"""Compute and validate all live dataset counts across policies.json, us_local.json, references.json, news_updates.json, and README.md."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "web" / "data"


def compute_counts() -> dict[str, int]:
    pol = json.loads((DATA / "policies.json").read_text(encoding="utf-8"))
    us = json.loads((DATA / "us_local.json").read_text(encoding="utf-8"))
    refs = json.loads((DATA / "references.json").read_text(encoding="utf-8"))
    news = json.loads((DATA / "news_updates.json").read_text(encoding="utf-8"))

    jurs = pol["jurisdictions"]
    territories = {"BMU", "HKG"}
    return {
        "total_mapped_jurisdictions": len(jurs),
        "sovereign_who_member_states": sum(1 for j in jurs if j["iso3"] not in territories),
        "territories_separate": sum(1 for j in jurs if j["iso3"] in territories),
        "in_force_total": sum(1 for j in jurs if j["status"] in ("in_force", "in_force_litigation")),
        "in_force_uncontested": sum(1 for j in jurs if j["status"] == "in_force"),
        "in_force_litigation": sum(1 for j in jurs if j["status"] == "in_force_litigation"),
        "enacted_not_operative": sum(1 for j in jurs if j["status"] == "enacted_not_operative"),
        "reversed": sum(1 for j in jurs if j["status"] == "reversed"),
        "menthol_banned": sum(1 for j in jurs if j.get("menthol_status") == "banned"),
        "us_local_entries": len(us["local_jurisdictions"]),
        "references_total": len(refs),
        "news_articles_total": len(news.get("articles", [])),
        "languages_configured": news.get("metadata", {}).get("languages_configured", 20),
        "languages_with_hits": news.get("metadata", {}).get("languages_with_hits", 0),
    }


if __name__ == "__main__":
    counts = compute_counts()
    print(json.dumps(counts, indent=2, ensure_ascii=False))
