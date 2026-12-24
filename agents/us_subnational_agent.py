"""
US Subnational Regulatory Monitor Agent (3rd Monday Agent):
Monitors US state, county, municipal, and tribal tobacco/nicotine flavour and
menthol regulations across:
  1) Official surveillance trackers (CTFK, ANRF, Truth Initiative, PHLC)
  2) Targeted US municipal/county ordinances and active preemption litigation via Google News RSS

Compares results against web/data/us_local.json (453+ baseline entries) and
persistent state (agents/output/us_subnational_state.json) so both changes and
"no updates found" checks are accurately reported and fed into the Monday
weekly email digest.
"""

from __future__ import annotations

import argparse
import email.utils
import hashlib
import html
import io
import json
import re
import subprocess
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import requests
from bs4 import BeautifulSoup

from agents.classifier_agent import RegulatoryClassifierAgent

ROOT = Path(__file__).resolve().parent.parent
US_LOCAL_PATH = ROOT / "web" / "data" / "us_local.json"
STATE_PATH = ROOT / "agents" / "output" / "us_subnational_state.json"
LATEST_JSON_PATH = ROOT / "agents" / "output" / "us_subnational_latest.json"
LATEST_MD_PATH = ROOT / "agents" / "output" / "us_subnational_latest.md"

CTFK_PDF_URL = "https://cdn.tobaccofreekids.org/resourceFiles/Fact-Sheets/US/0398.pdf"
ANRF_PDF_URL = "https://no-smoke.org/wp-content/uploads/pdf/flavored-tobacco-product-sales.pdf"
TRUTH_PAGE_URL = "https://truthinitiative.org/research-resources"
TRUTH_FALLBACK_PDF_URL = (
    "https://truthinitiative.org/sites/default/files/media/files/2026/11/"
    "Flavored-Tobacco-Sales-Restrictions-Q2-2026.pdf"
)
PHLC_PDF_URL = (
    "https://www.publichealthlawcenter.org/sites/default/files/resources/"
    "US-sales-restrictions-flavored-tobacco-products.pdf"
)

ST_ABBR: dict[str, str] = {
    "CA": "California",
    "CO": "Colorado",
    "DC": "Washington, DC",
    "GA": "Georgia",
    "HI": "Hawaii",
    "IL": "Illinois",
    "MA": "Massachusetts",
    "MD": "Maryland",
    "ME": "Maine",
    "MN": "Minnesota",
    "MT": "Montana",
    "ND": "North Dakota",
    "NJ": "New Jersey",
    "NY": "New York",
    "OH": "Ohio",
    "OR": "Oregon",
    "RI": "Rhode Island",
    "UT": "Utah",
    "WY": "Wyoming",
}

US_SUBNATIONAL_QUERIES: list[tuple[str, str]] = [
    (
        "local_ordinance",
        '"flavored tobacco" (city OR county OR town OR ordinance OR council) (ban OR restrict OR passed OR enacted)',
    ),
    (
        "litigation",
        '"City of Columbus" ("State of Ohio" OR "2025-1057" OR "R.C. 9.681") flavored tobacco',
    ),
    (
        "litigation",
        '("Unflavored Tobacco List" OR "AB 3218" OR "Rocky Patel") California flavored tobacco',
    ),
    (
        "local_ordinance",
        '("Multnomah County" OR "Washington County" OR "Clackamas County") "flavored tobacco"',
    ),
    (
        "litigation",
        'Hawaii "flavored tobacco" (preemption OR county OR "trigger")',
    ),
    (
        "statewide_policy",
        '(Colorado OR Massachusetts OR Minnesota OR Maine OR "New York" OR "New Jersey") "flavored tobacco" (ban OR ordinance OR passed)',
    ),
]


def _extract_pdf_text(pdf_bytes: bytes) -> str:
    """Extract text from PDF bytes using PyMuPDF (fitz) first, then pypdf or PyPDF2."""
    try:
        import fitz  # type: ignore

        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        return "\n".join(page.get_text("text") for page in doc)
    except ImportError:
        pass
    except Exception:
        pass

    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(io.BytesIO(pdf_bytes))
        return "\n".join((p.extract_text() or "") for p in reader.pages)
    except ImportError:
        pass
    except Exception:
        pass

    try:
        import PyPDF2  # type: ignore

        reader = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))
        return "\n".join((p.extract_text() or "") for p in reader.pages)
    except Exception:
        return ""


