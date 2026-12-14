"""
Human-in-the-Loop Regulatory Profile Diff & Proposal Generator:
Compares accumulated Regulatory Radar signals (web/data/news_updates.json)
against the authoritative country inventory (web/data/policies.json) and
produces structured update proposals for GitHub Pull Request review.
"""

from __future__ import annotations

import argparse
import json
import os
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agents.orchestrator import _has_legislative_change_signal

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_POLICIES_PATH = ROOT / "web" / "data" / "policies.json"
DEFAULT_NEWS_PATH = ROOT / "web" / "data" / "news_updates.json"
DEFAULT_OUTPUT_JSON = ROOT / "agents" / "output" / "profile_update_proposals.json"
DEFAULT_OUTPUT_MD = ROOT / "agents" / "output" / "profile_update_pr_body.md"

STRONG_STAGES = {
    "enacted_in_force",
    "enacted_pending",
    "proposed_bill",
    "litigation_challenge",
    "reversed_repealed",
}


def _synthesize_with_gemini(
    api_key: str,
    proposal: dict[str, Any],
) -> dict[str, Any] | None:
    """Optionally synthesize bilingual proposed summary and suggested status using Gemini 2.5 Flash."""
    try:
        from google import genai  # type: ignore
        from google.genai import types  # type: ignore

        client = genai.Client(api_key=api_key)
        compact = {
            "iso3": proposal["iso3"],
            "country": proposal["country_name_en"],
            "proposal_type": proposal["proposal_type"],
            "current_snapshot": proposal["current_snapshot"],
            "detected_stages": proposal["detected_stages"],
            "detected_menthol_signals": proposal["detected_menthol_signals"],
            "evidence_headlines": [
                {
                    "date": e["published_date"],
                    "title": e["title_en"],
                    "stage": e["regulatory_stage"],
                    "menthol": e["menthol_signal"],
                    "source": e["source"],
                }
                for e in proposal["evidence_articles"][:5]
            ],
        }
        prompt = (
            "You are a senior tobacco-control regulatory analyst assisting human curators. "
            "Given the current policy baseline and recent Regulatory Radar headlines, synthesize a concise, cautious draft proposal.\n"
            "Return ONLY valid JSON with keys:\n"
            "  \"proposed_summary_en\": string (1-2 sentences),\n"
            "  \"proposed_summary_pt\": string (1-2 sentences in Brazilian Portuguese),\n"
            "  \"suggested_status\": \"in_force\" | \"in_force_litigation\" | \"enacted_not_operative\" | \"reversed\" | \"verify_no_change\",\n"
            "  \"suggested_menthol_status\": \"banned\" | \"partial_or_product_specific\" | \"exempted\" | \"not_applicable\" | \"verify_no_change\",\n"
            "  \"rationale\": string (brief explanation why human verification is warranted).\n"
            f"Input:\n{json.dumps(compact, ensure_ascii=False)}"
        )
        resp = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1,
            ),
        )
        raw = re.sub(r"^```(?:json)?|```$", "", (resp.text or "").strip(), flags=re.M).strip()
        parsed = json.loads(raw)
        if isinstance(parsed, dict) and parsed.get("proposed_summary_en"):
            return parsed
    except Exception as exc:
        print(f"[ProfileUpdater] Gemini fallback for {proposal['iso3']}: {type(exc).__name__}: {exc}")
    return None


