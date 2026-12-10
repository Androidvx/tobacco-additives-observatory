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
    BING_RSS_BASE = "https://www.bing.com/news/search"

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
        raw = raw_date.strip()
        try:
            iso_candidate = raw.replace("Z", "+00:00")
            if re.match(r"^\d{4}-\d{2}-\d{2}", iso_candidate):
                dt = datetime.fromisoformat(iso_candidate)
                if dt.tzinfo is None:
                    return dt.strftime("%Y-%m-%d")
                return dt.astimezone(timezone.utc).strftime("%Y-%m-%d")
        except Exception:
            pass
        try:
            dt = email.utils.parsedate_to_datetime(raw)
            return dt.astimezone(timezone.utc).strftime("%Y-%m-%d")
        except Exception:
            return None

    def _unwrap_bing_url(self, raw_link: str) -> tuple[str, str]:
        link = (raw_link or "").strip()
        if not link:
            return "", ""
        if "bing.com/news/apiclick.aspx" in link.lower():
            try:
                parsed = urllib.parse.urlsplit(link)
                qs = urllib.parse.parse_qs(parsed.query)
                real = (qs.get("url") or [""])[0].strip()
                if real:
                    link = real
            except Exception:
                pass
        try:
            p = urllib.parse.urlsplit(link)
            origin = f"{p.scheme}://{p.netloc}" if p.scheme and p.netloc else ""
        except Exception:
            origin = ""
        return link, origin

    def _matches_native_language(self, title: str, snippet: str) -> bool:
        markers = self.cfg.get("native_markers") or []
        if not markers:
            return True
        blob = f"{title} {snippet}".lower()
        hits = 0
        for marker in markers:
            m = marker.strip().lower()
            if m and re.search(rf"(?<!\w){re.escape(m)}(?!\w)", blob, re.UNICODE):
                hits += 1
                if hits >= 2:
                    return True
        return False

    def _is_candidate_relevant(self, title: str, snippet: str) -> bool:
        blob = f"{title} {snippet}".lower()
        has_tobacco = any(t.lower() in blob for t in self.cfg["tobacco_terms"])
        has_additive = any(t.lower() in blob for t in self.cfg["additive_terms"])
        has_policy = any(t.lower() in blob for t in self.cfg["policy_terms"])
        # Require tobacco/nicotine context + either an additive/flavour signal or strong policy signal
        return has_tobacco and (has_additive or has_policy)

    def _is_press_release_candidate_relevant(self, title: str, snippet: str) -> bool:
        blob = f"{title} {snippet}".lower()
        if re.search(r"(caffeine pouch|sachês de cafeína|milk tea|ミルクティー|リプトン|\blipton\b|energy pouch)", blob):
            return False
        tobacco_universal = set(self.cfg["tobacco_terms"]) | {
            "vape", "vaping", "e-cig", "pod", "puff", "iqos", "ploom", "glo",
            "nicotine", "nikotin", "nikotini", "pouch", "heated tobacco",
        }
        additive_universal = set(self.cfg["additive_terms"]) | {
            "flavor", "flavour", "menthol", "mentol", "capsule", "cápsula",
            "sabor", "aroma", "saveur", "arôme", "geschmack", "フレーバー",
            "口味", "风味", "вкус", "ladha",
        }
        has_tobacco = any(t.lower() in blob for t in tobacco_universal)
        has_additive = any(t.lower() in blob for t in additive_universal)
        return has_tobacco and has_additive

    def _append_candidate(
        self,
        *,
        collected: list[dict[str, Any]],
        seen_titles: set[str],
        clean_title: str,
        snippet: str,
        source_name: str,
        source_url: str,
        pub_date: str | None,
        link: str,
        query: str,
        press_release: bool = False,
    ) -> bool:
        if not pub_date or (self.min_date and pub_date < self.min_date):
            return False
        clean_title = clean_title.strip(" -–—|:")
        norm_key = re.sub(r"\W+", "", clean_title.lower())[:60]
        if not norm_key or norm_key in seen_titles:
            return False
        if not self._matches_native_language(clean_title, snippet):
            return False
        rel_ok = (
            self._is_press_release_candidate_relevant(clean_title, snippet)
            if press_release
            else self._is_candidate_relevant(clean_title, snippet)
        )
        if not rel_ok:
            return False
        seen_titles.add(norm_key)
        item_dict: dict[str, Any] = {
            "language_code": self.code,
            "language_name_en": self.cfg["name_en"],
            "language_name_pt": self.cfg["name_pt"],
            "language_native": self.cfg["native_name"],
            "who_regions": self.cfg["who_regions"],
            "query_used": query,
            "title_original": clean_title,
            "snippet_original": snippet[:320],
            "source": (source_name or "Google News RSS").strip(" -–—|:") or "Google News RSS",
            "source_url": source_url,
            "published_date": pub_date,
            "url": link,
        }
        if press_release:
            item_dict["is_press_release_query"] = True
        collected.append(item_dict)
        return True

    def _fetch_bing_news(
        self,
        seen_titles: set[str],
        collected: list[dict[str, Any]],
        errors: list[str],
        max_items: int,
    ) -> int:
        succeeded = 0
        for qcfg in self.cfg.get("bing_news_queries") or []:
            if len(collected) >= max_items:
                break
            mkt = qcfg["mkt"]
            query = qcfg["q"]
            url = f"{self.BING_RSS_BASE}?{urllib.parse.urlencode({'format': 'rss', 'mkt': mkt, 'q': query})}"
            try:
                resp = self.session.get(url, timeout=self.timeout)
                resp.raise_for_status()
                root = ET.fromstring(resp.content)
                succeeded += 1
            except Exception as exc:
                errors.append(f"bing:{mkt}:{query[:24]}: {type(exc).__name__}")
                continue

            for item in root.findall("./channel/item"):
                clean_title = (item.findtext("title") or "").strip()
                raw_link = (item.findtext("link") or "").strip()
                link, source_url = self._unwrap_bing_url(raw_link)
                pub_date = self._parse_pubdate(item.findtext("pubDate") or "")
                source_name = ""
                for child in item:
                    if child.tag.endswith("Source") and child.text:
                        source_name = child.text.strip()
                        break
                snippet = self._clean_html(item.findtext("description") or "")
                self._append_candidate(
                    collected=collected,
                    seen_titles=seen_titles,
                    clean_title=clean_title,
                    snippet=snippet,
                    source_name=source_name or "Bing News RSS",
                    source_url=source_url,
                    pub_date=pub_date,
                    link=link,
                    query=f"bing:{mkt}:{query}",
                )
                if len(collected) >= max_items:
                    break
        return succeeded

    def _fetch_direct_rss(
        self,
        seen_titles: set[str],
        collected: list[dict[str, Any]],
        errors: list[str],
        max_items: int,
    ) -> int:
        succeeded = 0
        rss1_ns = "{http://purl.org/rss/1.0/}"
        dc_date_tag = "{http://purl.org/dc/elements/1.1/}date"
        for feed in self.cfg.get("direct_rss_feeds") or []:
            if len(collected) >= max_items:
                break
            feed_name = feed["name"]
            feed_url = feed["url"]
            try:
                resp = self.session.get(feed_url, timeout=self.timeout)
                resp.raise_for_status()
                root = ET.fromstring(resp.content)
                succeeded += 1
            except Exception as exc:
                errors.append(f"rss:{feed_name}: {type(exc).__name__}")
                continue

            try:
                p = urllib.parse.urlsplit(feed_url)
                source_origin = f"{p.scheme}://{p.netloc}" if p.scheme and p.netloc else ""
            except Exception:
                source_origin = ""

            items = root.findall("./channel/item")
            is_rdf = False
            if not items:
                items = root.findall(f".//{rss1_ns}item")
                is_rdf = True

            for item in items:
                if is_rdf:
                    raw_title = item.findtext(f"{rss1_ns}title") or item.findtext("title") or ""
                    link = (item.findtext(f"{rss1_ns}link") or item.findtext("link") or "").strip()
                    raw_desc = item.findtext(f"{rss1_ns}description") or item.findtext("description") or ""
                    raw_date = item.findtext(dc_date_tag) or item.findtext("pubDate") or ""
                else:
                    raw_title = item.findtext("title") or ""
                    link = (item.findtext("link") or "").strip()
                    raw_desc = item.findtext("description") or ""
                    raw_date = item.findtext("pubDate") or item.findtext(dc_date_tag) or ""

                pub_date = self._parse_pubdate(raw_date)
                snippet = self._clean_html(raw_desc)
                self._append_candidate(
                    collected=collected,
                    seen_titles=seen_titles,
                    clean_title=raw_title.strip(),
                    snippet=snippet,
                    source_name=feed_name,
                    source_url=source_origin,
                    pub_date=pub_date,
                    link=link,
                    query=f"direct_rss:{feed_name}",
                )
                if len(collected) >= max_items:
                    break
        return succeeded

    def _fetch_press_releases(
        self,
        seen_titles: set[str],
        collected: list[dict[str, Any]],
        errors: list[str],
        max_pr_items: int = 2,
    ) -> int:
        succeeded = 0
        added = 0
        for query in self.cfg.get("press_release_queries") or []:
            if added >= max_pr_items:
                break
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
                succeeded += 1
            except Exception as exc:
                errors.append(f"pr:{query[:24]}: {type(exc).__name__}")
                continue

            for item in root.findall("./channel/item"):
                raw_title = item.findtext("title") or ""
                link = (item.findtext("link") or "").strip()
                pub_date = self._parse_pubdate(item.findtext("pubDate") or "")
                source_el = item.find("source")
                source_name = source_el.text.strip() if source_el is not None and source_el.text else ""
                source_url = source_el.attrib.get("url", "").strip() if source_el is not None else ""
                snippet = self._clean_html(item.findtext("description") or "")

                clean_title = raw_title.strip()
                if source_name and clean_title.endswith(f" - {source_name}"):
                    clean_title = clean_title[: -len(f" - {source_name}")].strip()

                if self._append_candidate(
                    collected=collected,
                    seen_titles=seen_titles,
                    clean_title=clean_title,
                    snippet=snippet,
                    source_name=source_name or "Google News RSS",
                    source_url=source_url,
                    pub_date=pub_date,
                    link=link,
                    query=query,
                    press_release=True,
                ):
                    added += 1
                    if added >= max_pr_items:
                        break
        return succeeded

    def fetch(self, max_items: int = 6) -> dict[str, Any]:
        collected: list[dict[str, Any]] = []
        seen_titles: set[str] = set()
        errors: list[str] = []
        succeeded_sources = 0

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
                succeeded_sources += 1
            except Exception as exc:
                errors.append(f"{query[:32]}: {type(exc).__name__}")
                continue

            for item in root.findall("./channel/item"):
                raw_title = item.findtext("title") or ""
                link = (item.findtext("link") or "").strip()
                pub_date = self._parse_pubdate(item.findtext("pubDate") or "")
                source_el = item.find("source")
                source_name = source_el.text.strip() if source_el is not None and source_el.text else ""
                source_url = source_el.attrib.get("url", "").strip() if source_el is not None else ""
                snippet = self._clean_html(item.findtext("description") or "")

                # Google News appends " - Publisher" to title
                clean_title = raw_title.strip()
                if source_name and clean_title.endswith(f" - {source_name}"):
                    clean_title = clean_title[: -len(f" - {source_name}")].strip()

                self._append_candidate(
                    collected=collected,
                    seen_titles=seen_titles,
                    clean_title=clean_title,
                    snippet=snippet,
                    source_name=source_name or "Google News RSS",
                    source_url=source_url,
                    pub_date=pub_date,
                    link=link,
                    query=query,
                )
                if len(collected) >= max_items:
                    break
            if len(collected) >= max_items:
                break

        if (self.cfg.get("bing_news_queries") or []) and len(collected) < max_items:
            succeeded_sources += self._fetch_bing_news(seen_titles, collected, errors, max_items)

        if (self.cfg.get("direct_rss_feeds") or []) and len(collected) < max_items:
            succeeded_sources += self._fetch_direct_rss(seen_titles, collected, errors, max_items)

        if self.cfg.get("press_release_queries") or []:
            succeeded_sources += self._fetch_press_releases(seen_titles, collected, errors, max_pr_items=2)

        return {
            "language_code": self.code,
            "status": "ok" if (succeeded_sources > 0 or collected) else "partial_error",
            "errors": errors,
            "items": collected,
        }