def _norm_name(s: str) -> str:
    s = s.replace("\u2019", "'").replace("’", "'")
    s = re.sub(r"\s*-\s*", "-", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"^E\.\s+", "East ", s)
    s = re.sub(r"^W\.\s+", "West ", s)
    s = re.sub(r"^N\.\s+", "North ", s)
    s = re.sub(r"^S\.\s+", "South ", s)
    s = s.replace("Breckenr idge", "Breckenridge")
    s = s.replace("Silvert horne", "Silverthorne")
    s = s.replace("Manchester-By-The-Sea", "Manchester-by-the-Sea")
    s = s.replace("San Juan Batista", "San Juan Bautista")
    return s


def _canon_key(state: str, muni: str) -> tuple[str, str]:
    cleaned = re.sub(r"\s*\(.*?\)\s*", "", muni)
    return (state.strip().lower(), re.sub(r"[^a-z0-9]+", "", _norm_name(cleaned).lower()))


def _make_session() -> requests.Session:
    s = requests.Session()
    s.headers.update(
        {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
            ),
            "Accept-Language": "en-US,en;q=0.9",
        }
    )
    return s


def _http_get_bytes(session: requests.Session, url: str, timeout: int = 25) -> bytes:
    """Fetch URL bytes via requests, falling back to curl when TLS drops Python clients."""
    try:
        resp = session.get(url, timeout=timeout)
        resp.raise_for_status()
        return resp.content
    except requests.HTTPError:
        raise
    except Exception:
        res = subprocess.run(
            ["curl", "-fsSL", "-m", str(timeout), "-A", "Mozilla/5.0", url],
            capture_output=True,
            check=True,
        )
        return res.stdout


def _check_ctfk(session: requests.Session, prev: dict[str, Any]) -> dict[str, Any]:
    """Fetch CTFK PDF factsheet and extract SHA-256, edition date, and community claim."""
    res: dict[str, Any] = {
        "id": "ctfk",
        "name": "CTFK (Campaign for Tobacco-Free Kids)",
        "url": CTFK_PDF_URL,
        "status": "error",
        "changed": False,
        "edition": None,
        "summary": "",
    }
    try:
        content = _http_get_bytes(session, CTFK_PDF_URL, timeout=25)
        sha = hashlib.sha256(content).hexdigest()
        text = _extract_pdf_text(content)
        m_date = re.search(r"\b(\d{1,2}/\d{1,2}/\d{2,4})\b", text[:600])
        edition = m_date.group(1) if m_date else None
        m_over = re.search(r"(Over\s+\d+\s+localities)", text, re.IGNORECASE)
        headline = m_over.group(1) if m_over else "PDF parsed"
        changed = bool(prev.get("sha256") and prev["sha256"] != sha)
        res.update(
            {
                "status": "ok",
                "sha256": sha,
                "edition": edition,
                "changed": changed,
                "summary": f"{headline} (ed. {edition or 'n/d'})",
            }
        )
    except Exception as exc:
        res["summary"] = f"Fetch error: {type(exc).__name__}"
        if prev.get("sha256"):
            res["sha256"] = prev["sha256"]
            res["edition"] = prev.get("edition")
    return res


def _parse_anrf_text(text: str) -> tuple[str | None, int | None, list[tuple[str, str]]]:
    """Parse ANRF PDF text whether Municipality and State appear on the same line or separate lines."""
    norm_text = re.sub(r"(?<=\d)\s+(?=\d)", "", text)
    m_ed = re.search(r"Enacted as of\s+([A-Za-z]+\s+\d{1,2},\s*\d{4})", norm_text, re.IGNORECASE)
    edition = re.sub(r"\s+", " ", m_ed.group(1)).strip() if m_ed else None

    m_tot = re.search(r"(\d+)\s+municipalities\s+in\s+total", text, re.IGNORECASE)
    total_restricted = int(m_tot.group(1)) if m_tot else None

    cleaned = re.sub(r"\bMunicipality\s+State\b", "\n", text)
    lines = [ln.strip() for ln in cleaned.splitlines() if ln.strip()]
    parsed: list[tuple[str, str]] = []
    i = 0
    while i < len(lines):
        m_num = re.match(r"^(\d+)\.\s*(.*)$", lines[i])
        if m_num:
            rest = m_num.group(2).strip()
            if not rest and i + 1 < len(lines):
                i += 1
                rest = lines[i].strip()
            m_same = re.match(r"^(.+?)\s+([A-Z]{2})$", rest)
            if m_same and m_same.group(2) in ST_ABBR:
                abbr = m_same.group(2)
                parsed.append((ST_ABBR[abbr], _norm_name(m_same.group(1))))
                i += 1
                continue
            if i + 1 < len(lines) and re.match(r"^[A-Z]{2}$", lines[i + 1]) and lines[i + 1] in ST_ABBR:
                abbr = lines[i + 1]
                parsed.append((ST_ABBR[abbr], _norm_name(rest)))
                i += 2
                continue
        i += 1
    return edition, total_restricted, parsed


