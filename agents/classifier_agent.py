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
import urllib.parse
from typing import Any

from agents.taxonomy_2024 import LLM_SYSTEM_PROMPT
from agents.translator import TitleTranslator

# Multilingual country/jurisdiction matcher -> (ISO3, EN, PT)
COUNTRY_PATTERNS: list[tuple[str, str, str, list[str]]] = [
    ("USA", "United States of America", "Estados Unidos da América", ["united states", "u.s.", "fda", "truth initiative", "california", "massachusetts", "new york", "new jersey", "n.j.", "denver", "ohio", "oregon", "pennsylvania", "philly", "philadelphia", "colorado", "steamboat springs", "santa cruz", "rutgers", "rhode island", "alabama", "minnesota", "maine", "texas", "florida", "illinois", "michigan", "federal comment process", "trump administration", "u.s. senator", "米トランプ政権", "eua", "estados unidos", "ee.uu.", "états-unis", "сша", "アメリカ", "米国", "미국"]),
    ("BRA", "Brazil", "Brasil", ["brazil", "brazilian", "brasil", "brasileiro", "brasileira", "anvisa", "rdc 14", "stf", "inca", "act promoção da saúde", "são paulo", "rio de janeiro", "brasília", "бразилия", "ブラジル"]),
    ("CAN", "Canada", "Canadá", ["canada", "canadá", "canadian", "health canada", "santé canada", "ontario", "quebec", "québec", "british columbia", "alberta", "nova scotia", "new brunswick", "newfoundland", "manitoba", "saskatchewan", "nunavut", "加拿大", "канада", "カナダ"]),
    ("GBR", "United Kingdom", "Reino Unido", ["united kingdom", "u.k.", "uk", "britain", "british", "england", "scotland", "wales", "westminster", "tobacco and vapes bill", "reino unido", "royaume-uni", "großbritannien", "великобритания", "イギリス", "영국"]),
    ("AUS", "Australia", "Austrália", ["australia", "australian", "tga", "queensland", "victoria", "tasmania", "new south wales", "австралия", "オーストラリア", "호주"]),
    ("HKG", "China - Hong Kong", "China - Hong Kong", ["hong kong", "香港"]),
    ("TWN", "China - Taiwan", "China - Taiwan", ["taiwan", "台湾"]),
    ("CHN", "China", "China", ["china", "beijing", "中国", "国家烟草", "китай", "چین"]),
    ("ALB", "Albania", "Albânia", ["albania", "albânia", "shqipëria"]),
    ("AUT", "Austria", "Áustria", ["austria", "áustria", "österreich"]),
    ("BGR", "Bulgaria", "Bulgária", ["bulgaria", "bulgarian", "bulgária", "българия"]),
    ("HRV", "Croatia", "Croácia", ["croatia", "croatian", "croácia", "hrvatska"]),
    ("CYP", "Cyprus", "Chipre", ["cyprus", "chipre", "κύπρος"]),
    ("CZE", "Czechia", "Tchéquia", ["czechia", "czech republic", "tchéquia", "república tcheca"]),
    ("DEU", "Germany", "Alemanha", ["germany", "german", "deutschland", "bundesernährungsministerium", "alemanha", "alemania", "allemagne", "германия", "ドイツ"]),
    ("FRA", "France", "França", ["france", "french", "frança", "francia", "frankreich", "франция", "フランス"]),
    ("GRC", "Greece", "Grécia", ["greece", "greek", "grécia", "ελλάδα"]),
    ("HUN", "Hungary", "Hungria", ["hungary", "hungarian", "hungria", "magyarország"]),
    ("NLD", "Netherlands", "Países Baixos", ["netherlands", "dutch", "nederland", "países baixos", "holanda", "niederlande"]),
    ("EST", "Estonia", "Estônia", ["estonia", "estonian", "estônia", "eesti"]),
    ("FIN", "Finland", "Finlândia", ["finland", "finlândia", "finnish", "suomi", "finlande", "finnland"]),
    ("DNK", "Denmark", "Dinamarca", ["denmark", "danish", "danmark", "dinamarca", "danemark", "dänemark"]),
    ("LTU", "Lithuania", "Lituânia", ["lithuania", "lithuanian", "lituânia", "lietuva"]),
    ("POL", "Poland", "Polônia", ["poland", "polish", "polska", "polônia", "polonia", "pologne", "polen", "польша"]),
    ("LUX", "Luxembourg", "Luxemburgo", ["luxembourg", "luxemburgo", "luxemburg"]),
    ("MLT", "Malta", "Malta", ["malta", "maltese", "valletta"]),
    ("LVA", "Latvia", "Letônia", ["latvia", "latvian", "latvija", "letônia", "letonia", "lettland", "латвия"]),
    ("BEL", "Belgium", "Bélgica", ["belgium", "belgian", "bélgica", "belgique", "belgien", "belgië"]),
    ("ITA", "Italy", "Itália", ["italy", "italian", "italia", "itália", "italie", "italien", "италия"]),
    ("URY", "Uruguay", "Uruguai", ["uruguay", "uruguai", "el país uruguay"]),
    ("ESP", "Spain", "Espanha", ["spain", "spanish", "españa", "español", "española", "espanha", "espagne", "espagnol", "espagnole", "spanien", "испания", "real decreto", "boletín oficial del estado", "ministerio de sanidad", "andalucía", "andalucia", "madrid", "barcelona", "valencia", "sevilla", "ceuta", "mesa del tabaco", "estancos"]),
    ("PRT", "Portugal", "Portugal", ["portugal", "portuguese", "português", "portuguesa", "portugueses", "lisboa", "lisbon"]),
    ("ROU", "Romania", "Romênia", ["romania", "romanian", "romênia", "românia"]),
    ("SVK", "Slovakia", "Eslováquia", ["slovakia", "slovak", "eslováquia", "slovensko"]),
    ("SVN", "Slovenia", "Eslovênia", ["slovenia", "slovenian", "eslovênia", "slovenija"]),
    ("SWE", "Sweden", "Suécia", ["sweden", "swedish", "sverige", "suécia", "suecia", "suède", "schweden", "швеция"]),
    ("IRL", "Ireland", "Irlanda", ["ireland", "irish", "irlanda", "irlande", "irland", "dáil", "seanad", "爱尔兰", "ирландия"]),
    ("MDA", "Moldova", "Moldávia", ["moldova", "moldávia"]),
    ("MNE", "Montenegro", "Montenegro", ["montenegro"]),
    ("TUR", "Türkiye", "Turquia", ["turkey", "turkish", "türkiye", "turquia", "turquía", "turquie", "türkei", "турция"]),
    ("RUS", "Russia", "Rússia", ["russia", "russian", "rússia", "россия", "россии", "россию", "российской", "рф", "государственная дума", "госдума", "госдумы", "госдуме", "госдуму", "минздрав", "роспотребнадзор", "хмао", "ханты-мансийск", "khanty-mansi", "khanty–mansi", "сургут", "сургутского", "surgut", "татарстан", "tatarstan", "казань", "казани", "kazan", "москва", "москвы", "moscow", "санкт-петербург"]),
    ("UKR", "Ukraine", "Ucrânia", ["ukraine", "ukrainian", "ucrânia", "ucrania", "украина", "украины", "украине", "украину", "украинский", "україна", "україни", "україні"]),
    ("SAU", "Saudi Arabia", "Arábia Saudita", ["saudi", "sfda", "السعودية", "المملكة العربية السعودية"]),
    ("ARE", "United Arab Emirates", "Emirados Árabes Unidos", ["united arab emirates", "uae", "dubai", "abu dhabi", "الإمارات"]),
    ("BHR", "Bahrain", "Bahrein", ["bahrain", "bahrein", "البحرين"]),
    ("KWT", "Kuwait", "Kuwait", ["kuwait", "الكويت"]),
    ("OMN", "Oman", "Omã", ["oman", "oman's", "sultanate of oman", "سلطنة عمان"]),
    ("QAT", "Qatar", "Catar", ["qatar", "catar", "قطر"]),
    ("IND", "India", "Índia", ["india", "indian", "índia", "भारत", "индия", "gutka", "gutkha", "pan masala", "paan masala", "zarda", "khaini", "bjp", "fssai", "cotpa", "himachal pradesh", "himachal", "हिमाचल", "गुटखा", "जर्दा", "खैनी", "গুটখা", "পান মশলা", "haryana", "gurugram", "maharashtra", "karnataka", "tamil nadu", "west bengal", "uttar pradesh", "delhi", "mumbai", "kolkata", "bengaluru"]),
    ("LKA", "Sri Lanka", "Sri Lanka", ["sri lanka"]),
    ("IDN", "Indonesia", "Indonésia", ["indonesia", "indonesian", "indonésia", "bpom", "kemenkes", "iyctc", "mui", "jakarta", "badan narkotika nasional", "bnn", "jatim", "jawa timur", "jawa barat", "jawa tengah", "surabaya", "bandung", "kementerian kesehatan"]),
    ("JPN", "Japan", "Japão", ["japan", "japanese", "japão", "日本", "厚労省"]),
    ("KOR", "South Korea", "Coreia do Sul", ["south korea", "korea", "korean", "coreia", "corea", "한국", "식약처", "보건복지부", "윤석열", "담배 유해성분"]),
    ("VNM", "Vietnam", "Vietnã", ["vietnam", "vietnamese", "vietnã", "việt nam", "quốc hội", "hanoi", "hà nội", "hànộimới", "lâm đồng", "bộ y tế", "tp.hcm", "hồ chí minh", "ho chi minh", "đà nẵng", "hải phòng"]),
    ("THA", "Thailand", "Tailândia", ["thailand", "thai", "tailândia", "ไทย", "ประเทศไทย", "ปคบ", "bangkok", "bangkok metropolitan", "กทม", "กรุงเทพ", "กระทรวงสาธารณสุข"]),
    ("PHL", "Philippines", "Filipinas", ["philippines", "philippine", "filipino", "filipinas", "republic act no. 11900", "ra 11900", "manila"]),
    ("MYS", "Malaysia", "Malásia", ["malaysia", "malaysian", "malásia"]),
    ("SGP", "Singapore", "Singapura", ["singapore", "singapura", "hsa"]),
    ("KIR", "Kiribati", "Kiribati", ["kiribati"]),
    ("NZL", "New Zealand", "Nova Zelândia", ["new zealand", "nova zelândia", "kids nz", "special nz"]),
    ("MEX", "Mexico", "México", ["mexico", "mexican", "méxico", "cofepris"]),
    ("ARG", "Argentina", "Argentina", ["argentina"]),
    ("CHL", "Chile", "Chile", ["chile"]),
    ("COL", "Colombia", "Colômbia", ["colombia", "colômbia"]),
    ("ATG", "Antigua and Barbuda", "Antígua e Barbuda", ["antigua and barbuda", "antigua"]),
    ("BMU", "Bermuda", "Bermudas", ["bermuda", "bermudas"]),
    ("CPV", "Cabo Verde", "Cabo Verde", ["cabo verde", "cape verde"]),
    ("COG", "Congo", "República do Congo", ["republic of the congo", "congo-brazzaville", "república do congo"]),
    ("ETH", "Ethiopia", "Etiópia", ["ethiopia", "etiópia"]),
    ("MRT", "Mauritania", "Mauritânia", ["mauritania", "mauritânia"]),
    ("MUS", "Mauritius", "Maurício", ["mauritius", "maurício"]),
    ("NGA", "Nigeria", "Nigéria", ["nigeria", "nigerian", "nigéria"]),
    ("NER", "Niger", "Níger", ["niger", "niger's"]),
    ("SEN", "Senegal", "Senegal", ["senegal", "sénégal"]),
    ("SLE", "Sierra Leone", "Serra Leoa", ["sierra leone", "serra leoa"]),
    ("UGA", "Uganda", "Uganda", ["uganda", "ugandan", "kampala"]),
    ("KEN", "Kenya", "Quênia", ["kenya", "kenyan", "nairobi", "mombasa", "mkenya", "wakenya", "nacada", "kebs", "quênia"]),
    ("ZAF", "South Africa", "África do Sul", ["south africa", "áfrica do sul"]),
    ("IRN", "Iran (Islamic Republic of)", "Irã (República Islâmica do)", ["iran", "iran's", "iranian", "irã", "ایران", "تهران"]),
    ("PAK", "Pakistan", "Paquistão", ["pakistan", "پاکستان"]),
    ("BGD", "Bangladesh", "Bangladesh", ["bangladesh", "বাংলাদেশ", "নতুন নিকোটিন"]),
    ("CHE", "Switzerland", "Suíça", ["switzerland", "swiss", "schweiz", "suisse", "svizzera", "suíça"]),
    ("NOR", "Norway", "Noruega", ["norway", "norwegian", "noruega", "norge"]),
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
    ("AZE", "Azerbaijan", "Azerbaijão", ["azerbaijan", "azerbaijani", "azerbaijão", "azerbaycan", "азербайджан"]),
    ("BLR", "Belarus", "Belarus", ["belarus", "беларусь"]),
    ("SRB", "Serbia", "Sérvia", ["serbia", "sérvia", "сербия"]),
    ("TZA", "Tanzania", "Tanzânia", ["tanzania", "tanzanian", "tanzânia", "dodoma", "dar es salaam", "zanzibar", "tmda", "mtanzania", "watanzania"]),
    ("GHA", "Ghana", "Gana", ["ghana", "gana"]),
    ("RWA", "Rwanda", "Ruanda", ["rwanda", "rwandan", "ruanda", "kigali"]),
    ("BDI", "Burundi", "Burundi", ["burundi", "burundian", "bujumbura", "gitega"]),
    ("COD", "Democratic Republic of the Congo", "República Democrática do Congo", ["democratic republic of the congo", "dr congo", "drc", "kinshasa", "jamhuri ya kidemokrasia ya kongo"]),
    ("EUR", "European Union", "União Europeia", ["european union", "eu", "eutpd", "brussels", "european commission", "união europeia", "unión europea", "union européenne", "europäische union", "ес", "евросоюз", "eu법"]),
]

