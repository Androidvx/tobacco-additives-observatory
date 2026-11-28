"""
Headline translator for the 20-language Regulatory Radar.
Translates non-English headlines into English via MyMemory API with a local JSON cache
so repeated orchestrator runs reuse cached translations without extra network calls.
"""

from __future__ import annotations

import html
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import requests

ROOT = Path(__file__).resolve().parent.parent
CACHE_PATH = ROOT / "agents" / "output" / "translation_cache.json"

MYMEMORY_LANG_MAP = {
    "zh": "zh-CN",
    "hi": "hi",
    "es": "es",
    "fr": "fr",
    "ar": "ar",
    "bn": "bn",
    "pt": "pt",
    "ru": "ru",
    "ur": "ur",
    "id": "id",
    "de": "de",
    "ja": "ja",
    "sw": "sw",
    "tr": "tr",
    "vi": "vi",
    "ko": "ko",
    "it": "it",
    "fa": "fa",
    "th": "th",
}


class TitleTranslator:
    """Translates non-English news headlines into English with persistent disk caching."""

    ENDPOINT = "https://api.mymemory.translated.net/get"

    def __init__(self, cache_path: Path = CACHE_PATH, timeout: int = 10) -> None:
        self.cache_path = cache_path
        self.timeout = timeout
        self.cache: dict[str, str] = self._load_cache()

    def _load_cache(self) -> dict[str, str]:
        if not self.cache_path.exists():
            return {}
        try:
            data = json.loads(self.cache_path.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def _save_cache(self) -> None:
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        self.cache_path.write_text(
            json.dumps(self.cache, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def _translate_one(self, text: str, lang_code: str) -> str:
        text = (text or "").strip()
        if not text or lang_code == "en":
            return text
        src = MYMEMORY_LANG_MAP.get(lang_code)
        if not src:
            return text
        cache_key = f"{lang_code}|en|{text}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        try:
            resp = requests.get(
                self.ENDPOINT,
                params={
                    "q": text[:450],
                    "langpair": f"{src}|en",
                    "de": "tobacco.observatory@research.org",
                },
                headers={"User-Agent": "TobaccoAdditivesRegulatoryMonitor/1.0"},
                timeout=self.timeout,
            )
            resp.raise_for_status()
            payload = resp.json()
            if payload.get("quotaFinished") or payload.get("responseStatus") not in (200, "200"):
                return text
            translated = html.unescape(
                (payload.get("responseData") or {}).get("translatedText") or ""
            ).strip()
            upper = translated.upper()
            if (
                not translated
                or "MYMEMORY WARNING" in upper
                or "QUERY LENGTH LIMIT" in upper
                or "PLEASE SELECT TWO DISTINCT LANGUAGES" in upper
            ):
                return text
            self.cache[cache_key] = translated
            return translated
        except Exception:
            return text

    def translate_batch(self, items: list[dict[str, Any]]) -> dict[int, str]:
        """Return mapping idx -> English title for all items."""
        results: dict[int, str] = {}
        pending: list[tuple[int, str, str]] = []

        for idx, it in enumerate(items):
            lang = it.get("language_code", "en")
            title = (it.get("title_original") or "").strip()
            if not title or lang == "en":
                results[idx] = title
                continue
            key = f"{lang}|en|{title}"
            if key in self.cache:
                results[idx] = self.cache[key]
            else:
                pending.append((idx, title, lang))

        if pending:
            with ThreadPoolExecutor(max_workers=4) as pool:
                future_map = {
                    pool.submit(self._translate_one, title, lang): idx
                    for idx, title, lang in pending
                }
                for fut in as_completed(future_map):
                    idx = future_map[fut]
                    try:
                        results[idx] = fut.result()
                    except Exception:
                        results[idx] = items[idx].get("title_original", "")
            self._save_cache()

        return results
