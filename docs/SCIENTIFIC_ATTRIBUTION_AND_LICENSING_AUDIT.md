# Auditoria de Atribuição Científica, Autoria e Licenciamento

*Global Observatory on Additives in Tobacco and Nicotine Products*  
**Data da auditoria:** 25 de dezembro de 2026  
**Escopo:** Raiz do workspace local (sem publicação em produção / sem `git push` para `origin main`).

---

## 1. Arquivos modificados

| Arquivo | Alteração principal |
| :--- | :--- |
| `web/data/references.json` | Referência `96` corrigida para **Davis D, Li W, Oliveira da Silva AL, Krishnan-Sarin S** (WHO TRS No. 1066, Cap. 3, p. 63–110, 2025; `CC BY-NC-SA 3.0 IGO`). |
| `web/data/policies.json` | Entrada `metadata.framework.sources` (`id: who_2025`) atualizada de `El-Hellani A et al.` para `Davis D, Li W, Oliveira da Silva AL, Krishnan-Sarin S... Chapter 3, p. 63–110`. |
| `scripts/apply_phase1_data_updates.py` | Referência `96` e metadado `who_2025` atualizados para `Davis et al., 2025`. |
| `tests/verify_audit_2026_12_23.py` | Asserção da governança atualizada de `"El-Hellani"` para `"Davis et al."`. |
| `web/index.html` | Adicionadas as subseções `#about-scientific-background` e `#about-licensing-section` (antes de `Methodological Basis`), destacadas as duas referências principais com links cruzados (`#about-ref-2024` e `#about-ref-who2025`), atualizado o fallback de `fw_t33_note` e incrementado o cache-buster para `app.js?v=20261225a`. |
| `web/app.js` | Inseridos textos EN/PT exatos de **Scientific background and authorship / Fundamentação científica e autoria** e **Licensing / Licenciamento**; substituída a terminologia *Third-party adapted content* / *Conteúdo adaptado de terceiros* por *Material adapted from WHO publications* / *Material adaptado de publicações da OMS*; atualizada atribuição localizada `fw_t33_note` (com licença da obra original `CC BY-NC-SA 3.0 IGO`, licença da adaptação `CC BY-NC-SA 4.0`, modificações e aviso de não responsabilização da OMS); simplificado o rodapé (`Original content: CC BY 4.0 · Source code: MIT · Licensing details` / `Conteúdo original: CC BY 4.0 · Código-fonte: MIT · Detalhes do licenciamento`) com link interativo para a seção de licenciamento; ajustados metadados de exportação (`buildExportPayload`) para **CC BY 4.0** (dados) e **MIT** (código) sem acoplar a licença da OMS; corrigido o quadro de Governança (`renderFramework`). |
| `README.md` | Corrigida atribuição para `Davis et al., 2025`, removida duplicação textual pré-existente no item 3, detalhado licenciamento por componente e incluído link para este relatório. |
| `LICENSE` | Adicionada Seção 3 esclarecendo a exceção localizada para material adaptado do capítulo 3 / Tabela 3.3 do WHO TRS No. 1066 (`Davis et al., 2025`, `CC BY-NC-SA 3.0 IGO` / adaptação `CC BY-NC-SA 4.0`). |
| `docs/GOVERNANCE_AND_REVIEW_HISTORY.md` | Atualizada Seção 6 (`Davis et al., 2025`, terminologia `Material Adapted from WHO Publications`, licença de adaptação `CC BY-NC-SA 4.0` e referência a este relatório). |
| `docs/SCIENTIFIC_ATTRIBUTION_AND_LICENSING_AUDIT.md` | Criado este relatório completo de auditoria. |

---

## 2. Erros de autoria encontrados

Foi identificado erro sistemático de atribuição do **Capítulo 3 do WHO Technical Report Series No. 1066 (2025)** a `El-Hellani et al., 2025` / `El-Hellani A et al.` em:

