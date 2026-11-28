# Global Observatory on Additives in Tobacco and Nicotine Products

**Live site:** https://androidvx.github.io/tobacco-additives-observatory/

Interactive cartographic web platform and **20-language regulatory monitoring system** tracking additive, flavour, and menthol regulations in tobacco and nicotine products worldwide.

## Author

- **André Luiz Oliveira da Silva, Ph.D.**
- Email: `andre.sp.ensp@gmail.com`
- Lattes (CNPq): https://lattes.cnpq.br/773185247965855
- ORCID iD: https://orcid.org/0000-0003-4768-959X

## Methodological Basis

This map is based on the data, nomenclature, and classification presented in:

> Oliveira da Silva AL, Bialous S. Global landscape of nicotine and tobacco products additives policies. *Tob Control.* 2024 Oct 14:tc-2024-058622. doi: [10.1136/tc-2024-058622](https://doi.org/10.1136/tc-2024-058622). PMID: [39401890](https://pubmed.ncbi.nlm.nih.gov/39401890/); PMCID: [PMC12116206](https://pmc.ncbi.nlm.nih.gov/articles/PMC12116206/).

## Key Features

- **Cartographic D3-Geo Engine (`Equal Earth` / `Natural Earth`)**:
  - Natural Earth **50m** coastline resolution (`world.geojson`, Antarctica excluded for clean thematic framing).
  - High-contrast colourblind-accessible palette with two distinct SVG hatching overlays (rendered as colourless overlay swatches in the Regulatory Profile legend, both clickable to isolate): **45° diagonal stripes** for **`Litigation / Injunctions`** (Brazil, Latvia) and **horizontal stripes** for **`Enacted, not yet operative`** (China (Hong Kong), Norway), plus responsive legend positioned below the map on mobile (`<= 768px`).
  - High-resolution **PNG (3200×1800)** and vector **SVG (1600×900)** export directly from the map toolbar, a **Reset Zoom** button below `PNG ↓`, and a bilingual **"Cite this" / "Como citar"** modal (APA 7th, Vancouver, AMA 11th, Chicago 17th, MLA 9th, IEEE, and BibTeX with 1-click copy).
- **Consolidated Global Policy Inventory (63 Jurisdictions)**:
  - Covers EU-27, GCC-6, individual countries, and **China (Hong Kong)** (ordered immediately after China across lists), with harmonized **Menthol** status badges (47 national/bloc bans plus explicit badges for Australia, China, USA, China (Hong Kong), Norway, and Iran) and a dynamically recalculated **Coverage by WHO Region** table.
  - **Subnational Explorer**: USA (17 states/DC + 239 named local rows), Canada (10 provinces + 3 territories = 13), and Australia (6 states + 2 territories = 8).
- **20-Language + 63-Jurisdiction Regulatory Radar (2025+)**:
  - Automated multilingual Google News RSS scouts across 20 languages (`en`, `zh`, `hi`, `es`, `fr`, `ar`, `bn`, `pt`, `ru`, `ur`, `id`, `de`, `ja`, `sw`, `tr`, `vi`, `ko`, `it`, `fa`, `th`) combined with **country-targeted scouts for all 63 mapped jurisdictions** (`agents/country_scouts.py`) and deduplicated accumulated history in `web/data/news_updates.json`. Includes automatic headline translation to English, 2024 taxonomy classification (multilingual lexicon or optional Gemini `gemini-2.5-flash` via `GEMINI_API_KEY`), a deduplicated Monitoring Watchlist, and a weekly **Human-in-the-Loop Pull Request workflow** (`agents/profile_updater.py` + `.github/workflows/propose_profile_updates.yml`) to review profile updates before merging into `policies.json`.
- **Bilingual Interface (`EN` default / `PT`)**: Full English and Brazilian Portuguese (PT-BR) UI, built-in **Report Error / Update** form modal (delivered directly via FormSubmit AJAX), searchable References modal (103 legislative/documentary references + 10 further-reading papers), and interactive CSV/JSON exports.

## Repository Structure

- `web/` — Static web application (`index.html`, `styles.css`, `app.js`, `data/*.json`, `data/world.geojson`) ready for GitHub Pages.
- `agents/` — 20-language Regulatory Radar Python modules and outputs (`news_updates.json`, `regulatory_radar_latest.md`, `translation_cache.json`).
- `.github/workflows/update_radar.yml` — GitHub Actions workflow that deploys `web/` to GitHub Pages on every push to `main`, and runs the 20-language radar update + redeploy weekly (Mondays at 06:00 UTC) or manually via `workflow_dispatch`.
- `serve.py` — Optional local HTTP server (`python serve.py --port 8080`).

## Local Preview

```bash
python serve.py --port 8080
# Open http://127.0.0.1:8080/
```

## Online Deployment (GitHub Pages)

See [`PASSO_A_PASSO_GITHUB.md`](PASSO_A_PASSO_GITHUB.md) for the complete deployment instructions.
