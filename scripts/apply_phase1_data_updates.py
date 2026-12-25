"""Apply Phase 1 & Item 17/18 data updates to references.json, us_local.json, and policies.json."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "web" / "data"


def update_references() -> list[dict]:
    path = DATA / "references.json"
    refs: list[dict] = json.loads(path.read_text(encoding="utf-8"))
    by_id = {r["id"]: r for r in refs}

    # Upgrade Ref 14 to HTTPS
    if 14 in by_id:
        by_id[14]["url"] = "https://laws-lois.justice.gc.ca/eng/acts/T-11.5/"
        by_id[14]["citation"] = by_id[14]["citation"].replace(
            "http://laws-lois.justice.gc.ca/eng/acts/T-11.5/",
            "https://laws-lois.justice.gc.ca/eng/acts/T-11.5/",
        )

    # Document distinct editions on shared-URL pairs (41/74, 63/81, 88/135)
    if 41 in by_id:
        by_id[41]["edition_date"] = "2024-03-14"
        by_id[41]["edition_note"] = "Original gazettal edition (Staatscourant 2024 No. 7582, 14 March 2024) as catalogued in the 1 July 2024 baseline."
    if 74 in by_id:
        by_id[74]["edition_date"] = "2025-01-01"
        by_id[74]["edition_note"] = "2025 operative commencement record of Staatscourant 2024 No. 7582 (see Ref. 41 for original 14 March 2024 gazettal)."
        by_id[74]["citation"] = (
            "Netherlands (2024; operative commencement 2025). Regulation establishing prohibited additives in tobacco "
            "products and electronic vaping goods (Staatscourant 2024 No. 7582; 2025 commencement record — see Ref. 41 "
            "for 14 March 2024 gazettal). https://zoek.officielebekendmakingen.nl/stcrt-2024-7582.html"
        )

    if 63 in by_id:
        by_id[63]["edition_date"] = "2024-07-01"
        by_id[63]["edition_note"] = "July 2024 baseline edition (rolling ANRF canonical PDF URL; see Ref. 81 for the 1 July 2026 edition)."
        by_id[63]["citation"] = (
            "American Nonsmokers’ Rights Foundation (ANRF). Municipalities Prohibiting the Sale of Flavored Tobacco "
            "Products [Internet]. July 2024 baseline edition (rolling canonical URL; see Ref. 81 for 1 July 2026 edition). "
            "Disponível em: https://no-smoke.org/wp-content/uploads/pdf/flavored-tobacco-product-sales.pdf"
        )
    if 81 in by_id:
        by_id[81]["edition_date"] = "2026-07-01"
        by_id[81]["edition_note"] = "1 July 2026 edition (147 no-exception municipalities out of 336 total; rolling ANRF canonical PDF URL; see Ref. 63 for July 2024 baseline edition)."
        by_id[81]["citation"] = (
            "American Nonsmokers’ Rights Foundation (2026). Municipalities Prohibiting the Sale of Flavored Tobacco "
            "Products. Edition enacted as of 1 July 2026 (147 no-exception municipalities among 336 with restrictions; "
            "rolling canonical URL — see Ref. 63 for July 2024 baseline). "
            "https://no-smoke.org/wp-content/uploads/pdf/flavored-tobacco-product-sales.pdf"
        )

    if 88 in by_id:
        by_id[88]["edition_date"] = "2026-11-19"
        by_id[88]["edition_note"] = "Media report on Multnomah County judicial closure and 2027 rollout (19 November 2026; see Ref. 135 for County Health Dept. retailer guidance of 17 November 2026)."
        by_id[88]["url"] = "https://katu.com/news/local/multnomah-county-to-start-flavored-tobacco-nicotine-ban-jan-1-2027"
        by_id[88]["citation"] = (
            "KATU News / Multnomah County, Oregon (19 Nov 2026). Multnomah County to start flavored tobacco, nicotine "
            "ban Jan. 1, 2027 (reporting October 2026 closure of court challenges; see Ref. 135 for County Health Dept. "
            "official retailer guidance of 17 Nov 2026). "
            "https://katu.com/news/local/multnomah-county-to-start-flavored-tobacco-nicotine-ban-jan-1-2027"
        )
    if 135 in by_id:
        by_id[135]["edition_date"] = "2026-11-17"
        by_id[135]["edition_note"] = "Official Multnomah County Health Department retailer rollout schedule published 17 November 2026 (3 phases: Jan 1, 2027 education; Jul 1, 2027 complaint-based inspections; Jan 1, 2028 routine inspections)."
        by_id[135]["citation"] = (
            "Multnomah County Health Department, Oregon (17 Nov 2026). Flavored Tobacco Sales Ban Coming in 2027: "
            "What Retailers Can Expect (official 3-phase rollout: 1 Jan 2027 retailer outreach/education; 1 Jul 2027 "
            "complaint-based inspections; 1 Jan 2028 routine inspections). "
            "https://multco.us/news/flavored-tobacco-sales-ban-coming-2027-what-retailers-can-expect"
        )

    # Update Ref 96: WHO TRS 1066 Chapter 3 (Davis et al., 2025) + CC BY-NC-SA 3.0 IGO
    if 96 in by_id:
        by_id[96]["url"] = "https://www.who.int/publications/i/item/9789240117488"
        by_id[96]["citation"] = (
            "Davis D, Li W, Oliveira da Silva AL, Krishnan-Sarin S. Flavours in tobacco and nicotine products: new "
            "developments, implications and regulation. In: WHO Study Group on Tobacco Product Regulation. Report on "
            "the scientific basis of tobacco product regulation: tenth report of a WHO study group. Geneva: World "
            "Health Organization. 2025. WHO Technical Report Series No. 1066. Chapter 3. p. 63–110. Licence: "
            "CC BY-NC-SA 3.0 IGO. https://www.who.int/publications/i/item/9789240117488"
        )

    # Fix homepage links on 97-103, 129, 131
    specific_updates = {
        97: (
            "https://www.nunavutlegislation.ca/en/consolidated-law/tobacco-and-smoking-act",
            "Government of Nunavut (2021; in force 31 May 2023). Tobacco and Smoking Act (S.Nu. 2021, c. 20 / Bill 57), "
            "Official Consolidated Law — prohibition on flavoured tobacco and vapour products. "
            "https://www.nunavutlegislation.ca/en/consolidated-law/tobacco-and-smoking-act",
        ),
        98: (
            "https://nsra-adnf.ca/resources",
            "Non-Smokers' Rights Association (NSRA / ADNF) (2025–2026). Official Tobacco and Vaping Resources in Canada "
            "by Topic — Provincial and Territorial Vaping Flavour Regulations (BC, ON, SK specialty-store rules; QC, NS, "
            "NB, PE, NT, NU flavour bans; MB Bill 54; AB Bill 208; NL Bill 35). https://nsra-adnf.ca/resources",
        ),
        99: (
            "https://docs.assembly.ab.ca/LADDAR_files/docs/bills/bill/legislature_31/session_2/20251023_bill-208.pdf",
            "Legislative Assembly of Alberta (2025–2026). Bill 208: Tobacco, Smoking and Vaping Reduction Amendment Act "
            "(31st Legislature, 2nd Session — proposed ban on flavoured single-use vaping products). "
            "https://docs.assembly.ab.ca/LADDAR_files/docs/bills/bill/legislature_31/session_2/20251023_bill-208.pdf",
        ),
        100: (
            "https://www.gov.nl.ca/releases/2026/health/1125n09/",
            "Government of Newfoundland and Labrador — Department of Health and Community Services (25 Nov 2026). "
            "Bill 35: An Act to Amend the Tobacco and Vapour Products Control Act (introduced and paused November 2026 "
            "for further consultation). https://www.gov.nl.ca/releases/2026/health/1125n09/",
        ),
        101: (
            "https://www.tobaccoinaustralia.org.au/chapter-18-e-cigarettes/18-13-regulation-of-vapes-in-australia",
            "Cancer Council Victoria — Tobacco in Australia: Facts and Issues (2025–2026). Section 18.13: Regulation of "
            "vapes in Australia and state/territory therapeutic vaping pharmacy and tobacco flavour rules (ACT, NSW, NT, "
            "QLD, SA, TAS, VIC, WA). "
            "https://www.tobaccoinaustralia.org.au/chapter-18-e-cigarettes/18-13-regulation-of-vapes-in-australia",
        ),
        102: (
            "https://www.cmtedd.act.gov.au/open_government/inform/act_government_media_releases/cheyne/2025/stronger-laws-tackling-illicit-tobacco-and-vapes",
            "Australian Capital Territory (ACT) Government (2025). Stronger laws tackling illicit tobacco and vapes — "
            "Tobacco and Other Smoking Products Amendment Bill 2025 (enforcement and seizure powers). "
            "https://www.cmtedd.act.gov.au/open_government/inform/act_government_media_releases/cheyne/2025/stronger-laws-tackling-illicit-tobacco-and-vapes",
        ),
        103: (
            "https://www.health.wa.gov.au/News/2026/New-tobacco-and-vape-laws-now-in-effect",
            "Government of Western Australia — Department of Health (2026). New tobacco and vape laws now in effect — "
            "Tobacco Products Control Amendment Act 2026 (illicit trade penalties, store closure orders, and vape-free "
            "public spaces). https://www.health.wa.gov.au/News/2026/New-tobacco-and-vape-laws-now-in-effect",
        ),
        129: (
            "https://www.supremecourt.ohio.gov/rod/docs/pdf/0/2026/2026-ohio-5102.pdf",
            "Supreme Court of Ohio (21 Dec 2026). City of Columbus, et al. v. State of Ohio, Slip Opinion No. "
            "2026-Ohio-5102, Case No. 2025-1057 (reversing 10th Dist. 2025-Ohio-2408, overruling State v. Canton, and "
            "remanding to the trial court to determine whether state tobacco preemption R.C. 9.681 operates uniformly "
            "across the state). https://www.supremecourt.ohio.gov/rod/docs/pdf/0/2026/2026-ohio-5102.pdf",
        ),
        131: (
            "https://multco.us/services/tobacco-retail-license",
            "Multnomah County, Oregon — Tobacco Retail License Program (2026). Flavored Tobacco and Nicotine Products "
            "Sales Restriction (Ordinance No. 1311, MCC §§ 21.560 & 21.563(B); court challenges closed Oct 2026; "
            "3-phase rollout: 1 Jan 2027 retailer education, 1 Jul 2027 complaint-based inspections, 1 Jan 2028 routine "
            "inspections). https://multco.us/services/tobacco-retail-license",
        ),
    }
    for rid, (url, cit) in specific_updates.items():
        if rid in by_id:
            by_id[rid]["url"] = url
            by_id[rid]["citation"] = cit

    # Append new primary references (136-141) if not already present
    new_refs = [
        {
            "id": 136,
            "citation": (
                "BRASIL, Agência Nacional de Vigilância Sanitária (ANVISA). Resolução da Diretoria Colegiada — "
                "RDC nº 855, de 23 de abril de 2024, art. 3º. Proíbe a fabricação, a importação, a comercialização, "
                "a distribuição, o armazenamento, o transporte e a propaganda de dispositivos eletrônicos para fumar "
                "(DEF). Diário Oficial da União, 24 abr. 2024. "
                "https://anvisalegis.datalegis.net/action/ActionDatalegis.php?acao=abrirTextoAto&cod_menu=9431&cod_modulo=310&link=S&numeroAto=00000855&orgao=RDC%2FDC%2FANVISA%2FMS&seqAto=000&tipo=RDC&valorAno=2024"
            ),
            "url": "https://anvisalegis.datalegis.net/action/ActionDatalegis.php?acao=abrirTextoAto&cod_menu=9431&cod_modulo=310&link=S&numeroAto=00000855&orgao=RDC%2FDC%2FANVISA%2FMS&seqAto=000&tipo=RDC&valorAno=2024",
            "era": "2025-2026_update",
        },
        {
            "id": 137,
            "citation": (
                "Canada. Tobacco and Vaping Products Act (S.C. 1997, c. 13), Section 5.1 — Prohibition on use of "
                "prohibited additives listed in Column 1 of Schedule 1 in manufacturing Column 2 tobacco products. "
                "Justice Laws Website. https://laws-lois.justice.gc.ca/eng/acts/T-11.5/section-5.1.html"
            ),
            "url": "https://laws-lois.justice.gc.ca/eng/acts/T-11.5/section-5.1.html",
            "era": "2025-2026_update",
        },
        {
            "id": 138,
            "citation": (
                "Canada. Tobacco and Vaping Products Act (S.C. 1997, c. 13), Section 5.2 — Prohibition on sale by "
                "manufacturers of Column 2 tobacco products containing prohibited Schedule 1 additives. "
                "Justice Laws Website. https://laws-lois.justice.gc.ca/eng/acts/T-11.5/section-5.2.html"
            ),
            "url": "https://laws-lois.justice.gc.ca/eng/acts/T-11.5/section-5.2.html",
            "era": "2025-2026_update",
        },
        {
            "id": 139,
            "citation": (
                "Canada. Tobacco and Vaping Products Act (S.C. 1997, c. 13), Schedule 1, Item 1.2 — Prohibited "
                "additives: Menthol, including l-menthol, and menthone, including l-menthone, in Column 2 tobacco "
                "products (excluding products manufactured or sold for export). Justice Laws Website. "
                "https://laws-lois.justice.gc.ca/eng/acts/T-11.5/section-sched450048.html?txthl=menthol"
            ),
            "url": "https://laws-lois.justice.gc.ca/eng/acts/T-11.5/section-sched450048.html?txthl=menthol",
            "era": "2025-2026_update",
        },
        {
            "id": 140,
            "citation": (
                "Australian Government — Department of Health and Aged Care (2025). Tobacco control legislation "
                "changes (Public Health (Tobacco and Other Products) Act 2023 and Regulations 2024: ban on menthol, "
                "synthetic coolants, flavourings, and flavour accessories in combustible tobacco products). "
                "https://www.health.gov.au/tobacco-changes"
            ),
            "url": "https://www.health.gov.au/tobacco-changes",
            "era": "2025-2026_update",
        },
        {
            "id": 141,
            "citation": (
                "Australian Government — Therapeutic Goods Administration (TGA) (2024–2025). Product standards for "
                "therapeutic vapes (Therapeutic Goods (Standard for Therapeutic Vaping Goods) (TGO 110) Order: "
                "flavours restricted to mint, menthol, or tobacco for pharmacy-supplied therapeutic vaping goods). "
                "https://www.tga.gov.au/products/unapproved-therapeutic-goods/therapeutic-vaping-goods/vaping-hub/vapes-product-standards-therapeutic-vapes"
            ),
            "url": "https://www.tga.gov.au/products/unapproved-therapeutic-goods/therapeutic-vaping-goods/vaping-hub/vapes-product-standards-therapeutic-vapes",
            "era": "2025-2026_update",
        },
    ]
    for nr in new_refs:
        if nr["id"] not in by_id:
            refs.append(nr)
            by_id[nr["id"]] = nr

    refs.sort(key=lambda r: r["id"])
    path.write_text(json.dumps(refs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return refs


def update_us_local() -> dict:
    path = DATA / "us_local.json"
    us: dict = json.loads(path.read_text(encoding="utf-8"))

    # Item 02: surveillance_totals context_text (+ PT)
    st = us["surveillance_totals"]
    st["context_text"] = (
        "2026 DATA CONTEXT: Truth Initiative (30 June 2026) tracked 437 U.S. jurisdictions (7 states, 13 full counties, "
        "22 unincorporated counties, 217 cities, 176 towns, 2 villages; 27.04% population coverage) plus 3 sovereign "
        "Native American tribes. Cross-referencing CTFK (May 2026), ANRF (1 July 2026: 147 no-exception municipalities "
        "among 336 with restrictions), and 2026 judicial filings yields 453 verified deduplicated named entries "
        "(7 statewide + 443 local + 3 tribal). On 21 December 2026, the Supreme Court of Ohio (Columbus v. State, "
        "2026-Ohio-5102, Case No. 2025-1057) reversed the Tenth District, overruled State v. Canton, and remanded the "
        "case to the trial court to determine whether state preemption R.C. 9.681 operates uniformly across the state. "
        "[80–83, 129–131]"
    )
    st["context_text_pt"] = (
        "CONTEXTO DOS DADOS (2026): A Truth Initiative (30/06/2026) registrou 437 jurisdições nos EUA (7 estados, "
        "13 condados integrais, 22 áreas não incorporadas de condados, 217 cidades, 176 towns, 2 vilas; cobertura de "
        "27,04% da população) além de 3 nações indígenas soberanas. O cruzamento com CTFK (maio/2026), ANRF "
        "(01/07/2026: 147 municípios sem exceções entre 336 com restrições) e decisões judiciais de 2026 consolida "
        "453 registros nominais deduplicados (7 estaduais + 443 locais + 3 tribais). Em 21/12/2026, a Suprema Corte de "
        "Ohio (Columbus v. State, 2026-Ohio-5102, nº 2025-1057) reformou o acórdão do 10º Distrito, superou o precedente "
        "State v. Canton e devolveu o processo à primeira instância para examinar se a lei estadual R.C. 9.681 opera "
        "uniformemente em todo o estado. [80–83, 129–131]"
    )

    # States summary: Ohio & Oregon
    for s in us["states"]:
        if s["state"] == "Ohio":
            s["summary"] = (
                "Municipal Home Rule litigation remanded to trial court: in City of Columbus et al. v. State of Ohio "
                "(2026-Ohio-5102, Case No. 2025-1057, decided 21 December 2026), the Supreme Court of Ohio overruled "
                "State v. Canton, reversed the Tenth District (2025-Ohio-2408), and remanded the case to the Franklin "
                "County Court of Common Pleas to examine whether state tobacco preemption R.C. 9.681 operates uniformly "
                "across the state under Article XVIII, Section 3 of the Ohio Constitution. Coalition comprises 21 Ohio "
                "cities; 6 municipalities with distinct local flavour/ENDS ordinances remain listed in litigation_contested "
                "pending trial-court remand proceedings (Bexley, Columbus, Grandview Heights, Heath, Toledo, Worthington) "
                "(2026). [80–82, 87, 129]"
            )
            s["summary_pt"] = (
                "Litígio municipal sob Home Rule devolvido à primeira instância: em City of Columbus et al. v. State of "
                "Ohio (2026-Ohio-5102, nº 2025-1057, decidido em 21/12/2026), a Suprema Corte de Ohio superou o "
                "precedente State v. Canton, reformou o acórdão do 10º Distrito (2025-Ohio-2408) e devolveu o processo "
                "ao juízo de primeira instância (Franklin County Court of Common Pleas) para examinar se a preempção "
                "estadual R.C. 9.681 opera uniformemente em todo o estado. A coalizão reúne 21 municípios; 6 normas "
                "locais com escopos documentados seguem em litígio aguardando o reexame na primeira instância (Bexley, "
                "Columbus, Grandview Heights, Heath, Toledo, Worthington) (2026). [80–82, 87, 129]"
            )
        elif s["state"] == "Oregon":
            s["summary"] = (
                "County bans litigation resolved in 2026: Washington County Ordinance 878 (comprehensive no-exemption "
                "ban) was upheld by the Oregon Supreme Court on 7 May 2026; Multnomah County Ordinance 1311 (adopted "
                "Dec 2022; original 1 Jan 2024 effective date stayed during litigation) cleared all court challenges in "
                "October 2026 and follows an official 3-phase rollout: retailer outreach & education starting 1 Jan 2027, "
                "complaint-based inspections starting 1 Jul 2027, and routine inspections starting 1 Jan 2028. Separately, "
                "12 Clackamas County cities urged a countywide ban in Aug–Fall 2026. [80–82, 88, 89, 131, 134, 135]"
            )
            s["summary_pt"] = (
                "Contencioso judicial encerrado em 2026 nos condados do Oregon: a Ordinance 878 do Condado de Washington "
                "(proibição abrangente sem exceções) foi confirmada pela Suprema Corte do Oregon em 07/05/2026; a "
                "Ordinance 1311 do Condado de Multnomah (adotada em dez/2022, com vigência original de 01/01/2024 "
                "suspensa durante o litígio) teve ações encerradas em out/2026 e segue cronograma oficial em três fases: "
                "orientação educativa aos varejistas em 01/01/2027, inspeções por denúncia em 01/07/2027 e inspeções de "
                "rotina em 01/01/2028. Em ago–nov/2026, 12 cidades do Condado de Clackamas propuseram proibição condadal. "
                "[80–82, 88, 89, 131, 134, 135]"
            )

    ohio_remand_en = (
        "In City of Columbus et al. v. State of Ohio (2026-Ohio-5102, Case No. 2025-1057, decided 21 December 2026), "
        "the Supreme Court of Ohio overruled State v. Canton, reversed the Tenth District (2025-Ohio-2408), and "
        "remanded the case to the trial court to examine whether state preemption R.C. 9.681 operates uniformly across "
        "the state; classified as litigation_contested pending remand proceedings."
    )
    ohio_remand_pt = (
        "Em City of Columbus et al. v. State of Ohio (2026-Ohio-5102, nº 2025-1057, decidido em 21/12/2026), a Suprema "
        "Corte de Ohio superou State v. Canton, reformou o acórdão do 10º Distrito (2025-Ohio-2408) e devolveu o caso "
        "à primeira instância para examinar se a preempção estadual R.C. 9.681 opera uniformemente em todo o estado; "
        "mantida em litígio até o desfecho do reexame."
    )

    ohio_entries = {
        433: (
            True,
            f"Ordinance scope: comprehensive local sales ban prohibiting all flavoured tobacco products including menthol cigarettes without retailer exemptions (listed in ANRF no-exceptions). Co-plaintiff in Columbus v. State. {ohio_remand_en}",
            f"Escopo da norma local: proibição abrangente da venda de todos os produtos de tabaco com sabor, incluindo cigarros mentolados, sem exceções de varejo (consta na lista sem exceções da ANRF). Colitigante em Columbus v. State. {ohio_remand_pt}",
        ),
        434: (
            True,
            f"Ordinance scope: local sales ban on flavoured tobacco and nicotine products including menthol, exempting licensed hookah tobacco/hookah bars. Lead plaintiff in Columbus v. State. {ohio_remand_en}",
            f"Escopo da norma local: proibição local de produtos de tabaco e nicotina com sabor, incluindo mentol, com exceção para tabaco/bares de narguilé licenciados. Autor principal em Columbus v. State. {ohio_remand_pt}",
        ),
        435: (
            True,
            f"Ordinance scope: comprehensive local sales ban prohibiting all flavoured tobacco products including menthol cigarettes without retailer exemptions (listed in ANRF no-exceptions). Co-plaintiff in Columbus v. State. {ohio_remand_en}",
            f"Escopo da norma local: proibição abrangente da venda de todos os produtos de tabaco com sabor, incluindo cigarros mentolados, sem exceções de varejo (consta na lista sem exceções da ANRF). Colitigante em Columbus v. State. {ohio_remand_pt}",
        ),
        436: (
            False,
            f"Ordinance scope: local restriction prohibiting retail sales of flavoured electronic smoking devices (ENDS/e-cigarettes). Co-plaintiff in Columbus v. State. {ohio_remand_en}",
            f"Escopo da norma local: restrição local proibindo a venda no varejo de dispositivos eletrônicos para fumar (cigarros eletrônicos/ENDS) com sabor. Colitigante em Columbus v. State. {ohio_remand_pt}",
        ),
        437: (
            False,
            f"Ordinance scope: local restriction on flavoured e-cigarettes with exemptions for smoking bars and adult-only tobacco specialty stores deriving at least 60% of revenue from tobacco. Co-plaintiff in Columbus v. State. {ohio_remand_en}",
            f"Escopo da norma local: restrição local para cigarros eletrônicos com sabor, isentando smoking bars e tabacarias especializadas com ao menos 60% da receita proveniente de tabaco. Colitigante em Columbus v. State. {ohio_remand_pt}",
        ),
        438: (
            True,
            f"Ordinance scope: local flavoured tobacco sales restriction including menthol. Co-plaintiff in Columbus v. State. {ohio_remand_en}",
            f"Escopo da norma local: restrição local à venda de produtos de tabaco com sabor, incluindo mentol. Colitigante em Columbus v. State. {ohio_remand_pt}",
        ),
    }

    multnomah_core_en = (
        "Comprehensive countywide sales ban (Ordinance No. 1311, adopted 15 Dec 2022; MCC §§ 21.560 & 21.563(B); "
        "original 1 Jan 2024 effective clause stayed during court challenges closed in Oct 2026) covering all tobacco "
        "and natural/synthetic nicotine products (cigarettes, cigars, little cigars, pipe tobacco, shisha/hookah, snuff, "
        "chewing/dipping tobacco, bidis, and other preparations) with any distinguishable taste, flavor, smell, or aroma "
        "other than tobacco (including mint, menthol, wintergreen, fruit, candy, honey, cocoa, chocolate, herb, spice, "
        "vanilla, and liquor). Official 3-phase rollout: (1) 1 Jan 2027 retailer outreach & education; (2) 1 Jul 2027 "
        "complaint-based inspections; (3) 1 Jan 2028 routine store inspections [131, 134, 135]."
    )
    multnomah_core_pt = (
        "Proibição condadal abrangente (Ordinance nº 1311, adotada em 15/12/2022; MCC §§ 21.560 e 21.563(B); "
        "vigência original de 01/01/2024 suspensa durante ações judiciais encerradas em out/2026) cobrindo todos os "
        "produtos de tabaco e nicotina natural ou sintética (cigarros, charutos, cigarrilhas, tabaco para cachimbo, "
        "narguilé/shisha, rapé, tabaco de mascar, bidis e outras preparações) com qualquer sabor, aroma ou odor "
        "perceptível diferente de tabaco (incluindo menta, mentol, hortelã-do-inverno (wintergreen), frutas, doces, "
        "mel, cacau, chocolate, ervas, especiarias, baunilha e bebidas alcoólicas). Cronograma oficial em 3 fases: "
        "(1) 01/01/2027 orientação educativa aos varejistas; (2) 01/07/2027 inspeções por denúncia; (3) 01/01/2028 "
        "inspeções de rotina [131, 134, 135]."
    )

    for e in us["local_jurisdictions"]:
        eid = e.get("id")
        if eid in ohio_entries:
            menthol_flag, desc_en, desc_pt = ohio_entries[eid]
            e["category"] = "litigation_contested"
            e["menthol_restricted"] = menthol_flag
            e["description"] = desc_en
            e["description_pt"] = desc_pt
        elif eid == 439:
            e["category"] = "enacted_not_operative"
            e.pop("effective_date", None)
            e.pop("category_after_effective_date", None)
            e["ordinance_original_effective_date"] = "2024-01-01"
            e["description"] = f"Enacted, not yet in force (phased rollout begins 1 Jan 2027). {multnomah_core_en}"
            e["description_pt"] = f"Promulgada, ainda não vigente (implementação escalonada inicia em 01/01/2027). {multnomah_core_pt}"
            e["rollout_schedule"] = [
                {
                    "phase_id": "pre_rollout",
                    "from": "2022-12-15",
                    "until_exclusive": "2027-01-01",
                    "category": "enacted_not_operative",
                    "badge_en": "Enacted (rollout starts 1 Jan 2027)",
                    "badge_pt": "Promulgada (início em 01/01/2027)",
                    "badge_cls": "badge-purple",
                    "description_en": f"Enacted, not yet in force (phased rollout begins 1 Jan 2027). {multnomah_core_en}",
                    "description_pt": f"Promulgada, ainda não vigente (implementação escalonada inicia em 01/01/2027). {multnomah_core_pt}",
                },
                {
                    "phase_id": "phase1_education",
                    "from": "2027-01-01",
                    "until_exclusive": "2027-07-01",
                    "category": "phased_implementation",
                    "badge_en": "Phase 1: Retailer education (no routine enforcement)",
                    "badge_pt": "Fase 1: Orientação educativa (sem fiscalização plena)",
                    "badge_cls": "badge-amber",
                    "description_en": f"Phase 1 active since 1 Jan 2027 (Retailer outreach & education — not yet routine enforcement; complaint-based inspections start 1 Jul 2027 and routine inspections 1 Jan 2028). {multnomah_core_en}",
                    "description_pt": f"Fase 1 ativa desde 01/01/2027 (Orientação educativa aos varejistas — ainda sem fiscalização plena; inspeções por denúncia em 01/07/2027 e rotina em 01/01/2028). {multnomah_core_pt}",
                },
                {
                    "phase_id": "phase2_complaint_inspections",
                    "from": "2027-07-01",
                    "until_exclusive": "2028-01-01",
                    "category": "phased_implementation",
                    "badge_en": "Phase 2: Complaint-based inspections (routine 1 Jan 2028)",
                    "badge_pt": "Fase 2: Inspeções por denúncia (rotina em 01/01/2028)",
                    "badge_cls": "badge-amber",
                    "description_en": f"Phase 2 active since 1 Jul 2027 (Complaint-based inspections and violations; routine store inspections begin 1 Jan 2028). {multnomah_core_en}",
                    "description_pt": f"Fase 2 ativa desde 01/07/2027 (Inspeções mediante denúncia e autuações; inspeções de rotina iniciam em 01/01/2028). {multnomah_core_pt}",
                },
                {
                    "phase_id": "phase3_routine_inspections",
                    "from": "2028-01-01",
                    "until_exclusive": None,
                    "category": "comprehensive_no_exemption",
                    "badge_en": "Comprehensive / No exemptions (Routine inspections)",
                    "badge_pt": "Abrangente / Sem exceções (Fiscalização de rotina)",
                    "badge_cls": "badge-green",
                    "description_en": f"Phase 3 active since 1 Jan 2028 (Full routine store inspections in force). {multnomah_core_en}",
                    "description_pt": f"Fase 3 ativa desde 01/01/2028 (Fiscalização plena em inspeções de rotina). {multnomah_core_pt}",
                },
            ]

    path.write_text(json.dumps(us, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return us


def build_measures_for_jurisdiction(j: dict) -> list[dict]:
    """Generate structured per-product regulatory_measures (Item 17) separating scope, validity, enforcement, and litigation."""
    iso = j["iso3"]
    status = j.get("status", "in_force")
    y_first = j.get("year_first_implemented")
    y_upd = j.get("last_update_year") or y_first
    refs = list(j.get("reference_ids") or [])

    if iso == "AUS":
        return [
            {
                "measure_id": "AUS-M1",
                "jurisdiction_iso3": "AUS",
                "governance_level": "national",
                "legal_act_en": "Public Health (Tobacco and Other Products) Act 2023 & Regulations 2024",
                "legal_act_pt": "Public Health (Tobacco and Other Products) Act 2023 e Regulamentos de 2024",
                "provision": "Part 2 / Regulations (prohibited ingredients & flavour accessories)",
                "substances": ["menthol", "ws23_ws3_synthetic_coolants", "characterizing_flavours", "sugars_sweeteners", "clove_eugenol", "caffeine_taurine_vitamins"],
                "menthol_treatment": "prohibited",
                "products": ["cigarettes", "ryo", "cigars", "pipe_tobacco", "shisha", "herbal_smoking", "flavour_capsules", "flavour_accessories_external"],
                "regulated_conduct": ["manufacture", "import", "retail_sale"],
                "exceptions_en": "None for retail combustible tobacco products (retail compliance from 1 July 2025).",
                "exceptions_pt": "Sem exceções para produtos de tabaco combustíveis no varejo (fiscalização a partir de 01/07/2025).",
                "period": {"enacted_year": 2023, "effective_from": "2025-07-01", "effective_to": None},
                "rule_scope": "additive_flavour_ban",
                "validity_status": "in_force",
                "enforcement_status": "active_routine",
                "litigation_status": "none",
                "reference_ids": [66, 67, 140],
            },
            {
                "measure_id": "AUS-M2",
                "jurisdiction_iso3": "AUS",
                "governance_level": "national",
                "legal_act_en": "Therapeutic Goods and Other Legislation Amendment (Vaping Reforms) Act 2024",
                "legal_act_pt": "Therapeutic Goods and Other Legislation Amendment (Vaping Reforms) Act 2024",
                "provision": "General retail supply prohibition (non-therapeutic vaping goods)",
                "substances": ["device_category_non_therapeutic"],
                "menthol_treatment": "device_banned_outright",
                "products": ["e_cigarettes_nicotine", "e_cigarettes_nicotine_free"],
                "regulated_conduct": ["commercial_retail_sale", "import_without_licence", "supply_outside_pharmacy"],
                "exceptions_en": "Therapeutic vaping goods lawfully supplied via pharmacies under TGA standards.",
                "exceptions_pt": "Produtos terapêuticos de vaporização dispensados legalmente em farmácias sob normas da TGA.",
                "period": {"enacted_year": 2024, "effective_from": "2024-07-01", "effective_to": None},
                "rule_scope": "product_category_ban_outright",
                "validity_status": "in_force",
                "enforcement_status": "active_routine",
                "litigation_status": "none",
                "reference_ids": [101, 102, 103, 141],
            },
            {
                "measure_id": "AUS-M3",
                "jurisdiction_iso3": "AUS",
                "governance_level": "national",
                "legal_act_en": "Therapeutic Goods (Standard for Therapeutic Vaping Goods) (TGO 110) Order",
                "legal_act_pt": "Norma TGA TGO 110 — Padrão para Produtos Terapêuticos de Vaporização",
                "provision": "TGO 110 Flavour restrictions for therapeutic vapes",
                "substances": ["non_tobacco_non_mint_non_menthol_flavours"],
                "menthol_treatment": "permitted_specific",
                "products": ["e_cigarettes_nicotine", "e_cigarettes_nicotine_free"],
                "regulated_conduct": ["therapeutic_pharmacy_supply", "product_standard"],
                "exceptions_en": "Explicitly permits tobacco, mint, and menthol flavours in therapeutic vaping goods supplied through pharmacies.",
                "exceptions_pt": "Permite expressamente os sabores tabaco, menta e mentol em produtos terapêuticos de vaporização dispensados em farmácias.",
                "period": {"enacted_year": 2024, "effective_from": "2024-03-01", "effective_to": None},
                "rule_scope": "partial_flavour_restriction_permitting_menthol",
                "validity_status": "in_force",
                "enforcement_status": "active_routine",
                "litigation_status": "none",
                "reference_ids": [101, 141],
            },
        ]

    if iso == "BRA":
        return [
            {
                "measure_id": "BRA-M1",
                "jurisdiction_iso3": "BRA",
                "governance_level": "national",
                "legal_act_en": "ANVISA Collegiate Board Resolution (RDC) No. 14/2012",
                "legal_act_pt": "Resolução da Diretoria Colegiada Anvisa (RDC) nº 14/2012",
                "provision": "Arts. 6º–7º (prohibition of flavouring and palatability-enhancing additives)",
                "substances": ["all_flavour_and_aroma_additives", "menthol", "sweeteners", "palatability_enhancers"],
                "menthol_treatment": "prohibited",
                "products": ["cigarettes", "ryo", "cigars", "pipe_tobacco", "shisha", "smokeless_tobacco", "herbal_smoking"],
                "regulated_conduct": ["manufacture", "import", "commercialization"],
                "exceptions_en": "Sugars strictly limited to replacing sugars lost during leaf curing; narrow technological processing aids; party-specific judicial injunctions temporarily suspend enforcement for covered litigants pending STF Tema 1252.",
                "exceptions_pt": "Açúcares limitados à reposição da perda na cura da folha; adjuvantes tecnológicos restritos; liminares judiciais específicas suspendem parcialmente a aplicação para litigantes abrangidos enquanto tramita o Tema 1252 no STF.",
                "period": {"enacted_year": 2012, "effective_from": "2012-03-16", "effective_to": None},
                "rule_scope": "additive_flavour_ban",
                "validity_status": "in_force",
                "enforcement_status": "partially_suspended_by_injunctions",
                "litigation_status": "national_constitutional_review_injunctions",
                "reference_ids": [11, 12, 126, 127, 132, 133],
            },
            {
                "measure_id": "BRA-M2",
                "jurisdiction_iso3": "BRA",
                "governance_level": "national",
                "legal_act_en": "ANVISA Collegiate Board Resolution (RDC) No. 855/2024",
                "legal_act_pt": "Resolução da Diretoria Colegiada Anvisa (RDC) nº 855/2024",
                "provision": "Art. 3º (outright prohibition of electronic smoking devices)",
                "substances": ["device_category_outright"],
                "menthol_treatment": "device_banned_outright",
                "products": ["e_cigarettes_nicotine", "e_cigarettes_nicotine_free", "htp"],
                "regulated_conduct": ["manufacture", "import", "commercialization", "distribution", "storage", "transport", "advertising"],
                "exceptions_en": "None (not subject to STF Tema 1252 / ARE 1348238 litigation on RDC 14/2012).",
                "exceptions_pt": "Nenhuma (não integra o litígio do Tema 1252 / ARE 1348238 no STF, restrito à RDC 14/2012).",
                "period": {"enacted_year": 2024, "effective_from": "2024-05-02", "effective_to": None},
                "rule_scope": "product_category_ban_outright",
                "validity_status": "in_force",
                "enforcement_status": "active_routine",
                "litigation_status": "none",
                "reference_ids": [136],
            },
        ]

    if iso == "CAN":
        return [
            {
                "measure_id": "CAN-M1",
                "jurisdiction_iso3": "CAN",
                "governance_level": "national",
                "legal_act_en": "Tobacco and Vaping Products Act (S.C. 1997, c. 13)",
                "legal_act_pt": "Tobacco and Vaping Products Act (S.C. 1997, c. 13)",
                "provision": "Sections 5.1, 5.2 & Schedule 1, Item 1.2",
                "substances": ["flavouring_additives", "menthol_including_l_menthol", "menthone_including_l_menthone"],
                "menthol_treatment": "prohibited",
                "products": ["cigarettes", "cigars", "flavour_accessories_external"],
                "regulated_conduct": ["manufacture", "manufacturer_sale"],
                "exceptions_en": "Excludes tobacco products manufactured or sold for export; federal §§ 5.1–5.2 apply to manufacturers (Schedule 1 Column 2 tobacco products).",
                "exceptions_pt": "Ressalva produtos de tabaco fabricados ou vendidos para exportação; os §§ 5.1 e 5.2 aplicam-se à fabricação e venda pelo fabricante (produtos de tabaco da Coluna 2 do Anexo 1).",
                "period": {"enacted_year": 2009, "effective_from": "2017-10-02", "effective_to": None},
                "rule_scope": "additive_flavour_ban",
                "validity_status": "in_force",
                "enforcement_status": "active_routine",
                "litigation_status": "none",
                "reference_ids": [14, 15, 137, 138, 139],
            },
            {
                "measure_id": "CAN-M2",
                "jurisdiction_iso3": "CAN",
                "governance_level": "national",
                "legal_act_en": "Tobacco and Vaping Products Act (S.C. 1997, c. 13) — Vaping Provisions",
                "legal_act_pt": "Tobacco and Vaping Products Act — Regras Federais para Líquidos de Vaporização",
                "provision": "Sections 7.21–7.22 (Schedule 2 ingredients) & Section 30.48 (Schedule 3 flavour descriptors)",
                "substances": ["schedule_2_health_additives", "confectionery_dessert_cannabis_softdrink_descriptors"],
                "menthol_treatment": "permitted_specific",
                "products": ["e_cigarettes_nicotine", "e_cigarettes_nicotine_free"],
                "regulated_conduct": ["manufacture", "packaging_labelling", "promotion"],
                "exceptions_en": "Federal vaping flavour prohibition remains under Health Canada 2026–2028 Forward Regulatory Plan (not yet in force); mint/menthol and other e-liquid flavours not banned federally.",
                "exceptions_pt": "A proibição federal de sabores em líquidos de cigarros eletrônicos segue no Plano Regulatório 2026–2028 da Health Canada (ainda não vigente); mentol e outros sabores não são proibidos federalmente em e-líquidos.",
                "period": {"enacted_year": 2018, "effective_from": "2018-05-23", "effective_to": None},
                "rule_scope": "packaging_descriptor_restriction",
                "validity_status": "in_force",
                "enforcement_status": "active_routine",
                "litigation_status": "none",
                "reference_ids": [14, 68],
            },
            {
                "measure_id": "CAN-M3",
                "jurisdiction_iso3": "CAN",
                "governance_level": "subnational",
                "legal_act_en": "Provincial & Territorial Vaping Flavour Bans and Specialty-Store Rules",
                "legal_act_pt": "Leis Provinciais e Territoriais sobre Sabores em Vapes",
                "provision": "QC, NS, NB, PE, NT, NU retail flavour bans; BC, ON, SK adult specialty-store limits",
                "substances": ["non_tobacco_vaping_flavours"],
                "menthol_treatment": "prohibited",
                "products": ["e_cigarettes_nicotine", "e_cigarettes_nicotine_free"],
                "regulated_conduct": ["retail_sale"],
                "exceptions_en": "Applies in 6 provinces/territories (full non-tobacco ban: QC, NS, NB, PE, NT, NU); BC, ON, SK restrict flavours other than tobacco/menthol (and mint in ON) to adult-only specialty stores.",
                "exceptions_pt": "Vigora em 6 províncias/territórios (proibição total de sabores diferentes de tabaco: QC, NS, NB, PE, NT, NU); BC, ON e SK restringem sabores além de tabaco/mentol (e menta em ON) a lojas especializadas para adultos.",
                "period": {"enacted_year": 2020, "effective_from": "2020-04-01", "effective_to": None},
                "rule_scope": "additive_flavour_ban",
                "validity_status": "in_force",
                "enforcement_status": "active_routine",
                "litigation_status": "none",
                "reference_ids": [97, 98, 99, 100],
            },
        ]

    if iso == "USA":
        return [
            {
                "measure_id": "USA-M1",
                "jurisdiction_iso3": "USA",
                "governance_level": "national",
                "legal_act_en": "Family Smoking Prevention and Tobacco Control Act (2009)",
                "legal_act_pt": "Family Smoking Prevention and Tobacco Control Act (2009)",
                "provision": "Section 907(a)(1)(A) (21 U.S.C. § 387g(a)(1)(A))",
                "substances": ["characterizing_flavours_other_than_tobacco_or_menthol"],
                "menthol_treatment": "exempted",
                "products": ["cigarettes"],
                "regulated_conduct": ["manufacture", "sale", "distribution"],
                "exceptions_en": "Menthol cigarettes explicitly exempted federally (2022 FDA proposed product standards on menthol cigarettes and flavoured cigars withdrawn Jan 2025).",
                "exceptions_pt": "Cigarros mentolados expressamente isentos em nível federal (propostas da FDA de 2022 sobre mentol e charutos aromatizados retiradas em jan/2025).",
                "period": {"enacted_year": 2009, "effective_from": "2009-09-22", "effective_to": None},
                "rule_scope": "additive_flavour_ban",
                "validity_status": "in_force",
                "enforcement_status": "active_routine",
                "litigation_status": "none",
                "reference_ids": [61, 79],
            },
            {
                "measure_id": "USA-M2",
                "jurisdiction_iso3": "USA",
                "governance_level": "subnational",
                "legal_act_en": "US State, Local & Tribal Flavoured Tobacco Retail Sales Restrictions (453 entries)",
                "legal_act_pt": "Restrições Estaduais, Locais e Tribais de Venda nos EUA (453 registros)",
                "provision": "7 statewide laws (CA, MA, NJ, NY, RI, UT, DC) + 443 local ordinances + 3 tribal laws",
                "substances": ["characterizing_flavours", "menthol_in_covered_subnational_laws"],
                "menthol_treatment": "prohibited",
                "products": ["cigarettes", "cigars", "e_cigarettes_nicotine", "smokeless_tobacco", "nicotine_pouches"],
                "regulated_conduct": ["retail_sale"],
                "exceptions_en": "Scope varies by state/municipality (147 ANRF no-exception municipalities; Ohio R.C. 9.681 preemption remanded 21 Dec 2026 in 2026-Ohio-5102; Multnomah County OR 3-phase rollout 2027–2028).",
                "exceptions_pt": "Escopo varia por estado/município (147 municípios sem exceções na ANRF; preempção R.C. 9.681 de Ohio devolvida à 1ª instância em 21/12/2026 em 2026-Ohio-5102; Condado de Multnomah OR em 3 fases 2027–2028).",
                "period": {"enacted_year": 2019, "effective_from": "2020-06-01", "effective_to": None},
                "rule_scope": "additive_flavour_ban",
                "validity_status": "in_force",
                "enforcement_status": "active_routine",
                "litigation_status": "subnational_preemption_remanded",
                "reference_ids": [80, 81, 82, 83, 84, 85, 129, 130, 131, 134, 135],
            },
        ]

    # Generic structured generation for the other 59 jurisdictions
    measures: list[dict] = []
    pm = j.get("product_matrix") or {}
    tx = j.get("taxonomy_2024") or {}
    ms = j.get("menthol_status", "exempted")
    scope = j.get("coverage_scope", "specific_products")
    bloc = j.get("regional_bloc")

    broad_map = {
        "all_tobacco": ["cigarettes", "ryo", "cigars", "pipe_tobacco", "shisha", "smokeless_tobacco", "htp"],
        "all_combustible": ["cigarettes", "ryo", "cigars", "pipe_tobacco", "shisha", "herbal_smoking"],
        "all_tobacco_and_nicotine": [
            "cigarettes", "ryo", "cigars", "pipe_tobacco", "shisha", "htp", "heated_herbal",
            "e_cigarettes_nicotine", "e_cigarettes_nicotine_free", "smokeless_tobacco", "nicotine_pouches", "other_oral_nicotine",
        ],
    }

    in_force_prods = list(pm.get("additive_ban_in_force") or [])
    if not in_force_prods and scope in broad_map:
        in_force_prods = list(broad_map[scope])

    def _menthol_treat() -> str:
        if status == "enacted_not_operative":
            return "pending"
        if ms == "banned":
            return "prohibited"
        if ms == "partial_or_product_specific":
            return "prohibited"
        if ms == "exempted":
            return "exempted"
        return "packaging_only" if tx.get("packaging_labelling") and not (tx.get("design_functional") or tx.get("design_sensorial") or tx.get("sales_ban")) else "exempted"

    val_status = "in_force" if status in ("in_force", "in_force_litigation") else status
    enf_status = "pending_effective_date" if status == "enacted_not_operative" else ("not_applicable" if status == "reversed" else "active_routine")
    lit_status = "national_constitutional_review_injunctions" if status == "in_force_litigation" else ("subnational_preemption_remanded" if j.get("has_local_litigation") else "none")

    act_en = f"EU TPD 2014/40/EU & National Transposition ({j['name_en']})" if bloc == "EU" else f"National Tobacco/Nicotine Additive Regulation ({j['name_en']})"
    act_pt = f"Diretiva UE 2014/40/UE e Transposição Nacional ({j['name_pt']})" if bloc == "EU" else f"Regulação Nacional de Aditivos de Tabaco/Nicotina ({j['name_pt']})"
    prov = "Art. 7(1), 7(6), 7(7), 7(12) & Delegated Directive (EU) 2022/2100" if bloc == "EU" else "Primary national statute / technical regulation"

    if in_force_prods or (not pm.get("product_banned_outright") and not pm.get("enacted_pending")):
        rule_sc = "additive_flavour_ban"
        if tx.get("packaging_labelling") and not (tx.get("design_functional") or tx.get("design_sensorial") or tx.get("sales_ban")):
            rule_sc = "packaging_descriptor_restriction"
        elif tx.get("design_health_concerns") and not (tx.get("design_functional") or tx.get("design_sensorial") or tx.get("sales_ban")):
            rule_sc = "health_hazard_additive_ban"
        measures.append({
            "measure_id": f"{iso}-M1",
            "jurisdiction_iso3": iso,
            "governance_level": "regional_supranational" if bloc in ("EU", "GCC") else "national",
            "legal_act_en": act_en,
            "legal_act_pt": act_pt,
            "provision": prov,
            "substances": ["characterizing_flavours", "menthol"] if ms == "banned" else ["characterizing_flavours_or_additives"],
            "menthol_treatment": _menthol_treat(),
            "products": in_force_prods or list(j.get("products_covered") or []),
            "regulated_conduct": ["manufacture", "placing_on_market", "retail_sale"],
            "exceptions_en": j.get("menthol_note_en") or "See national summary for product-specific exemptions.",
            "exceptions_pt": j.get("menthol_note_pt") or "Consultar resumo nacional para exceções por produto.",
            "period": {"enacted_year": y_first, "effective_from": f"{y_first}-01-01" if y_first else None, "effective_to": None},
            "rule_scope": rule_sc,
            "validity_status": val_status,
            "enforcement_status": enf_status,
            "litigation_status": lit_status,
            "reference_ids": refs,
        })

    if pm.get("product_banned_outright"):
        measures.append({
            "measure_id": f"{iso}-M{len(measures)+1}",
            "jurisdiction_iso3": iso,
            "governance_level": "national",
            "legal_act_en": f"Outright Product Category Prohibition ({j['name_en']})",
            "legal_act_pt": f"Proibição Integral de Categoria de Produto ({j['name_pt']})",
            "provision": "National product ban provision",
            "substances": ["device_category_outright"],
            "menthol_treatment": "device_banned_outright",
            "products": list(pm["product_banned_outright"]),
            "regulated_conduct": ["manufacture", "import", "commercialization"],
            "exceptions_en": "Total prohibition of covered product category irrespective of flavour.",
            "exceptions_pt": "Proibição integral da categoria de produto abrangida, independentemente de sabor.",
            "period": {"enacted_year": y_upd, "effective_from": f"{y_upd}-01-01" if y_upd else None, "effective_to": None},
            "rule_scope": "product_category_ban_outright",
            "validity_status": "in_force",
            "enforcement_status": "active_routine",
            "litigation_status": "none",
            "reference_ids": refs,
        })

    if pm.get("enacted_pending"):
        measures.append({
            "measure_id": f"{iso}-M{len(measures)+1}",
            "jurisdiction_iso3": iso,
            "governance_level": "national",
            "legal_act_en": f"Enacted / Pending Flavour Measure ({j['name_en']})",
            "legal_act_pt": f"Medida Promulgada / Pendente de Vigência ({j['name_pt']})",
            "provision": "Scheduled / enabling statutory provision",
            "substances": ["characterizing_flavours"],
            "menthol_treatment": "pending",
            "products": list(pm["enacted_pending"]),
            "regulated_conduct": ["placing_on_market", "retail_sale"],
            "exceptions_en": "Enacted or enabling powers; pending operative effective date.",
            "exceptions_pt": "Promulgada ou com poder regulamentar; aguardando data de vigência.",
            "period": {"enacted_year": y_upd, "effective_from": None, "effective_to": None},
            "rule_scope": "additive_flavour_ban",
            "validity_status": "enacted_not_operative",
            "enforcement_status": "pending_effective_date",
            "litigation_status": "none",
            "reference_ids": refs,
        })

    return measures


def update_policies(refs_count: int) -> dict:
    path = DATA / "policies.json"
    pol: dict = json.loads(path.read_text(encoding="utf-8"))
    meta = pol["metadata"]

    # Item 10 & Item 15 metadata separation & baseline correction
    meta["dataset_version"] = "v2026.12.23"
    meta["original_publication_date"] = "2026-11-27"
    meta["original_article_baseline"] = "2024-07-01"
    meta["original_article_published_online"] = "2024-10-14"
    meta.pop("inventory_cutoff_date", None)
    meta["baseline_date"] = "2026-12-02"
    meta["last_legal_review_date"] = "2026-12-25"
    meta["content_updated"] = "2026-12-25"
    meta["territories_count"] = 2
    meta["references_count"] = refs_count

    for src in meta.get("framework", {}).get("sources", []):
        if src.get("id") == "docx_2026":
            src["role"] = (
                f"Primary authoritative policy inventory (61 WHO Member States + 2 non-sovereign territories "
                f"[Bermuda; China - Hong Kong] = 63 mapped profiles + 453 US subnational entries, Refs 1–{refs_count})"
            )
        elif src.get("id") == "who_2025":
            src["title"] = (
                "Davis D, Li W, Oliveira da Silva AL, Krishnan-Sarin S. Flavours in tobacco and nicotine products: new "
                "developments, implications and regulation. In: WHO Study Group on Tobacco Product Regulation, Tenth "
                "Report (WHO Technical Report Series No. 1066, 2025, Chapter 3, p. 63–110; Licence: CC BY-NC-SA 3.0 IGO)"
            )
            src["role"] = (
                "Chapter 3 scientific background & Table 3.3 Advantages/Disadvantages of Additive Policy Approaches "
                "(adapted in Regulatory Framework)"
            )

    ohio_sub_en = (
        "Ohio — Municipal Home Rule litigation remanded to trial court: in City of Columbus et al. v. State of Ohio "
        "(2026-Ohio-5102, Case No. 2025-1057, decided 21 December 2026), the Supreme Court of Ohio overruled State v. "
        "Canton, reversed the Tenth District (2025-Ohio-2408), and remanded to the trial court to examine whether state "
        "preemption R.C. 9.681 operates uniformly across the state. Coalition comprises 21 Ohio cities; 6 municipalities "
        "with documented local ordinances remain listed in litigation_contested (Bexley, Columbus, Grandview Heights, "
        "Heath, Toledo, Worthington) (2026). [80–82, 87, 129]"
    )
    ohio_sub_pt = (
        "Ohio — Litígio municipal sob Home Rule devolvido à primeira instância: em City of Columbus et al. v. State of "
        "Ohio (2026-Ohio-5102, nº 2025-1057, decidido em 21/12/2026), a Suprema Corte de Ohio superou State v. Canton, "
        "reformou o acórdão do 10º Distrito (2025-Ohio-2408) e devolveu o processo à primeira instância para examinar "
        "se a preempção estadual R.C. 9.681 opera uniformemente em todo o estado. A coalizão reúne 21 municípios; 6 "
        "normas locais com escopos documentados seguem em litígio (Bexley, Columbus, Grandview Heights, Heath, Toledo, "
        "Worthington) (2026). [80–82, 87, 129]"
    )
    oregon_sub_en = (
        "Oregon — County bans litigation resolved in 2026: Washington County Ordinance 878 (comprehensive no-exemption "
        "ban) was upheld by the Oregon Supreme Court on 7 May 2026; Multnomah County Ordinance 1311 (original 1 Jan 2024 "
        "effective date stayed during litigation) cleared remaining court challenges in October 2026 and follows an "
        "official 3-phase rollout: retailer outreach/education on 1 Jan 2027, complaint-based inspections on 1 Jul 2027, "
        "and routine inspections on 1 Jan 2028. Separately, 12 Clackamas County cities urged a countywide ban in "
        "Aug–Fall 2026. [80–82, 88, 89, 131, 134, 135]"
    )
    oregon_sub_pt = (
        "Oregon — Contencioso judicial encerrado em 2026 nos condados do Oregon: a Ordinance 878 do Condado de "
        "Washington (proibição abrangente sem exceções) foi confirmada pela Suprema Corte do Oregon em 07/05/2026; a "
        "Ordinance 1311 do Condado de Multnomah (vigência original de 01/01/2024 suspensa durante o litígio) teve ações "
        "encerradas em out/2026 e segue cronograma oficial em 3 fases: orientação educativa em 01/01/2027, inspeções por "
        "denúncia em 01/07/2027 e inspeções de rotina em 01/01/2028. Em ago–nov/2026, 12 cidades do Condado de Clackamas "
        "propuseram proibição condadal. [80–82, 88, 89, 131, 134, 135]"
    )

    review_reasons = {
        "BRA": (
            "2026-12-23",
            "Linked ANVISA RDC 855/2024 art. 3º [136] for outright DEF ban, separated from RDC 14/2012 STF Tema 1252 90-day Nusol conciliation suspension (16 Dec 2026) [132, 133], and documented judicial injunction scope.",
            "Vinculada a RDC Anvisa nº 855/2024, art. 3º [136] para a proibição de DEF, separada do julgamento do STF (Tema 1252, suspensão de 90 dias para conciliação no Nusol em 16/12/2026) sobre a RDC 14/2012 [132, 133], com detalhamento do alcance das liminares.",
        ),
        "USA": (
            "2026-12-23",
            "Incorporated Supreme Court of Ohio decision Columbus v. State (2026-Ohio-5102, 21 Dec 2026 remand on uniform operation of R.C. 9.681) [129] and Multnomah County Ord. 1311 3-phase 2027–2028 rollout [131, 134, 135].",
            "Incorporada a decisão da Suprema Corte de Ohio em Columbus v. State (2026-Ohio-5102, devolução à 1ª instância em 21/12/2026 sobre operação uniforme da R.C. 9.681) [129] e o cronograma em 3 fases (2027–2028) da Ordinance 1311 de Multnomah [131, 134, 135].",
        ),
        "CAN": (
            "2026-12-23",
            "Added primary TVPA §§ 5.1–5.2 and Schedule 1 item 1.2 (menthol and menthone, export exemption, manufacturer-level conduct) [137–139] and clarified federal vs provincial e-liquid rules.",
            "Adicionados os dispositivos primários do TVPA (§§ 5.1, 5.2 e Anexo 1, item 1.2 — mentol e mentona, ressalva de exportação e conduta do fabricante) [137–139] e distinção frente às regras para líquidos de cigarros eletrônicos.",
        ),
        "AUS": (
            "2026-12-23",
            "Linked primary Dept. of Health [140] and TGA TGO 110 [141] sources clarifying that menthol is banned in combustible tobacco while explicitly permitted (alongside mint and tobacco) in pharmacy-supplied therapeutic vapes.",
            "Vinculadas as fontes primárias do Dept. of Health [140] e da TGA TGO 110 [141], distinguindo a proibição de mentol em combustíveis da permissão específica de mentol, menta e tabaco em vaporizadores terapêuticos de farmácia.",
        ),
        "NLD": (
            "2026-12-23",
            "Clarified distinct edition dates for Staatscourant 2024 No. 7582 (14 March 2024 gazettal [41] vs 2025 operative commencement [74]).",
            "Documentadas as datas de edição distintas da Staatscourant 2024 nº 7582 (publicação em 14/03/2024 [41] vs vigência em 2025 [74]).",
        ),
        "HKG": (
            "2026-12-15",
            "Updated Tobacco Control Legislation (Amendment) Ordinance 2025 phased implementation and linked TACO primary legislation reference [78].",
            "Atualizada a implementação escalonada da Tobacco Control Legislation (Amendment) Ordinance 2025 e vinculada a referência primária do TACO [78].",
        ),
    }

    for j in pol["jurisdictions"]:
        iso = j["iso3"]
        if iso == "USA":
            j["update_2025_2026_summary_en"] = (
                "2025: In January 2025, the FDA withdrew its 2022 proposed product standards on menthol cigarettes and "
                "flavoured cigars; menthol cigarettes remain federally permitted.\n"
                "2026: Subnationally, the consolidated Truth Initiative (437 jurisdictions + 3 tribes), CTFK, and ANRF "
                "(147 no-exception among 336 restricted) union spans 453 named entries across 19 states/DC + 3 tribal "
                "nations (including CA AB 3218/SB 1230 Unflavored Tobacco List & Denver 2026 ban). On 21 December 2026, "
                "the Supreme Court of Ohio (Columbus v. State, 2026-Ohio-5102) overruled State v. Canton and remanded "
                "the case to the trial court to examine whether R.C. 9.681 operates uniformly statewide; in Oregon, "
                "challenges closed in May/Oct 2026 with Multnomah County phasing in across 2027–2028."
            )
            j["update_2025_2026_summary_pt"] = (
                "2025: Em janeiro de 2025, a FDA retirou as propostas de padrões federais de 2022 sobre cigarros "
                "mentolados e charutos aromatizados; cigarros mentolados seguem permitidos em nível federal.\n"
                "2026: Na esfera subnacional, a consolidação entre Truth Initiative (437 jurisdições + 3 tribos), CTFK "
                "e ANRF (147 sem exceções entre 336 com restrições) reúne 453 registros nominais em 19 estados/DC + 3 "
                "nações tribais (incluindo a Unflavored Tobacco List na CA e a proibição de Denver em 2026). Em "
                "21/12/2026, a Suprema Corte de Ohio (Columbus v. State, 2026-Ohio-5102) superou State v. Canton e "
                "devolveu o processo à primeira instância para avaliar se a R.C. 9.681 opera uniformemente no estado; "
                "no Oregon, as ações encerraram-se em maio/out de 2026, com implementação escalonada em Multnomah entre 2027 e 2028."
            )
            j["national_summary_en"] = (
                "2009: Family Smoking Prevention and Tobacco Control Act banned cigarettes with characterizing flavours "
                "other than tobacco or menthol.\n"
                "2025: In January 2025, the FDA withdrew its 2022 proposed product standards on menthol cigarettes and "
                "flavoured cigars; menthol remains federally permitted.\n"
                "2026: Extensive subnational sales restrictions apply across 19 states/DC + 3 sovereign tribal nations "
                "(453 consolidated entries); in Ohio, the Supreme Court's 21 Dec 2026 ruling (Columbus v. State, "
                "2026-Ohio-5102) remanded R.C. 9.681 preemption to the trial court to examine uniform statewide operation."
            )
            j["national_summary_pt"] = (
                "2009: A Lei Federal de Controle do Tabaco (TCA) proibiu cigarros com sabores característicos, exceto "
                "tabaco ou mentol.\n"
                "2025: Em janeiro de 2025, a FDA retirou as propostas de padrões federais de 2022 sobre cigarros "
                "mentolados e charutos aromatizados; o mentol permanece permitido em nível federal.\n"
                "2026: Amplas restrições subnacionais vigoram em 19 estados/DC + 3 nações tribais soberanas (453 "
                "registros consolidados); em Ohio, a decisão da Suprema Corte de 21/12/2026 (Columbus v. State, "
                "2026-Ohio-5102) devolveu o exame da preempção R.C. 9.681 à primeira instância quanto à operação uniforme."
            )
            j["legal_notes_en"] = (
                "2025–2026: In Ohio (City of Columbus et al. v. State of Ohio, Slip Opinion No. 2026-Ohio-5102, Case No. "
                "2025-1057, decided 21 December 2026), the Supreme Court of Ohio overruled State v. Canton, reversed the "
                "Tenth District (2025-Ohio-2408), and remanded to the trial court to determine whether state preemption "
                "R.C. 9.681 operates uniformly across the state [87, 129].\n"
                "2026: In California (Rocky Patel v. Bonta), Unflavored Tobacco List (UTL) injunctions were denied "
                "(Dec 2025 / Jan 2026) and enforcement moved forward; in Oregon, Washington County was upheld "
                "(7 May 2026) and Multnomah County cleared remaining challenges (Oct 2026; 3-phase rollout: 1 Jan 2027 "
                "education, 1 Jul 2027 complaint-based inspections, 1 Jan 2028 routine inspections) [88, 89, 130, 131, 134, 135]."
            )
            j["legal_notes_pt"] = (
                "2025–2026: Em Ohio (City of Columbus et al. v. State of Ohio, 2026-Ohio-5102, nº 2025-1057, decidido em "
                "21/12/2026), a Suprema Corte de Ohio superou State v. Canton, reformou o acórdão do 10º Distrito "
                "(2025-Ohio-2408) e devolveu o processo à primeira instância para examinar se a preempção estadual "
                "R.C. 9.681 opera uniformemente em todo o estado [87, 129].\n"
                "2026: Na Califórnia (Rocky Patel v. Bonta), liminares contra a Unflavored Tobacco List (UTL) foram "
                "negadas (dez/2025 e jan/2026); no Oregon, o Condado de Washington foi confirmado (07/05/2026) e o de "
                "Multnomah teve ações encerradas (out/2026; cronograma em 3 fases: educação em 01/01/2027, inspeções por "
                "denúncia em 01/07/2027 e rotina em 01/01/2028) [88, 89, 130, 131, 134, 135]."
            )
            j["local_litigation_note_en"] = (
                "Ohio Home Rule preemption remanded to trial court: in City of Columbus et al. v. State of Ohio "
                "(2026-Ohio-5102, Case No. 2025-1057, decided 21 Dec 2026), the Supreme Court of Ohio overruled State v. "
                "Canton, reversed the Tenth District, and remanded to the trial court to examine whether R.C. 9.681 "
                "operates uniformly across the state. Separately, in California (Rocky Patel v. Bonta), UTL preliminary "
                "injunctions were denied (Dec 2025 / Jan 2026); in Oregon, Washington County was upheld (7 May 2026) and "
                "Multnomah County cleared remaining challenges (Oct 2026; 3-phase rollout 2027–2028)."
            )
            j["local_litigation_note_pt"] = (
                "Preempção estadual de Ohio devolvida à primeira instância: em City of Columbus et al. v. State of Ohio "
                "(2026-Ohio-5102, nº 2025-1057, decidido em 21/12/2026), a Suprema Corte de Ohio superou State v. Canton, "
                "reformou o acórdão do 10º Distrito e devolveu o caso à primeira instância para examinar se a R.C. 9.681 "
                "opera uniformemente em todo o estado. Na Califórnia (Rocky Patel v. Bonta), liminares contra a UTL foram "
                "negadas (dez/2025 e jan/2026); no Oregon, Washington County foi confirmado (07/05/2026) e Multnomah "
                "encerrou ações (out/2026; implementação em 3 fases 2027–2028)."
            )
            j["subnational_entries"] = [
                ohio_sub_en if s.startswith("Ohio") else (oregon_sub_en if s.startswith("Oregon") else s)
                for s in (j.get("subnational_entries") or [])
            ]
            j["subnational_entries_pt"] = [
                ohio_sub_pt if s.startswith("Ohio") else (oregon_sub_pt if s.startswith("Oregon") else s)
                for s in (j.get("subnational_entries_pt") or [])
            ]
            for rid in (134, 135):
                if rid not in j["reference_ids"]:
                    j["reference_ids"].append(rid)

        elif iso == "CAN":
            j["menthol_note_en"] = (
                "Menthol (including l-menthol) and menthone (including l-menthone) are prohibited federally under "
                "Tobacco and Vaping Products Act (TVPA) Sections 5.1–5.2 and Schedule 1, item 1.2 (since 2017) in "
                "covered tobacco products (cigarettes, little cigars, blunt wraps, and other Schedule 1 Column 2 tobacco "
                "products), excluding products manufactured or sold for export [14, 137–139]. Federal §§ 5.1–5.2 govern "
                "manufacture and sale by manufacturers; e-cigarette liquids are regulated separately (TVPA Schedules 2–3 "
                "federally, plus provincial/territorial retail flavour bans in 6 jurisdictions) [68, 97–100]."
            )
            j["menthol_note_pt"] = (
                "Mentol (incluindo l-mentol) e mentona (incluindo l-mentona) são proibidos federalmente pelo Tobacco and "
                "Vaping Products Act (TVPA), §§ 5.1–5.2 e Anexo 1, item 1.2 (desde 2017), nos produtos de tabaco "
                "abrangidos (cigarros, cigarrilhas, blunt wraps e demais produtos de tabaco da Coluna 2 do Anexo 1), "
                "ressalvados os produtos fabricados ou vendidos para exportação [14, 137–139]. Os §§ 5.1–5.2 regulam a "
                "fabricação e a venda pelo fabricante; líquidos de cigarros eletrônicos seguem regras distintas (Anexos "
                "2–3 do TVPA na esfera federal e proibições provinciais/territoriais de venda no varejo em 6 jurisdições) [68, 97–100]."
            )
            j["national_summary_en"] = (
                "2009: Enacted functional ban on characterizing and palatability additives in cigarettes, little cigars, "
                "and blunt wraps.\n"
                "2017: Extended federal prohibition under TVPA Sections 5.1–5.2 and Schedule 1, item 1.2 to ban menthol "
                "(including l-menthol) and menthone (including l-menthone) in Schedule 1 Column 2 tobacco products "
                "(manufacture and sale by manufacturers), excluding tobacco products manufactured or sold for export [14, 137–139].\n"
                "2018: Regulated vaping liquids separately under TVPA Schedules 2–3 (prohibited health/function ingredients "
                "and youth-appealing flavour descriptors on packaging/promotion).\n"
                "2026–2028: Nationwide ban on flavours in vaping e-liquids remains under Health Canada Forward Regulatory "
                "Plan consideration, while provincial/territorial retail restrictions cover most jurisdictions [68, 97–100]."
            )
            j["national_summary_pt"] = (
                "2009: Promulgou proibição funcional de aditivos e aromatizantes em cigarros, cigarrilhas e papéis para "
                "enrolar (blunt wraps).\n"
                "2017: Estendeu a proibição federal pelos §§ 5.1–5.2 e Anexo 1, item 1.2 do TVPA para incluir mentol "
                "(incluindo l-mentol) e mentona (incluindo l-mentona) nos produtos de tabaco da Coluna 2 do Anexo 1 "
                "(fabricação e venda pelo fabricante), ressalvados os produtos fabricados ou vendidos para exportação [14, 137–139].\n"
                "2018: Regulou separadamente os líquidos de cigarros eletrônicos pelos Anexos 2–3 do TVPA (ingredientes "
                "proibidos e restrição a ilustrações/descritores de sabores atrativos a jovens nas embalagens).\n"
                "2026–2028: Banimento federal de sabores em líquidos de vapes segue em análise no Plano Regulatório da "
                "Health Canada, enquanto leis provinciais e territoriais restringem o varejo na maioria das jurisdições [68, 97–100]."
            )
            j["products_note_en"] = (
                "TVPA §§ 5.1–5.2 & Schedule 1 item 1.2 prohibit manufacturers from using or selling Schedule 1 Column 2 "
                "tobacco products containing menthol or menthone (excluding products manufactured or sold for export) [137–139]. "
                "Vaping e-liquids are governed separately (TVPA §§ 7.21–7.22 / Schedule 2 ingredients and § 30.48 / Schedule 3 "
                "flavour descriptors federally; retail non-tobacco flavour bans operate at provincial/territorial level) [68, 97–100]."
            )
            j["products_note_pt"] = (
                "Os §§ 5.1–5.2 e o Anexo 1, item 1.2 do TVPA proíbem fabricantes de utilizar ou vender produtos de tabaco "
                "da Coluna 2 do Anexo 1 contendo mentol ou mentona (ressalvados produtos fabricados ou vendidos para "
                "exportação) [137–139]. Líquidos de cigarros eletrônicos são regulados separadamente (§§ 7.21–7.22 / Anexo 2 "
                "para ingredientes e § 30.48 / Anexo 3 para descritores de sabor na esfera federal; proibições de sabores no "
                "varejo vigoram em nível provincial/territorial) [68, 97–100]."
            )
            for rid in (137, 138, 139):
                if rid not in j["reference_ids"]:
                    j["reference_ids"].append(rid)

        elif iso == "BRA":
            j["products_note_en"] = (
                "ANVISA RDC 14/2012 covers all conventional tobacco products (in force nationally, with party-specific "
                "judicial injunctions pending STF Tema 1252 / ARE 1348238) [11, 12, 126, 127, 132, 133]. Separately, "
                "ANVISA RDC 855/2024, art. 3º prohibits the manufacture, import, commercialization, distribution, storage, "
                "transport, and advertising of electronic smoking devices (e-cigarettes and HTPs) outright and is NOT "
                "subject to the STF Tema 1252 litigation [136]."
            )
            j["products_note_pt"] = (
                "A RDC Anvisa nº 14/2012 abrange todos os produtos fumígenos derivados do tabaco (em vigor nacionalmente, "
                "com liminares judiciais específicas vinculadas ao Tema 1252 / ARE 1348238 no STF) [11, 12, 126, 127, 132, 133]. "
                "Separadamente, a RDC Anvisa nº 855/2024, art. 3º proíbe integralmente a fabricação, importação, "
                "comercialização, distribuição, armazenamento, transporte e propaganda de dispositivos eletrônicos para "
                "fumar (cigarros eletrônicos e tabaco aquecido), não sendo objeto do litígio do Tema 1252 no STF [136]."
            )
            j["legal_notes_en"] = (
                "2026 (RDC 14/2012 — conventional tobacco additives): ANVISA RDC 14/2012 remains legally valid and in force "
                "nationally, while party-specific lower-court injunctions temporarily allow covered litigants to market "
                "flavoured tobacco products pending Supreme Federal Court review (STF Tema 1252 / ARE 1348238). After "
                "transfer to the in-person Plenary in May 2026, on 16 December 2026 the Plenary suspended the trial for "
                "90 days and referred the case to Nusol for a conciliation attempt [11, 12, 126, 127, 132, 133].\n"
                "2024 (RDC 855/2024, art. 3º — electronic smoking devices): Separate ANVISA resolution prohibiting "
                "electronic smoking devices (e-cigarettes and HTPs) outright; outside the scope of STF Tema 1252 [136]."
            )
            j["legal_notes_pt"] = (
                "2026 (RDC 14/2012 — aditivos em produtos de tabaco): A RDC Anvisa nº 14/2012 permanece juridicamente "
                "válida e em vigor em âmbito nacional, mas liminares judiciais individuais permitem temporariamente que "
                "empresas litigantes comercializem produtos saborizados enquanto tramita o Tema 1252 / ARE 1348238 no STF. "
                "Após remessa ao Plenário Presencial em maio de 2026, em 16/12/2026 o Plenário suspendeu o julgamento por "
                "90 dias e encaminhou o caso ao Nusol para tentativa de conciliação [11, 12, 126, 127, 132, 133].\n"
                "2024 (RDC 855/2024, art. 3º — dispositivos eletrônicos para fumar): Resolução autônoma da Anvisa que "
                "proíbe integralmente cigarros eletrônicos e tabaco aquecido, distinta e fora do escopo do Tema 1252 no STF [136]."
            )
            if 136 not in j["reference_ids"]:
                j["reference_ids"].append(136)

        elif iso == "AUS":
            j["menthol_note_en"] = (
                "Menthol is banned in combustible tobacco products (and flavour capsules/cards/filters) alongside WS-23/WS-3 "
                "coolants under 2025 enforcement [140]; by contrast, pharmacy-supplied therapeutic vaping goods under "
                "TGA TGO 110 are restricted to tobacco, mint, or menthol (menthol is specifically permitted in therapeutic "
                "vapes, while non-therapeutic retail vapes are banned outright) [141]."
            )
            j["menthol_note_pt"] = (
                "Mentol proibido em produtos de tabaco combustíveis (e em cápsulas/cartões/filtros) junto a agentes "
                "refrescantes WS-23/WS-3 desde 2025 [140]; em contraste, produtos terapêuticos de vaporização dispensados "
                "em farmácias sob a norma TGA TGO 110 são restritos a tabaco, menta ou mentol (o mentol é expressamente "
                "permitido em vaporizadores terapêuticos, enquanto vapes não terapêuticos são proibidos no varejo) [141]."
            )
            for rid in (140, 141):
                if rid not in j["reference_ids"]:
                    j["reference_ids"].append(rid)

        # Item 10 & Item 18: per-profile legal review date & change reason
        rev_date, reason_en, reason_pt = review_reasons.get(
            iso,
            (
                "2026-12-02",
                "Verified against December 2026 consolidated regulatory inventory and Oliveira da Silva & Bialous (2024) 1 July 2024 baseline.",
                "Verificado frente ao inventário regulatório consolidado de dezembro de 2026 e à linha de base de 01/07/2024 de Oliveira da Silva & Bialous (2024).",
            ),
        )
        j["last_legal_review_date"] = rev_date
        j["last_change_reason_en"] = reason_en
        j["last_change_reason_pt"] = reason_pt

        # Item 17: structured per-product regulatory_measures
        j["regulatory_measures"] = build_measures_for_jurisdiction(j)

    # Recompute live metadata counts from jurisdictions
    jurs = pol["jurisdictions"]
    meta["total_mapped_jurisdictions"] = len(jurs)
    meta["in_force_count"] = sum(1 for x in jurs if x["status"] in ("in_force", "in_force_litigation"))
    meta["in_force_uncontested_count"] = sum(1 for x in jurs if x["status"] == "in_force")
    meta["in_force_litigation_count"] = sum(1 for x in jurs if x["status"] == "in_force_litigation")
    meta["enacted_not_operative_count"] = sum(1 for x in jurs if x["status"] == "enacted_not_operative")
    meta["reversed_count"] = sum(1 for x in jurs if x["status"] == "reversed")
    meta["menthol_banned_count"] = sum(1 for x in jurs if x.get("menthol_status") == "banned")
    meta["updated_2025_2026_count"] = sum(1 for x in jurs if x.get("has_2025_2026_update"))

    path.write_text(json.dumps(pol, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return pol


if __name__ == "__main__":
    refs = update_references()
    us = update_us_local()
    pol = update_policies(len(refs))
    print(
        f"Phase 1 data updated OK: refs={len(refs)}, "
        f"us_local={len(us['local_jurisdictions'])}, "
        f"jurisdictions={len(pol['jurisdictions'])}, "
        f"in_force={pol['metadata']['in_force_count']}"
    )
