# Global Observatory on Additives in Tobacco and Nicotine Products
*Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina*

Plataforma cartográfica interativa (pronta para publicação online estática no GitHub Pages) e sistema multiagente nas **20 principais línguas do mundo** para monitoramento contínuo de políticas regulatórias sobre aditivos, aromatizantes e mentol em produtos de tabaco e produtos de nicotina.

## Autor

- **André Luiz Oliveira da Silva, Ph.D.**
- E-mail: `andre.sp.ensp@gmail.com`
- Lattes (CNPq): https://busca-cv-lattes.cnpq.br/curriculo/7731852479658556
- ORCID iD: https://orcid.org/0000-0003-4768-959X

## Base Científica, Contagens Atuais e Fontes Autoritativas

1. **Edição atual do observatório (`v2026.12.23` · atualizado em: `2026-12-25`):**
   - **63 perfis mapeados** — compostos por **61 Estados-Membros da OMS** (contabilizados na tabela de cobertura regional da OMS) + **2 territórios não soberanos listados separadamente** (**Bermudas** e **China - Hong Kong**), incluindo expansão dos 27 membros da UE e 6 membros do GCC.
   - **Situação jurídica (63 perfis):** **60** com regras em vigor (**59** sem litígio nacional + **1** em vigor sob litígio nacional/liminares: Brasil), **2** promulgadas ainda não vigentes (China - Hong Kong; Noruega) e **1** revogada (Irã).
   - **Explorador Subnacional:** EUA (**20** grupos estaduais/distritais/tribais + **453** registros nominais cruzando Truth Initiative 437 + 3 tribos, CTFK e ANRF [147 municípios sem exceções entre 336 com restrições em 01/07/2026]); Canadá (**10** províncias + **3** territórios = 13); Austrália (**6** estados + **2** territórios = 8).
   - **Referências e Radar:** **141 referências legislativas e documentais** (`web/data/references.json`) e **341 sinais de mídia em triagem** no Radar Regulatório (**20** idiomas configurados; **18** idiomas com itens retornados nesta edição). Todos os totais podem ser auditados via `python scripts/sync_and_validate_counts.py`.
