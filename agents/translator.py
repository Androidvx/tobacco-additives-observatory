"""
Headline translator for the 20-language Regulatory Radar.
Translates non-English headlines into English via MyMemory API with a local JSON cache
so repeated orchestrator runs reuse cached translations without extra network calls.
"""

from __future__ import annotations

import html
import json
import time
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
    FALLBACK_ENDPOINT = "https://translate.googleapis.com/translate_a/single"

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

    @staticmethod
    def _is_valid_translation(translated: str, original: str) -> bool:
        if not translated:
            return False
        upper = translated.upper()
        if (
            "MYMEMORY WARNING" in upper
            or "QUERY LENGTH LIMIT" in upper
            or "PLEASE SELECT TWO DISTINCT LANGUAGES" in upper
            or "TOO MANY REQUESTS" in upper
        ):
            return False
        return translated.strip() != original.strip()

    def _translate_mymemory(self, text: str, src: str) -> str | None:
        for attempt in range(2):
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
                if resp.status_code == 429:
                    time.sleep(0.8 * (attempt + 1))
                    continue
                resp.raise_for_status()
                payload = resp.json()
                if payload.get("quotaFinished") or payload.get("responseStatus") not in (200, "200"):
                    return None
                translated = html.unescape(
                    (payload.get("responseData") or {}).get("translatedText") or ""
                ).strip()
                if self._is_valid_translation(translated, text):
                    return translated
                return None
            except Exception:
                if attempt == 0:
                    time.sleep(0.4)
        return None

    def _translate_google_gtx(self, text: str, src: str) -> str | None:
        try:
            resp = requests.get(
                self.FALLBACK_ENDPOINT,
                params={
                    "client": "gtx",
                    "sl": src,
                    "tl": "en",
                    "dt": "t",
                    "q": text[:900],
                },
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=self.timeout,
            )
            resp.raise_for_status()
            payload = resp.json()
            if isinstance(payload, list) and payload and isinstance(payload[0], list):
                joined = "".join(
                    seg[0] for seg in payload[0] if isinstance(seg, list) and seg and isinstance(seg[0], str)
                ).strip()
                if self._is_valid_translation(joined, text):
                    return joined
        except Exception:
            pass
        return None

    def _translate_one(self, text: str, lang_code: str) -> str:
        text = (text or "").strip()
        if not text or lang_code == "en":
            return text
        src = MYMEMORY_LANG_MAP.get(lang_code)
        if not src:
            return text
        cache_key = f"{lang_code}|en|{text}"
        cached = self.cache.get(cache_key)
        if cached and self._is_valid_translation(cached, text):
            return cached

        translated = self._translate_mymemory(text, src)
        if not translated:
            translated = self._translate_google_gtx(text, src)
        if translated:
            self.cache[cache_key] = translated
            return translated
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
            cached = self.cache.get(key)
            if cached and self._is_valid_translation(cached, title):
                results[idx] = cached
            else:
                pending.append((idx, title, lang))

        if pending:
            with ThreadPoolExecutor(max_workers=2) as pool:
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
