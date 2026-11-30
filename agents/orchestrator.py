"""
Multi-Agent Orchestrator for the 20-Language Regulatory Radar — Global Observatory on Additives in Tobacco and Nicotine Products.

Usage:
  python -m agents.orchestrator
  python -m agents.orchestrator --languages en,pt,es,zh,fr --max-per-lang 8
  python -m agents.orchestrator --use-llm   (requires GEMINI_API_KEY env var)
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agents.classifier_agent import RegulatoryClassifierAgent
from agents.country_scouts import CountryScoutAgent, select_country_batch
from agents.language_agents import LanguageScoutAgent
from agents.languages_config import LANGUAGES_20
from agents.translator import TitleTranslator

ROOT = Path(__file__).resolve().parent.parent
POLICIES_PATH = ROOT / "web" / "data" / "policies.json"
DEFAULT_OUTPUT_JSON = ROOT / "web" / "data" / "news_updates.json"
DEFAULT_REPORT_MD = ROOT / "agents" / "output" / "regulatory_radar_latest.md"


def load_policies_jurisdictions() -> list[dict[str, Any]]:
    if not POLICIES_PATH.exists():
        return []
    data = json.loads(POLICIES_PATH.read_text(encoding="utf-8"))
    return data.get("jurisdictions", [])


def load_known_isos() -> set[str]:
    return {j["iso3"] for j in load_policies_jurisdictions() if j.get("iso3")}


def write_markdown_report(payload: dict[str, Any], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    meta = payload["metadata"]
    lines = [
        "# Global Observatory on Additives in Tobacco and Nicotine Products — 20-Language Regulatory Radar",
        "",
        f"- **Generated at (UTC):** {meta['generated_at_utc']}",
        f"- **Monitoring Window:** `>= {meta.get('min_date', '2025-01-01')}`",
        f"- **Classifier Mode:** `{meta['classifier_mode']}`",
        f"- **Taxonomy Baseline:** Oliveira da Silva & Bialous (*Tobacco Control* 2024; doi:10.1136/tc-2024-058622)",
        f"- **Active Language Scouts:** {meta['languages_succeeded']} / {meta['languages_configured']}",
        f"- **Mapped Jurisdiction Coverage:** {meta.get('mapped_jurisdictions_with_news', 0)} / {meta.get('mapped_jurisdictions_total', 0)} (country scouts run: {meta.get('country_scouts_run', 0)})",
        f"- **Total Classified Items:** {meta['total_items']} (merged history: {meta.get('history_merged_items', 0)})",
        f"- **Potential New Jurisdictions Flagged:** {meta['potential_new_jurisdictions_count']}",
        "",
        "## Coverage by Language (20 Scouts)",
        "",
        "| Code | Language | Native | WHO Regions | Items | Status |",
        "|---|---|---|---|---:|---|",
    ]
    for st in payload["language_stats"]:
        lines.append(
            f"| `{st['code']}` | {st['name_en']} | {st['native_name']} | "
            f"{', '.join(st['who_regions'])} | {st['items_count']} | {st['status']} |"
        )

    lines.extend(["", "## Monitoring Watchlist (Potential New Jurisdictions & Legislative Changes)", ""])
    watchlist = payload.get("monitoring_watchlist", [])
    if watchlist:
        lines.extend([
            "| ISO3 | Country | Watch Type | Mentions | Languages | 2024 Taxonomy | Stage | Latest Headline |",
            "|---|---|---|---:|---|---|---|---|",
        ])
        for w in watchlist:
            lines.append(
                f"| `{w['iso3']}` | {w['country_name_en']} | `{w['watch_type']}` | {w['articles_count']} | "
                f"{', '.join(w['languages'])} | {', '.join(w['policy_categories'])} | "
                f"`{', '.join(w['stages'])}` | {w['top_headline_en']} ({w['latest_date']}) |"
            )
    else:
        lines.append("_No monitoring watchlist entries detected in this run._")

    lines.extend(["", "## Top Classified Regulatory Updates", ""])
    for idx, art in enumerate(payload["articles"][:40], start=1):
        cats = ", ".join(art["policy_categories"])
        prods = ", ".join(art["products"])
        lines.append(
            f"### {idx}. [{art['language_code'].upper()}] {art['title_en']}\n"
            f"- **Jurisdiction:** {art['country_name_en']} (`{art['country_iso3'] or 'N/A'}`) · "
            f"**Delta:** `{art['baseline_delta']}` · **Stage:** `{art['regulatory_stage']}`\n"
            f"- **2024 Taxonomy:** `{cats}` · **Menthol:** `{art['menthol_signal']}` · **Products:** `{prods}`\n"
            f"- **Source:** {art['source']} ({art['published_date']}) · [Link]({art['url']})\n"
        )
    out_path.write_text("\n".join(lines), encoding="utf-8")


LEGISLATIVE_CHANGE_CUES = re.compile(
    r"(bill|propos|plan|prepar|draft|amend|consult|new law|passes|approved|ban|prohibit|restrict|withdr|repeal|revers|overturn|lawsuit|court|injunction|litigation|appeal|debate|consider|expand|extend|effective|202[5-9]|projeto|proposta|prepara|nova lei|aprova|proibi|restring|altera|liminar|processo|justiça|debate)",
    re.I,
)
INFO_ONLY_HEADLINE = re.compile(r"^(are |what |how |why |can you )", re.I)


def _has_legislative_change_signal(art: dict[str, Any]) -> bool:
    stage = art.get("regulatory_stage", "")
    title_en = (art.get("title_en") or art.get("title_original") or "").strip()
    if INFO_ONLY_HEADLINE.match(title_en):
        return False
    if stage in {"proposed_bill", "enacted_pending", "litigation_challenge", "reversed_repealed"}:
        return True
    if stage == "enacted_in_force":
        return True
    return bool(LEGISLATIVE_CHANGE_CUES.search(f"{title_en} {art.get('title_original', '')}"))


def aggregate_monitoring_watchlist(
    classified: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Aggregate uniquely by country across both new jurisdictions and mapped countries with potential legislative changes."""
    grouped: dict[str, dict[str, Any]] = {}
    for art in classified:
        delta = art.get("baseline_delta")
        iso3 = art.get("country_iso3")
        if not iso3:
            continue
        if delta == "potential_new_jurisdiction":
            watch_type = "new_jurisdiction"
        elif delta == "known_jurisdiction_update" and _has_legislative_change_signal(art):
            watch_type = "potential_legislative_change"
        else:
            continue

        bucket = grouped.get(iso3)
        if bucket is None:
            grouped[iso3] = {
                "iso3": iso3,
                "country_name_en": art.get("country_name_en") or iso3,
                "country_name_pt": art.get("country_name_pt") or art.get("country_name_en") or iso3,
                "watch_type": watch_type,
                "articles_count": 1,
                "languages": [art["language_code"]],
                "policy_categories": list(art.get("policy_categories") or []),
                "products": list(art.get("products") or []),
                "stages": [art.get("regulatory_stage", "enforcement_update")],
                "menthol_signals": (
                    [art["menthol_signal"]]
                    if art.get("menthol_signal") and art["menthol_signal"] != "none"
                    else []
                ),
                "latest_date": art.get("published_date", ""),
                "max_relevance_score": int(art.get("relevance_score", 0)),
                "top_headline_en": art.get("title_en") or art.get("title_original", ""),
                "top_headline_original": art.get("title_original", ""),
                "top_url": art.get("url", ""),
                "top_source": art.get("source", ""),
            }
        else:
            # Prefer new_jurisdiction if ever mixed, though ISO3 sets are disjoint
            if watch_type == "new_jurisdiction":
                bucket["watch_type"] = "new_jurisdiction"
            bucket["articles_count"] += 1
            if art["language_code"] not in bucket["languages"]:
                bucket["languages"].append(art["language_code"])
            for cat in art.get("policy_categories") or []:
                if cat not in bucket["policy_categories"]:
                    bucket["policy_categories"].append(cat)
            for prod in art.get("products") or []:
                if prod not in bucket["products"]:
                    bucket["products"].append(prod)
            st = art.get("regulatory_stage")
            if st and st not in bucket["stages"]:
                bucket["stages"].append(st)
            ms = art.get("menthol_signal")
            if ms and ms != "none" and ms not in bucket["menthol_signals"]:
                bucket["menthol_signals"].append(ms)
            score = int(art.get("relevance_score", 0))
            if score > bucket["max_relevance_score"]:
                bucket["max_relevance_score"] = score
            if art.get("published_date", "") > bucket["latest_date"]:
                bucket["latest_date"] = art.get("published_date", "")
                bucket["top_headline_en"] = art.get("title_en") or art.get("title_original", "")
                bucket["top_headline_original"] = art.get("title_original", "")
                bucket["top_url"] = art.get("url", "")
                bucket["top_source"] = art.get("source", "")

    watchlist = list(grouped.values())
    for item in watchlist:
        item["languages"].sort()
    watchlist.sort(
        key=lambda x: (
            x["latest_date"],
            x["max_relevance_score"],
            x["articles_count"],
        ),
        reverse=True,
    )
    return watchlist


