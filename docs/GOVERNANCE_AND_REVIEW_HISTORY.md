# Editorial Governance, Classification Rules & Review History

*Global Observatory on Additives in Tobacco and Nicotine Products — Version `v2026.12.23`*

## 1. Reviewers & Human-in-the-Loop Curation
- **Lead Curator & Scientific Reviewer:** André Luiz Oliveira da Silva, Ph.D. (`andre.sp.ensp@gmail.com`, ORCID: `0000-0003-4768-959X`).
- **Role of Automated Agents:** The 20-language Regulatory Radar and US Subnational Monitor operate strictly as automated discovery and triage layers. Automated news items never modify normative profiles (`web/data/policies.json` or `web/data/us_local.json`) without human legal verification against a primary source.

## 2. Source Selection Hierarchy
1. **Primary Official Sources (required for normative rules):** Official gazettes, consolidated statutory codes, ministerial regulations, technical standards (e.g., ANVISA RDCs, Canada TVPA, EU TPD, TGA TGO 110, Multnomah County Ordinance 1311), and official court slip opinions/dockets (e.g., Supreme Court of Ohio `2026-Ohio-5102`, STF ARE 1348238 / Tema 1252).
2. **Secondary Institutional & Legal Trackers (cross-checking & rollout tracking):** WHO/FCTC reports, Truth Initiative Flavored Tobacco Policy Tracker, Campaign for Tobacco-Free Kids (CTFK), American Nonsmokers' Rights Foundation (ANRF), Public Health Law Center (PHLC), Non-Smokers' Rights Association (NSRA), and Cancer Council Victoria (*Tobacco in Australia*).
3. **Media Signals (Radar only):** Multilingual news articles are displayed exclusively in the Regulatory Radar with an explicit verification-stage badge until corroborated by a primary act.

## 3. Resolving Discrepancies Across Sources
- Primary statutory texts and binding appellate/supreme court rulings prevail over secondary trackers and press summaries.
- **Orthogonal Status Separation:** Substantive rule scope (e.g., ANRF's 147 no-exception ordinances) is recorded separately from legal validity (`in_force`, `enacted_not_operative`, `reversed`), enforcement phase (e.g., Multnomah County's 3-phase 2027–2028 rollout: retailer education vs complaint-based vs routine inspections), and active litigation (e.g., Brazil RDC 14/2012 injunctions; Ohio `2026-Ohio-5102` remand; Hawaii County trigger-law preemption).

