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
import unicodedata
import urllib.parse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agents.classifier_agent import RegulatoryClassifierAgent
from agents.country_scouts import (
    CountryScoutAgent,
    EAST_AFRICA_WATCH_JURISDICTIONS,
    select_country_batch,
)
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
        if not iso3 or art.get("regulatory_stage") == "product_launch":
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


_TRACKING_QUERY_PARAMS = {
    "outputtype", "amp", "oc", "utm_source", "utm_medium", "utm_campaign",
    "utm_term", "utm_content", "fbclid", "gclid", "mc_cid", "mc_eid",
}


def _normalize_url(url: str | None) -> str:
    """Normalize article URLs by removing tracking/AMP query parameters and trailing slashes."""
    raw = (url or "").strip()
    if not raw:
        return ""
    try:
        p = urllib.parse.urlsplit(raw)
        host = p.netloc.lower()
        if host.startswith("www."):
            host = host[4:]
        path = p.path.rstrip("/")
        if host == "news.google.com":
            return f"{p.scheme.lower()}://{host}{path}"
        kept_q = [
            (k, v)
            for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=False)
            if k.lower() not in _TRACKING_QUERY_PARAMS
        ]
        return urllib.parse.urlunsplit(
            (p.scheme.lower(), host, path, urllib.parse.urlencode(kept_q), "")
        )
    except Exception:
        return raw.split("?")[0].strip().rstrip("/")


def _normalize_source(source: str | None) -> str:
    """Normalize publisher source names to catch multilingual editions of the same outlet."""
    s = (source or "").strip().lower()
    s = re.sub(r"^https?://", "", s)
    s = re.sub(r"^www\.", "", s).strip("/")
    if "2firsts" in s:
        return "2firsts"
    if "hindustan times" in s or "hindustantimes" in s:
        return "hindustan times"
    if "detik" in s:
        return "detik"
    if "cadenaser" in s or "cadena ser" in s:
        return "cadena ser"
    return s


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
            u = _normalize_url(it.get("url"))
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
        if iso_bucket in ("GLOBAL", "EUR"):
            limit = 30
        elif iso_bucket == "USA":
            limit = max(20, max_per_country)
        else:
            limit = max(1, max_per_country)
        if per_iso_counts[iso_bucket] >= limit:
            continue
        per_iso_counts[iso_bucket] += 1
        capped.append(art)
        if is_hist:
            hist_kept += 1

    return capped, hist_kept


_ABBREV_BEFORE_DOT_RE = re.compile(
    r"\b(?:no|dr|mr|mrs|ms|prof|st|art|sec|inc|ltd|vs|etc|fig|vol|al|u\.s|u\.k)$",
    re.I,
)


def _sanitize_source(source: str | None) -> str:
    """Strip stray separator punctuation from publisher source strings."""
    return re.sub(r"\s+", " ", str(source or "")).strip(" -–—|:")


def _sanitize_headline(text: str | None, max_len: int = 165) -> str:
    """Normalize Unicode styling, join paragraph headers, collapse whitespace, and trim long social posts."""
    s = unicodedata.normalize("NFKC", str(text or "")).strip()
    s = re.sub(
        r"^([^\n]{3,80}?)(?<![.!?:;—–-])\s*\n\s*\n+\s*",
        r"\1 — ",
        s,
    )
    s = re.sub(r"\s+", " ", s).strip(" -–—|:")
    if len(s) <= max_len:
        return s
    sent_ends: list[int] = []
    for m in re.finditer(r"[.!?](?:\s|$)", s[: max_len + 1]):
        if m.start() < 55:
            continue
        if s[m.start()] == "." and _ABBREV_BEFORE_DOT_RE.search(s[: m.start()]):
            continue
        sent_ends.append(m.start() + 1)
    if sent_ends:
        return s[: sent_ends[-1]].strip()
    cut = s[: max_len - 1].rsplit(" ", 1)[0].rstrip(" ,;:-–—")
    if len(cut) < 40:
        cut = s[: max_len - 1].rstrip()
    return f"{cut}…"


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


