"""
Language Scout Agents: fetch and pre-filter news items in a specific language via Google News RSS.
"""

from __future__ import annotations

import email.utils
import html
import re
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import Any

import requests
from bs4 import BeautifulSoup


class LanguageScoutAgent:
    """Autonomous scout agent responsible for one of the 20 world languages."""

    RSS_BASE = "https://news.google.com/rss/search"

    def __init__(
        self,
        lang_cfg: dict[str, Any],
        timeout: int = 12,
        min_date: str = "2025-01-01",
    ) -> None:
        self.cfg = lang_cfg
        self.code = lang_cfg["code"]
        self.timeout = timeout
        self.min_date = min_date
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "TobaccoAdditivesRegulatoryMonitor/1.0"
                )
            }
        )

    def _clean_html(self, raw: str) -> str:
        if not raw:
            return ""
        text = BeautifulSoup(html.unescape(raw), "html.parser").get_text(" ", strip=True)
        return re.sub(r"\s+", " ", text).strip()

    def _parse_pubdate(self, raw_date: str) -> str | None:
        if not raw_date:
            return None
        try:
            dt = email.utils.parsedate_to_datetime(raw_date)
            return dt.astimezone(timezone.utc).strftime("%Y-%m-%d")
        except Exception:
            return None

    def _is_candidate_relevant(self, title: str, snippet: str) -> bool:
        blob = f"{title} {snippet}".lower()
        has_tobacco = any(t.lower() in blob for t in self.cfg["tobacco_terms"])
        has_additive = any(t.lower() in blob for t in self.cfg["additive_terms"])
        has_policy = any(t.lower() in blob for t in self.cfg["policy_terms"])
        # Require tobacco/nicotine context + either an additive/flavour signal or strong policy signal
        return has_tobacco and (has_additive or has_policy)

    def fetch(self, max_items: int = 6) -> dict[str, Any]:
        collected: list[dict[str, Any]] = []
        seen_titles: set[str] = set()
        errors: list[str] = []

        for query in self.cfg["queries"]:
            scoped_query = f"{query} after:{self.min_date}" if self.min_date else query
            params = {
                "q": scoped_query,
                "hl": self.cfg["hl"],
                "gl": self.cfg["gl"],
                "ceid": self.cfg["ceid"],
            }
            url = f"{self.RSS_BASE}?{urllib.parse.urlencode(params)}"
            try:
                resp = self.session.get(url, timeout=self.timeout)
                resp.raise_for_status()
                root = ET.fromstring(resp.content)
            except Exception as exc:
                errors.append(f"{query[:32]}: {type(exc).__name__}")
                continue

            for item in root.findall("./channel/item"):
                raw_title = item.findtext("title") or ""
                link = (item.findtext("link") or "").strip()
                pub_date = self._parse_pubdate(item.findtext("pubDate") or "")
                if not pub_date or (self.min_date and pub_date < self.min_date):
                    continue
                source_el = item.find("source")
                source_name = source_el.text.strip() if source_el is not None and source_el.text else ""
                source_url = source_el.attrib.get("url", "").strip() if source_el is not None else ""
                snippet = self._clean_html(item.findtext("description") or "")

                # Google News appends " - Publisher" to title
                clean_title = raw_title.strip()
                if source_name and clean_title.endswith(f" - {source_name}"):
                    clean_title = clean_title[: -len(f" - {source_name}")].strip()

                norm_key = re.sub(r"\W+", "", clean_title.lower())[:60]
                if not norm_key or norm_key in seen_titles:
                    continue
                if not self._is_candidate_relevant(clean_title, snippet):
                    continue

                seen_titles.add(norm_key)
                collected.append(
                    {
                        "language_code": self.code,
                        "language_name_en": self.cfg["name_en"],
                        "language_name_pt": self.cfg["name_pt"],
                        "language_native": self.cfg["native_name"],
                        "who_regions": self.cfg["who_regions"],
                        "query_used": query,
                        "title_original": clean_title,
                        "snippet_original": snippet[:320],
                        "source": source_name or "Google News RSS",
                        "source_url": source_url,
                        "published_date": pub_date,
                        "url": link,
                    }
                )
                if len(collected) >= max_items:
                    break
            if len(collected) >= max_items:
                break

        return {
            "language_code": self.code,
            "status": "ok" if not errors or collected else "partial_error",
            "errors": errors,
            "items": collected,
        }