# National media/institution hints used when headline/snippet itself mentions no country (or to corroborate)
SOURCE_COUNTRY_HINTS: list[tuple[str, str, str, list[str]]] = [
    ("URY", "Uruguay", "Uruguai", ["el país uruguay", "diario río uruguay"]),
    ("USA", "United States of America", "Estados Unidos da América", ["nj.com", "al.com", "colorado public radio"]),
    ("ESP", "Spain", "Espanha", ["demócrata", "el país", "el economista", "el mundo", "noticias de navarra", "diario de sevilla", "forbes españa", "mundo deportivo", "lavozdelsur.es", "europa press", "rtve", "20minutos", "abc.es", "diario en positivo", "la razón", "cadena ser", "cadenaser", "infocop.es", "infocop", "teleceuta", "cronica norte", "vandal"]),
    ("BRA", "Brazil", "Brasil", ["o joio e o trigo", "agência brasil", "agência cidades", "consultor jurídico", "jota info", "migalhas", "campo grande news", "folha de s.paulo", "estadão", "cnn brasil", "poder360", "metrópoles"]),
    ("IDN", "Indonesia", "Indonésia", ["suara merdeka", "pikiran-rakyat", "prohealth.id", "kabarprima", "ekbisbanten", "kompas", "detikcom", "detik.com", "detik", "tempo.co", "ayojakarta", "topik.id", "antaranews", "cnn indonesia", "liputan6", "tribunnews"]),
    ("VNM", "Vietnam", "Vietnã", ["vietnam.vn", "vnexpress", "laodong.vn", "hcdc.vn", "chinhphu.vn", "thuonghieucongluan.com.vn", "báo sức khỏe", "báo pháp luật", "báo tiền phong", "báo hànộimới", "hànộimới", "hanoimoi", "công an tỉnh lâm đồng", "tạp chí điện tử luật sư việt nam", "tuổi trẻ", "thanh niên"]),
    ("KOR", "South Korea", "Coreia do Sul", ["법치뉴스", "헬스조선", "시민언론 뉴탐사", "ohmynews", "지디넷코리아"]),
    ("THA", "Thailand", "Tailândia", ["เชียงใหม่นิวส์", "เชียงไหม่นิวส์", "tnn thailand", "thansettakij", "แนวหน้า", "bangkok post", "thairath", "matichon", "khaosod"]),
    ("RUS", "Russia", "Rússia", ["medvestnik", "медвестник", "kazanfirst", "государственная дума", "гарант", "бизнес online", "business-gazeta", "новости казани", "вестник сургутского", "vestniksr", "эксперт", "вёрстка", "риа новости", "тасс", "коммерсант"]),
    ("IND", "India", "Índia", ["india tv hindi", "dainik tribune", "hindustan times", "mbm news network", "mbmnewsnetwork", "jagran", "lokmat", "times of india", "the hindu", "indian express", "ndtv"]),
    ("DEU", "Germany", "Alemanha", ["pharmazeutische zeitung", "lebensmittel zeitung"]),
    ("LUX", "Luxembourg", "Luxemburgo", ["virgule.lu"]),
    ("FRA", "France", "França", ["ouest-france", "tf1 info", "franceinfo", "le monde du tabac"]),
    ("BGD", "Bangladesh", "Bangladesh", ["bangladesherkhabor", "publichealth24.com", "প্রথম আলো"]),
    ("MLT", "Malta", "Malta", ["the malta independent", "times of malta", "maltatoday"]),
    ("PHL", "Philippines", "Filipinas", ["manila bulletin", "manila standard", "philstar", "inquirer.net", "rappler"]),
    ("KEN", "Kenya", "Quênia", ["taifa leo", "taifaleo.nation.co.ke", "the star, kenya", "the-star.co.ke", "citizen digital", "nation.africa", "standardmedia.co.ke", "kbc.co.ke", "tuko.co.ke"]),
    ("TZA", "Tanzania", "Tanzânia", ["mwananchi", "mwananchi.co.tz", "the citizen", "thecitizen.co.tz", "habarileo", "dailynews.co.tz", "ippmedia"]),
    ("UGA", "Uganda", "Uganda", ["daily monitor", "monitor.co.ug", "new vision", "newvision.co.ug", "nile post", "chimpreports"]),
    ("JPN", "Japan", "Japão", ["ウォーカープラス", "東京ウォーカー", "walkerplus", "impress watch"]),
]