_DEDUP_SYNONYMS: dict[str, str] = {
    "flavors": "flavor", "flavours": "flavor", "flavour": "flavor", "flavored": "flavor",
    "flavoured": "flavor", "flavoring": "flavor", "flavorings": "flavor", "flavouring": "flavor",
    "flavourings": "flavor", "aroma": "flavor", "aromas": "flavor", "scented": "flavor",
    "vapes": "vape", "vaping": "vape", "vapeadores": "vape", "ecigarette": "vape", "ecigarettes": "vape",
    "eliquid": "vape", "eliquids": "vape", "liquid": "vape", "liquids": "vape",
    "bans": "ban", "banned": "ban", "banning": "ban", "prohibit": "ban", "prohibits": "ban",
    "prohibited": "ban", "prohibiting": "ban", "prohibition": "ban", "forbid": "ban", "forbidden": "ban",
    "haram": "ban", "outlaw": "ban", "outlaws": "ban",
    "pouches": "pouch", "snus": "pouch",
    "cigarettes": "cigarette", "cigars": "cigar",
    "rules": "law", "rule": "law", "regulation": "law", "regulations": "law", "regulating": "law",
    "regulate": "law", "laws": "law", "decree": "law", "bill": "law", "standard": "law",
    "legislation": "law", "act": "law", "ordinance": "law", "norm": "law", "fatwa": "law",
    "sales": "sale", "selling": "sale", "sell": "sale", "trade": "sale", "retail": "sale",
    "limits": "limit", "limiting": "limit", "limit": "limit", "restrict": "limit",
    "restricts": "limit", "restriction": "limit", "restrictions": "limit", "tighten": "limit", "tightens": "limit",
    "tightening": "limit", "control": "control", "management": "control",
    "online": "electronic", "digital": "electronic", "means": "environment",
    "gutka": "gutkha", "heated": "htp", "sticks": "htp",
    "minors": "youth", "minor": "youth", "young": "youth", "teen": "youth", "teens": "youth",
    "teenagers": "youth", "children": "youth", "kids": "youth", "under21": "21",
    "singleuse": "disposable", "disposables": "disposable",
    "groceries": "store", "grocery": "store", "stores": "store", "shops": "store", "shop": "store",
    "taxes": "tax", "excise": "tax", "taxation": "tax",
    "packaging": "pack", "plain": "plain", "packages": "pack",
    "turkiye": "turkey", "uk": "britain", "british": "britain", "irish": "ireland",
    "spanish": "spain", "french": "france", "german": "germany", "greek": "greece",
    "russian": "russia", "indonesian": "indonesia", "romanian": "romania",
    "saudi": "saudia", "arabia": "saudia", "belgian": "belgium", "austrian": "austria",
    "passes": "pass", "passed": "pass", "approves": "pass", "approved": "pass",
    "seized": "seize", "siezed": "seize", "seizures": "seize",
    "smoking": "smoke", "smokers": "smoke", "smokefree": "smoke",
    "outdoors": "outdoor", "terraces": "terrace",
    "contraband": "smuggle", "illicit": "smuggle",
    "mistake": "mistake", "error": "mistake", "oops": "mistake",
    "ministry": "ministry", "minister": "ministry", "ministers": "ministry",
    "weakens": "weak", "weaknesses": "weak",
    "urges": "urge", "calls": "urge", "seeks": "urge",
    "launches": "launch", "dualcompartment": "dual", "dualflavor": "dual",
    "oppose": "oppose", "challenge": "oppose",
    "morris": "pmi", "philip": "pmi",
}

_DEDUP_GENERIC_DOMAIN = {"tobacco", "nicotine", "vape", "cigarette", "flavor", "ban", "law", "sale", "limit"}

