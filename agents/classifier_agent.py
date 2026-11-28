"""
Regulatory Classifier Agent:
Classifies multilingual news items using the Oliveira da Silva & Bialous (2024) taxonomy.
Supports:
  - Mode A: Gemini LLM via google-genai (when GEMINI_API_KEY is available and enabled)
  - Mode B: Deterministic multilingual lexicon & rule classifier (zero-dependency fallback)
"""

from __future__ import annotations

import json
import os
import re
from typing import Any

from agents.taxonomy_2024 import LLM_SYSTEM_PROMPT
from agents.translator import TitleTranslator

# Multilingual country/jurisdiction matcher -> (ISO3, EN, PT)
COUNTRY_PATTERNS: list[tuple[str, str, str, list[str]]] = [
    ("USA", "United States of America", "Estados Unidos da América", ["united states", "u.s.", "fda", "truth initiative", "california", "massachusetts", "new york", "denver", "ohio", "oregon", "rhode island", "eua", "estados unidos", "ee.uu.", "états-unis", "сша", "アメリカ", "米国", "미국"]),
    ("BRA", "Brazil", "Brasil", ["brazil", "brasil", "anvisa", "rdc 14", "stf", "бразилия", "ブラジル"]),
    ("CAN", "Canada", "Canadá", ["canada", "canadá", "health canada", "santé canada", "ontario", "quebec", "québec", "british columbia", "alberta", "nova scotia", "new brunswick", "manitoba", "saskatchewan", "nunavut", "канада", "カナダ"]),
    ("GBR", "United Kingdom", "Reino Unido", ["united kingdom", "u.k.", "uk ", "britain", "england", "scotland", "wales", "tobacco and vapes bill", "reino unido", "royaume-uni", "großbritannien", "великобритания", "イギリス", "영국"]),
    ("AUS", "Australia", "Austrália", ["australia", "australian", "tga", "queensland", "victoria", "tasmania", "new south wales", "австралия", "オーストラリア", "호주"]),
    ("CHN", "China", "China", ["china", "beijing", "中国", "国家烟草", "китай", "چین"]),
    ("HKG", "China (Hong Kong)", "China (Hong Kong)", ["hong kong", "香港"]),
    ("EUR", "European Union", "União Europeia", ["european union", " eu ", "eutpd", "brussels", "european commission", "união europeia", "unión europea", "union européenne", "europäische union", "ес ", "евросоюз", "eu법"]),
    ("ALB", "Albania", "Albânia", ["albania", "albânia", "shqipëria"]),
    ("AUT", "Austria", "Áustria", ["austria", "áustria", "österreich"]),
    ("BGR", "Bulgaria", "Bulgária", ["bulgaria", "bulgária", "българия"]),
    ("HRV", "Croatia", "Croácia", ["croatia", "croácia", "hrvatska"]),
    ("CYP", "Cyprus", "Chipre", [" cyprus ", "chipre", "κύπρος"]),
    ("CZE", "Czechia", "Tchéquia", ["czechia", "czech republic", "tchéquia", "república tcheca"]),
    ("DEU", "Germany", "Alemanha", ["germany", "deutschland", "alemanha", "alemania", "allemagne", "германия", "ドイツ"]),
    ("FRA", "France", "França", ["france", "frança", "francia", "frankreich", "франция", "フランス"]),
    ("GRC", "Greece", "Grécia", ["greece", "grécia", "ελλάδα"]),
    ("HUN", "Hungary", "Hungria", ["hungary", "hungria", "magyarország"]),
    ("NLD", "Netherlands", "Países Baixos", ["netherlands", "dutch", "nederland", "países baixos", "holanda", "niederlande"]),
    ("EST", "Estonia", "Estônia", ["estonia", "estônia", "eesti"]),
    ("FIN", "Finland", "Finlândia", ["finland", "finlândia", "finnish", "suomi", "finlande", "finnland"]),
    ("DNK", "Denmark", "Dinamarca", ["denmark", "danish", "danmark", "dinamarca", "danemark", "dänemark"]),
    ("LTU", "Lithuania", "Lituânia", ["lithuania", "lituânia", "lietuva"]),
    ("POL", "Poland", "Polônia", ["poland", "polish", "polska", "polônia", "polonia", "pologne", "polen", "польша"]),
    ("LUX", "Luxembourg", "Luxemburgo", ["luxembourg", "luxemburgo", "luxemburg"]),
    ("MLT", "Malta", "Malta", [" malta "]),
    ("LVA", "Latvia", "Letônia", ["latvia", "latvija", "letônia", "letonia", "lettland", "латвия"]),
    ("BEL", "Belgium", "Bélgica", ["belgium", "bélgica", "belgique", "belgien", "belgië"]),
    ("ITA", "Italy", "Itália", ["italy", "italia", "itália", "italie", "italien", "италия"]),
    ("ESP", "Spain", "Espanha", ["spain", "españa", "espanha", "espagne", "spanien", "испания"]),
    ("PRT", "Portugal", "Portugal", ["portugal", "portugu"]),
    ("ROU", "Romania", "Romênia", ["romania", "romênia", "românia"]),
    ("SVK", "Slovakia", "Eslováquia", ["slovakia", "eslováquia", "slovensko"]),
    ("SVN", "Slovenia", "Eslovênia", ["slovenia", "eslovênia", "slovenija"]),
    ("SWE", "Sweden", "Suécia", ["sweden", "sverige", "suécia", "suecia", "suède", "schweden", "швеция"]),
    ("IRL", "Ireland", "Irlanda", ["ireland", "irlanda", "irlande", "irland"]),
    ("MDA", "Moldova", "Moldávia", ["moldova", "moldávia"]),
    ("MNE", "Montenegro", "Montenegro", ["montenegro"]),
    ("TUR", "Türkiye", "Turquia", ["turkey", "türkiye", "turquia", "turquía", "turquie", "türkei", "турция"]),
    ("RUS", "Russia", "Rússia", ["russia", "россия", "россии", "госдум", "минздрав"]),
    ("UKR", "Ukraine", "Ucrânia", ["ukraine", "ucrânia", "ucrania", "украин"]),
    ("SAU", "Saudi Arabia", "Arábia Saudita", ["saudi", "sfda", "السعودية", "المملكة العربية السعودية"]),
    ("ARE", "United Arab Emirates", "Emirados Árabes Unidos", ["united arab emirates", "uae", "dubai", "abu dhabi", "الإمارات"]),
    ("BHR", "Bahrain", "Bahrein", ["bahrain", "bahrein", "البحرين"]),
    ("KWT", "Kuwait", "Kuwait", ["kuwait", "الكويت"]),
    ("OMN", "Oman", "Omã", [" oman ", "oman's", "sultanate of oman", "سلطنة عمان"]),
    ("QAT", "Qatar", "Catar", ["qatar", "catar", "قطر"]),
    ("IND", "India", "Índia", ["india", "índia", "भारत", "ভারত", "индия"]),
    ("LKA", "Sri Lanka", "Sri Lanka", ["sri lanka"]),
    ("IDN", "Indonesia", "Indonésia", ["indonesia", "indonésia", "bpom", "kemenkes"]),
    ("JPN", "Japan", "Japão", ["japan", "japão", "日本", "厚労省"]),
    ("KOR", "South Korea", "Coreia do Sul", ["korea", "한국", "식약처", "보건복지부", "coreia"]),
    ("VNM", "Vietnam", "Vietnã", ["vietnam", "vietnã", "việt nam", "quốc hội"]),
    ("THA", "Thailand", "Tailândia", ["thailand", "tailândia", "ไทย", "ประเทศไทย"]),
    ("PHL", "Philippines", "Filipinas", ["philippines", "filipinas"]),
    ("MYS", "Malaysia", "Malásia", ["malaysia", "malásia"]),
    ("SGP", "Singapore", "Singapura", ["singapore", "singapura", "hsa"]),
    ("KIR", "Kiribati", "Kiribati", ["kiribati"]),
    ("NZL", "New Zealand", "Nova Zelândia", ["new zealand", "nova zelândia"]),
    ("MEX", "Mexico", "México", ["mexico", "méxico", "cofepris"]),
    ("ARG", "Argentina", "Argentina", ["argentina"]),
    ("CHL", "Chile", "Chile", ["chile"]),
    ("COL", "Colombia", "Colômbia", ["colombia", "colômbia"]),
    ("ATG", "Antigua and Barbuda", "Antígua e Barbuda", ["antigua and barbuda", "antigua"]),
    ("BMU", "Bermuda", "Bermudas", ["bermuda", "bermudas"]),
    ("URY", "Uruguay", "Uruguai", ["uruguay", "uruguai"]),
    ("CPV", "Cabo Verde", "Cabo Verde", ["cabo verde", "cape verde"]),
    ("COG", "Congo", "República do Congo", ["republic of the congo", "congo-brazzaville", "república do congo"]),
    ("ETH", "Ethiopia", "Etiópia", ["ethiopia", "etiópia"]),
    ("MRT", "Mauritania", "Mauritânia", ["mauritania", "mauritânia"]),
    ("MUS", "Mauritius", "Maurício", ["mauritius", "maurício"]),
    ("NGA", "Nigeria", "Nigéria", ["nigeria", "nigéria"]),
    ("NER", "Niger", "Níger", [" niger ", "niger's"]),
    ("SEN", "Senegal", "Senegal", ["senegal", "sénégal"]),
    ("SLE", "Sierra Leone", "Serra Leoa", ["sierra leone", "serra leoa"]),
    ("UGA", "Uganda", "Uganda", ["uganda"]),
    ("KEN", "Kenya", "Quênia", ["kenya", "quênia"]),
    ("ZAF", "South Africa", "África do Sul", ["south africa", "áfrica do sul"]),
    ("IRN", "Iran (Islamic Republic of)", "Irã (República Islâmica do)", [" iran ", "iran's", "iranian", "irã", "ایران", "تهران"]),
    ("PAK", "Pakistan", "Paquistão", ["pakistan", "پاکستان"]),
    ("BGD", "Bangladesh", "Bangladesh", ["bangladesh", "বাংলাদেশ"]),
    ("CHE", "Switzerland", "Suíça", ["switzerland", "schweiz", "suisse", "svizzera", "suíça"]),
    ("NOR", "Norway", "Noruega", ["norway", "noruega", "norge"]),
    ("CRI", "Costa Rica", "Costa Rica", ["costa rica", "哥斯达黎加"]),
    ("PER", "Peru", "Peru", ["peru", "perú"]),
    ("ECU", "Ecuador", "Equador", ["ecuador", "equador"]),
    ("BOL", "Bolivia", "Bolívia", ["bolivia", "bolívia"]),
    ("PRY", "Paraguay", "Paraguai", ["paraguay", "paraguai"]),
    ("EGY", "Egypt", "Egito", ["egypt", "egito", "مصر"]),
    ("MAR", "Morocco", "Marrocos", ["morocco", "marrocos", "المغرب"]),
    ("ISR", "Israel", "Israel", ["israel", "إسرائيل"]),
    ("JOR", "Jordan", "Jordânia", ["jordan", "jordânia", "الأردن"]),
    ("KAZ", "Kazakhstan", "Cazaquistão", ["kazakhstan", "казахстан"]),
    ("BLR", "Belarus", "Belarus", ["belarus", "беларусь"]),
    ("SRB", "Serbia", "Sérvia", ["serbia", "sérvia", "сербия"]),
    ("TZA", "Tanzania", "Tanzânia", ["tanzania", "tanzânia"]),
    ("GHA", "Ghana", "Gana", ["ghana", "gana"]),
    ("TWN", "China (Taiwan)", "China (Taiwan)", ["taiwan", "台湾"]),
]