def _merge_with_history(
    new_classified: list[dict[str, Any]],
    existing_articles: list[dict[str, Any]],
    min_date: str,
    max_per_country: int = 8,
) -> tuple[list[dict[str, Any]], int]:
    """Merge new classified articles with historical articles, deduplicating and capping per country."""
    combined: list[dict[str, Any]] = []
    seen_urls: set[str] = set()
    seen_titles: set[str] = set()

    # Process new_classified first so fresh / Gemini-classified entries win over older entries
    for src in (new_classified, existing_articles):
        is_hist = src is existing_articles
        for it in src:
            pub_date = it.get("published_date") or ""
            if min_date and pub_date < min_date:
                continue
            u = (it.get("url") or "").split("?")[0].strip()
            t = re.sub(r"\W+", "", (it.get("title_original") or "").lower())[:65]
            if (u and u in seen_urls) or (t and t in seen_titles):
                continue
            if u:
                seen_urls.add(u)
            if t:
                seen_titles.add(t)
            combined.append((it, is_hist))

    combined.sort(
        key=lambda pair: (pair[0].get("published_date", ""), int(pair[0].get("relevance_score", 0))),
        reverse=True,
    )

    capped: list[dict[str, Any]] = []
    per_iso_counts: Counter[str] = Counter()
    hist_kept = 0
    for art, is_hist in combined:
        iso_bucket = art.get("country_iso3") or "GLOBAL"
        limit = 30 if iso_bucket in ("GLOBAL", "EUR") else max(1, max_per_country)
        if per_iso_counts[iso_bucket] >= limit:
            continue
        per_iso_counts[iso_bucket] += 1
        capped.append(art)
        if is_hist:
            hist_kept += 1

    return capped, hist_kept