_DEDUP_STOPWORDS = {
    "the", "and", "for", "with", "that", "from", "into", "new", "will", "are", "its", "their", "about",
    "after", "under", "over", "amid", "soon", "says", "how", "why", "what", "who", "not", "all", "has",
    "have", "been", "was", "were", "this", "they", "you", "your", "can", "could", "should", "would",
    "more", "than", "now", "also", "only", "just", "very", "here", "there", "when", "where", "which",
    "while", "between", "through", "against", "without", "during", "before", "both", "each", "other",
    "some", "such", "most", "many", "much", "first", "last", "next", "year", "years", "day", "days",
    "month", "months", "week", "weeks", "time", "set", "get", "make", "take", "come", "comes", "coming",
    "effect", "force", "put", "use", "using", "product", "products", "people", "individuals", "country",
    "state", "states", "nation", "national", "government", "gov", "official", "officially", "said",
    "warn", "warns", "highlights", "report", "news", "opinion", "article", "story", "update", "latest",
    "throughout", "around", "move", "moves", "moving", "change", "changing", "start", "starting", "allowed",
    "explains", "declare", "declares", "declared", "imposed", "imposes", "impose", "issue", "issues", "push", "face", "faces",
}

_DEDUP_SUBNATIONAL_GUARDS = {
    "california", "oregon", "multnomah", "colorado", "steamboat", "denver", "massachusetts", "ohio",
    "pennsylvania", "philadelphia", "philly", "rhode", "island", "york", "jersey", "minnesota", "maine",
    "quebec", "ontario", "newfoundland", "labrador", "alberta", "manitoba", "saskatchewan", "nova", "scotia",
    "victoria", "queensland", "tasmania", "sydney", "melbourne", "wales",
}

_AUTH_SOURCE_HINTS = (
    "world health organization", "gov.uk", "parlament", "reuters", "bloomberg", "the guardian",
    "el país", "agência brasil", "bbc", "associated press", "deutschlandfunk", "tobacco reporter",
    "abc news", "franceinfo", "tf1 info", "south china morning post",
)