- `web/data/references.json` (Referência `96`)
- `web/data/policies.json` (`metadata.framework.sources` id `who_2025`)
- `web/app.js` (`fw_t33_note` PT e EN, `buildExportPayload` PT e EN, `about-license-list` PT e EN, quadro de Governança PT e EN)
- `README.md` (seção de fontes autoritativas)
- `docs/GOVERNANCE_AND_REVIEW_HISTORY.md` (Seção 6)
- `scripts/apply_phase1_data_updates.py` (gerador de dados)
- `tests/verify_audit_2026_12_23.py` (teste automatizado)

**Causa raiz confirmada na fonte primária:** Na cópia PDF do relatório (`2025 - (C2) - WHO Study group WHO technical Report 1066_Cap 3.pdf`), a página 63 identifica explicitamente os autores do capítulo como **Danielle Davis, Wei Li, Andre Luiz Oliveira da Silva e Suchitra Krishnan-Sarin**. Na página 93, a **Tabela 3.3** traz uma nota de rodapé interna indicando *"Reproduced from El-Hellani et al. (1)"*, que havia sido equivocadamente copiada como autoria do capítulo inteiro.

---

## 3. Correções realizadas

- Substituídas todas as atribuições incorretas do Capítulo 3 / Tabelas 3.2 e 3.3 de `El-Hellani et al.` para **`Davis et al., 2025`** com citação bibliográfica completa:
  > Davis D, Li W, Oliveira da Silva AL, Krishnan-Sarin S. Flavours in tobacco and nicotine products: new developments, implications and regulation. In: WHO Study Group on Tobacco Product Regulation. Report on the scientific basis of tobacco product regulation: tenth report of a WHO study group. Geneva: World Health Organization. 2025. WHO Technical Report Series No. 1066. Chapter 3. p. 63–110.
- Mantido link oficial da OMS verificado como ativo (`HTTP 200`): `https://www.who.int/publications/i/item/9789240117488`.
- Substituídas as expressões **"Third-party adapted content"** / **"Conteúdo adaptado de terceiros"** por **"Material adapted from WHO publications"** / **"Material adaptado de publicações da OMS"**.
- Criada subseção **Scientific background and authorship / Fundamentação científica e autoria** antes de **Licensing / Licenciamento** no modal About/Sobre (em EN e PT), seguindo exatamente os textos aprovados e destacando as duas publicações fundamentais com links cruzados.
- Simplificado o rodapé para `Original content: CC BY 4.0 · Source code: MIT · Licensing details` (EN) e `Conteúdo original: CC BY 4.0 · Código-fonte: MIT · Detalhes do licenciamento` (PT), direcionando para `#about-licensing-section`.
- Corrigidos os metadados de exportação (`buildExportPayload` em CSV/JSON/PDF) para informar **CC BY 4.0** (dados originais) e **MIT License** (código-fonte), sem acoplar `CC BY-NC-SA 3.0 IGO` às exportações do Diretório que não contêm a Tabela 3.3 da OMS.

---

## 4. Comparação entre o conteúdo original e as tabelas da OMS

Foram inspecionados os arquivos-fonte do projeto:

1. `2024 - (F3) Global landscape of nicotine and tobacco products additives policies_full.pdf` (`Oliveira da Silva AL, Bialous S. Tob Control 2024;0:1–6. doi:10.1136/tc-2024-058622`).
2. `2025 - (C2) - WHO Study group WHO technical Report 1066_Cap 3.pdf` (Cap. 3, p. 63–110; Tabela 3.3 na p. 93).
3. `Tab 3_2.pdf` (recorte da Tabela 3.2, p. 88 do TRS 1066).
4. `web/data/policies.json`, `web/data/references.json`, `web/data/us_local.json` e `scripts/apply_phase1_data_updates.py`.

Classificação de procedência por componente (categorias A–E):