def backfill_missing_translations(articles: list[dict[str, Any]]) -> int:
    """Translate any non-English articles whose title_en is still missing or identical to title_original."""
    missing = [
        a
        for a in articles
        if a.get("language_code") != "en"
        and (not a.get("title_en") or a["title_en"].strip() == (a.get("title_original") or "").strip())
    ]
    if not missing:
        return 0
    translator = TitleTranslator()
    translations = translator.translate_batch(missing)
    updated = 0
    for idx, art in enumerate(missing):
        orig = (art.get("title_original") or "").strip()
        en_title = (translations.get(idx) or "").strip()
        if en_title and en_title != orig:
            art["title_en"] = en_title
            art["is_translated_en"] = True
            updated += 1
    return updated


def run_radar(
    selected_langs: list[dict[str, Any]],
    max_per_lang: int = 6,
    use_llm: bool = False,
    min_date: str = "2025-01-01",
    output_json: Path = DEFAULT_OUTPUT_JSON,
    report_md: Path = DEFAULT_REPORT_MD,
    country_mode: str = "all",
    country_batch_size: int = 16,
    country_isos: list[str] | None = None,
    max_per_country: int = 3,
    merge_existing: bool = True,
    max_history_per_country: int = 8,
) -> dict[str, Any]:
    jurisdictions = load_policies_jurisdictions()
    known_isos = {j["iso3"] for j in jurisdictions if j.get("iso3")}
    raw_items: list[dict[str, Any]] = []
    lang_results: dict[str, dict[str, Any]] = {}

    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {
            pool.submit(LanguageScoutAgent(cfg, min_date=min_date).fetch, max_per_lang): cfg
            for cfg in selected_langs
        }
        for fut in as_completed(futures):
            cfg = futures[fut]
            try:
                res = fut.result()
            except Exception as exc:
                res = {
                    "language_code": cfg["code"],
                    "status": "error",
                    "errors": [str(exc)],
                    "items": [],
                }
            lang_results[cfg["code"]] = res
            raw_items.extend(res["items"])

    selected_countries = select_country_batch(
        jurisdictions,
        mode=country_mode,
        batch_size=country_batch_size,
        isos=country_isos,
    )
    country_scouts_run = len(selected_countries)
    if selected_countries:
        with ThreadPoolExecutor(max_workers=6) as cpool:
            cfutures = {
                cpool.submit(CountryScoutAgent(timeout=10, min_date=min_date).fetch_for_jurisdiction, j, max_per_country): j
                for j in selected_countries
            }
            for fut in as_completed(cfutures):
                try:
                    cres = fut.result()
                    raw_items.extend(cres.get("items", []))
                except Exception:
                    pass

    # Global deduplication across languages/countries by normalized URL & title + strict date floor
    deduped: list[dict[str, Any]] = []
    seen_urls: set[str] = set()
    seen_titles: set[str] = set()
    for it in raw_items:
        if min_date and (it.get("published_date") or "") < min_date:
            continue
        u = it["url"].split("?")[0].strip()
        t = re.sub(r"\W+", "", it["title_original"].lower())[:65]
        if (u and u in seen_urls) or (t and t in seen_titles):
            continue
        if u:
            seen_urls.add(u)
        if t:
            seen_titles.add(t)
        deduped.append(it)

    classifier = RegulatoryClassifierAgent(known_isos=known_isos, use_llm=use_llm)
    newly_classified = classifier.classify_all(deduped)

    existing_articles: list[dict[str, Any]] = []
    if merge_existing and output_json.exists():
        try:
            prev = json.loads(output_json.read_text(encoding="utf-8"))
            existing_articles = prev.get("articles", [])
        except Exception:
            existing_articles = []

    if merge_existing and existing_articles:
        classified, history_merged_items = _merge_with_history(
            newly_classified,
            existing_articles,
            min_date=min_date,
            max_per_country=max_history_per_country,
        )
    else:
        newly_classified.sort(
            key=lambda x: (x["published_date"], x["relevance_score"]),
            reverse=True,
        )
        classified = newly_classified
        history_merged_items = 0

    backfill_missing_translations(classified)

    per_lang_counts = Counter(a["language_code"] for a in classified)
    per_cat_counts = Counter(c for a in classified for c in a["policy_categories"])
    per_stage_counts = Counter(a["regulatory_stage"] for a in classified)
    country_coverage = dict(
        Counter(
            a["country_iso3"]
            for a in classified
            if a.get("country_iso3") in known_isos
        )
    )

    language_stats = []
    for cfg in selected_langs:
        code = cfg["code"]
        r = lang_results.get(code, {})
        language_stats.append(
            {
                "code": code,
                "name_en": cfg["name_en"],
                "name_pt": cfg["name_pt"],
                "native_name": cfg["native_name"],
                "who_regions": cfg["who_regions"],
                "items_count": per_lang_counts.get(code, 0),
                "status": r.get("status", "ok"),
                "errors": r.get("errors", []),
            }
        )

    monitoring_watchlist = aggregate_monitoring_watchlist(classified)
    potential_new_only = [w for w in monitoring_watchlist if w["watch_type"] == "new_jurisdiction"]
    potential_changes_only = [
        w for w in monitoring_watchlist if w["watch_type"] == "potential_legislative_change"
    ]

    payload = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "min_date": min_date,
            "classifier_mode": classifier.mode,
            "taxonomy_basis": "Oliveira da Silva & Bialous, Tobacco Control 2024 (doi:10.1136/tc-2024-058622)",
            "languages_configured": len(selected_langs),
            "languages_succeeded": sum(1 for s in language_stats if s["status"] != "error"),
            "languages_with_hits": sum(1 for s in language_stats if s["items_count"] > 0),
            "country_scouts_run": country_scouts_run,
            "mapped_jurisdictions_total": len(known_isos),
            "mapped_jurisdictions_with_news": len(country_coverage),
            "country_coverage": country_coverage,
            "history_merged_items": history_merged_items,
            "total_items": len(classified),
            "monitoring_watchlist_count": len(monitoring_watchlist),
            "potential_new_jurisdictions_count": len(potential_new_only),
            "potential_legislative_changes_count": len(potential_changes_only),
            "potential_new_articles_count": sum(w["articles_count"] for w in potential_new_only),
            "known_jurisdiction_updates_count": sum(
                1 for a in classified if a["baseline_delta"] == "known_jurisdiction_update"
            ),
            "category_counts": dict(per_cat_counts),
            "stage_counts": dict(per_stage_counts),
        },
        "language_stats": language_stats,
        "monitoring_watchlist": monitoring_watchlist,
        "potential_new_jurisdictions": potential_new_only,
        "articles": classified,
    }

    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    write_markdown_report(payload, report_md)
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the 20-language Regulatory Radar for the Global Observatory on Additives in Tobacco and Nicotine Products."
    )
    parser.add_argument(
        "--languages",
        default="all",
        help="Comma-separated language codes (e.g., en,pt,zh) or 'all'",
    )
    parser.add_argument(
        "--max-per-lang",
        type=int,
        default=6,
        help="Maximum articles per language scout (default: 6)",
    )
    parser.add_argument(
        "--use-llm",
        action="store_true",
        help="Enable Gemini LLM translation & classification when GEMINI_API_KEY is set",
    )
    parser.add_argument(
        "--min-date",
        default="2025-01-01",
        help="Minimum publication date YYYY-MM-DD (default: 2025-01-01)",
    )
    parser.add_argument(
        "--country-mode",
        choices=["all", "batch", "none"],
        default="all",
        help="Country-targeted scout mode (default: all 63 mapped jurisdictions)",
    )
    parser.add_argument(
        "--country-batch-size",
        type=int,
        default=16,
        help="Batch size when --country-mode=batch (default: 16)",
    )
    parser.add_argument(
        "--country-isos",
        default="",
        help="Optional comma-separated ISO3 list for targeted run (e.g., CAN,USA)",
    )
    parser.add_argument(
        "--max-per-country",
        type=int,
        default=3,
        help="Maximum new items fetched per country scout (default: 3)",
    )
    parser.add_argument(
        "--no-merge-existing",
        action="store_true",
        help="Do not merge with historical items in existing news_updates.json",
    )
    parser.add_argument(
        "--max-history-per-country",
        type=int,
        default=8,
        help="Maximum retained historical articles per country (default: 8)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_JSON,
        help="Output JSON path (default: web/data/news_updates.json)",
    )
    args = parser.parse_args()

    if args.languages.strip().lower() == "all":
        selected = LANGUAGES_20
    else:
        wanted = {x.strip().lower() for x in args.languages.split(",") if x.strip()}
        selected = [cfg for cfg in LANGUAGES_20 if cfg["code"] in wanted]

    iso_list = [x.strip().upper() for x in args.country_isos.split(",") if x.strip()] or None

    payload = run_radar(
        selected_langs=selected,
        max_per_lang=args.max_per_lang,
        use_llm=args.use_llm,
        min_date=args.min_date,
        output_json=args.output,
        country_mode=args.country_mode,
        country_batch_size=args.country_batch_size,
        country_isos=iso_list,
        max_per_country=args.max_per_country,
        merge_existing=not args.no_merge_existing,
        max_history_per_country=args.max_history_per_country,
    )
    meta = payload["metadata"]
    print(
        f"20-Language Radar complete ({meta['classifier_mode']}):\n"
        f"  - Languages active: {meta['languages_succeeded']}/{meta['languages_configured']} "
        f"(with hits: {meta['languages_with_hits']})\n"
        f"  - Mapped jurisdictions covered: {meta.get('mapped_jurisdictions_with_news', 0)}/{meta.get('mapped_jurisdictions_total', 0)} "
        f"(country scouts run: {meta.get('country_scouts_run', 0)})\n"
        f"  - Total classified articles: {meta['total_items']} (merged history: {meta.get('history_merged_items', 0)})\n"
        f"  - Known jurisdiction updates: {meta['known_jurisdiction_updates_count']} | "
        f"Potential new jurisdictions: {meta['potential_new_jurisdictions_count']}"
    )


if __name__ == "__main__":
    main()