def _event_tokens(text: str, country_en: str = "") -> set[str]:
    """Normalize headline into stemmed event tokens, excluding generic stopwords and country name."""
    s = unicodedata.normalize("NFKD", (text or "").lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace("e-cigarettes", "ecigarettes").replace("e-cigarette", "ecigarette")
    s = s.replace("e-liquids", "eliquids").replace("e-liquid", "eliquid")
    s = s.replace("single-use", "singleuse").replace("under-21", "under21")
    s = s.replace("dual-flavor", "dualflavor").replace("dual-compartment", "dualcompartment")
    s = s.replace("world health organization", "who_org")
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    c_words = set(re.findall(r"[a-z]{3,}", (country_en or "").lower()))
    out: set[str] = set()
    for w in s.split():
        if len(w) < 2:
            continue
        w2 = _DEDUP_SYNONYMS.get(w, w)
        if len(w2) < 3 and w2 not in {"21", "18"}:
            continue
        if w2 in _DEDUP_STOPWORDS or w2 in c_words:
            continue
        out.add(w2)
    return out


def _en_tokens(text: str) -> set[str]:
    return _event_tokens(text)


def _parse_iso_date(s: str | None) -> datetime | None:
    try:
        return datetime.strptime((s or "")[:10], "%Y-%m-%d")
    except Exception:
        return None


def _source_authority_rank(source: str | None) -> int:
    low = (source or "").lower()
    return 1 if any(hint in low for hint in _AUTH_SOURCE_HINTS) else 0


def deduplicate_classified_articles(articles: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Remove duplicate URLs, cross-language mirrors, and same-country ±5-day event duplicates."""
    ranked = sorted(
        articles,
        key=lambda a: (
            1 if a.get("country_iso3") and a.get("country_iso3") not in ("EUR", "GLOBAL") else 0,
            0 if (a.get("source") or "").strip().lower() == "vietnam.vn" else 1,
            int(a.get("relevance_score", 0)),
            _source_authority_rank(a.get("source")),
            2 if a.get("language_code") == "en" else (1 if a.get("language_code") == "pt" else 0),
            a.get("published_date", ""),
            0 if (a.get("title_en") or "").endswith(("…", "...")) else 1,
        ),
        reverse=True,
    )

    kept: list[dict[str, Any]] = []
    kept_meta: list[tuple[str, str, str, str, datetime | None, str, set[str], set[str], set[str]]] = []

    for art in ranked:
        u = _normalize_url(art.get("url"))
        t_orig = re.sub(r"\W+", "", (art.get("title_original") or "").lower())[:65]
        t_en = re.sub(r"[^a-z0-9]+", "", (art.get("title_en") or "").lower())[:65]
        src = _normalize_source(art.get("source"))
        dt = _parse_iso_date(art.get("published_date"))
        iso = art.get("country_iso3") or "GLOBAL"
        toks = _event_tokens(art.get("title_en") or art.get("title_original") or "", art.get("country_name_en") or "")
        spec = toks - _DEDUP_GENERIC_DOMAIN
        sub = toks & _DEDUP_SUBNATIONAL_GUARDS

        is_dup = False
        for ku, kt_orig, kt_en, ksrc, kdt, kiso, ktoks, kspec, ksub in kept_meta:
            if (u and u == ku) or (t_orig and t_orig == kt_orig) or (t_en and len(t_en) >= 18 and t_en == kt_en):
                is_dup = True
                break
            if not toks or not ktoks:
                continue
            day_diff = abs((dt - kdt).days) if (dt and kdt) else 999
            inter_all = len(toks & ktoks)
            union_all = len(toks | ktoks)
            jacc_all = inter_all / union_all if union_all else 0.0
            overlap_all = inter_all / min(len(toks), len(ktoks))

            inter_spec = len(spec & kspec)
            same_src = bool(src and src == ksrc)
            if same_src:
                if day_diff <= 3 and jacc_all >= 0.30:
                    is_dup = True
                    break
                if day_diff <= 2 and inter_spec >= 2 and (iso == kiso or "GLOBAL" in (iso, kiso)):
                    is_dup = True
                    break
                if day_diff <= 3 and iso != "GLOBAL" and iso == kiso and inter_all >= 2:
                    is_dup = True
                    break
                if iso != "GLOBAL" and iso == kiso and jacc_all >= 0.55:
                    is_dup = True
                    break

            if day_diff > 7:
                continue
            if sub and ksub and not (sub & ksub):
                continue

            overlap_spec = inter_spec / min(len(spec), len(kspec)) if (spec and kspec) else 0.0
            same_country = (iso == kiso) and (iso not in ("GLOBAL", "EUR"))

            if same_country:
                if day_diff <= 5 and (
                    (jacc_all >= 0.40 and inter_all >= 3)
                    or (overlap_all >= 0.55 and inter_all >= 3)
                    or (inter_spec >= 2 and overlap_spec >= 0.45 and inter_all >= 3)
                    or (inter_spec >= 2 and inter_all >= 4)
                    or (day_diff <= 2 and jacc_all >= 0.80 and inter_all >= 2)
                    or (day_diff <= 1 and overlap_all >= 0.65 and inter_all >= 2)
                ):
                    is_dup = True
                    break
                if day_diff <= 7 and inter_spec >= 2 and overlap_spec >= 0.60 and inter_all >= 3:
                    is_dup = True
                    break
            elif "GLOBAL" in (iso, kiso) or "EUR" in (iso, kiso):
                if day_diff <= 2 and (
                    (jacc_all >= 0.55 and inter_all >= 4)
                    or (inter_spec >= 2 and overlap_all >= 0.65)
                ):
                    is_dup = True
                    break

        if not is_dup:
            kept.append(art)
            kept_meta.append((u, t_orig, t_en, src, dt, iso, toks, spec, sub))

    kept.sort(
        key=lambda x: (x.get("published_date", ""), int(x.get("relevance_score", 0))),
        reverse=True,
    )
    return kept


def build_country_recent_alerts(
    articles: list[dict[str, Any]],
    known_isos: set[str],
    limit: int = 5,
) -> dict[str, list[dict[str, Any]]]:
    """Return up to the N most recent Radar alerts for each mapped jurisdiction."""
    grouped: dict[str, list[dict[str, Any]]] = {iso: [] for iso in sorted(known_isos)}
    ordered = sorted(
        articles,
        key=lambda x: (
            x.get("regulatory_stage") != "product_launch",
            x.get("published_date", ""),
            int(x.get("relevance_score", 0)),
        ),
        reverse=True,
    )
    for art in ordered:
        iso = art.get("country_iso3")
        if iso in grouped and len(grouped[iso]) < limit:
            grouped[iso].append(
                {
                    "title_en": art.get("title_en") or art.get("title_original") or "",
                    "title_original": art.get("title_original") or "",
                    "language_code": art.get("language_code") or "en",
                    "published_date": art.get("published_date") or "",
                    "source": art.get("source") or "",
                    "url": art.get("url") or "",
                    "regulatory_stage": art.get("regulatory_stage") or "",
                    "relevance_score": int(art.get("relevance_score", 0)),
                }
            )
    return grouped


def _load_us_subnational_news(min_date: str = "2025-01-01") -> list[dict[str, Any]]:
    """Load state/local/litigation news collected by us_subnational_agent into Radar format."""
    us_path = ROOT / "agents" / "output" / "us_subnational_latest.json"
    if not us_path.exists():
        return []
    try:
        data = json.loads(us_path.read_text(encoding="utf-8"))
    except Exception:
        return []
    out: list[dict[str, Any]] = []
    for key in ("new_litigation_items", "new_ordinance_items"):
        for it in data.get(key) or []:
            title = (it.get("title") or "").strip()
            pub_date = (it.get("published_date") or "").strip()
            if not title or not pub_date or (min_date and pub_date < min_date):
                continue
            out.append(
                {
                    "scout_type": "us_subnational",
                    "target_iso3": "USA",
                    "target_name_en": "United States of America",
                    "target_name_pt": "Estados Unidos da América",
                    "language_code": "en",
                    "language_name_en": "English",
                    "language_name_pt": "Inglês",
                    "language_native": "English",
                    "who_regions": ["AMR"],
                    "query_used": f"us_subnational:{it.get('topic', key)}",
                    "title_original": title,
                    "snippet_original": title,
                    "source": (it.get("source") or "US Subnational Monitor").strip(),
                    "source_url": "",
                    "published_date": pub_date,
                    "url": (it.get("url") or "").strip(),
                }
            )
    return out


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
    max_per_country: int = 5,
    merge_existing: bool = True,
    max_history_per_country: int = 10,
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
    selected_lang_codes = {cfg["code"] for cfg in selected_langs}
    want_east_africa_watch = (country_mode != "none" and not country_isos) or (
        "sw" in selected_lang_codes
    )
    if want_east_africa_watch:
        seen_scouts = {j["iso3"] for j in selected_countries}
        for ea_j in EAST_AFRICA_WATCH_JURISDICTIONS:
            if ea_j["iso3"] not in seen_scouts:
                selected_countries.append(ea_j)
                seen_scouts.add(ea_j["iso3"])
    country_scouts_run = len(selected_countries)
    if country_mode != "none" and (not country_isos or "USA" in {x.upper() for x in country_isos}):
        raw_items.extend(_load_us_subnational_news(min_date=min_date))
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
        u = _normalize_url(it.get("url"))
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
    prev_lang_stats: dict[str, dict[str, Any]] = {}
    if merge_existing and output_json.exists():
        try:
            prev = json.loads(output_json.read_text(encoding="utf-8"))
            existing_articles = prev.get("articles", [])
            prev_lang_stats = {
                s["code"]: s for s in prev.get("language_stats", []) if s.get("code")
            }
        except Exception:
            existing_articles = []
            prev_lang_stats = {}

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
    for art in classified:
        if art.get("source"):
            art["source"] = _sanitize_source(art["source"])
        for fld in ("title_en", "title_original", "title_pt"):
            if art.get(fld):
                art[fld] = _sanitize_headline(art[fld])
        classifier.reclassify_article_country(art)
        classifier.reclassify_article_stage(art)
    classified = [a for a in classified if classifier.is_article_in_scope(a)]
    classified = deduplicate_classified_articles(classified)

    merged_lang_results = {**prev_lang_stats, **lang_results} if prev_lang_stats else lang_results
    output_langs = LANGUAGES_20 if prev_lang_stats else selected_langs

    return _finalize_and_save_payload(
        classified=classified,
        known_isos=known_isos,
        selected_langs=output_langs,
        lang_results=merged_lang_results,
        classifier_mode=classifier.mode,
        min_date=min_date,
        country_scouts_run=country_scouts_run,
        history_merged_items=history_merged_items,
        output_json=output_json,
        report_md=report_md,
    )


def _finalize_and_save_payload(
    *,
    classified: list[dict[str, Any]],
    known_isos: set[str],
    selected_langs: list[dict[str, Any]],
    lang_results: dict[str, dict[str, Any]],
    classifier_mode: str,
    min_date: str,
    country_scouts_run: int,
    history_merged_items: int,
    output_json: Path,
    report_md: Path,
) -> dict[str, Any]:
    """Compute summary statistics, recent country alerts, write JSON payload and Markdown report."""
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
    country_recent_alerts = build_country_recent_alerts(classified, known_isos, limit=5)

    payload = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "min_date": min_date,
            "classifier_mode": classifier_mode,
            "taxonomy_basis": "Oliveira da Silva & Bialous, Tobacco Control 2024 (doi:10.1136/tc-2024-058622)",
            "languages_configured": len(selected_langs),
            "languages_succeeded": sum(1 for s in language_stats if s["status"] != "error"),
            "languages_with_hits": sum(1 for s in language_stats if s["items_count"] > 0),
            "country_scouts_run": country_scouts_run,
            "mapped_jurisdictions_total": len(known_isos),
            "mapped_jurisdictions_with_news": len(country_coverage),
            "countries_with_5_alerts": sum(1 for iso in known_isos if len(country_recent_alerts.get(iso, [])) >= 5),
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
        "country_recent_alerts": country_recent_alerts,
        "articles": classified,
    }

    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    write_markdown_report(payload, report_md)
    return payload


def reprocess_existing_radar(
    output_json: Path = DEFAULT_OUTPUT_JSON,
    report_md: Path = DEFAULT_REPORT_MD,
    min_date: str = "2025-01-01",
    use_llm: bool = False,
) -> dict[str, Any]:
    """Re-classify countries, backfill translations, and run ±5-day event deduplication on stored articles."""
    prev = json.loads(output_json.read_text(encoding="utf-8"))
    prev_meta = prev.get("metadata", {})
    prev_lang_stats = {s["code"]: s for s in prev.get("language_stats", []) if s.get("code")}
    jurisdictions = load_policies_jurisdictions()
    known_isos = {j["iso3"] for j in jurisdictions if j.get("iso3")}

    articles = [
        art for art in prev.get("articles", [])
        if not min_date or (art.get("published_date") or "") >= min_date
    ]
    backfill_missing_translations(articles)
    classifier = RegulatoryClassifierAgent(known_isos=known_isos, use_llm=use_llm)
    for art in articles:
        if art.get("source"):
            art["source"] = _sanitize_source(art["source"])
        for fld in ("title_en", "title_original", "title_pt"):
            if art.get(fld):
                art[fld] = _sanitize_headline(art[fld])
        classifier.reclassify_article_country(art)
        classifier.reclassify_article_stage(art)
    articles = [a for a in articles if classifier.is_article_in_scope(a)]
    cleaned = deduplicate_classified_articles(articles)

    return _finalize_and_save_payload(
        classified=cleaned,
        known_isos=known_isos,
        selected_langs=LANGUAGES_20,
        lang_results=prev_lang_stats,
        classifier_mode=prev_meta.get("classifier_mode", classifier.mode),
        min_date=min_date,
        country_scouts_run=int(prev_meta.get("country_scouts_run", len(known_isos))),
        history_merged_items=int(prev_meta.get("history_merged_items", 0)),
        output_json=output_json,
        report_md=report_md,
    )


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
        default=5,
        help="Maximum new items fetched per country scout (default: 5)",
    )
    parser.add_argument(
        "--no-merge-existing",
        action="store_true",
        help="Do not merge with historical items in existing news_updates.json",
    )
    parser.add_argument(
        "--max-history-per-country",
        type=int,
        default=10,
        help="Maximum retained historical articles per country (default: 10)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_JSON,
        help="Output JSON path (default: web/data/news_updates.json)",
    )
    parser.add_argument(
        "--reprocess-existing",
        action="store_true",
        help="Re-classify countries and deduplicate events in existing output JSON without fetching RSS",
    )
    args = parser.parse_args()

    if args.reprocess_existing:
        payload = reprocess_existing_radar(
            output_json=args.output,
            report_md=DEFAULT_REPORT_MD,
            min_date=args.min_date,
            use_llm=args.use_llm,
        )
    else:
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