| Componente | Categoria | Evidência / Justificativa |
| :--- | :---: | :--- |
| Código-fonte da aplicação web, agentes multilíngues e scripts (`web/*.{html,css,js}`, `agents/*.py`, `scripts/*.py`) | **A** | Desenvolvimento original do Observatório. |
| Perfis regulatórios das 63 jurisdições, medidas por produto (`regulatory_measures`), histórico jurídico e atualizações 2025–2026 | **B + C** | Extração factual independente de atos oficiais, diários oficiais e decisões judiciais, estruturada segundo a metodologia publicada por Oliveira da Silva & Bialous (2024). |
| Explorador Subnacional (EUA 453 registros, Canadá 13, Austrália 8) e Radar Regulatório (20 idiomas) | **A + B** | Coleta, normalização e monitoramento originais a partir de fontes primárias e rastreadores públicos (Truth Initiative, CTFK, ANRF, PHLC, NSRA). |
| Comparação de vantagens e desvantagens exibida na aba *Regulatory Framework* (`table_3_3_comparison`, 4 linhas: Sales ban, Packaging & labelling, Functional, Sensorial) | **D** | Efetivamente adaptada/traduzida da **Tabela 3.3** do Capítulo 3 do WHO TRS No. 1066 (p. 93), com nota adicional indicando que políticas baseadas em *Health Concerns* não constam da tabela original. |
| Tabela 3.2 (`Tab 3_2.pdf`, p. 88 do WHO TRS 1066) | **E (parcial) / B (predominante)** | Embora citada historicamente como referência de contexto, os perfis atuais do Observatório não reproduzem o formato da Tabela 3.2 e incorporam dados factuais e atualizações muito posteriores ao relatório. |

---

## 5. Identificação dos materiais efetivamente adaptados

- **`table_3_3_comparison` (`web/data/policies.json`, exibida em `#table-3-3` na aba *Regulatory Framework*):** única tabela efetivamente adaptada e traduzida diretamente da Tabela 3.3 do Capítulo 3 do *WHO Technical Report Series No. 1066* (**Davis et al., 2025**, p. 63–110).
- Atribuição localizada e completa mantida imediatamente abaixo da tabela (`fw_t33_note` em EN e PT), incluindo: obra original, autores do capítulo, licença da obra original (`CC BY-NC-SA 3.0 IGO`), modificações realizadas, licença aplicável à adaptação (`CC BY-NC-SA 4.0`) e aviso de não responsabilização da OMS. Nenhum logotipo da OMS é utilizado e nenhum endosso institucional é sugerido.

---

## 6. Identificação dos materiais originais

- Código-fonte completo da plataforma e dos agentes (`web/`, `agents/`, `scripts/`, `serve.py`, `.github/workflows/`).
- Base de dados regulatórios atualizada (`web/data/policies.json` exceto `table_3_3_comparison`, `web/data/us_local.json`, `web/data/references.json`, `web/data/news_updates.json`, `web/data/proposal_triage_2026.json`).
- Textos analíticos, traduções originais de interface, visualização cartográfica, documentação e exportações do Diretório (`CSV`, `JSON`, `PDF`).

---

## 7. Licença aplicável a cada componente

| Componente | Licença aplicável | URL oficial |
| :--- | :--- | :--- |
| Código-fonte | **MIT License** (`Copyright © 2026 André Luiz Oliveira da Silva`) | [LICENSE](../LICENSE) |
| Dados e conteúdo originais do Observatório | **Creative Commons Attribution 4.0 International (CC BY 4.0)** | <https://creativecommons.org/licenses/by/4.0/> |
| Material adaptado da Tabela 3.3 (WHO TRS No. 1066, Cap. 3) — obra original | **CC BY-NC-SA 3.0 IGO** | <https://creativecommons.org/licenses/by-nc-sa/3.0/igo/> |
| Material adaptado da Tabela 3.3 — adaptação/tradução no Observatório | **CC BY-NC-SA 4.0** | <https://creativecommons.org/licenses/by-nc-sa/4.0/> |