2. **Linha de base do artigo original de 2024 (`Taxonomia (Oliveira da Silva & Bialous, 2024)`):** Oliveira da Silva AL, Bialous S. *Global landscape of nicotine and tobacco products additives policies*. Tobacco Control 2024;0:1–6 (`doi:10.1136/tc-2024-058622`; PMID: `39401890`; PMCID: `PMC12116206`). Define as 3 categorias principais (*Packaging & Labelling*, *Sales Bans*, *Product Design*: Funcional, Sensorial e Preocupações com a Saúde) e fundamenta a arquitetura de busca multilíngue. As tabelas publicadas no artigo utilizam data de corte empírica de **01/07/2024** (`original_article_baseline: "2024-07-01"`, coleta de agosto de 2021 a julho de 2024), com publicação online *ahead of print* em **14/10/2024** (`original_article_published_online: "2024-10-14"` — corrigindo menção anterior a `2024-10-04`, referente a marco pré-publicação do manuscrito). Os totais da linha de base de 2024 são mantidos separados das contagens correntes da edição de dezembro de 2026.
3. **Relatório Técnico OMS 1066 e Governança:** Davis D, Li W, Oliveira da Silva AL, Krishnan-Sarin S. *Flavours in tobacco and nicotine products: new developments, implications and regulation*. In: WHO Study Group on Tobacco Product Regulation. *Report on the scientific basis of tobacco product regulation: tenth report of a WHO study group*. Geneva: World Health Organization. 2025. WHO Technical Report Series No. 1066. Chapter 3. p. 63–110 (<https://www.who.int/publications/i/item/9789240117488>; licença da obra original: **CC BY-NC-SA 3.0 IGO**). O material adaptado de publicações da OMS (Tabela 3.3, exibida na seção *Regulatory Framework*) mantém atribuição localizada e licença de adaptação **CC BY-NC-SA 4.0**. Veja regras de classificação, hierarquia de fontes, registro de triagem da PR #2 e histórico de revisões em [`docs/GOVERNANCE_AND_REVIEW_HISTORY.md`](docs/GOVERNANCE_AND_REVIEW_HISTORY.md) e a auditoria de autoria/licenciamento em [`docs/SCIENTIFIC_ATTRIBUTION_AND_LICENSING_AUDIT.md`](docs/SCIENTIFIC_ATTRIBUTION_AND_LICENSING_AUDIT.md).

## Principais Recursos da Aplicação Web

- **Motor Cartográfico D3-Geo (`Equal Earth` / `Natural Earth` 50m):**
  - Malha Natural Earth 50m (`web/data/world.geojson`, sem a Antártica para enquadramento limpo).
  - Paleta de alto contraste acessível a daltonismo com dois padrões distintos de hachura SVG (sem cor na legenda do Perfil Regulatório): listras diagonais a 45° para *"Litigation / Injunctions"* (ex.: Brasil; Letônia atualizada para *In force* após decisão do Tribunal Constitucional) e listras horizontais para *"Enacted, not yet operative"* (ex.: China - Hong Kong, Noruega).
  - Legenda interativa no *Regulatory Profile* (incluindo filtros clicáveis sem cor para `enacted_not_operative` e `in_force_litigation`) e legenda posicionada abaixo do mapa em telas móveis (`<= 768px`).
  - Exportação cartográfica em **PNG (3200×1800)** e **SVG vetorial (1600×900)** direto da barra do mapa, botão **Reset Zoom** (*Redefinir zoom*) abaixo de `PNG ↓`, botão **"Cite this" / "Como citar"** no canto inferior esquerdo do mapa (no lugar do texto de atribuição) e na janela **Sobre / About** (ao lado de **Referências**), exibindo a data original de publicação, a data geral de atualização (*Atualizado em / Updated on*) e 8 formatos prontos (APA, Vancouver, AMA, Chicago, MLA, IEEE, ABNT e BibTeX) com cópia em 1 clique, além de rodapé discreto com rastreabilidade temporal e link para detalhes do licenciamento.
- **Interface Bilíngue (`EN` padrão / `PT-BR`):** Alternância completa inglês/português brasileiro, etiquetas detalhadas do **Status do Mentol** (`47` proibições nacionais/por bloco e distinção específica para Austrália, Brasil, China, Dinamarca, EUA, Finlândia, China - Hong Kong, Noruega, Países Baixos e Irã), tabela dinâmica de **Cobertura por Região da OMS**, modal pesquisável de Referências (`141` referências + `10` leituras complementares), Diretório com caixas de seleção individual e **"Todos / All"** para download completo em **PDF, CSV e JSON** (incluindo todas as informações da gaveta, referências bibliográficas, data do download e recomendação de atualização periódica) e Explorador Subnacional (EUA, Canadá, Austrália).
- **Envio de Erros ou Atualizações Regulatórias (`#report-modal`):** Botão dedicado no cabeçalho para envio direto via formulário (FormSubmit AJAX para `androidvx@gmail.com`), sem abrir o cliente de e-mail do usuário.
- **Radar Regulatório em 20 Línguas + Busca Dirigida nos 63 Países (2025+):** Agentes Google News RSS em 20 idiomas (`en`, `zh`, `hi`, `es`, `fr`, `ar`, `bn`, `pt`, `ru`, `ur`, `id`, `de`, `ja`, `sw`, `tr`, `vi`, `ko`, `it`, `fa`, `th`) combinados com agentes dirigidos para todas as **63 jurisdições mapeadas** (`agents/country_scouts.py`) e **histórico acumulado deduplicado** em `web/data/news_updates.json`. Inclui tradução automática para o inglês, classificação pela Taxonomia de 2024 (modo léxico multilíngue ou Gemini `gemini-2.5-flash` via `GEMINI_API_KEY`), Watchlist deduplicada e gerador semanal de **Pull Requests de revisão humana** (`agents/profile_updater.py` + `.github/workflows/propose_profile_updates.yml`) antes de alterar `policies.json`.
- **Agente Subnacional dos EUA + Notificador Semanal por E-mail (segundas-feiras):**
  - `06:00 UTC` (`update_radar.yml`): Radar Global de Notícias (`agents/orchestrator.py`).
  - `06:15 UTC` (`us_subnational_monitor.yml`): Agente Subnacional dos EUA (`agents/us_subnational_agent.py`) verifica os 4 rastreadores oficiais (**Truth Initiative**, **CTFK**, **ANRF**, **PHLC**) e buscas dirigidas estaduais/municipais/litígios, abrindo PR de revisão quando há alterações em bases oficiais ou novos municípios.
  - `06:30 UTC` (`propose_profile_updates.yml`): Agente de Propostas para Diretório/Gavetas (`agents/profile_updater.py`).
  - `06:45 UTC` (`weekly_email_digest.yml`): Notificador Consolidado por E-mail (`agents/email_notifier.py`) envia relatório semanal toda segunda-feira para `androidvx@gmail.com` informando as atualizações encontradas (ou a ausência de novas atualizações) pelos agentes de notícias e pelo agente subnacional dos EUA. Para ativar o envio automático no GitHub Actions, adicione o segredo `SMTP_PASSWORD` (Senha de App do Gmail) ou `RESEND_API_KEY` em **Settings → Secrets and variables → Actions**.

## Estrutura do Projeto

- `scripts/build_dataset.py` — Script local que processa `Global_Tobacco_Additives_Policies_Consolidated_2026.docx` e gera os arquivos estáticos em `web/data/` (`policies.json`, `us_local.json`, `references.json`, `world.geojson`).
- `agents/` — Sistema multiagente nas 20 línguas (`languages_config.py`, `language_agents.py`, `translator.py`, `taxonomy_2024.py`, `classifier_agent.py`, `orchestrator.py`) e arquivos gerados em `agents/output/` (`regulatory_radar_latest.md`, `translation_cache.json`).
- `web/` — Aplicação web estática (`index.html`, `styles.css`, `app.js`, `.nojekyll` e `data/*.json` / `data/world.geojson`) pronta para GitHub Pages.
- `serve.py` — Servidor HTTP local para visualização imediata.
- `.github/workflows/update_radar.yml` — Workflow do GitHub Actions para deploy no GitHub Pages a cada `push` na `main` e atualização semanal automática do Radar (segundas-feiras às 06:00 UTC) ou manual (`workflow_dispatch`).
- `github_deploy/` — Espelho limpo versionado no Git (conectado a `Androidvx/tobacco-additives-observatory`) contendo apenas os arquivos de publicação (`web/`, `agents/`, `.github/`, `serve.py`, `requirements.txt`, `README.md`, `PASSO_A_PASSO_GITHUB.md` e `.gitignore`).
- `Tutorial_Publicacao_GitHub_Observatorio.pdf` — Guia local em PDF (A4) com o passo a passo de publicação no GitHub Pages.

## Como Executar Localmente

```bash
# 1. (Opcional) Reconstruir a base a partir do DOCX
python scripts/build_dataset.py

# 2. Atualizar o Radar de notícias nas 20 línguas
python -m agents.orchestrator --max-per-lang 6

# (Opcional) Com tradução e classificação via Gemini LLM (gemini-2.5-flash):
# set GEMINI_API_KEY=sua_chave
# python -m agents.orchestrator --max-per-lang 8 --use-llm

# 3. Iniciar o site interativo localmente
python serve.py --port 8080
# Acesse: http://127.0.0.1:8080/
```

## Publicação Online (GitHub Pages)

- **Site publicado:** https://androidvx.github.io/tobacco-additives-observatory/
- **Repositório de publicação:** mantido em `github_deploy/` com deploy automático via `.github/workflows/update_radar.yml` (sem etapa de build obrigatória). Consulte [`github_deploy/PASSO_A_PASSO_GITHUB.md`](github_deploy/PASSO_A_PASSO_GITHUB.md) ou [`Tutorial_Publicacao_GitHub_Observatorio.pdf`](Tutorial_Publicacao_GitHub_Observatorio.pdf).

## Licença

Este repositório adota licenciamento por componente detalhado em [`LICENSE`](LICENSE):
- **Código-fonte** (`agents/*.py`, `scripts/*.py`, `web/*.{html,css,js}`, `serve.py`, `.github/workflows/*.yml`): **MIT License** (Copyright © 2026 André Luiz Oliveira da Silva).
- **Dados e conteúdo originais** (`web/data/*.json`, `README.md`, documentação e relatórios exportados, salvo indicação em contrário): **Creative Commons Attribution 4.0 International (CC BY 4.0)**, com citação recomendada ao observatório e à base metodológica de Oliveira da Silva & Bialous (*Tobacco Control*, 2024).
- **Material adaptado de publicações da OMS** (Tabela 3.3 do Capítulo 3 do *WHO Technical Report Series No. 1066*, Davis et al., 2025, exibida na aba *Regulatory Framework*): sujeito à licença **CC BY-NC-SA 3.0 IGO** na obra original e licenciado como adaptação sob **CC BY-NC-SA 4.0**. A OMS não se responsabiliza pelo conteúdo ou exatidão desta adaptação ou tradução.
