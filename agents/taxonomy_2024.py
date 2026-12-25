"""
Regulatory Classification Schema based on:
  Oliveira da Silva AL, Bialous S. Global landscape of nicotine and tobacco
  products additives policies. Tobacco Control 2024;0:1-6. doi:10.1136/tc-2024-058622
"""

from __future__ import annotations

TAXONOMY_2024_CATEGORIES = {
    "packaging_labelling": {
        "name_en": "Packaging & Labelling",
        "name_pt": "Embalagem e Rotulagem",
        "description_en": (
            "Prohibits mention or reference (text/images) of flavours or foods on packaging "
            "without necessarily prohibiting the additive inside the product."
        ),
        "description_pt": (
            "Proíbe menção ou referência (textos/imagens) a sabores ou alimentos nas embalagens, "
            "sem necessariamente proibir o uso do aditivo dentro do produto."
        ),
    },
    "sales_ban": {
        "name_en": "Sales Ban",
        "name_pt": "Proibição de Venda",
        "description_en": (
            "Prohibits distributors and retail points of sale from selling products with "
            "characterizing flavours or prohibited additives."
        ),
        "description_pt": (
            "Proíbe distribuidores e pontos de venda varejistas de comercializar produtos com "
            "sabores característicos ou aditivos proibidos."
        ),
    },
    "design_sensorial": {
        "name_en": "Product Design — Sensorial",
        "name_pt": "Design do Produto — Sensorial",
        "description_en": (
            "Restricts or prohibits additives producing a clearly noticeable smell or taste "
            "different from tobacco (characterizing flavours: fruit, menthol, vanilla, candy)."
        ),
        "description_pt": (
            "Restringe ou proíbe aditivos que produzem odor ou sabor claramente perceptível "
            "diferente de tabaco (sabores característicos: frutas, mentol, baunilha, doces)."
        ),
    },
    "design_functional": {
        "name_en": "Product Design — Functional",
        "name_pt": "Design do Produto — Funcional",
        "description_en": (
            "Prohibits additives based on function (e.g., JECFA/FEMA flavourings, sugars, "
            "TRPM8 coolants, flavour capsules) regardless of concentration or consumer perception."
        ),
        "description_pt": (
            "Proíbe aditivos com base em sua função (ex.: listas JECFA/FEMA, açúcares, "
            "refrigerantes TRPM8, cápsulas de sabor) independentemente da concentração ou percepção."
        ),
    },
    "design_health_concerns": {
        "name_en": "Product Design — Health Concerns",
        "name_pt": "Design do Produto — Preocupações com a Saúde",
        "description_en": (
            "Restricts CMR additives (carcinogenic, mutagenic, reprotoxic), compounds increasing "
            "nicotine uptake/inhalation (e.g., ammonia), emission colourants, or stimulants (caffeine, taurine)."
        ),
        "description_pt": (
            "Restringe aditivos CMR (carcinogênicos, mutagênicos, tóxicos à reprodução), compostos "
            "que facilitam absorção de nicotina/inalação (ex.: amônia), corantes de emissão ou estimulantes."
        ),
    },
}

LLM_SYSTEM_PROMPT = """You are a senior regulatory analyst implementing the classification methodology of:
Oliveira da Silva AL, Bialous S. "Global landscape of nicotine and tobacco products additives policies" (Tobacco Control 2024; doi:10.1136/tc-2024-058622) and WHO FCTC Articles 9 & 10 partial guidelines.

Given news items retrieved in one of the 20 major world languages, evaluate whether each item concerns regulation, bans, bills, enforcement, or court challenges on additives, flavourings, menthol, cooling agents (e.g. TRPM8), sugars, ammonia, CMR compounds, or flavour capsules/accessories in tobacco or nicotine products (cigarettes, RYO, cigars, e-cigarettes/vapes, heated tobacco products/HTP, nicotine pouches, shisha, smokeless tobacco).

Country attribution rules (CRITICAL — avoid false "Global / Regional" tags):
- Always identify the specific country (`country_iso3`) whenever the headline, snippet, source name, or publisher domain (`source_url`) points to a national or subnational jurisdiction, including via states/provinces/cities (e.g., Himachal Pradesh -> IND, Córdoba/Andalucía -> ESP, KhMAO/Kazan/Tatarstan -> RUS, Bangkok -> THA), national agencies or laws (e.g., BNN/BPOM -> IDN, ANVISA/ACT -> BRA, Real Decreto -> ESP, RA 11900 -> PHL), country-specific products (e.g., gutkha/pan masala/zarda/khaini -> IND), or national news outlets/ccTLDs (e.g., `.es` -> ESP, `.ru` -> RUS, `.id` -> IDN, `.vn` -> VNM, `.br` -> BRA, Hindustan Times -> IND, Cadena SER -> ESP, detikcom -> IDN).
- Return `country_iso3: null` ("Global / Regional") ONLY when the article is genuinely global, international, WHO/UN-wide, or compares multiple countries without focusing on one primary jurisdiction. Use `EUR` ONLY for EU-wide institutions/directives (e.g., TPD3, European Commission).

For each relevant item return strict JSON matching:
{
  "is_relevant": true/false,
  "relevance_score": 0-100,
  "title_en": "concise English translation",
  "title_pt": "concise Portuguese translation",
  "summary_en": "1-2 sentence regulatory summary in English",
  "summary_pt": "1-2 sentence regulatory summary in Portuguese",
  "country_iso3": "ISO-3166 alpha-3 code or null",
  "country_name_en": "Country/jurisdiction name in English or 'Global / Regional'",
  "country_name_pt": "Country/jurisdiction name in Portuguese or 'Global / Regional'",
  "policy_categories": ["packaging_labelling" | "sales_ban" | "design_sensorial" | "design_functional" | "design_health_concerns"],
  "menthol_signal": "banned" | "exempted" | "mentioned" | "none",
  "products": ["cigarettes" | "ryo" | "cigars" | "pipe_tobacco" | "shisha" | "htp" | "heated_herbal" | "e_cigarettes_nicotine" | "e_cigarettes_nicotine_free" | "smokeless_tobacco" | "nicotine_pouches" | "other_oral_nicotine" | "herbal_smoking" | "flavour_capsules" | "flavour_accessories_external"],
  "regulatory_stage": "enacted_in_force" | "enacted_pending" | "proposed_bill" | "litigation_challenge" | "reversed_repealed" | "enforcement_update" | "product_launch"
}
"""