---

## 8. Pendências que exigem confirmação do autor

1. **Publicação em produção (`github_deploy/` e `origin main`):** As alterações foram aplicadas e validadas **exclusivamente na raiz do workspace local**. A sincronização com o espelho `github_deploy/` e o `git push` para o GitHub Pages aguardam autorização explícita do autor.
2. **Eventual nota interna `El-Hellani et al. (1)` na Tabela 3.3:** A Tabela 3.3 do Capítulo 3 contém a nota interna *"Reproduced from El-Hellani et al. (1)"* no PDF original da OMS. Caso o autor deseje também mencionar essa fonte primária secundária *abaixo* da atribuição oficial do capítulo (`Davis et al., 2025`), isso pode ser incluído de forma complementar sem confundir a autoria do capítulo.
3. **Teste `test_01_anrf_parser` e data hardcoded em `tests/verify_audit_2026_12_23.py`:** Não relacionados a esta tarefa; ver Seção 9.

---

## 9. Resultados dos testes

| Verificação | Resultado | Detalhes |
| :--- | :---: | :--- |
| Busca recursiva (`el-hellani`, `hellani`, `third-party adapted`, `adaptado de terceiros`) na raiz (excl. `github_deploy/`) | **PASS** | **0 ocorrências** encontradas. |
| Validação de JSON (`web/data/*.json`) | **PASS** | 5/5 arquivos válidos (`news_updates.json`, `policies.json`, `proposal_triage_2026.json`, `references.json`, `us_local.json`). |
| `scripts/sync_and_validate_counts.py` | **PASS** | Código de saída `0`. Contagens intactas: `63` jurisdições mapeadas (`61` Estados-Membros + `2` territórios), `60` em vigor (`59` sem litígio + `1` em litígio), `2` promulgadas não vigentes, `1` revogada, `47` proibição de mentol, `453` registros locais EUA, `141` referências, `341` notícias, `20` idiomas (`18` com ocorrências). |
| `tests/verify_audit_2026_12_23.py` | **PASS parcial** | `test_02_ohio_everywhere`, `test_06_07_canada_and_brazil`, `test_11_12_14_15_data` e `test_13_us_pr_sync_simulation` **PASS**. `test_01_anrf_parser` falhou por ausência do pacote `PyPDF2` no ambiente Python local; `test_browser_bilingual_ui` falhou na linha 371 por espera pré-existente de `getLastLegalReviewDateIso() == "2026-12-23"` enquanto a base atual retorna `"2026-12-24"` (não alterado por esta tarefa). |
| Verificação Playwright dedicada (`desktop` 1280×900 e `mobile` 390×844; `EN` e `PT`) | **PASS (4/4)** | Rodapé simplificado, abertura do modal About via link *Licensing details / Detalhes do licenciamento*, textos exatos de *Scientific background and authorship* e *Licensing*, links cruzados `doi:10.1136/tc-2024-058622` e `WHO 9789240117488`, nota localizada `fw_t33_note`, quadro de Governança e metadados de exportação (`CC BY 4.0` + `MIT License`, sem `3.0 IGO`). **0 erros de console ou de página.** |

---

## 10. Resumo das alterações implementadas

Todas as correções solicitadas foram implementadas no código, nos dados bibliográficos, nos scripts de geração, nos testes e na documentação em inglês e português, preservando integralmente classificações regulatórias, contagens de jurisdições, mapa, filtros, Radar, agentes e identidade visual. As atribuições incorretas do Capítulo 3 do WHO TRS No. 1066 foram corrigidas para **Davis et al., 2025**, o licenciamento foi organizado por componente com atribuição localizada na Tabela 3.3 e o rodapé/exportações foram simplificados para refletir corretamente a titularidade de cada parte. Nenhuma publicação em produção foi realizada.