def _build_deterministic_actions(
    proposal_type: str,
    current_snapshot: dict[str, Any] | None,
    stages: list[str],
    menthol_signals: list[str],
    articles: list[dict[str, Any]],
) -> tuple[str, list[str], list[str]]:
    """Compute confidence level and concise bilingual review actions deterministically."""
    has_enacted_or_lit = bool(
        set(stages) & {"enacted_in_force", "enacted_pending", "litigation_challenge", "reversed_repealed"}
    )
    confidence = "high" if (len(articles) >= 2 and has_enacted_or_lit) else ("medium" if has_enacted_or_lit else "low")

    actions_en: list[str] = []
    actions_pt: list[str] = []
    if proposal_type == "new_jurisdiction":
        actions_en.append("Verify primary legislation text before adding jurisdiction to policies.json.")
        actions_pt.append("Confirmar o texto legal primário antes de adicionar a jurisdição ao policies.json.")
    else:
        cur_status = (current_snapshot or {}).get("status", "")
        if "reversed_repealed" in stages and cur_status != "reversed":
            actions_en.append("Check whether active ban was repealed, withdrawn, or modified.")
            actions_pt.append("Verificar se a norma vigente foi revogada, retirada ou alterada.")
        if "litigation_challenge" in stages and cur_status != "in_force_litigation":
            actions_en.append("Verify court injunction or constitutional challenge status.")
            actions_pt.append("Verificar eventual decisão judicial, liminar ou contestação ativa.")
        if "enacted_in_force" in stages and cur_status == "enacted_not_operative":
            actions_en.append("Check if previously enacted measure has now entered into force.")
            actions_pt.append("Confirmar se a norma antes não vigente já entrou em vigor.")
        if "proposed_bill" in stages:
            actions_en.append("Track bill progression or subnational adoption status.")
            actions_pt.append("Acompanhar tramitação do projeto ou adoção subnacional.")
        if any(m in ("banned", "exempted") for m in menthol_signals):
            actions_en.append("Verify whether menthol status or exemptions changed.")
            actions_pt.append("Conferir se houve mudança no status ou nas exceções do mentol.")
        if not actions_en:
            actions_en.append("Review recent enforcement/regulatory update against 2026 baseline summary.")
            actions_pt.append("Conferir atualização regulatória recente em comparação à base de 2026.")

    return confidence, actions_en, actions_pt