# Country-code TLD hints extracted from publisher domains (source, source_url, or non-Google-News url)
CCTLD_TO_ISO3: dict[str, str] = {
    "es": "ESP", "ru": "RUS", "id": "IDN", "in": "IND", "vn": "VNM", "br": "BRA",
    "th": "THA", "pl": "POL", "fr": "FRA", "de": "DEU", "it": "ITA", "nl": "NLD",
    "be": "BEL", "uk": "GBR", "au": "AUS", "ca": "CAN", "nz": "NZL", "mx": "MEX",
    "ar": "ARG", "cl": "CHL", "uy": "URY", "pt": "PRT", "se": "SWE", "no": "NOR",
    "fi": "FIN", "dk": "DNK", "ie": "IRL", "at": "AUT", "ch": "CHE", "cz": "CZE",
    "gr": "GRC", "hu": "HUN", "ro": "ROU", "bg": "BGR", "hr": "HRV", "sk": "SVK",
    "si": "SVN", "ee": "EST", "lv": "LVA", "lt": "LTU", "lu": "LUX", "cy": "CYP",
    "mt": "MLT", "ua": "UKR", "tr": "TUR", "sa": "SAU", "ae": "ARE", "qa": "QAT",
    "kw": "KWT", "bh": "BHR", "om": "OMN", "ir": "IRN", "pk": "PAK", "bd": "BGD",
    "lk": "LKA", "ph": "PHL", "my": "MYS", "sg": "SGP", "ng": "NGA", "ke": "KEN",
    "za": "ZAF", "eg": "EGY", "ma": "MAR", "il": "ISR", "kz": "KAZ", "by": "BLR",
    "rs": "SRB", "hk": "HKG", "tw": "TWN", "cn": "CHN", "jp": "JPN", "kr": "KOR",
    "pe": "PER", "ec": "ECU", "bo": "BOL", "py": "PRY", "cr": "CRI", "tz": "TZA",
    "gh": "GHA", "ug": "UGA", "rw": "RWA", "bi": "BDI", "cd": "COD",
}