ISO_TO_PT: dict[str, str] = {iso: pt for iso, _, pt, _ in COUNTRY_PATTERNS}

# Multilingual regex cues for 2024 Taxonomy & product detection
SALES_BAN_CUES = re.compile(
    r"(sales ban|ban on sale|retail ban|prohib\w+ la venta|proib\w+ a venda|interdi\w+.*vente|verkaufsverbot|запрет продаж|禁止销售|販売禁止|판매 금지|divieto di vendita|yasak|larangan jual|cấm bán|حظر بيع)",
    re.I,
)
PACKAGING_CUES = re.compile(
    r"(packag|label|descriptor|rotulagem|embalagem|envase|emballage|verpackung|упаковк|包装|パッケージ|포장)",
    re.I,
)
FUNCTIONAL_CUES = re.compile(
    r"(additive|ingredient|trpm8|coolant|cooling agent|sugar|sweetener|ammonia|aditivo|ingrediente|aditivos|zusatzstoff|добавк|添加剂|添加物|첨가물|additivi|katkı|phụ gia|مضافات|افزودنی)",
    re.I,
)
SENSORIAL_CUES = re.compile(
    r"(flavor|flavour|menthol|mint|fruit|candy|vanilla|sabor|aroma|mentol|arôme|saveur|aromen|geschmack|вкус|ароматизатор|ментол|口味|风味|薄荷|フレーバー|멘솔|가향|향료|नكهة|نكهات|ذائقہ|فلیور|rasa|perisa|ladha|hương|กลิ่น|طعم|اسانس)",
    re.I,
)
HEALTH_CUES = re.compile(
    r"(cmr|carcinogen|mutagen|nicotine uptake|toxicity|ammonia|caffeine|taurine|toxic|health concern|absorção de nicotina|canceríg|toxique|gesundheit|токсич|cafeína|таурин)",
    re.I,
)
MENTHOL_BANNED_CUES = re.compile(
    r"(menthol ban|ban\w* menthol|prohib\w+.*mentol|proib\w+.*mentol|interdi\w+.*menthol|mentholverbot|запрет.*ментол|禁止.*薄荷|メンソール.*禁止|멘솔.*금지)",
    re.I,
)
MENTHOL_EXEMPT_CUES = re.compile(
    r"(exempt\w* menthol|allow\w* menthol|except menthol|withdrew.*menthol|menthol.*allowed|isento.*mentol|excepto mentol)",
    re.I,
)
STAGE_LITIGATION = re.compile(r"(court|lawsuit|injunction|sued|litigation|appeal|liminar|stf|tribunal|gericht|суд|состояние суда|mahkeme)", re.I)
STAGE_REVERSED = re.compile(r"(withdrew|withdraw|repeal|revers|overturn|scrap|abandon|revog|anul|отмен|撤回|لغو)", re.I)
STAGE_PROPOSED = re.compile(r"(propos|bill|draft|plan|consider|consult|projeto de lei|proyecto de ley|projekt|entwurf|законопроект|草案|法案|법안|dự thảo|مقترح)", re.I)
STAGE_ENACTED_PENDING = re.compile(r"(2027|2028|upcoming|scheduled|effective next|commence|entra em vigor|vigência futura|予定|예정)", re.I)
STAGE_ENACTED = re.compile(r"(ban|enact|law|ordinance|directive|effective|in force|entra en vigor|entrou em vigor|proib|interdi|verbot|запрет|禁止|시행|cấm|حظر|ممنوع)", re.I)

