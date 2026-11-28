# Global Observatory on Additives in Tobacco and Nicotine Products

Interactive cartographic web platform and **20-language regulatory monitoring system** tracking tobacco and nicotine product additive, flavour, and menthol regulations worldwide.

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
  - High-contrast colourblind-accessible palette with 45° diagonal SVG hatching for **in-force laws under litigation** (e.g., Brazil, Latvia) and **enacted laws not yet operative** (e.g., China (Hong Kong), Norway).
  - High-resolution **PNG (3200×1800)** and vector **SVG (1600×900)** export directly from the map toolbar.
- **Consolidated Global Policy Inventory (63 Jurisdictions)**:
  - Covers EU-27, GCC-6, individual countries, and **China (Hong Kong)** (ordered immediately after China across lists).
  - **Subnational Explorer**: USA (17 states/DC + 239 named local rows), Canada (10 provinces + 3 territories = 13), and Australia (6 states + 2 territories = 8).
- **20-Language Regulatory Radar (2025+)**:
  - Automated multilingual Google News RSS scouts across 20 languages (`en`, `zh`, `hi`, `es`, `fr`, `ar`, `bn`, `pt`, `ru`, `ur`, `id`, `de`, `ja`, `sw`, `tr`, `vi`, `ko`, `it`, `fa`, `th`), automatic headline translation to English, 2024 taxonomy classification, and a deduplicated Monitoring Watchlist (New Jurisdictions & Potential Legislative Changes).
- **Bilingual Interface (`EN` default / `PT`)**: Full English and Brazilian Portuguese (PT-BR) UI, searchable References modal (103 legislative/documentary references + 10 further-reading papers), and interactive CSV/JSON exports.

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