# Headlines clearly discussing global / international / multi-country scope (should NOT fall back to local media ccTLD)
GLOBAL_SCOPE_CUES = re.compile(
    r"(world health organization|who urges|who calls|international\s+(?:vaping|tobacco|call)|global\s+(?:legal|landscape|tobacco|ban)|worldwide|around the world|les\s+\d+\s+pays|\b\d+\s+countries\s+where|ทั่วโลก|منظمة الصحة العالمية|دعوة أممية)",
    re.I,
)

# Scripts without whitespace word boundaries (use substring match)
_NON_SPACED_SCRIPT_RE = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af\u0e00-\u0e7f]")
_DOMAIN_IN_TEXT_RE = re.compile(r"(?:https?://)?(?:www\.)?([a-z0-9-]+(?:\.[a-z0-9-]+)+)", re.I)
_NEEDLE_REGEX_CACHE: dict[str, re.Pattern[str]] = {}

COUNTRY_NAME_PT_MAP: dict[str, str] = {iso: pt for iso, _, pt, _ in COUNTRY_PATTERNS}
COUNTRY_NAME_EN_MAP: dict[str, str] = {iso: en for iso, en, _, _ in COUNTRY_PATTERNS}

ISO_TO_PT: dict[str, str] = COUNTRY_NAME_PT_MAP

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
    r"(additive|ingredient|trpm8|coolant|cooling agent|sugar|sweetener|ammonia|aditivo|ingrediente|aditivos|zusatzstoff|добавк|添加剂|添加物|첨가물|additivi|katkı|phụ gia|مضافات|افزودنی|viungo|vionjo)",
    re.I,
)
SENSORIAL_CUES = re.compile(
    r"(flavor|flavour|menthol|mint|fruit|candy|vanilla|sabor|aroma|mentol|arôme|saveur|aromen|geschmack|вкус|ароматизатор|ментол|口味|风味|薄荷|フレーバー|멘솔|가향|향료|नكهة|نكهات|ذائقہ|فلیور|rasa|perisa|ladha|harufu|vionjo|hương|กลิ่น|طعم|اسانس)",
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
STAGE_PRODUCT_LAUNCH = re.compile(
    r"(debuts?\s+at|world\s+vape\s+show|redefining\s+flavou?r|is\s+now\s+available|launches?\s+(?:a\s+|its\s+|new\s+|the\s+)?(?:dual[- ]mode\s+|flavou?red\s+|menthol\s+|vape|pod|nicotine|e-cig|heated|iqos|ploom|glo|solidarity\s+range)|unveils?\s+(?:a\s+|its\s+|new\s+)?(?:flavou?red\s+|menthol\s+|vape|pod|nicotine|e-cig|heated|iqos)|introduces?\s+(?:new\s+|limited[- ]edition\s+)?(?:flavou?r|vape|pod|nicotine|capsule|nexlim|iqos)|new\s+flavou?r(?:s|ed)?\s+(?:line|lineup|range|edition|pod|capsule)|flavou?r(?:s)?\s+(?:lineup|collection)\s+(?:launch|debut)|cooling\s+(?:blend|solution)|re-cool|sentia.{0,40}(?:capsule|カプセル)|センティア.{0,20}カプセル|glo.{0,30}(?:lucky\s+strike|refresh|menthol)|lança(?:mento)?s?\b.*(?:pod|vape|sabor|aroma|tabaco aquecido|nicotina|cigarro eletr)|lanza(?:miento)?\b.*(?:pod|vape|sabor|aroma|tabaco calentado|nicotina|cigarrillo eletr)|expande la línea|lance(?:ment)?\b.*(?:pod|vape|saveur|arôme|puff|nicotine|tabac chauffé)|markteinführung|lanciert|neue(?:r|s)?\s+geschmacksrichtung|新発売|[がを]発売|新フレーバー|新カプセル銘柄|が登場|新品发布|推出.*(?:口味|风味|电子烟|加热烟草|尼古丁)|신제품\s*출시|새\s*맛\s*출시|플레이버\s*출시|выпустил[аи]?.*(?:вкус|вейп|под|никотин)|meluncurkan.*(?:rasa|vape|rokok elektrik|pod)|ra\s+mắt.*(?:hương vị|vape|pod|thuốc lá điện tử)|lancia.*(?:gusto|aroma|pod|vape|sigaretta elettronica)|yeni\s+aroma.*(?:vape|pod|nikotin)|piyasaya\s+sür|yazindua.*(?:ladha|vape|sigara|nikotini))",
    re.I,
)
_STRONG_REGULATOR_ACTION_CUES = re.compile(
    r"(?:\b(?:fda|anvisa|who|ministry|parliament|senate|congress|court|attorney\s+general|government|sues|lawsuit|bans?|prohibits?|bill|decree|ordinance|directive|regulations?|restrictions?|rules?|postpones?|delays?|legislat\w*|enforcement|seizes?|fine|prison|penalty|marufuku|sheria|proibição|prohibición|interdiction|verbot|liminar|stf)\b|calls?\s+for\s+(?:immediate\s+)?(?:action|ban|restrictions?|rules?)|запрет|禁止|規制|금지|cấm|حظر)",
    re.I,
)
_PRESS_RELEASE_WIRES = (
    "pr newswire", "prnewswire", "globenewswire", "business wire", "businesswire",
    "markets.businessinsider.com", "accesswire", "ein presswire", "vaping360",
)
_NATION_MEDIA_OUTLETS = (
    "the eastafrican", "the citizen", "thecitizen.co.tz", "daily nation", "daily monitor",
)
_ARCHIVE_MIGRATION_DATES = {"2026-06-04", "2026-06-05", "2026-06-06"}

STAGE_LITIGATION = re.compile(r"(court|lawsuit|injunction|sued|litigation|appeal|liminar|stf|tribunal|gericht|суд|состояние суда|mahkeme)", re.I)
STAGE_REVERSED = re.compile(
    r"(withdrew|withdraw(?:n|s|ing)?(?!\s+from\s+(?:retail|sale|shelves|the\s+market|stores|shops))|repeal|revers|overturn|scrap|abandon|revog|anul|отмен|撤回|لغو)",
    re.I,
)
STAGE_PROPOSED = re.compile(r"(propos|bill|draft|plan|consider|consult|projeto de lei|proyecto de ley|projekt|entwurf|законопроект|草案|法案|법안|dự thảo|مقترح|muswada|pendekezo)", re.I)
STAGE_ENACTED_PENDING = re.compile(r"(2027|2028|upcoming|scheduled|effective next|commence|entra em vigor|vigência futura|予定|예정)", re.I)
STAGE_ENFORCEMENT_ACTION = re.compile(
    r"\b(?:arrest(?:ed|s)?|criminal\s+charges|seiz(?:ed|es|ure)|confiscat(?:ed|es|ion)|contraband|smuggl(?:ed|ing|er)|raid(?:ed|s)?|crackdown|police|customs|apreensão|apreendid[oa]s?|pres[oa]s?|contrabando)\b",
    re.I,
)
STAGE_ENACTED = re.compile(r"(ban|enact|law|ordinance|directive|effective|in force|entra en vigor|entrou em vigor|proib|interdi|verbot|запрет|禁止|시행|cấm|حظر|ممنوع|marufuku|piga marufuku|kanuni|sheria)", re.I)

PRODUCT_PATTERNS = {
    "cigarettes": re.compile(r"(cigarette|cigarrillo|cigarro|zigarette|сигарет|卷烟|香烟|たばこ|담배|sigara|thuốc lá|السجائر|सिगरेट|rokok|บุหรี่)", re.I),
    "ryo": re.compile(r"(roll-your-own|\bryo\b|rolling tobacco|fine-cut|hand-rolling|tabaco de enrolar|tabaco de liar|tabac à rouler|feinschnitt)", re.I),
    "cigars": re.compile(r"(cigar|little cigar|charuto|cigarillo|puro|blunt wrap)", re.I),
    "pipe_tobacco": re.compile(r"(pipe tobacco|tabaco (?:para|de) cachimbo|tabac à pipe|tabaco de pipa|pfeifentabak)", re.I),
    "shisha": re.compile(r"(shisha|hookah|waterpipe|narguil|cachimba|chicha|кальян|الشيشة|المعسل|شیشہ|قلیان)", re.I),
    "htp": re.compile(r"(heated tobacco|\bhtp\b|iqos|tabaco aquecido|tabac chauffé|tabakerhitzer|нагреваем|加热烟草|加熱式|궐련형|nung nóng)", re.I),
    "heated_herbal": re.compile(r"(heated herbal|herbal heated|ervas aquecidas|herbais aquecidos|hierbas calentadas|tobacco-free heated)", re.I),
    "e_cigarettes_nicotine": re.compile(r"(e-cig|vape|vaping|e-liquid|eliquid|vapote|vapeo|zigarett|вейп|电子烟|電子タバコ|전자담배|cigarro eletrônico|السجائر الإلكترونية|الفيب|ई-सिगरेट|rokok elektrik|บุหรี่ไฟฟ้า|sigara za kielektroniki|sigara ya kielektroniki|e-sigara)", re.I),
    "e_cigarettes_nicotine_free": re.compile(r"(0\s*mg|nicotine-free|without nicotine|sem nicotina|sin nicotina|sans nicotine|\bennds\b|zero-nicotine)", re.I),
    "smokeless_tobacco": re.compile(r"(smokeless tobacco|chewing tobacco|snuff|gutka|gutkha|pan masala|zarda|khaini|tabaco sem fumaça|tabaco de mascar|tabaco sin humo)", re.I),
    "nicotine_pouches": re.compile(r"(pouch|zyn|snus|sachê|sachet de nicotine|nikotinbeutel|снюс|никпэк|bolsas de nicotina|mifuko ya nikotini)", re.I),
    "other_oral_nicotine": re.compile(r"(oral nicotine|nicotine lozenge|nicotine gum|nicotine bead|pérolas de nicotina|pastilhas de nicotina)", re.I),
    "herbal_smoking": re.compile(r"(herbal cigarette|cigarros herbais|cigarros de ervas|cigarrillos herbales|herbal smoking)", re.I),
    "flavour_capsules": re.compile(r"(capsule|crush\s*ball|bead|click|cápsula|kapsel|капсул|爆珠|캡슐|แคปซูล)", re.I),
    "flavour_accessories_external": re.compile(r"(flavour card|flavor card|flavoured filter|flavored filter|flavoured paper|flavored paper|rolling paper|flavour accessory|flavor accessory|acessório de sabor)", re.I),
}

CORE_IN_SCOPE_CUES = re.compile(
    r"(flavou?r|menthol|additive|ingredient|sweetener|coolant|trpm8|sabor|aroma|aditivo|mentol|arôme|saveur|aromen|ароматизатор|口味|フレーバー|가향|nicotine pouch|ban on vapes|smokeless products|ladha|viungo|vionjo|shisha ban|ban on shisha|shisha regulation|shisha violation|ban on e-cigarettes|e-cigarette ban|marufuku.*(?:shisha|sigara|tumbaku|vape)|(?:shisha|sigara|tumbaku|vape).*marufuku)",
    re.I,
)
OUT_OF_SCOPE_CRIME_CUES = re.compile(
    r"(assault|injur(?:ed|ing)\s+police|mater dei|denied a cigarette|cigarette theft|smuggl|contraband|balloons from belarus|seize[d]?\s+(?:more than|over|\$)?[\d,\.]*\s*(?:million\s+)?(?:contraband\s+|banned\s+|foreign\s+)?(?:e-)?cigarettes|siezed.*cigarettes|convictions in cigarette|customs seizes|seizes?\s+(?:over|more than)?\s*[\d,\.]*\s*(?:kg|ton|prohibited)|seized in (?:three|police|\d+)\s+operat|packs of foreign cigarettes seized|cpa seizes|illicit tobacco cost estimate|alleged marijuana use|zilinaswa|seized in an operation|seizes \d+ vapes|smuggled vapes|uingizaji wa bidhaa haramu)",
    re.I,
)
OUT_OF_SCOPE_NONREG_CUES = re.compile(
    r"(investment in icbc|agricultural bank|dismantle.*tobacco.*monopoly|motorways and tobacco|\$32\.5 billion settlement|tobacco victims|excise dispute|record tax revenue|tobacco and alcohol revenue|billion-rupee paradox|hikes cigarette prices|tobacco tax act|where couples go for their honeymoon|world no tobacco day|quit all forms of smoking|first cigarette starts as early|fdi ban on tobacco manufacturing|eu tobacco tax directive|vape excise law|shoring up banks|cigarette butt(?:s)?\s+(?:pollution|on playgrounds)|5 harms of e-cigarettes|age quickly,\s*die young|inaccessible to generations born after|minimum age to buy these products will rise|tobacco-free farms|tobacco farmers trained|forest that pays its way|hidden cost of cheap cigarettes|raising tobacco taxes is a win-win|caffeine pouch|sachês de cafeína|milk tea|ミルクティー|リプトン|\blipton\b|cookie.{0,12}cream.{0,18}tea|energy pouch)",
    re.I,
)
OUT_OF_SCOPE_SMOKEFREE_CUES = re.compile(
    r"(banned outdoors|smoking (?:and vaping )?on (?:outdoor )?terraces|smoking tobacco and marijuana in public spaces|prohibited in non-smoking areas|ban on smoking in open|is smoking completely banned|parks,\s*bus stops,\s*stadiums|smoking is now prohibited in)",
    re.I,
)
OUT_OF_SCOPE_HEALTH_PSA_CUES = re.compile(
    r"(risk of ['\"]?popcorn lung['\"]?|mistaking it for a pen or a smartwatch|news about arrests related to e-cigarettes|จับกุมบุหรี่ไฟฟ้า|alleged marijuana use|libel case|madhara ya kuvuta sigara|harms of (?:smoking )?e-cigarettes|harmful effects of e-cigarettes|why vapes are dangerous to health)",
    re.I,
)
_REGULATORY_ACTION_CUES = re.compile(
    r"(law|bill|decree|ordinance|\bban\b|prohibit|regulator|ministry|anvisa|fda|marufuku|sheria|kanuni|muswada)",
    re.I,
)
_MONTENEGRO_SURNAME_RE = re.compile(
    r"\b(?:actress|actor|mr\.?|ms\.?|mrs\.?|dr\.?|senator|pm|prime\s+minister|minister|nadia|lu[ií]s|fernanda|carlos|juan|jos[eé]|mar[ií]a)\s+montenegro\b",
    re.I,
)
_MONTENEGRO_COUNTRY_RE = re.compile(
    r"\b(?:in|from|of|to|republic\s+of|government\s+of|parliament\s+of|laws?\s+in)\s+montenegro\b",
    re.I,
)


class RegulatoryClassifierAgent:
    """Classifies multilingual items using Gemini LLM (optional) or deterministic rules."""

    def __init__(self, known_isos: set[str], use_llm: bool = False) -> None:
        self.known_isos = known_isos
        self.api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        self.use_llm = bool(use_llm and self.api_key)
        self.mode = "gemini_llm" if self.use_llm else "multilingual_lexicon"
        self.translator = TitleTranslator()

    @staticmethod
    def _needle_find_pos(low: str, needle: str) -> int | None:
        """Return earliest match position of needle in low, using Unicode word boundaries for spaced scripts."""
        n = needle.strip().lower()
        if not n:
            return None
        if n not in low:
            return None
        if _NON_SPACED_SCRIPT_RE.search(n):
            idx = low.find(n)
            return idx if idx != -1 else None
        rx = _NEEDLE_REGEX_CACHE.get(n)
        if rx is None:
            rx = re.compile(rf"(?<!\w){re.escape(n)}(?!\w)", re.UNICODE)
            _NEEDLE_REGEX_CACHE[n] = rx
        m = rx.search(low)
        return m.start() if m else None

    @classmethod
    def _needle_matches(cls, low: str, needle: str) -> bool:
        return cls._needle_find_pos(low, needle) is not None

    @staticmethod
    def _source_hint_matches(src_low: str, needle: str) -> bool:
        n = needle.strip().lower()
        if not n:
            return False
        if _NON_SPACED_SCRIPT_RE.search(n) or len(n) >= 5 or "." in n:
            return n in src_low
        return bool(re.search(rf"(?<!\w){re.escape(n)}(?!\w)", src_low, re.UNICODE))

    @staticmethod
    def _extract_cctld_iso3(*candidates: str) -> str | None:
        """Extract a country-code TLD from publisher source/URL strings (ignoring news.google.com)."""
        for raw in candidates:
            if not raw:
                continue
            for m in _DOMAIN_IN_TEXT_RE.finditer(raw):
                host = m.group(1).lower().strip(".")
                if not host or host.endswith("google.com") or host in ("instagram.com", "facebook.com", "youtube.com", "x.com", "twitter.com", "tiktok.com"):
                    continue
                parts = host.split(".")
                if len(parts) < 2:
                    continue
                tld = parts[-1]
                if tld in CCTLD_TO_ISO3:
                    return CCTLD_TO_ISO3[tld]
        return None

    def _detect_source_country(
        self, source: str = "", source_url: str = "", url: str = ""
    ) -> tuple[str | None, str, str]:
        src_blob = f" {source} {source_url} ".lower()
        if src_blob.strip():
            for iso3, name_en, name_pt, needles in SOURCE_COUNTRY_HINTS:
                if any(self._source_hint_matches(src_blob, n) for n in needles):
                    return iso3, name_en, name_pt
        cctld_iso = self._extract_cctld_iso3(source, source_url, url)
        if cctld_iso and cctld_iso in COUNTRY_NAME_EN_MAP:
            return cctld_iso, COUNTRY_NAME_EN_MAP[cctld_iso], COUNTRY_NAME_PT_MAP.get(cctld_iso, COUNTRY_NAME_EN_MAP[cctld_iso])
        return None, "Global / Regional", "Global / Regional"

    def _find_country_matches(self, text: str) -> list[tuple[int, bool, str, str, str]]:
        """Find all COUNTRY_PATTERNS matches in text as (earliest_pos, is_comparative_only, iso3, en, pt)."""
        if not text:
            return []
        low = f" {text.lower()} "
        matches: list[tuple[int, bool, str, str, str]] = []
        for iso3, name_en, name_pt, needles in COUNTRY_PATTERNS:
            if iso3 == "MNE" and _MONTENEGRO_SURNAME_RE.search(low) and not _MONTENEGRO_COUNTRY_RE.search(low):
                continue
            best_pos: int | None = None
            has_non_comparative = False
            for n in needles:
                pos = self._needle_find_pos(low, n)
                if pos is None:
                    continue
                after = low[pos + len(n.strip()) : pos + len(n.strip()) + 8]
                is_comp = bool(re.match(r"^[-\s]style\b", after))
                if not is_comp:
                    has_non_comparative = True
                if best_pos is None or pos < best_pos:
                    best_pos = pos
            if iso3 == "USA":
                m_usa = re.search(r"\bU\.?S\.?A\.?\b", text)
                if m_usa:
                    has_non_comparative = True
                    if best_pos is None or m_usa.start() < best_pos:
                        best_pos = m_usa.start()
            if best_pos is not None:
                matches.append((best_pos, not has_non_comparative, iso3, name_en, name_pt))
        matches.sort(key=lambda x: x[0])
        return matches

    def _pick_best_match(
        self,
        matches: list[tuple[int, bool, str, str, str]],
        source_iso: str | None = None,
        target_iso3: str | None = None,
    ) -> tuple[str | None, str, str] | None:
        if not matches:
            return None
        # Prefer specific country over regional bloc EUR when both appear
        specific = [m for m in matches if m[2] != "EUR"]
        pool = specific if specific else matches

        # Filter out comparative-only references (e.g., "UK-style") when a domestic signal exists
        non_comp = [m for m in pool if not m[1]]
        if non_comp:
            pool = non_comp
        elif source_iso and source_iso in COUNTRY_NAME_EN_MAP:
            return source_iso, COUNTRY_NAME_EN_MAP[source_iso], COUNTRY_NAME_PT_MAP.get(source_iso, COUNTRY_NAME_EN_MAP[source_iso])
        elif target_iso3 and target_iso3 in COUNTRY_NAME_EN_MAP:
            return target_iso3, COUNTRY_NAME_EN_MAP[target_iso3], COUNTRY_NAME_PT_MAP.get(target_iso3, COUNTRY_NAME_EN_MAP[target_iso3])

        # If publisher's national outlet corroborates one of the matched countries, prefer it
        if source_iso:
            for m in pool:
                if m[2] == source_iso:
                    return m[2], m[3], m[4]

        # Otherwise return earliest-mentioned country in text
        best = pool[0]
        return best[2], best[3], best[4]

    def _detect_country(
        self,
        text: str,
        source: str = "",
        title_text: str = "",
        source_url: str = "",
        url: str = "",
        target_iso3: str | None = None,
    ) -> tuple[str | None, str, str]:
        src_iso, src_en, src_pt = self._detect_source_country(source=source, source_url=source_url, url=url)

        # Stage 1: Title-first matching (prevents passing mentions deep in snippet from overriding the headline subject)
        if title_text:
            title_matches = self._find_country_matches(title_text)
            picked = self._pick_best_match(title_matches, source_iso=src_iso, target_iso3=target_iso3)
            if picked is not None:
                return picked

        # Stage 2: Full content (title + cleaned snippet) matching
        content_matches = self._find_country_matches(text)
        picked = self._pick_best_match(content_matches, source_iso=src_iso, target_iso3=target_iso3)
        if picked is not None:
            return picked

        # Stage 3: Global/international/multi-country guard (avoid forcing genuinely global stories to a local outlet's country)
        if GLOBAL_SCOPE_CUES.search(title_text or text):
            return None, "Global / Regional", "Global / Regional"

        # Stage 4: National media outlet & ccTLD fallback
        if src_iso is not None:
            return src_iso, src_en, src_pt

        return None, "Global / Regional", "Global / Regional"

    def is_article_in_scope(self, article: dict[str, Any]) -> bool:
        """Return False for crime/smuggling, pure tax/finance/monopoly, or outdoor smoke-free articles lacking additive/product-regulation cues."""
        pub_date = (article.get("published_date") or "").strip()
        src_low = (article.get("source") or "").strip().lower()
        if pub_date in _ARCHIVE_MIGRATION_DATES and any(m in src_low for m in _NATION_MEDIA_OUTLETS):
            return False
        title_blob = f"{article.get('title_en') or ''} {article.get('title_original') or ''}"
        blob = f"{title_blob} {article.get('snippet_original') or ''}"
        if OUT_OF_SCOPE_HEALTH_PSA_CUES.search(blob) and not _REGULATORY_ACTION_CUES.search(title_blob):
            return False
        if re.search(r"\b(?:diazepam|cut\s+tobacco\s+and|criminal\s+charges\s+filed|citizen\s+arrested)\b", blob, re.I) and not CORE_IN_SCOPE_CUES.search(blob):
            return False
        if OUT_OF_SCOPE_NONREG_CUES.search(blob) and not _STRONG_REGULATOR_ACTION_CUES.search(title_blob):
            return False
        has_core = bool(CORE_IN_SCOPE_CUES.search(blob))
        if has_core:
            return True
        if OUT_OF_SCOPE_CRIME_CUES.search(blob):
            return False
        if OUT_OF_SCOPE_NONREG_CUES.search(blob):
            return False
        if OUT_OF_SCOPE_SMOKEFREE_CUES.search(blob):
            return False
        return True

    def _is_product_launch(self, title_blob: str, blob: str, source: str = "") -> bool:
        """Detect commercial product launches with additives/flavours, excluding regulator enforcement/rules."""
        if re.search(r"(?:re-cool|cooling\s+(?:blend|solution)|world\s+vape\s+show)", blob, re.I):
            return True
        if _STRONG_REGULATOR_ACTION_CUES.search(title_blob):
            return False
        if STAGE_PRODUCT_LAUNCH.search(blob):
            return True
        src_low = (source or "").strip().lower()
        if any(w in src_low for w in _PRESS_RELEASE_WIRES):
            if re.search(
                r"\b(?:launch(?:es|ed)?|debuts?|unveils?|introduces?|reviews?|edition|redefining|cartridges?|coolant|cooling\s+(?:blend|solution)|lineup|series|kit|refills?|\d+k\s*puff)\b",
                blob,
                re.I,
            ) and re.search(
                r"(flavou?r|menthol|sabor|aroma|saveur|arôme|capsule|cápsula|フレーバー|口味|nikotin|nicotine|vape|pod|puff|iqos|cool)",
                blob,
                re.I,
            ):
                return True
        return False

    def reclassify_article_stage(self, article: dict[str, Any]) -> bool:
        """Ensure commercial product-launch press releases are classified under `product_launch` and fix misclassified items."""
        title_orig = article.get("title_original") or ""
        title_en = article.get("title_en") or ""
        clean_snip = self._strip_source_from_snippet(article.get("snippet_original") or "", article.get("source") or "")
        title_blob = f"{title_orig} {title_en}".strip()
        blob = f"{title_blob} {clean_snip}".strip()
        is_launch = self._is_product_launch(title_blob, blob, source=article.get("source") or "")
        if is_launch:
            if article.get("regulatory_stage") != "product_launch":
                article["regulatory_stage"] = "product_launch"
                return True
            return False
        if STAGE_ENFORCEMENT_ACTION.search(title_blob) and not re.search(r"\b(?:enacted|passed|signed\s+into\s+law|ordinance|statute|directive|decree)\b", title_blob, re.I):
            if article.get("regulatory_stage") == "enacted_in_force":
                article["regulatory_stage"] = "enforcement_update"
                return True
        if article.get("regulatory_stage") == "product_launch":
            if STAGE_LITIGATION.search(blob):
                article["regulatory_stage"] = "litigation_challenge"
            elif STAGE_REVERSED.search(blob):
                article["regulatory_stage"] = "reversed_repealed"
            elif STAGE_PROPOSED.search(blob):
                article["regulatory_stage"] = "proposed_bill"
            elif STAGE_ENACTED_PENDING.search(blob):
                article["regulatory_stage"] = "enacted_pending"
            elif STAGE_ENFORCEMENT_ACTION.search(title_blob):
                article["regulatory_stage"] = "enforcement_update"
            elif STAGE_ENACTED.search(blob):
                article["regulatory_stage"] = "enacted_in_force"
            else:
                article["regulatory_stage"] = "enforcement_update"
            return True
        return False

    def _strip_source_from_snippet(self, snippet: str, source: str) -> str:
        s = (snippet or "").strip()
        src = (source or "").strip()
        if src and s.lower().endswith(src.lower()):
            s = s[: -len(src)].strip(" -–—|·:")
        return s

    def reclassify_article_country(self, article: dict[str, Any]) -> bool:
        """Re-evaluate country_iso3, country_name_en/pt, and baseline_delta in-place."""
        if article.get("country_verified") and article.get("country_iso3"):
            iso3 = article["country_iso3"]
            country_en = COUNTRY_NAME_EN_MAP.get(iso3, article.get("country_name_en") or iso3)
            country_pt = COUNTRY_NAME_PT_MAP.get(iso3, article.get("country_name_pt") or country_en)
        else:
            title_orig = article.get("title_original") or ""
            title_en = article.get("title_en") or ""
            source = article.get("source") or ""
            source_url = article.get("source_url") or ""
            url = article.get("url") or ""
            clean_snip = self._strip_source_from_snippet(article.get("snippet_original") or "", source)
            title_blob = f"{title_orig} {title_en}".strip()
            content_blob = f"{title_blob} {clean_snip}".strip()
            iso3, country_en, country_pt = self._detect_country(
                content_blob,
                source=source,
                title_text=title_blob,
                source_url=source_url,
                url=url,
                target_iso3=article.get("target_iso3"),
            )
            if iso3 is None and article.get("target_iso3"):
                iso3 = article["target_iso3"]
                country_en = article.get("target_name_en") or COUNTRY_NAME_EN_MAP.get(iso3, iso3)
                country_pt = article.get("target_name_pt") or ISO_TO_PT.get(iso3, country_en)

        if iso3 is None or iso3 == "EUR":
            delta = "regional_watch"
        elif iso3 in self.known_isos:
            delta = "known_jurisdiction_update"
        else:
            delta = "potential_new_jurisdiction"

        old_iso = article.get("country_iso3")
        changed = (
            old_iso != iso3
            or article.get("country_name_en") != country_en
            or article.get("baseline_delta") != delta
        )
        article["country_iso3"] = iso3
        article["country_name_en"] = country_en
        article["country_name_pt"] = country_pt
        article["baseline_delta"] = delta
        if old_iso is None and iso3 is not None and isinstance(article.get("relevance_score"), int):
            article["relevance_score"] = min(100, article["relevance_score"] + 10)
        return changed

    def _classify_rule_based(
        self, item: dict[str, Any], title_en: str | None = None
    ) -> dict[str, Any]:
        resolved_en = (title_en or item["title_original"]).strip()
        source = item.get("source", "")
        source_url = item.get("source_url", "")
        url = item.get("url", "")
        clean_snip = self._strip_source_from_snippet(item.get("snippet_original", ""), source)
        title_blob = f"{item['title_original']} {resolved_en}".strip()
        blob = f"{title_blob} {clean_snip}".strip()
        iso3, country_en, country_pt = self._detect_country(
            blob,
            source=source,
            title_text=title_blob,
            source_url=source_url,
            url=url,
            target_iso3=item.get("target_iso3"),
        )
        if iso3 is None and item.get("target_iso3"):
            iso3 = item["target_iso3"]
            country_en = item.get("target_name_en") or COUNTRY_NAME_EN_MAP.get(iso3, iso3)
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

        if self._is_product_launch(title_blob, blob, source=source):
            stage = "product_launch"
        elif STAGE_LITIGATION.search(blob):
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
                "source_url": it.get("source_url", ""),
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
            title_en = llm.get("title_en") or item["title_original"]
            iso3 = llm.get("country_iso3") or item.get("target_iso3")
            det_en, det_pt = None, None
            if not iso3:
                clean_snip = self._strip_source_from_snippet(item.get("snippet_original", ""), item.get("source", ""))
                title_blob = f"{item['title_original']} {title_en}".strip()
                iso3, det_en, det_pt = self._detect_country(
                    f"{title_blob} {clean_snip}".strip(),
                    source=item.get("source", ""),
                    title_text=title_blob,
                    source_url=item.get("source_url", ""),
                    url=item.get("url", ""),
                    target_iso3=item.get("target_iso3"),
                )
            if iso3 is None or iso3 == "EUR":
                delta = "regional_watch"
            elif iso3 in self.known_isos:
                delta = "known_jurisdiction_update"
            else:
                delta = "potential_new_jurisdiction"

            country_en = (
                llm.get("country_name_en")
                if llm.get("country_iso3")
                else (det_en or item.get("target_name_en") or COUNTRY_NAME_EN_MAP.get(iso3 or "", "") or llm.get("country_name_en") or "Global / Regional")
            )
            country_pt = (
                (llm.get("country_name_pt") if llm.get("country_iso3") else None)
                or det_pt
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
            return [r for r in results if self.is_article_in_scope(r)]
        translations = self.translator.translate_batch(items)
        results = [
            self._classify_rule_based(it, title_en=translations.get(idx))
            for idx, it in enumerate(items)
        ]
        return [r for r in results if self.is_article_in_scope(r)]