def generate_proposals(
    policies_path: Path = DEFAULT_POLICIES_PATH,
    news_path: Path = DEFAULT_NEWS_PATH,
    since_date: str | None = None,
    min_score: int = 65,
    use_llm: bool = False,
    apply_draft: bool = False,
    output_json: Path = DEFAULT_OUTPUT_JSON,
    output_md: Path = DEFAULT_OUTPUT_MD,
) -> dict[str, Any]:
    if not policies_path.exists():
        raise FileNotFoundError(f"Policies JSON not found: {policies_path}")
    if not news_path.exists():
        raise FileNotFoundError(f"News updates JSON not found: {news_path}")

    policies_data = json.loads(policies_path.read_text(encoding="utf-8"))
    news_data = json.loads(news_path.read_text(encoding="utf-8"))

    baseline_date = policies_data.get("metadata", {}).get("baseline_date", "2026-11-23")
    effective_since = since_date or baseline_date
    by_iso = {j["iso3"]: j for j in policies_data.get("jurisdictions", []) if j.get("iso3")}

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for art in news_data.get("articles", []):
        iso3 = art.get("country_iso3")
        if not iso3 or iso3 == "EUR":
            continue
        pub_date = art.get("published_date") or ""
        if effective_since and pub_date < effective_since:
            continue
        stage = art.get("regulatory_stage", "")
        if stage == "product_launch":
            continue
        score = int(art.get("relevance_score", 0))
        if stage in STRONG_STAGES or (score >= min_score and _has_legislative_change_signal(art)):
            grouped[iso3].append(art)

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    llm_enabled = bool(use_llm and api_key)

    proposals: list[dict[str, Any]] = []
    for iso3, arts in grouped.items():
        arts_sorted = sorted(
            arts,
            key=lambda a: (a.get("published_date", ""), int(a.get("relevance_score", 0))),
            reverse=True,
        )
        reg = by_iso.get(iso3)
        proposal_type = "mapped_update" if reg else "new_jurisdiction"

        stages = list(dict.fromkeys(a.get("regulatory_stage", "enforcement_update") for a in arts_sorted))
        menthol_signals = list(
            dict.fromkeys(
                a.get("menthol_signal")
                for a in arts_sorted
                if a.get("menthol_signal") and a.get("menthol_signal") != "none"
            )
        )
        cats = list(dict.fromkeys(c for a in arts_sorted for c in (a.get("policy_categories") or [])))

        current_snapshot = (
            {
                "status": reg.get("status"),
                "menthol_status": reg.get("menthol_status"),
                "last_update_year": reg.get("last_update_year"),
                "has_2025_2026_update": reg.get("has_2025_2026_update"),
                "taxonomy_2024": reg.get("taxonomy_2024"),
            }
            if reg
            else None
        )

        confidence, actions_en, actions_pt = _build_deterministic_actions(
            proposal_type, current_snapshot, stages, menthol_signals, arts_sorted
        )

        top = arts_sorted[0]
        latest_date = top.get("published_date", "")
        headline_en = top.get("title_en") or top.get("title_original", "")
        prop_record: dict[str, Any] = {
            "iso3": iso3,
            "country_name_en": (reg or {}).get("name_en") or top.get("country_name_en") or iso3,
            "country_name_pt": (reg or {}).get("name_pt") or top.get("country_name_pt") or iso3,
            "proposal_type": proposal_type,
            "confidence": confidence,
            "latest_evidence_date": latest_date,
            "current_snapshot": current_snapshot,
            "detected_stages": stages,
            "detected_menthol_signals": menthol_signals,
            "detected_categories": cats,
            "suggested_review_actions_en": actions_en,
            "suggested_review_actions_pt": actions_pt,
            "proposed_summary_en": f"Radar signal ({latest_date}, {top.get('source', 'News')}): {headline_en}",
            "proposed_summary_pt": f"Sinal do Radar ({latest_date}, {top.get('source', 'Notícia')}): {headline_en}",
            "evidence_articles": [
                {
                    "published_date": a.get("published_date", ""),
                    "language": a.get("language_code", ""),
                    "title_en": a.get("title_en") or a.get("title_original", ""),
                    "source": a.get("source", ""),
                    "url": a.get("url", ""),
                    "regulatory_stage": a.get("regulatory_stage", ""),
                    "menthol_signal": a.get("menthol_signal", "none"),
                    "relevance_score": int(a.get("relevance_score", 0)),
                }
                for a in arts_sorted[:5]
            ],
        }

        if llm_enabled:
            synth = _synthesize_with_gemini(api_key, prop_record)
            if synth:
                prop_record["proposed_summary_en"] = synth.get("proposed_summary_en") or prop_record["proposed_summary_en"]
                prop_record["proposed_summary_pt"] = synth.get("proposed_summary_pt") or prop_record["proposed_summary_pt"]
                prop_record["suggested_status"] = synth.get("suggested_status", "verify_no_change")
                prop_record["suggested_menthol_status"] = synth.get("suggested_menthol_status", "verify_no_change")
                prop_record["llm_rationale"] = synth.get("rationale", "")

        proposals.append(prop_record)

    conf_rank = {"high": 3, "medium": 2, "low": 1}
    proposals.sort(
        key=lambda p: (conf_rank.get(p["confidence"], 0), p["latest_evidence_date"], len(p["evidence_articles"])),
        reverse=True,
    )

    draft_applied_isos: list[str] = []
    if apply_draft:
        changed = False
        for prop in proposals:
            if prop["proposal_type"] == "mapped_update" and prop["confidence"] == "high":
                reg = by_iso.get(prop["iso3"])
                if not reg:
                    continue
                draft_en = f"[DRAFT REVIEW] {prop['proposed_summary_en']}"
                draft_pt = f"[REVISÃO PENDENTE] {prop['proposed_summary_pt']}"
                if not str(reg.get("update_2025_2026_summary_en", "")).startswith("[DRAFT REVIEW]"):
                    reg["has_2025_2026_update"] = True
                    reg["update_2025_2026_summary_en"] = draft_en
                    reg["update_2025_2026_summary_pt"] = draft_pt
                    draft_applied_isos.append(prop["iso3"])
                    changed = True
        if changed:
            policies_path.write_text(
                json.dumps(policies_data, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )

    conf_counts = Counter(p["confidence"] for p in proposals)
    payload = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "baseline_date": baseline_date,
            "since_date": effective_since,
            "min_score": min_score,
            "llm_synthesis_used": llm_enabled,
            "draft_applied_isos": draft_applied_isos,
            "proposals_count": len(proposals),
            "mapped_updates_count": sum(1 for p in proposals if p["proposal_type"] == "mapped_update"),
            "new_jurisdictions_count": sum(1 for p in proposals if p["proposal_type"] == "new_jurisdiction"),
            "confidence_counts": dict(conf_counts),
        },
        "proposals": proposals,
    }

    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    md_lines = [
        "# Proposed Regulatory Profile Updates (Human-in-the-Loop Review)",
        "",
        f"- **Generated at (UTC):** {payload['metadata']['generated_at_utc']}",
        f"- **Policies Baseline Date:** `{baseline_date}`",
        f"- **Radar Window (`--since`):** `>= {effective_since}`",
        f"- **Total Proposals:** `{len(proposals)}` "
        f"({payload['metadata']['mapped_updates_count']} mapped jurisdictions · "
        f"{payload['metadata']['new_jurisdictions_count']} new jurisdictions)",
        "",
    ]

    if not proposals:
        md_lines.append("_No post-baseline legislative or regulatory profile changes detected in this cycle._")
    else:
        md_lines.extend([
            "## Summary Table for Reviewer",
            "",
            "| ISO3 | Jurisdiction | Type | Confidence | Current Status | Detected Stages | Latest Signal |",
            "|---|---|---|---|---|---|---|",
        ])
        for p in proposals:
            cur = (p.get("current_snapshot") or {}).get("status") or "not_mapped"
            stages_str = ", ".join(p["detected_stages"])
            top_ev = p["evidence_articles"][0]
            md_lines.append(
                f"| `{p['iso3']}` | {p['country_name_en']} | `{p['proposal_type']}` | `{p['confidence']}` | "
                f"`{cur}` | `{stages_str}` | {p['latest_evidence_date']} ([{top_ev['source']}]({top_ev['url']})) |"
            )

        md_lines.extend(["", "## Detailed Evidence & Review Checklist", ""])
        for p in proposals:
            md_lines.append(f"### `{p['iso3']}` — {p['country_name_en']} ({p['proposal_type']} · `{p['confidence']}`)")
            md_lines.append(f"- **Proposed EN summary:** {p['proposed_summary_en']}")
            md_lines.append(f"- **Proposed PT summary:** {p['proposed_summary_pt']}")
            for act in p["suggested_review_actions_en"]:
                md_lines.append(f"- [ ] {act}")
            md_lines.append("- **Evidence links:**")
            for ev in p["evidence_articles"]:
                md_lines.append(
                    f"  - [{ev['published_date']}] ({ev['language'].upper()}, `{ev['regulatory_stage']}`) "
                    f"[{ev['title_en']}]({ev['url']}) — *{ev['source']}*"
                )
            md_lines.append("")

    output_md.parent.mkdir(parents=True, exist_ok=True)
    output_md.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate Human-in-the-Loop regulatory profile update proposals from Radar signals."
    )
    parser.add_argument("--policies", type=Path, default=DEFAULT_POLICIES_PATH)
    parser.add_argument("--news", type=Path, default=DEFAULT_NEWS_PATH)
    parser.add_argument("--since", default="", help="Override minimum evidence date YYYY-MM-DD (default: policies baseline_date)")
    parser.add_argument("--min-score", type=int, default=65)
    parser.add_argument("--use-llm", action="store_true", help="Synthesize summaries via Gemini if GEMINI_API_KEY is set")
    parser.add_argument("--apply-draft", action="store_true", help="Write conservative [DRAFT REVIEW] notes into policies.json for high-confidence mapped updates")
    parser.add_argument("--output-json", type=Path, default=DEFAULT_OUTPUT_JSON)
    parser.add_argument("--output-md", type=Path, default=DEFAULT_OUTPUT_MD)
    args = parser.parse_args()

    payload = generate_proposals(
        policies_path=args.policies,
        news_path=args.news,
        since_date=args.since.strip() or None,
        min_score=args.min_score,
        use_llm=args.use_llm,
        apply_draft=args.apply_draft,
        output_json=args.output_json,
        output_md=args.output_md,
    )
    meta = payload["metadata"]
    print(
        f"PROPOSALS_COUNT={meta['proposals_count']} | "
        f"mapped={meta['mapped_updates_count']} | "
        f"new={meta['new_jurisdictions_count']} | "
        f"since={meta['since_date']}"
    )


if __name__ == "__main__":
    main()