## 4. Category Overlap & Coverage Boundaries
- The five Oliveira da Silva & Bialous (2024) categories (**Packaging & Labelling**, **Sales Ban**, **Product Design: Functional**, **Sensorial**, and **Health Concerns**) are complementary and non-mutually exclusive. Map colouring reflects the broadest active layer, while Country Drawers, Directory columns, and `regulatory_measures` detail each category and product-level rule individually.
- **Coverage:** 61 WHO Member States (counted in the WHO regional breakdown) + 2 non-sovereign territories shown separately (**Bermuda** and **China - Hong Kong**) = **63 mapped additive-policy profiles**, plus Subnational Explorers for the USA (453 entries), Canada (13 provinces/territories), and Australia (8 states/territories).
- **Exclusions:** Countries whose sole tobacco/nicotine restriction is an outright device/category ban with no additive, flavour, or menthol standard on permitted tobacco products (e.g., Vietnam's Resolution 173/2024/QH15 banning ENDS/HTPs) are documented on the watchlist/triage log rather than counted among additive-policy profiles.

## 5. How to Report a Correction or Submit Legislation
- Open an issue at <https://github.com/Androidvx/tobacco-additives-observatory/issues> or send an email to `andre.sp.ensp@gmail.com` including: (1) jurisdiction and governance level, (2) direct link to the primary official act or judicial decision, (3) specific legal provision and product scope, and (4) effective date.

## 6. Licensing & Material Adapted from WHO Publications (WHO TRS 1066 / Davis et al., 2025)
- **Original Observatory Data, Profiles & Texts:** Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), except where otherwise indicated.
- **Platform & Agent Source Code:** Licensed under the [MIT License](../LICENSE).
- **Material Adapted from WHO Publications (WHO Technical Report Series No. 1066, 2025 — Chapter 3, Table 3.3, Davis et al., 2025):** Comparative advantages/disadvantages adapted from *Davis D, Li W, Oliveira da Silva AL, Krishnan-Sarin S. Flavours in tobacco and nicotine products: new developments, implications and regulation. In: WHO Study Group on Tobacco Product Regulation. Report on the scientific basis of tobacco product regulation: tenth report of a WHO study group. Geneva: World Health Organization. 2025. WHO Technical Report Series No. 1066. Chapter 3. p. 63–110* (<https://www.who.int/publications/i/item/9789240117488>) remain subject to WHO's [CC BY-NC-SA 3.0 IGO](https://creativecommons.org/licenses/by-nc-sa/3.0/igo/) licence for the original work, and this adaptation/translation is licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). WHO is not responsible for the content or accuracy of any adaptation or translation.
- See full provenance analysis in [`docs/SCIENTIFIC_ATTRIBUTION_AND_LICENSING_AUDIT.md`](SCIENTIFIC_ATTRIBUTION_AND_LICENSING_AUDIT.md).

## 7. Revision Changelog & Stable Versions
- **`2024-07-01` (Original Article Baseline):** Empirical table cutoff for Oliveira da Silva & Bialous, *Tobacco Control* (data collected Aug 2021 – 1 Jul 2024; published online `2024-10-14`, `doi:10.1136/tc-2024-058622`).
- **`2026-11-27`:** Original public launch of the interactive Global Observatory.
- **`2026-12-02`:** Consolidated global dataset baseline (61 WHO Member States + 2 territories + 453 US subnational entries).
- **`2026-12-15`:** China - Hong Kong Ordinance 2025 phased timeline & TACO primary source update.
- **`v2026.12.23` (`2026-12-23`):** Comprehensive 18-item methodological, legal, and UI audit:
  - Fixed ANRF PDF parser (`147` no-exception of `336` restricted municipalities as of 1 Jul 2026, with parse-error count preservation);
  - Incorporated Ohio Supreme Court `Columbus v. State` (`2026-Ohio-5102`, 21 Dec 2026 remand on uniform operation of R.C. 9.681);
  - Separated Multnomah County Ordinance 1311 3-phase rollout (`2027-01-01` education, `2027-07-01` complaint-based, `2028-01-01` routine);
  - Added structured per-product `regulatory_measures` across all 63 profiles and product-level Menthol+Product filtering/warnings (distinguishing Australia's combustible menthol ban from TGA TGO 110 therapeutic vape menthol allowance);
  - Harmonized `in_force` (`60` active = `59` uncontested + `1` under national litigation) across KPIs, Map, and Directory;
  - Updated Canada federal scope (`TVPA §§ 5.1–5.2` & `Schedule 1 item 1.2`, export carve-out, e-liquid distinction) and linked Brazil `ANVISA RDC 855/2024 art. 3º` separately from `RDC 14/2012` STF Tema 1252;
  - Unified Map & Directory search, updated export manifests (JSON/CSV/PDF), fixed Radar crime-blotter filtering & verification badges, fixed US monitor PR forwarding (`agents/us_subnational_pr_sync.py`), fixed homepage reference links (`97–103, 129, 131`), documented distinct edition dates (`41/74, 63/81, 88/135`), and completed triage of all 15 proposals from PR #2 (`web/data/proposal_triage_2026.json`).
- **`2026-12-25` (Scientific Attribution, Component Licensing & Textual Consistency Update):**
  - Corrected Chapter 3 authorship of *WHO Technical Report Series No. 1066 (2025)* across the entire site, bibliography (`Ref. 96`), data scripts, and docs to **Davis D, Li W, Oliveira da Silva AL, Krishnan-Sarin S** (`Davis et al., 2025`), replacing all incorrect `El-Hellani et al.` attributions;
  - Added **Scientific background and authorship / Fundamentação científica e autoria** and component-based **Licensing / Licenciamento** sections (`CC BY 4.0`, `MIT License`, and localized WHO Table 3.3 `CC BY-NC-SA 3.0 IGO` → adaptation `CC BY-NC-SA 4.0`), simplified the site footer, and aligned Directory export metadata;
  - Removed *Inventory cutoff / Corte do inventário* labels across drawers, modals, and exports, unifying site temporal display into a single general **Updated on / Atualizado em** indicator;
  - Mapped raw `regulatory_measures` enum codes in Country Drawers to human-readable bilingual labels (EN & PT), standardized PT terminology for *Health Concerns* to **Preocupações com a Saúde**, standardized Hong Kong naming to **China - Hong Kong**, cleaned tracking parameters from Ref. `22`, clarified Australian Refs. `119`/`140`, removed redundant inline bracket citations from Multnomah County (*Scope & Notes*), and localized Further Reading labels and Radar watchlist buttons.
