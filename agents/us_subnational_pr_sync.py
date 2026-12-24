"""
US Subnational Monitor Git & Pull Request Sync Helper (Item 13).

Guarantees two invariants:
  1. On a week with NO tracker changes and NO new localities:
     - Commits routine state/latest files to `main`, pushes `main`, and exits 0 without touching PRs.
  2. On a week WITH tracker changes OR >=1 new locality detected:
     - Commits ONLY `us_subnational_latest.json` and `us_subnational_latest.md` to `main` (so the
       monitoring log and weekly digest on `main` never lose the record of the detected change,
       while `us_subnational_state.json` on `main` remains at the last human-validated baseline).
     - Checks out `radar/us-subnational-updates` from `main`, writes dedicated review proposal
       artifacts (`us_subnational_review_proposal.json` and `.md`), stages `us_subnational_state.json`,
       commits on `radar/us-subnational-updates` (guaranteed >= 1 commit ahead of `main`),
       pushes `radar/us-subnational-updates`, and creates or updates the open review PR.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any


def _run(cmd: list[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=str(cwd), text=True, capture_output=True, check=check)


def _git_has_staged_changes(repo_dir: Path) -> bool:
    p = _run(["git", "diff", "--staged", "--quiet"], cwd=repo_dir, check=False)
    return p.returncode != 0


def sync_us_subnational_outputs(
    repo_dir: Path,
    branch_name: str = "radar/us-subnational-updates",
    base_branch: str = "main",
    push: bool = True,
    manage_pr: bool = False,
) -> dict[str, Any]:
    out_dir = repo_dir / "agents" / "output"
    latest_json = out_dir / "us_subnational_latest.json"
    latest_md = out_dir / "us_subnational_latest.md"
    state_json = out_dir / "us_subnational_state.json"
    prop_json = out_dir / "us_subnational_review_proposal.json"
    prop_md = out_dir / "us_subnational_review_proposal.md"

    report = json.loads(latest_json.read_text(encoding="utf-8"))
    has_tracker_changes = bool(report.get("has_tracker_changes"))
    new_locs = report.get("new_localities_detected") or []
    needs_review = has_tracker_changes or len(new_locs) > 0

    result: dict[str, Any] = {
        "needs_review": needs_review,
        "has_tracker_changes": has_tracker_changes,
        "new_localities_count": len(new_locs),
        "main_committed": False,
        "review_branch_commits_ahead": 0,
        "pr_action": "none",
    }

    if not needs_review:
        _run(["git", "add", str(state_json), str(latest_json), str(latest_md)], cwd=repo_dir)
        if _git_has_staged_changes(repo_dir):
            _run(["git", "commit", "-m", "chore(us-subnational): weekly US state & local surveillance check"], cwd=repo_dir)
            result["main_committed"] = True
            if push:
                _run(["git", "pull", "--rebase", "origin", base_branch], cwd=repo_dir, check=False)
                _run(["git", "push", "origin", base_branch], cwd=repo_dir)
        return result

    # Preserve the updated state content in memory before resetting it on main
    new_state_bytes = state_json.read_bytes() if state_json.exists() else b"{}\n"

    # 1) Commit latest report to main while keeping state_json at the human-validated baseline on main
    _run(["git", "checkout", "--", str(state_json)], cwd=repo_dir, check=False)
    _run(["git", "add", str(latest_json), str(latest_md)], cwd=repo_dir)
    if _git_has_staged_changes(repo_dir):
        _run(
            ["git", "commit", "-m", "chore(us-subnational): record detected US tracker/locality updates"],
            cwd=repo_dir,
        )
        result["main_committed"] = True
        if push:
            _run(["git", "pull", "--rebase", "origin", base_branch], cwd=repo_dir, check=False)
            _run(["git", "push", "origin", base_branch], cwd=repo_dir)

    # 2) Create/update review branch from base_branch with proposal + updated state
    _run(["git", "checkout", "-B", branch_name, base_branch], cwd=repo_dir)
    state_json.write_bytes(new_state_bytes)
    proposal_payload = {
        "generated_at_utc": report.get("generated_at_utc"),
        "has_tracker_changes": has_tracker_changes,
        "new_localities_detected": new_locs,
        "changed_trackers": [tc for tc in report.get("tracker_checks", []) if tc.get("changed")],
    }
    prop_json.write_text(json.dumps(proposal_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    prop_md.write_text(latest_md.read_text(encoding="utf-8"), encoding="utf-8")

    _run(["git", "add", str(state_json), str(prop_json), str(prop_md)], cwd=repo_dir)
    if _git_has_staged_changes(repo_dir):
        _run(
            [
                "git",
                "commit",
                "-m",
                f"chore(us-subnational): review proposal ({len(new_locs)} new localities, tracker_changes={has_tracker_changes})",
            ],
            cwd=repo_dir,
        )

    ahead_out = _run(["git", "rev-list", "--count", f"{base_branch}..{branch_name}"], cwd=repo_dir).stdout.strip()
    ahead = int(ahead_out or "0")
    result["review_branch_commits_ahead"] = ahead

    if push and ahead > 0:
        _run(["git", "push", "-f", "origin", branch_name], cwd=repo_dir)

    if manage_pr and ahead > 0:
        pr_list = _run(
            ["gh", "pr", "list", "--head", branch_name, "--state", "open", "--json", "number", "--jq", ".[0].number"],
            cwd=repo_dir,
            check=False,
        )
        existing_pr = pr_list.stdout.strip()
        if existing_pr:
            _run(["gh", "pr", "edit", existing_pr, "--body-file", str(prop_md)], cwd=repo_dir)
            result["pr_action"] = f"updated:{existing_pr}"
        else:
            _run(
                [
                    "gh",
                    "pr",
                    "create",
                    "--base",
                    base_branch,
                    "--head",
                    branch_name,
                    "--title",
                    "US Subnational Monitor: Official Tracker or Municipality Updates Detected",
                    "--body-file",
                    str(prop_md),
                ],
                cwd=repo_dir,
            )
            result["pr_action"] = "created"

    # Return working tree to base_branch cleanly
    _run(["git", "checkout", base_branch], cwd=repo_dir)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync US subnational monitoring outputs and review PR branch.")
    parser.add_argument("--repo-dir", default=".", help="Path to git repository root")
    parser.add_argument("--no-push", action="store_true", help="Do not push to origin")
    parser.add_argument("--manage-pr", action="store_true", help="Create or update PR via gh CLI")
    args = parser.parse_args()
    res = sync_us_subnational_outputs(
        repo_dir=Path(args.repo_dir).resolve(),
        push=not args.no_push,
        manage_pr=args.manage_pr,
    )
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