def _check_anrf(
    session: requests.Session,
    prev: dict[str, Any],
    known_keys: set[tuple[str, str]],
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    """Fetch ANRF no-exceptions PDF and diff municipality list against us_local.json."""
    res: dict[str, Any] = {
        "id": "anrf",
        "name": "ANRF (American Nonsmokers' Rights Foundation)",
        "url": ANRF_PDF_URL,
        "status": "error",
        "changed": False,
        "edition": None,
        "count": prev.get("count", 0) or 0,
        "total_restricted": prev.get("total_restricted"),
        "summary": "",
    }
    new_locs: list[dict[str, str]] = []
    try:
        content = _http_get_bytes(session, ANRF_PDF_URL, timeout=25)
        sha = hashlib.sha256(content).hexdigest()
        text = _extract_pdf_text(content)
        edition, total_restricted, parsed = _parse_anrf_text(text)

        if len(parsed) < 50:
            res["parse_error"] = True
            preserved = prev.get("count", 0) or 0
            res["count"] = preserved
            res["edition"] = prev.get("edition") or edition
            res["sha256"] = prev.get("sha256")
            res["total_restricted"] = prev.get("total_restricted") or total_restricted
            res["summary"] = (
                f"Parse error: extracted {len(parsed)} localities from ANRF PDF; "
                f"preserved last validated count ({preserved}, as of {res['edition'] or 'n/d'})"
            )
            return res, new_locs

        known_canon = {_canon_key(st, mu) for st, mu in known_keys}
        for st_name, muni in parsed:
            if (st_name, muni.lower()) not in known_keys and _canon_key(st_name, muni) not in known_canon:
                new_locs.append({"state": st_name, "municipality": muni, "source": "ANRF"})

        changed = bool(prev.get("sha256") and prev["sha256"] != sha) or bool(new_locs)
        tot_part = f" of {total_restricted} with some restriction" if total_restricted else ""
        res.update(
            {
                "status": "ok",
                "sha256": sha,
                "edition": edition,
                "count": len(parsed),
                "total_restricted": total_restricted,
                "changed": changed,
                "summary": f"{len(parsed)} no-exception municipalities{tot_part} (as of {edition or 'n/d'})",
            }
        )
    except Exception as exc:
        res["summary"] = f"Fetch error: {type(exc).__name__}"
        if prev.get("sha256"):
            res["sha256"] = prev["sha256"]
            res["edition"] = prev.get("edition")
            res["count"] = prev.get("count", 0)
            res["total_restricted"] = prev.get("total_restricted")
    return res, new_locs


def _check_truth_initiative(session: requests.Session, prev: dict[str, Any]) -> dict[str, Any]:
    """Check Truth Initiative for latest quarterly PDF (Q2/Q3/Q4+), hash, date, and count."""
    res: dict[str, Any] = {
        "id": "truth_initiative",
        "name": "Truth Initiative (Quarterly Flavored Policy Report)",
        "url": TRUTH_FALLBACK_PDF_URL,
        "status": "error",
        "changed": False,
        "edition": None,
        "count": None,
        "summary": "",
    }
    pdf_url = TRUTH_FALLBACK_PDF_URL
    try:
        # Discover newest Flavored-Tobacco-Sales-Restrictions-Q*-YYYY.pdf if published
        search_resp = session.get(
            TRUTH_PAGE_URL,
            params={"keys": "Flavored Tobacco Sales Restrictions"},
            timeout=20,
        )
        if search_resp.ok:
            m_pdf = re.search(
                r'https?://[^\s"\']+Flavored[-_%20A-Za-z0-9]*Sales[-_%20A-Za-z0-9]*Restrictions[^\s"\']*\.pdf',
                search_resp.text,
                re.IGNORECASE,
            )
            if m_pdf:
                pdf_url = m_pdf.group(0)

        content = _http_get_bytes(session, pdf_url, timeout=25)
        sha = hashlib.sha256(content).hexdigest()
        text = _extract_pdf_text(content)
        m_asof = re.search(r"as of\s+([A-Za-z]+\s+\d{1,2},\s+\d{4})", text, re.IGNORECASE)
        edition = m_asof.group(1) if m_asof else None
        m_cnt = re.search(r"(\d+)\s+U\.S\.\s+jurisdictions", text)
        cnt = int(m_cnt.group(1)) if m_cnt else None
        changed = bool(prev.get("sha256") and prev["sha256"] != sha)
        res.update(
            {
                "status": "ok",
                "url": pdf_url,
                "sha256": sha,
                "edition": edition,
                "count": cnt,
                "changed": changed,
                "summary": f"{cnt or 'n/d'} jurisdictions (as of {edition or 'n/d'})",
            }
        )
    except Exception as exc:
        res["summary"] = f"Fetch error: {type(exc).__name__}"
        if prev.get("sha256"):
            res["sha256"] = prev["sha256"]
            res["edition"] = prev.get("edition")
            res["count"] = prev.get("count")
    return res


def _check_phlc(session: requests.Session, prev: dict[str, Any]) -> dict[str, Any]:
    """Check PHLC US Sales Restrictions PDF tracker for binary hash and edition updates."""
    res: dict[str, Any] = {
        "id": "phlc",
        "name": "Public Health Law Center (PHLC)",
        "url": PHLC_PDF_URL,
        "status": "error",
        "changed": False,
        "edition": None,
        "summary": "",
    }
    try:
        pdf_bytes = _http_get_bytes(session, PHLC_PDF_URL, timeout=30)
        sha = hashlib.sha256(pdf_bytes).hexdigest()
        text = _extract_pdf_text(pdf_bytes)
        head = re.sub(r"\s+", " ", text[:800])
        m_ed = re.search(
            r"\b((?:January|February|March|April|May|June|July|August|September|October|November|December)\s+(?:\d{1,2},\s+)?202\d)\b",
            head,
            re.IGNORECASE,
        )
        edition = m_ed.group(1) if m_ed else None
        same_source = prev.get("url") == PHLC_PDF_URL
        changed = bool(same_source and prev.get("sha256") and prev["sha256"] != sha)
        res.update(
            {
                "status": "ok",
                "url": PHLC_PDF_URL,
                "sha256": sha,
                "edition": edition,
                "changed": changed,
                "summary": f"PDF tracker monitored (edition: {edition or 'n/d'})",
            }
        )
    except Exception as exc:
        res["summary"] = f"Fetch error: {type(exc).__name__}"
        if prev.get("sha256"):
            res["sha256"] = prev["sha256"]
            res["edition"] = prev.get("edition")
    return res


_EVENT_STOPWORDS = {
    "flavored", "flavoured", "tobacco", "vape", "vapes", "vaping", "ban", "bans",
    "banned", "sales", "sale", "ordinance", "county", "city", "town", "state",
    "products", "product", "nicotine", "menthol", "health", "committee", "council",
    "after", "court", "year", "next", "start", "take", "effect", "2025", "2026", "2027",
}


def _deduplicate_us_events(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Collapse repeated coverage of the same local ordinance/ruling within +-5 days."""
    kept: list[dict[str, Any]] = []
    kept_meta: list[tuple[datetime, set[str]]] = []
    for it in sorted(items, key=lambda x: x["published_date"], reverse=True):
        try:
            dt = datetime.strptime(it["published_date"], "%Y-%m-%d")
        except Exception:
            kept.append(it)
            continue
        tokens = {
            w for w in re.findall(r"[a-z0-9]{4,}", it["title"].lower())
            if w not in _EVENT_STOPWORDS
        }
        dup = False
        for kdt, ktoks in kept_meta:
            if abs((dt - kdt).days) <= 5 and tokens and ktoks:
                overlap = len(tokens & ktoks) / max(1, min(len(tokens), len(ktoks)))
                if overlap >= 0.45:
                    dup = True
                    break
        if not dup:
            kept.append(it)
            kept_meta.append((dt, tokens))
    return kept


def _fetch_us_rss(
    session: requests.Session,
    lookback_days: int,
    max_per_query: int,
) -> tuple[list[dict[str, Any]], list[str]]:
    """Fetch targeted US subnational and litigation news via Google News RSS."""
    since_dt = datetime.now(timezone.utc) - timedelta(days=lookback_days)
    since_str = since_dt.strftime("%Y-%m-%d")
    rss_base = "https://news.google.com/rss/search"

    classifier = RegulatoryClassifierAgent(known_isos={"USA"}, use_llm=False)
    items: list[dict[str, Any]] = []
    seen_title_keys: set[str] = set()
    seen_links: set[str] = set()
    errors: list[str] = []

    for topic, query in US_SUBNATIONAL_QUERIES:
        params = {
            "q": f"{query} after:{since_str}",
            "hl": "en-US",
            "gl": "US",
            "ceid": "US:en",
        }
        url = f"{rss_base}?{urllib.parse.urlencode(params)}"
        try:
            resp = session.get(url, timeout=15)
            resp.raise_for_status()
            root = ET.fromstring(resp.content)
        except Exception as exc:
            errors.append(f"{topic}: {type(exc).__name__}")
            continue

        added = 0
        for item in root.findall("./channel/item"):
            raw_title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            raw_date = item.findtext("pubDate") or ""
            try:
                pub_date = email.utils.parsedate_to_datetime(raw_date).astimezone(timezone.utc).strftime("%Y-%m-%d")
            except Exception:
                continue
            if pub_date < since_str or not link or link in seen_links:
                continue

            src_el = item.find("source")
            source_name = src_el.text.strip() if src_el is not None and src_el.text else ""
            title = raw_title
            if source_name and title.endswith(f" - {source_name}"):
                title = title[: -len(f" - {source_name}")].strip()

            norm_key = re.sub(r"\W+", "", title.lower())[:65]
            if not norm_key or norm_key in seen_title_keys:
                continue

            snippet = BeautifulSoup(html.unescape(item.findtext("description") or ""), "html.parser").get_text(" ", strip=True)
            candidate = {
                "title_original": title,
                "title_en": title,
                "snippet_original": snippet[:320],
            }
            if not classifier.is_article_in_scope(candidate):
                continue

            # Require US tobacco/flavour relevance
            blob = f"{title} {snippet}".lower()
            if not any(k in blob for k in ("flavor", "flavour", "menthol", "vape", "e-cig", "tobacco", "nicotine", "unflavored tobacco list", "9.681", "2025-1057")):
                continue

            seen_title_keys.add(norm_key)
            seen_links.add(link)
            items.append(
                {
                    "topic": topic,
                    "title": title,
                    "published_date": pub_date,
                    "source": source_name,
                    "url": link,
                    "snippet": snippet[:280],
                }
            )
            added += 1
            if added >= max_per_query:
                break

    return _deduplicate_us_events(items), errors


def _build_markdown_report(report: dict[str, Any]) -> str:
    lines = [
        "# Agente Subnacional dos EUA — Relatório de Monitoramento",
        "",
        f"- **Executado em (UTC):** `{report['generated_at_utc']}`",
        f"- **Base local consolidada (`web/data/us_local.json`):** `{report['baseline_entries_count']}` registros estaduais, municipais e tribais",
        f"- **Novas atualizações detectadas:** {'**Sim**' if report['has_updates'] else 'Não (nenhuma nova alteração)'}",
        "",
        "## 1. Bases Oficiais Monitoradas (CTFK, ANRF, Truth Initiative, PHLC)",
        "",
        "| Fonte | Status | Edição / Resumo | Alteração vs. execução anterior |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for tc in report["tracker_checks"]:
        ch = "**ATUALIZADO**" if tc.get("changed") else "Sem alteração"
        lines.append(f"| [{tc['name']}]({tc['url']}) | `{tc['status']}` | {tc['summary']} | {ch} |")

    if report["new_localities_detected"]:
        lines.extend(["", "## 2. Novos Municípios/Condados ainda ausentes em `us_local.json`", ""])
        for loc in report["new_localities_detected"]:
            lines.append(f"- **{loc['municipality']}, {loc['state']}** (fonte: {loc['source']})")

    if report["new_litigation_items"]:
        lines.extend(["", "## 3. Novas Notícias de Litígios Subnacionais (OH / CA / OR / HI)", ""])
        for it in report["new_litigation_items"]:
            lines.append(f"- `{it['published_date']}` — **{it['title']}** ({it['source']}) — [link]({it['url']})")

    if report["new_ordinance_items"]:
        lines.extend(["", "## 4. Novas Notícias de Normas Estaduais/Municipais nos EUA", ""])
        for it in report["new_ordinance_items"]:
            lines.append(f"- `{it['published_date']}` — **{it['title']}** ({it['source']}) — [link]({it['url']})")

    if not report["has_updates"]:
        lines.extend(
            [
                "",
                "Nenhuma nova alteração foi identificada nas bases oficiais subnacionais nem nas notícias recentes dos EUA desde a última verificação.",
            ]
        )
    return "\n".join(lines).strip() + "\n"


def run_us_subnational_agent(
    lookback_days: int = 14,
    max_per_query: int = 8,
    dry_run: bool = False,
) -> dict[str, Any]:
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    us_local = json.loads(US_LOCAL_PATH.read_text(encoding="utf-8"))
    known_keys = {
        (row["state"], _norm_name(row["municipality"]).lower())
        for row in us_local.get("local_jurisdictions", [])
    }
    baseline_count = len(us_local.get("local_jurisdictions", []))

    prev_state: dict[str, Any] = {}
    if STATE_PATH.exists():
        try:
            prev_state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        except Exception:
            prev_state = {}

    prev_trackers = prev_state.get("trackers", {})
    prev_seen_urls = set(prev_state.get("seen_urls", []))

    session = _make_session()
    ctfk_res = _check_ctfk(session, prev_trackers.get("ctfk", {}))
    anrf_res, new_localities = _check_anrf(session, prev_trackers.get("anrf", {}), known_keys)
    truth_res = _check_truth_initiative(session, prev_trackers.get("truth_initiative", {}))
    phlc_res = _check_phlc(session, prev_trackers.get("phlc", {}))
    tracker_checks = [truth_res, ctfk_res, anrf_res, phlc_res]

    news_items, rss_errors = _fetch_us_rss(session, lookback_days=lookback_days, max_per_query=max_per_query)
    new_items = [it for it in news_items if it["url"] not in prev_seen_urls]
    new_litigation = [it for it in new_items if it["topic"] == "litigation"]
    new_ordinances = [it for it in new_items if it["topic"] != "litigation"]

    has_tracker_changes = any(tc.get("changed") for tc in tracker_checks)
    has_updates = bool(has_tracker_changes or new_localities or new_items)

    report = {
        "generated_at_utc": now_iso,
        "lookback_days": lookback_days,
        "baseline_entries_count": baseline_count,
        "has_updates": has_updates,
        "has_tracker_changes": has_tracker_changes,
        "tracker_checks": tracker_checks,
        "new_localities_detected": new_localities,
        "new_litigation_items": new_litigation,
        "new_ordinance_items": new_ordinances,
        "total_scanned_news": len(news_items),
        "rss_errors": rss_errors,
    }

    if not dry_run:
        STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
        updated_urls = list(dict.fromkeys([it["url"] for it in news_items] + prev_state.get("seen_urls", [])))[:500]
        new_state = {
            "last_run_utc": now_iso,
            "baseline_entries_count": baseline_count,
            "trackers": {
                tc["id"]: {
                    "url": tc.get("url"),
                    "sha256": tc.get("sha256"),
                    "edition": tc.get("edition"),
                    "count": tc.get("count"),
                    **({"total_restricted": tc.get("total_restricted")} if tc.get("total_restricted") is not None else {}),
                    "status": tc["status"],
                }
                for tc in tracker_checks
            },
            "seen_urls": updated_urls,
        }
        STATE_PATH.write_text(json.dumps(new_state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        LATEST_JSON_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        LATEST_MD_PATH.write_text(_build_markdown_report(report), encoding="utf-8")

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Run US Subnational Tobacco Flavour Monitor Agent")
    parser.add_argument("--lookback-days", type=int, default=14, help="News lookback window in days")
    parser.add_argument("--max-per-query", type=int, default=8, help="Max news items per RSS query")
    parser.add_argument("--dry-run", action="store_true", help="Do not persist state/output files")
    args = parser.parse_args()

    rep = run_us_subnational_agent(
        lookback_days=args.lookback_days,
        max_per_query=args.max_per_query,
        dry_run=args.dry_run,
    )
    print(
        f"[USSubnational] baseline={rep['baseline_entries_count']} | "
        f"has_updates={rep['has_updates']} | has_tracker_changes={rep['has_tracker_changes']} | "
        f"new_localities={len(rep['new_localities_detected'])} | "
        f"new_litigation={len(rep['new_litigation_items'])} | "
        f"new_ordinances={len(rep['new_ordinance_items'])}"
    )
    for tc in rep["tracker_checks"]:
        print(f"  - {tc['id']}: {tc['status']} | changed={tc.get('changed')} | {tc['summary']}")


if __name__ == "__main__":
    main()