PRODUCT_PATTERNS = {
    "cigarettes": re.compile(r"(cigarette|cigarrillo|cigarro|zigarette|сигарет|卷烟|香烟|たばこ|담배|sigara|thuốc lá|السجائر|सिगरेट|rokok|บุหรี่)", re.I),
    "e_cigarettes": re.compile(r"(e-cig|vape|vaping|e-liquid|eliquid|vapote|vapeo|zigarett|вейп|电子烟|電子タバコ|전자담배|cigarro eletrônico|السجائر الإلكترونية|الفيب|ई-सिगरेट|rokok elektrik|บุหรี่ไฟฟ้า)", re.I),
    "htp": re.compile(r"(heated tobacco|htp|iqos|tabaco aquecido|tabac chauffé|tabakerhitzer|нагреваем|加热烟草|加熱式|궐련형|nung nóng)", re.I),
    "nicotine_pouches": re.compile(r"(pouch|zyn|snus|sachê|sachet de nicotine|nikotinbeutel|снюс|никпэк)", re.I),
    "flavour_accessories": re.compile(r"(capsule|bead|click|cápsula|kapsel|капсул|爆珠|캡슐|แคปซูล)", re.I),
    "cigars": re.compile(r"(cigar|little cigar|charuto|cigarillo|puro)", re.I),
    "shisha": re.compile(r"(shisha|hookah|waterpipe|narguil|cachimba|chicha|кальян|الشيشة|المعسل|شیشہ|قلیان)", re.I),
}


