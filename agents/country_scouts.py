"""
Country-Targeted Scout Agents:
Ensures every mapped jurisdiction in policies.json (63 jurisdictions) receives
dedicated Google News RSS monitoring with local regulator & subnational terms,
complementing the 20 broad language scouts that discover emerging jurisdictions.
"""

from __future__ import annotations

import email.utils
import html
import math
import re
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import Any

import requests
from bs4 import BeautifulSoup

from agents.languages_config import LANGUAGES_20

LANG_BY_CODE: dict[str, dict[str, Any]] = {cfg["code"]: cfg for cfg in LANGUAGES_20}

# Tailored profiles for priority jurisdictions (regulators, laws, subnational names, and Google News edition)
COUNTRY_SEARCH_PROFILES: dict[str, dict[str, Any]] = {
    "CAN": {
        "queries": [
            '("Canada" OR "Health Canada" OR "Ontario" OR "Quebec" OR "British Columbia" OR "Alberta") (menthol OR flavored OR flavour) (tobacco OR vape OR vaping OR "e-cigarette" OR "nicotine pouch")',
            '("Canada" OR "Santé Canada" OR "Québec") (arômes OR menthol OR tabac OR vapoteuse OR "sachets de nicotine") (interdiction OR règlement)',
        ],
        "lang_sequence": ["en", "fr"],
        "hl": "en-CA",
        "gl": "CA",
        "ceid": "CA:en",
        "match_needles": ["canada", "canadá", "health canada", "santé canada", "ontario", "quebec", "québec", "british columbia", "alberta", "nova scotia", "new brunswick", "manitoba", "saskatchewan", "nunavut", "prince edward island"],
    },
    "USA": {
        "queries": [
            '("FDA" OR "United States" OR "California" OR "Massachusetts" OR "Denver" OR "Truth Initiative") (menthol OR flavored OR flavour) (tobacco OR cigarette OR vape OR "nicotine pouch") (ban OR regulation OR court)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en",
        "match_needles": ["united states", "u.s.", "fda", "truth initiative", "california", "massachusetts", "new york", "denver", "ohio", "oregon", "rhode island", "maine", "minnesota", "michigan"],
    },
    "BRA": {
        "queries": [
            '("Brasil" OR "Brazil" OR "Anvisa" OR "STF") (aditivos OR mentol OR sabor OR aroma) (cigarro OR tabaco OR "cigarro eletrônico" OR vape)',
        ],
        "lang_sequence": ["pt"],
        "hl": "pt-BR",
        "gl": "BR",
        "ceid": "BR:pt-419",
        "match_needles": ["brasil", "brazil", "anvisa", "rdc 14", "stf"],
    },
    "AUS": {
        "queries": [
            '("Australia" OR "TGA") (menthol OR flavour OR flavor OR vape) (tobacco OR cigarette OR "Public Health") (ban OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-AU",
        "gl": "AU",
        "ceid": "AU:en",
        "match_needles": ["australia", "australian", "tga", "new south wales", "queensland", "victoria", "tasmania"],
    },
    "GBR": {
        "queries": [
            '("UK" OR "United Kingdom" OR "Britain" OR "England" OR "Scotland") ("Tobacco and Vapes Bill" OR menthol OR flavour OR flavor) (vape OR cigarette OR tobacco) (ban OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-GB",
        "gl": "GB",
        "ceid": "GB:en",
        "match_needles": ["united kingdom", "u.k.", "uk", "britain", "england", "scotland", "wales", "tobacco and vapes bill"],
    },
    "HKG": {
        "queries": [
            '("Hong Kong") (menthol OR flavoured OR flavored OR flavor) (tobacco OR cigarette OR vape OR smoking) (ban OR ordinance OR law)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "HK",
        "ceid": "HK:en",
        "match_needles": ["hong kong", "香港"],
    },
    "CHN": {
        "queries": [
            '("中国" OR "China") (电子烟 口味 OR 薄荷烟 OR 烟草 添加剂) (禁止 OR 监管 OR 法规)',
        ],
        "lang_sequence": ["zh"],
        "hl": "zh-CN",
        "gl": "CN",
        "ceid": "CN:zh-Hans",
        "match_needles": ["china", "beijing", "中国", "国家烟草"],
    },
    "NOR": {
        "queries": [
            '("Norway" OR "Norge") (menthol OR flavour OR flavor OR smak) (tobacco OR snus OR vape OR cigarette) (ban OR regulation OR forbud)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "NO",
        "ceid": "NO:en",
        "match_needles": ["norway", "norge", "norwegian"],
    },
    "DNK": {
        "queries": [
            '("Denmark" OR "Danmark") (menthol OR flavour OR flavor OR smag OR "nicotine pouch") (tobacco OR vape OR snus) (ban OR law OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "DK",
        "ceid": "DK:en",
        "match_needles": ["denmark", "danish", "danmark"],
    },
    "FIN": {
        "queries": [
            '("Finland" OR "Suomi") (menthol OR flavour OR flavor OR "nicotine pouch") (tobacco OR vape OR act) (ban OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "FI",
        "ceid": "FI:en",
        "match_needles": ["finland", "finnish", "suomi"],
    },
    "FRA": {
        "queries": [
            '("France") (arôme OR menthol OR sachets OR vapoteuse OR tabac) (interdiction OR loi OR réglementation)',
        ],
        "lang_sequence": ["fr"],
        "hl": "fr",
        "gl": "FR",
        "ceid": "FR:fr",
        "match_needles": ["france", "français", "française"],
    },
    "DEU": {
        "queries": [
            '("Germany" OR "Deutschland") (menthol OR aroma OR zusatzstoffe OR tabak OR "e-zigarette") (verbot OR gesetz OR verordnung)',
        ],
        "lang_sequence": ["de"],
        "hl": "de",
        "gl": "DE",
        "ceid": "DE:de",
        "match_needles": ["germany", "deutschland", "deutsche"],
    },
    "NLD": {
        "queries": [
            '("Netherlands" OR "Dutch" OR "Nederland") (menthol OR flavour OR flavor OR smaak OR vape) (tobacco OR tabak) (ban OR verbod OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "NL",
        "ceid": "NL:en",
        "match_needles": ["netherlands", "dutch", "nederland"],
    },
    "BEL": {
        "queries": [
            '("Belgium" OR "Belgique" OR "België") (menthol OR flavour OR arôme OR vape OR nicotine) (tobacco OR tabac) (ban OR interdiction)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "BE",
        "ceid": "BE:en",
        "match_needles": ["belgium", "belgian", "belgique", "belgië"],
    },
    "ESP": {
        "queries": [
            '("España" OR "Spain") (tabaco OR vapeo OR sabores OR mentol OR aditivos) (prohibición OR ley OR decreto)',
        ],
        "lang_sequence": ["es"],
        "hl": "es",
        "gl": "ES",
        "ceid": "ES:es",
        "match_needles": ["españa", "spain", "spanish"],
    },
    "ITA": {
        "queries": [
            '("Italia" OR "Italy") (tabacco OR sigarette elettroniche OR aromi OR mentolo) (divieto OR legge OR regolamento)',
        ],
        "lang_sequence": ["it"],
        "hl": "it",
        "gl": "IT",
        "ceid": "IT:it",
        "match_needles": ["italia", "italy", "italian"],
    },
    "PRT": {
        "queries": [
            '("Portugal") (tabaco OR "cigarros eletrónicos" OR aromas OR mentol OR aditivos) (proibição OR lei)',
        ],
        "lang_sequence": ["pt"],
        "hl": "pt-PT",
        "gl": "PT",
        "ceid": "PT:pt-150",
        "match_needles": ["portugal", "português", "portuguesa"],
    },
    "POL": {
        "queries": [
            '("Poland" OR "Polska") (menthol OR flavour OR flavor OR "heated tobacco" OR vape) (ban OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "PL",
        "ceid": "PL:en",
        "match_needles": ["poland", "polish", "polska"],
    },
    "SWE": {
        "queries": [
            '("Sweden" OR "Sverige") (menthol OR flavour OR flavor OR snus OR "nicotine pouch" OR vape) (ban OR regulation OR tobacco)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "SE",
        "ceid": "SE:en",
        "match_needles": ["sweden", "swedish", "sverige"],
    },
    "LVA": {
        "queries": [
            '("Latvia" OR "Latvija") (menthol OR flavour OR flavor OR vape OR tobacco) (ban OR court OR law)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "LV",
        "ceid": "LV:en",
        "match_needles": ["latvia", "latvian", "latvija"],
    },
    "TUR": {
        "queries": [
            '("Türkiye" OR "Turkey") (tütün OR sigara OR mentol OR aroma OR "elektronik sigara") (yasak OR yönetmelik)',
        ],
        "lang_sequence": ["tr"],
        "hl": "tr",
        "gl": "TR",
        "ceid": "TR:tr",
        "match_needles": ["türkiye", "turkey", "turkish"],
    },
    "SAU": {
        "queries": [
            '("Saudi Arabia" OR "SFDA" OR "السعودية") (tobacco OR vape OR menthol OR flavor OR flavour OR نكهات) (ban OR regulation OR حظر)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "SA",
        "ceid": "SA:en",
        "match_needles": ["saudi", "sfda", "السعودية"],
    },
    "ARE": {
        "queries": [
            '("UAE" OR "United Arab Emirates" OR "Dubai") (tobacco OR vape OR menthol OR flavor OR flavour) (ban OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "AE",
        "ceid": "AE:en",
        "match_needles": ["united arab emirates", "uae", "dubai", "abu dhabi", "الإمارات"],
    },
    "IRN": {
        "queries": [
            '("Iran" OR "ایران") (دخانیات OR تنباکو OR طعم OR اسانس OR tobacco OR flavour) (ممنوعیت OR لغو OR ban)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en",
        "match_needles": ["iran", "iranian", "ایران", "تهران"],
    },
    "PHL": {
        "queries": [
            '("Philippines") (vape OR tobacco OR flavor OR flavour OR menthol) (ban OR regulation OR law)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-PH",
        "gl": "PH",
        "ceid": "PH:en",
        "match_needles": ["philippines", "philippine"],
    },
    "URY": {
        "queries": [
            '("Uruguay") (tabaco OR cigarrillos OR aditivos OR saborizantes OR vapeo) (decreto OR ley OR prohibición)',
        ],
        "lang_sequence": ["es"],
        "hl": "es-419",
        "gl": "UY",
        "ceid": "UY:es-419",
        "match_needles": ["uruguay"],
    },
    "AUT": {
        "queries": [
            '("Austria" OR "Österreich") (tabak OR "e-zigarette" OR menthol OR aroma OR nikotinbeutel OR vape) (verbot OR gesetz OR regulation)',
        ],
        "lang_sequence": ["de"],
        "hl": "de",
        "gl": "AT",
        "ceid": "AT:de",
        "match_needles": ["austria", "austrian", "österreich"],
    },
    "HUN": {
        "queries": [
            '("Hungary" OR "Magyarország") (tobacco OR vape OR menthol OR flavour OR flavor OR "e-cigarette" OR dohány OR ízesített) (ban OR law OR regulation OR tilalom)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "HU",
        "ceid": "HU:en",
        "match_needles": ["hungary", "hungarian", "magyarország"],
    },
    "ROU": {
        "queries": [
            '("Romania" OR "România") (tobacco OR vape OR menthol OR flavour OR flavor OR tutun OR "țigări electronice") (ban OR law OR regulation OR interzicere)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "RO",
        "ceid": "RO:en",
        "match_needles": ["romania", "romanian", "românia"],
    },
    "SVK": {
        "queries": [
            '("Slovakia" OR "Slovensko") (tobacco OR vape OR menthol OR flavour OR flavor OR "nicotine pouch") (ban OR law OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "SK",
        "ceid": "SK:en",
        "match_needles": ["slovakia", "slovak", "slovensko"],
    },
    "SVN": {
        "queries": [
            '("Slovenia" OR "Slovenija") (tobacco OR vape OR menthol OR flavour OR flavor OR "e-cigarette") (ban OR law OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "SI",
        "ceid": "SI:en",
        "match_needles": ["slovenia", "slovenian", "slovenija"],
    },
    "LTU": {
        "queries": [
            '("Lithuania" OR "Lietuva") (tobacco OR vape OR menthol OR flavour OR flavor OR "e-cigarette") (ban OR law OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "LT",
        "ceid": "LT:en",
        "match_needles": ["lithuania", "lithuanian", "lietuva"],
    },
    "CYP": {
        "queries": [
            '("Cyprus") (tobacco OR vape OR menthol OR flavour OR flavor OR cigarette) (ban OR law OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "CY",
        "ceid": "CY:en",
        "match_needles": ["cyprus", "cypriot"],
    },
    "MLT": {
        "queries": [
            '("Malta") (tobacco OR vape OR menthol OR flavour OR flavor OR cigarette) (ban OR law OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "MT",
        "ceid": "MT:en",
        "match_needles": ["malta", "maltese"],
    },
    "ALB": {
        "queries": [
            '("Albania" OR "Shqipëria") (tobacco OR vape OR menthol OR flavour OR cigarette) (ban OR law OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en",
        "match_needles": ["albania", "albanian", "shqipëria"],
    },
    "MDA": {
        "queries": [
            '("Moldova") (tobacco OR vape OR menthol OR flavour OR cigarette) (ban OR law OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en",
        "match_needles": ["moldova", "moldovan"],
    },
    "MNE": {
        "queries": [
            '("Montenegro") (tobacco OR vape OR menthol OR flavour OR cigarette) (ban OR law OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en",
        "match_needles": ["montenegro"],
    },
    "BHR": {
        "queries": [
            '("Bahrain" OR "البحرين") (tobacco OR vape OR menthol OR flavour OR cigarette OR السجائر OR التبغ) (ban OR law OR regulation OR حظر)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en",
        "match_needles": ["bahrain", "bahraini", "البحرين"],
    },
    "OMN": {
        "queries": [
            '("Oman" OR "Sultanate of Oman" OR "سلطنة عمان") (tobacco OR vape OR menthol OR flavour OR cigarette OR التبغ) (ban OR law OR regulation OR حظر)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en",
        "match_needles": ["oman", "oman's", "sultanate of oman", "سلطنة عمان"],
    },
    "QAT": {
        "queries": [
            '("Qatar" OR "قطر") (tobacco OR vape OR menthol OR flavour OR cigarette OR التبغ) (ban OR law OR regulation OR حظر)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en",
        "match_needles": ["qatar", "qatari", "قطر"],
    },
    "SEN": {
        "queries": [
            '("Senegal" OR "Sénégal") (tabac OR tobacco OR cigarette OR vape OR menthol OR arôme) (loi OR interdiction OR ban OR regulation)',
        ],
        "lang_sequence": ["fr", "en"],
        "hl": "fr",
        "gl": "SN",
        "ceid": "SN:fr",
        "match_needles": ["senegal", "sénégal"],
    },
    "COG": {
        "queries": [
            '("Republic of the Congo" OR "Congo-Brazzaville") (tabac OR tobacco OR cigarette OR vape OR menthol) (loi OR interdiction OR ban)',
        ],
        "lang_sequence": ["en", "fr"],
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en",
        "match_needles": ["congo", "brazzaville"],
    },
    "UGA": {
        "queries": [
            '("Uganda" OR "Kampala") (shisha OR vape OR "e-cigarette" OR menthol OR flavour OR flavor OR "tobacco control") (ban OR law OR committee OR regulation OR bill)',
            '("Uganda") (tobacco OR cigarette OR nicotine) (ban OR regulation OR act OR ministry)',
        ],
        "lang_sequence": ["en", "en"],
        "hl": "en-US",
        "gl": "UG",
        "ceid": "UG:en",
        "match_needles": ["uganda", "ugandan", "kampala"],
    },
    "KEN": {
        "queries": [
            '("Kenya" OR "Nairobi") (shisha OR vape OR "e-cigarette" OR menthol OR flavour OR flavor OR tobacco) (ban OR law OR regulation OR rules OR bill OR fine OR ministry)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "KE",
        "ceid": "KE:en",
        "match_needles": ["kenya", "kenyan", "nairobi", "mombasa", "nacada"],
    },
    "TZA": {
        "queries": [
            '("Tanzania" OR "Dodoma" OR "Zanzibar") (shisha OR vape OR "e-cigarette" OR menthol OR flavour OR flavor OR tobacco) (ban OR law OR regulation OR policy OR ministry)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "TZ",
        "ceid": "TZ:en",
        "match_needles": ["tanzania", "tanzanian", "dodoma", "dar es salaam", "zanzibar", "tmda"],
    },
    "ETH": {
        "queries": [
            '("Ethiopia") (tobacco OR cigarette OR vape OR menthol OR shisha OR flavour) (ban OR law OR proclamation OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-ET",
        "gl": "ET",
        "ceid": "ET:en",
        "match_needles": ["ethiopia", "ethiopian"],
    },
    "MUS": {
        "queries": [
            '("Mauritius") (tobacco OR cigarette OR vape OR menthol OR flavour) (ban OR law OR regulation)',
        ],
        "lang_sequence": ["en"],
        "hl": "en-US",
        "gl": "MU",
        "ceid": "MU:en",
        "match_needles": ["mauritius", "mauritian"],
    },
}

# Unmapped East African jurisdictions monitored in English alongside Swahili for regional reinforcement
EAST_AFRICA_WATCH_JURISDICTIONS: list[dict[str, Any]] = [
    {"iso3": "KEN", "name_en": "Kenya", "name_pt": "Quênia", "who_region": "AFR"},
    {"iso3": "TZA", "name_en": "Tanzania", "name_pt": "Tanzânia", "who_region": "AFR"},
]

# Clean search aliases for mapped countries whose official ISO name is verbose or multi-word
CLEAN_QUERY_NAME: dict[str, str] = {
    "HKG": "Hong Kong",
    "IRN": "Iran",
    "USA": "United States",
    "GBR": "United Kingdom",
    "TUR": "Turkey",
    "ARE": "United Arab Emirates",
    "CZE": "Czechia OR Czech Republic",
    "COG": "Republic of the Congo OR Congo",
}


def select_country_batch(
    jurisdictions: list[dict[str, Any]],
    mode: str = "all",
    batch_size: int = 16,
    isos: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Select mapped jurisdictions to monitor based on mode ('all', 'batch', 'none') or explicit ISO3 filter."""
    if mode == "none":
        return []
    if isos:
        wanted = {x.strip().upper() for x in isos if x.strip()}
        return [j for j in jurisdictions if j.get("iso3") in wanted]
    ordered = sorted(jurisdictions, key=lambda j: j.get("iso3", ""))
    if mode == "batch" and ordered:
        bsize = max(1, int(batch_size))
        total_batches = max(1, math.ceil(len(ordered) / bsize))
        iso_week = datetime.now(timezone.utc).isocalendar().week
        idx = iso_week % total_batches
        start = idx * bsize
        return ordered[start : start + bsize]
    return ordered


class CountryScoutAgent:
    """Google News RSS scout targeting a single mapped jurisdiction."""

    RSS_BASE = "https://news.google.com/rss/search"

    def __init__(self, timeout: int = 10, min_date: str = "2025-01-01") -> None:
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

    def _build_plan(self, jurisdiction: dict[str, Any]) -> dict[str, Any]:
        iso3 = jurisdiction["iso3"]
        name_en = jurisdiction["name_en"]
        if iso3 in COUNTRY_SEARCH_PROFILES:
            plan = dict(COUNTRY_SEARCH_PROFILES[iso3])
            plan["queries"] = list(plan["queries"])
            return plan

        q_name = CLEAN_QUERY_NAME.get(iso3, name_en)
        short_needle = name_en.split("(")[0].strip().lower()
        needles = [short_needle]
        if iso3 == "CZE":
            needles.extend(["czech republic", "czechia"])
        elif iso3 == "TUR":
            needles.extend(["turkey", "türkiye"])
        elif iso3 == "NER":
            needles = ["niger", "niger's"]
        elif iso3 == "OMN":
            needles = ["oman", "oman's", "sultanate of oman"]

        return {
            "queries": [
                f'("{q_name}") (menthol OR flavored OR flavour OR additive OR additives) (tobacco OR cigarette OR vape OR nicotine) (ban OR law OR regulation OR policy)',
            ],
            "lang_sequence": ["en"],
            "hl": "en-US",
            "gl": "US",
            "ceid": "US:en",
            "match_needles": needles,
        }

    def _build_fallback_query(self, jurisdiction: dict[str, Any]) -> str:
        iso3 = jurisdiction["iso3"]
        name_en = jurisdiction["name_en"]
        q_name = CLEAN_QUERY_NAME.get(iso3, name_en.split("(")[0].strip())
        return f'("{q_name}") (tobacco OR cigarette OR vape OR "e-cigarette" OR nicotine OR menthol OR flavour OR flavor OR shisha) (ban OR regulation OR law OR tax OR policy)'

    @staticmethod
    def _needle_matches(blob: str, needle: str) -> bool:
        n = needle.strip().lower()
        if not n:
            return False
        if all(ord(c) < 128 for c in n):
            return bool(re.search(rf"(?<![a-z0-9]){re.escape(n)}(?![a-z0-9])", blob))
        return n in blob

    def _is_relevant_to_country(
        self, title: str, snippet: str, lang_code: str, match_needles: list[str]
    ) -> bool:
        cfg = LANG_BY_CODE.get(lang_code) or LANG_BY_CODE["en"]
        en_cfg = LANG_BY_CODE["en"]
        blob = f" {title} {snippet} ".lower()

        has_country = any(self._needle_matches(blob, n) for n in match_needles)
        if not has_country:
            return False

        tobacco_terms = set(cfg["tobacco_terms"]) | set(en_cfg["tobacco_terms"])
        additive_terms = set(cfg["additive_terms"]) | set(en_cfg["additive_terms"])
        policy_terms = set(cfg["policy_terms"]) | set(en_cfg["policy_terms"])

        has_tobacco = any(t.lower() in blob for t in tobacco_terms)
        has_additive = any(t.lower() in blob for t in additive_terms)
        has_policy = any(t.lower() in blob for t in policy_terms)
        return has_tobacco and (has_additive or has_policy)

    def fetch_for_jurisdiction(
        self, jurisdiction: dict[str, Any], max_items: int = 5
    ) -> dict[str, Any]:
        iso3 = jurisdiction["iso3"]
        name_en = jurisdiction["name_en"]
        name_pt = jurisdiction["name_pt"]
        who_region = jurisdiction.get("who_region", "")
        plan = self._build_plan(jurisdiction)

        queries = list(plan["queries"])
        lang_seq = list(plan.get("lang_sequence", ["en"]))
        fallback_q = self._build_fallback_query(jurisdiction)
        if fallback_q not in queries:
            queries.append(fallback_q)
            lang_seq.append("en")

        collected: list[dict[str, Any]] = []
        seen_titles: set[str] = set()
        errors: list[str] = []

        for q_idx, query in enumerate(queries):
            if len(collected) >= max_items:
                break
            is_fallback = q_idx == len(queries) - 1 and q_idx >= len(plan["queries"])
            lang_code = lang_seq[min(q_idx, len(lang_seq) - 1)]
            lang_cfg = LANG_BY_CODE.get(lang_code) or LANG_BY_CODE["en"]

            scoped_query = f"{query} after:{self.min_date}" if self.min_date else query
            if is_fallback:
                params = {
                    "q": scoped_query,
                    "hl": "en-US",
                    "gl": "US",
                    "ceid": "US:en",
                }
            else:
                params = {
                    "q": scoped_query,
                    "hl": plan.get("hl", lang_cfg["hl"]),
                    "gl": plan.get("gl", lang_cfg["gl"]),
                    "ceid": plan.get("ceid", lang_cfg["ceid"]),
                }
            url = f"{self.RSS_BASE}?{urllib.parse.urlencode(params)}"
            try:
                resp = self.session.get(url, timeout=self.timeout)
                resp.raise_for_status()
                root = ET.fromstring(resp.content)
            except Exception as exc:
                errors.append(f"{iso3}: {type(exc).__name__}")
                continue

            for item in root.findall("./channel/item"):
                raw_title = item.findtext("title") or ""
                link = (item.findtext("link") or "").strip()
                pub_date = self._parse_pubdate(item.findtext("pubDate") or "")
                if not pub_date or (self.min_date and pub_date < self.min_date):
                    continue
                source_el = item.find("source")
                source_name = (
                    source_el.text.strip()
                    if source_el is not None and source_el.text
                    else ""
                )
                source_url = (
                    source_el.attrib.get("url", "").strip()
                    if source_el is not None
                    else ""
                )
                snippet = self._clean_html(item.findtext("description") or "")

                clean_title = raw_title.strip()
                if source_name and clean_title.endswith(f" - {source_name}"):
                    clean_title = clean_title[: -len(f" - {source_name}")].strip()

                norm_key = re.sub(r"\W+", "", clean_title.lower())[:60]
                if not norm_key or norm_key in seen_titles:
                    continue
                if not self._is_relevant_to_country(
                    clean_title, snippet, lang_code, plan["match_needles"]
                ):
                    continue

                seen_titles.add(norm_key)
                collected.append(
                    {
                        "scout_type": "country_targeted",
                        "target_iso3": iso3,
                        "target_name_en": name_en,
                        "target_name_pt": name_pt,
                        "language_code": lang_code,
                        "language_name_en": lang_cfg["name_en"],
                        "language_name_pt": lang_cfg["name_pt"],
                        "language_native": lang_cfg["native_name"],
                        "who_regions": [who_region] if who_region else lang_cfg["who_regions"],
                        "query_used": query,
                        "title_original": clean_title,
                        "snippet_original": snippet[:320],
                        "source": source_name or "Google News RSS",
                        "source_url": source_url,
                        "published_date": pub_date,
                        "url": link,
                    }
                )

        collected.sort(key=lambda x: x.get("published_date", ""), reverse=True)
        return {
            "iso3": iso3,
            "status": "ok" if not errors or collected else "partial_error",
            "errors": errors,
            "items": collected[:max_items],
        }