class RegulatoryClassifierAgent:
    """Classifies multilingual items using Gemini LLM (optional) or deterministic rules."""

    def __init__(self, known_isos: set[str], use_llm: bool = False) -> None:
        self.known_isos = known_isos
        self.api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        self.use_llm = bool(use_llm and self.api_key)
        self.mode = "gemini_llm" if self.use_llm else "multilingual_lexicon"
        self.translator = TitleTranslator()

    def _detect_country(self, text: str) -> tuple[str | None, str, str]:
        low = f" {text.lower()} "
        for iso3, name_en, name_pt, needles in COUNTRY_PATTERNS:
            if any(n in low for n in needles):
                return iso3, name_en, name_pt
        return None, "Global / Regional", "Global / Regional"

    def _classify_rule_based(
        self, item: dict[str, Any], title_en: str | None = None
    ) -> dict[str, Any]:
        resolved_en = (title_en or item["title_original"]).strip()
        blob = f"{item['title_original']} {resolved_en} {item['snippet_original']}"
        iso3, country_en, country_pt = self._detect_country(blob)
        if iso3 is None and item.get("target_iso3"):
            iso3 = item["target_iso3"]
            country_en = item.get("target_name_en") or iso3
            country_pt = item.get("target_name_pt") or ISO_TO_PT.get(iso3, country_en)

        cats: list[str] = []
        if PACKAGING_CUES.search(blob):
            cats.append("packaging_labelling")
        if SALES_BAN_CUES.search(blob):
            cats.append("sales_ban")
        if FUNCTIONAL_CUES.search(blob):
            cats.append("design_functional")
        if SENSORIAL_CUES.search(blob):
            cats.append("design_sensorial")
        if HEALTH_CUES.search(blob):
            cats.append("design_health_concerns")
        if not cats:
            cats = ["design_sensorial"]

        menthol_signal = "none"
        if MENTHOL_BANNED_CUES.search(blob):
            menthol_signal = "banned"
        elif MENTHOL_EXEMPT_CUES.search(blob):
            menthol_signal = "exempted"
        elif re.search(r"(menthol|mentol|ментол|薄荷|メンソール|멘솔|मेंथॉल|مينتھول|เมนทอล|منثول)", blob, re.I):
            menthol_signal = "mentioned"

        products = [p for p, rx in PRODUCT_PATTERNS.items() if rx.search(blob)]
        if not products:
            products = ["cigarettes"]

        if STAGE_LITIGATION.search(blob):
            stage = "litigation_challenge"
        elif STAGE_REVERSED.search(blob):
            stage = "reversed_repealed"
        elif STAGE_PROPOSED.search(blob):
            stage = "proposed_bill"
        elif STAGE_ENACTED_PENDING.search(blob):
            stage = "enacted_pending"
        elif STAGE_ENACTED.search(blob):
            stage = "enacted_in_force"
        else:
            stage = "enforcement_update"

        # Compute relevance score (0-100)
        score = 55
        if any(c.startswith("design_") for c in cats):
            score += 15
        if len(cats) >= 2:
            score += 10
        if menthol_signal != "none":
            score += 10
        if iso3 is not None:
            score += 10
        score = min(100, score)

        if iso3 is None or iso3 == "EUR":
            delta = "regional_watch"
        elif iso3 in self.known_isos:
            delta = "known_jurisdiction_update"
        else:
            delta = "potential_new_jurisdiction"

        return {
            **item,
            "is_relevant": True,
            "relevance_score": score,
            "classification_mode": "multilingual_lexicon",
            "country_iso3": iso3,
            "country_name_en": country_en,
            "country_name_pt": country_pt,
            "policy_categories": cats,
            "menthol_signal": menthol_signal,
            "products": products,
            "regulatory_stage": stage,
            "baseline_delta": delta,
            "title_en": resolved_en,
            "is_translated_en": resolved_en != item["title_original"],
            "title_pt": item["title_original"],
            "summary_en": item["snippet_original"] or resolved_en,
            "summary_pt": item["snippet_original"] or item["title_original"],
        }

    def _classify_batch_gemini(self, items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        from google import genai  # type: ignore
        from google.genai import types  # type: ignore

        client = genai.Client(api_key=self.api_key)
        compact_inputs = [
            {
                "idx": idx,
                "lang": it["language_code"],
                "title": it["title_original"],
                "snippet": it["snippet_original"],
                "source": it["source"],
                "date": it["published_date"],
            }
            for idx, it in enumerate(items)
        ]
        prompt = (
            f"{LLM_SYSTEM_PROMPT}\n\n"
            "Return ONLY a JSON array (one object per input item in order, keeping `idx`).\n"
            f"Items:\n{json.dumps(compact_inputs, ensure_ascii=False)}"
        )
        resp = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1,
            ),
        )
        raw = (resp.text or "").strip()
        raw = re.sub(r"^```(?:json)?|```$", "", raw, flags=re.M).strip()
        parsed = json.loads(raw)
        by_idx = {obj["idx"]: obj for obj in parsed if isinstance(obj, dict) and "idx" in obj}

        results: list[dict[str, Any]] = []
        for idx, item in enumerate(items):
            llm = by_idx.get(idx)
            if not llm:
                results.append(self._classify_rule_based(item))
                continue
            if not llm.get("is_relevant", True):
                continue
            iso3 = llm.get("country_iso3") or item.get("target_iso3")
            if iso3 is None or iso3 == "EUR":
                delta = "regional_watch"
            elif iso3 in self.known_isos:
                delta = "known_jurisdiction_update"
            else:
                delta = "potential_new_jurisdiction"

            title_en = llm.get("title_en") or item["title_original"]
            country_en = (
                llm.get("country_name_en")
                if llm.get("country_iso3")
                else (item.get("target_name_en") or llm.get("country_name_en") or "Global / Regional")
            )
            country_pt = (
                (llm.get("country_name_pt") if llm.get("country_iso3") else None)
                or item.get("target_name_pt")
                or ISO_TO_PT.get(iso3 or "", "")
                or country_en
            )

            results.append(
                {
                    **item,
                    "is_relevant": True,
                    "relevance_score": int(llm.get("relevance_score", 75)),
                    "classification_mode": "gemini_llm",
                    "country_iso3": iso3,
                    "country_name_en": country_en,
                    "country_name_pt": country_pt,
                    "policy_categories": llm.get("policy_categories") or ["design_sensorial"],
                    "menthol_signal": llm.get("menthol_signal", "none"),
                    "products": llm.get("products") or ["cigarettes"],
                    "regulatory_stage": llm.get("regulatory_stage", "enforcement_update"),
                    "baseline_delta": delta,
                    "title_en": title_en,
                    "is_translated_en": title_en != item["title_original"],
                    "title_pt": llm.get("title_pt") or item["title_original"],
                    "summary_en": llm.get("summary_en") or item["snippet_original"],
                    "summary_pt": llm.get("summary_pt") or item["snippet_original"],
                }
            )
        return results

    def classify_all(self, items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not items:
            return []
        if self.use_llm:
            results: list[dict[str, Any]] = []
            batch_size = 15
            gemini_ok_batches = 0
            for start in range(0, len(items), batch_size):
                batch = items[start : start + batch_size]
                try:
                    results.extend(self._classify_batch_gemini(batch))
                    gemini_ok_batches += 1
                except Exception as exc:
                    print(f"[Gemini] Batch {start} failed: {type(exc).__name__}: {exc}", flush=True)
                    trans = self.translator.translate_batch(batch)
                    results.extend(
                        self._classify_rule_based(it, title_en=trans.get(i))
                        for i, it in enumerate(batch)
                    )
            if gemini_ok_batches == 0:
                self.mode = "multilingual_lexicon"
            return results
        translations = self.translator.translate_batch(items)
        return [
            self._classify_rule_based(it, title_en=translations.get(idx))
            for idx, it in enumerate(items)
        ]
