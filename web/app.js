/* Global Observatory on Additives in Tobacco and Nicotine Products — Interactive App */

const state = {
  lang: 'en',
  view: 'map',
  layer: 'taxonomy',
  legendFocus: null,
  policies: null,
  usLocal: null,
  referencesById: {},
  referencesList: [],
  worldGeo: null,
  newsData: null,
  triageData: null,
  filters: {
    search: '',
    taxonomy: new Set(),
    menthol: 'all',
    strictProductMenthol: true,
    who: 'all',
    products: new Set(),
    productMatch: 'all',
    productMode: 'all_regulated',
    includeBroadScope: true,
    status: 'all',
    only2025: false,
  },
  dirSort: { key: 'name', asc: true },
  dirSearch: '',
  dirMentholFilter: 'all',
  dirStrictProductMenthol: true,
  dirStatusFilter: 'all',
  dirExportTarget: 'filtered',
  dirProducts: new Set(),
  dirProductMatch: 'all',
  dirProductMode: 'all_regulated',
  dirIncludeBroadScope: true,
  dirSelectedIsos: new Set(),
  dirVisibleIsos: [],
  radarLang: 'all',
  radarProduct: 'all',
  radarCountryIso: null,
  radarYear: null,
  projectionType: 'equalEarth',
  d3Svg: null,
  d3RootG: null,
  d3Zoom: null,
  d3ZoomK: 1,
  d3Projection: null,
  d3Path: null,
  d3Features: [],
  featuresByIso: {},
  d3Width: 1000,
  d3Height: 640,
  selectedIso: null,
};

const I18N = {
  pt: {
    doc_title: 'Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina',
    app_title: 'Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina',
    nav_aria: 'Navegação principal',
    lang_toggle_aria: 'Idioma da interface',
    map_aria: 'Mapa mundial interativo de regulação de aditivos',
    proj_aria: 'Projeção cartográfica',
    export_png_title: 'Exportar imagem PNG em alta resolução',
    export_svg_title: 'Exportar gráfico vetorial SVG',
    btn_cite_this: 'Como citar',
    reset_zoom_map: 'Redefinir zoom',
    cite_btn_title: 'Citar este observatório',
    cite_modal_title: 'Como citar',
    cite_modal_intro: 'Selecione o formato de citação desejado abaixo ou clique em Copiar.',
    cite_copy: 'Copiar',
    cite_copied: 'Copiado!',
    zoom_in: 'Aproximar zoom',
    zoom_out: 'Afastar zoom',
    legend_enacted_hatch: 'Promulgada, ainda não vigente',
    legend_litigation_hatch: 'Litígios / Liminares',
    toggle_sidebar_title: 'Mostrar/ocultar painel de filtros',
    drawer_close_aria: 'Fechar painel',
    drawer_back_directory: '← Diretório e Busca',
    drawer_back_directory_title: 'Voltar para Diretório e Busca',
    btn_authorship: 'Sobre',
    btn_report: 'Reportar Erro / Atualização',
    btn_references: 'Referências',
    authorship_title: 'Sobre',
    authorship_dev_heading: 'Autor',
    authorship_contact_heading: 'Contato',
    authorship_email: 'E-mail:',
    authorship_lattes: 'Currículo Lattes (CNPq):',
    about_dates_heading: 'Publicação e Atualizações',
    date_original_label: 'Publicação original',
    date_updated_label: 'Atualizado em',
    about_sci_bg_heading: 'Fundamentação científica e autoria',
    about_license_heading: 'Licenciamento',
    license_label: 'Licença',
    about_ref_back_link: 'Fundamentação científica ↑',
    about_who_official_pub: 'Publicação oficial da OMS ↗',
    dir_export_target_aria: 'Escopo da exportação',
    about_methodology_heading: 'Base Metodológica',
    about_methodology_intro: 'Este mapa baseia-se nos dados, na nomenclatura e na classificação apresentados em:',
    btn_all_references: 'Referências',
    btn_acknowledgements: 'Agradecimentos',
    ack_modal_title: 'Agradecimentos',
    ack_modal_intro: 'Agradecemos sinceramente as valiosas contribuições, sugestões e colaborações dos seguintes colegas (em ordem alfabética):',
    ack_olalekan: 'Dr. Olalekan Ayo-Yusuf (Universidade de Pretória)',
    report_title: 'Reportar Erro ou Atualização Regulatória',
    report_intro: 'Encontrou uma imprecisão, link quebrado ou nova norma sobre aditivos/sabores? Preencha os campos abaixo e clique em Enviar, e sua mensagem será enviada diretamente para nossa equipe.',
    report_type_label: 'Tipo de envio',
    report_opt_error: 'Correção / Erro nos dados',
    report_opt_update: 'Atualização regulatória / Nova lei',
    report_opt_new_jur: 'Nova jurisdição não mapeada',
    report_country_label: 'País ou jurisdição (opcional)',
    report_country_placeholder: 'Ex.: Brasil, Califórnia (EUA), Japão...',
    report_email_label: 'Seu e-mail para retorno (opcional)',
    report_email_placeholder: 'voce@exemplo.com',
    report_details_label: 'Descrição do erro ou atualização',
    report_details_placeholder: 'Descreva o que deve ser corrigido ou atualizado (lei, data de vigência, produtos abrangidos)...',
    report_source_label: 'Fonte oficial ou link de referência (opcional)',
    report_source_placeholder: 'https://...',
    report_btn_submit: 'Enviar',
    report_sending: 'Enviando...',
    report_success: 'Mensagem enviada com sucesso! Obrigado pela contribuição.',
    report_error_send: 'Não foi possível enviar agora. Verifique sua conexão e tente novamente.',
    report_err_required: 'Por favor, preencha a descrição antes de enviar.',
    drawer_report_btn: 'Reportar erro ou atualização para esta jurisdição',
    references_modal_title: 'Referências Utilizadas',
    references_search_placeholder: 'Filtrar referências por país, ano, lei ou autor...',
    references_core_heading: 'Referência Metodológica Principal',
    references_inventory_heading: 'Referências',
    references_further_heading: 'Para saber mais sobre aditivos',
    nav_map: 'Mapa Interativo',
    nav_directory: 'Diretório e Busca',
    nav_subnational: 'Subnacional',
    nav_framework: 'Classificação',
    nav_radar: 'Radar Regulatório',
    kpi_regulated: 'Jurisdições mapeadas',
    kpi_in_force: 'Regras em vigor',
    kpi_menthol: 'Mentol proibido (nível nacional)',
    kpi_menthol_sub: 'Proibição nacional ou por bloco',
    kpi_radar: 'Alertas do Radar Regulatório',
    kpi_radar_sub_default: 'Agentes multilíngues ativos',
    filters_title: 'Busca e Filtros',
    reset_filters: 'Limpar tudo',
    search_label: 'Pesquisar país, aditivo, lei ou cidade',
    map_search_placeholder: 'Ex: Brasil, mentol, TRPM8, RDC 14, Denver...',
    layer_label: 'Camada de cores do mapa',
    opt_layer_taxonomy: 'Perfil Regulatório',
    opt_layer_menthol: 'Status do Mentol',
    opt_layer_status: 'Vigência e Litígios',
    opt_layer_updates: 'Atualizações 2025–2026',
    opt_layer_who: 'Região OMS',
    filter_taxonomy: 'Tipo de Regulação',
    cat_functional: 'Design — Funcional',
    cat_sensorial: 'Design — Sensorial',
    cat_health: 'Design — Preocupações com a Saúde (Tóxicos/Nicotina)',
    cat_sales: 'Proibição de Venda',
    cat_packaging: 'Embalagem e Rotulagem',
    filter_menthol: 'Status do Mentol',
    opt_all: 'Todos',
    opt_dir_menthol_all: 'Mentol: Todos',
    opt_menthol_banned: 'Proibido nacionalmente',
    opt_menthol_partial: 'Parcial (cigarros eletrônicos / subnacional)',
    opt_menthol_exempted: 'Isento / Permitido',
    opt_menthol_pending: 'Promulgada, ainda não vigente',
    opt_status_in_force_uncontested: 'Em vigor (sem litígio nacional)',
    opt_usa_cat_phased: 'Implementação escalonada (educação / inspeção parcial)',
    filter_who: 'Região OMS',
    opt_who_all: 'Todas as regiões',
    opt_who_EUR: 'EUR — Europa',
    opt_who_AFR: 'AFR — África',
    opt_who_AMR: 'AMR — Américas',
    opt_who_EMR: 'EMR — Mediterrâneo Oriental',
    opt_who_WPR: 'WPR — Pacífico Ocidental',
    opt_who_SEAR: 'SEAR — Sudeste Asiático',
    filter_product: 'Produto abrangido',
    filter_product_mode_aria: 'Tipo de medida no produto',
    opt_prod_all: 'Todos os produtos',
    opt_grp_combustible: 'Tabaco Combustível',
    opt_grp_all_combustible: 'Todos os combustíveis',
    opt_prod_cigarettes: 'Cigarros convencionais',
    opt_prod_ryo: 'Tabaco para enrolar (RYO)',
    opt_prod_cigars: 'Charutos e cigarrilhas',
    opt_prod_pipe_tobacco: 'Tabaco para cachimbo',
    opt_prod_shisha: 'Narguilé / Shisha',
    opt_grp_heated: 'Produtos Aquecidos',
    opt_grp_all_heated: 'Todos os produtos aquecidos',
    opt_prod_htp: 'Tabaco aquecido (HTP)',
    opt_prod_heated_herbal: 'Produtos herbais aquecidos',
    opt_grp_electronic: 'Cigarros Eletrônicos / Vapes',
    opt_grp_all_electronic: 'Todos os eletrônicos / vapes',
    opt_prod_e_cigarettes_nicotine: 'Vapes com nicotina (ENDS)',
    opt_prod_e_cigarettes_nicotine_free: 'Vapes sem nicotina / 0 mg (ENNDS)',
    opt_grp_oral_smokeless: 'Sem Fumaça e Nicotina Oral',
    opt_grp_all_oral_smokeless: 'Todos sem fumaça e orais',
    opt_prod_smokeless_tobacco: 'Tabaco sem fumaça',
    opt_prod_nicotine_pouches: 'Sachês de nicotina',
    opt_prod_other_oral_nicotine: 'Outros orais de nicotina',
    opt_grp_herbal_accessories: 'Herbais e Acessórios de Sabor',
    opt_grp_all_herbal_accessories: 'Todos herbais e acessórios',
    opt_prod_herbal_smoking: 'Cigarros herbais',
    opt_prod_flavour_capsules: 'Cápsulas de sabor (no filtro)',
    opt_prod_flavour_accessories_external: 'Acessórios externos (cartões/filtros/papéis)',
    product_match_aria: 'Lógica de combinação de produtos',
    pmatch_all: 'Todos marcados (E)',
    pmatch_any: 'Qualquer um (OU)',
    pmatch_all_short: 'Todos (E)',
    pmatch_any_short: 'Qualquer um (OU)',
    product_ms_hint: 'Marque 1 ou mais produtos',
    product_ms_clear: 'Limpar',
    product_ms_remove_aria: 'Remover produto',
    opt_pmode_all: 'Medida: Qualquer regulação',
    opt_pmode_in_force: 'Medida: Restrição de aditivos (em vigor)',
    opt_pmode_banned: 'Medida: Proibição total do produto',
    opt_pmode_pending: 'Medida: Promulgada / pendente / habilitadora',
    opt_pmode_subnational: 'Medida: Apenas subnacional',
    opt_pmode_exempted: 'Medida: Explicitamente isento',
    include_broad_scope: 'Incluir leis gerais ("todos os produtos de tabaco")',
    include_broad_scope_short: 'Incluir leis gerais',
    filter_status: 'Situação legal',
    opt_status_all: 'Todas',
    opt_dir_status_all: 'Todas as situações legais',
    opt_status_in_force: 'Em vigor',
    opt_status_litigation: 'Litígios / Liminares',
    opt_status_local_litigation: 'Litígios / Liminares Locais',
    badge_local_litigation: 'Litígios / Liminares Locais',
    opt_status_pending: 'Promulgada, ainda não vigente',
    opt_status_reversed: 'Revogada',
    only_updates_2025: 'Somente atualizações 2025–2026',
    reset_zoom: 'Redefinir zoom',
    filters_toggle: 'Filtros',
    dir_title: 'Diretório Global e Matriz Comparativa (63 Jurisdições)',
    dir_select_all: 'Todos',
    dir_select_all_aria: 'Selecionar todas as jurisdições',
    dir_search_placeholder: 'Filtrar tabela...',
    btn_dir_reset: 'Limpar filtros',
    btn_export_pdf: 'Exportar PDF',
    btn_export_pdf_busy: 'Gerando PDF...',
    btn_export_csv: 'Exportar CSV',
    btn_export_json: 'Exportar JSON',
    export_refresh_note: 'Aviso: As regulações sobre aditivos em produtos de tabaco e nicotina evoluem continuamente. Recomenda-se sempre atualizar sua busca em https://androidvx.github.io/tobacco-additives-observatory/ para verificar o status regulatório mais recente e as fontes oficiais.',
    th_jurisdiction: 'Jurisdição',
    th_who: 'OMS',
    th_status: 'Vigência',
    th_packaging: 'Embalagem',
    th_sales: 'Venda',
    th_sensorial: 'Sensorial',
    th_functional: 'Funcional',
    th_health: 'Preocupações com a Saúde',
    th_menthol: 'Mentol',
    th_year: 'Última atualização',
    th_action: 'Ação',
    sub_title: 'Explorador Subnacional (EUA, Canadá e Austrália)',
    sub_sub: 'Regulações estaduais, provinciais e municipais',
    subtab_usa: 'EUA (20 Estados/Grupos + 453 Registros)',
    subtab_canada: 'Canadá (10 Províncias + 3 Territórios)',
    subtab_australia: 'Austrália (6 Estados + 2 Territórios)',
    usa_states_heading: 'Resumo Consolidado por Estado / Distrito (2026)',
    usa_local_heading: 'Apêndice Estadual, Local e Tribal dos EUA (453 Registros)',
    opt_usa_cat_all: 'Todas as categorias',
    opt_usa_cat_comp: 'Abrangente / Sem exceções',
    opt_usa_cat_partial: 'Parcial / Com exceções',
    opt_usa_cat_pending: 'Promulgada, ainda não vigente',
    opt_usa_cat_lit: 'Em litígio / Contestada',
    opt_usa_cat_trigger: 'Bloqueada por lei estadual (lei gatilho)',
    usa_local_search_placeholder: 'Buscar município...',
    th_state: 'Estado',
    th_municipality: 'Município / Condado',
    th_category: 'Categoria',
    th_source: 'Fonte',
    th_scope: 'Escopo e Notas',
    btn_cat_guide: 'Entender categorias',
    btn_cat_guide_short: 'Guia',
    btn_cat_guide_title: 'Abrir guia rápido das categorias regulatórias',
    tax_guide_modal_title: 'Guia Rápido — Categorias Regulatórias',
    btn_open_full_framework: 'Ver explicação completa da Classificação Regulatória →',
    fw_title: 'Estrutura de Classificação Regulatória',
    fw_sub: 'Taxonomia proposta por Oliveira da Silva & Bialous (Tobacco Control, 2024) e incorporada ao décimo relatório do Grupo de Estudos da OMS (2025) para subsidiar os Artigos 9 e 10 da CQCT.',
    fw_t33_title: 'Vantagens e Desvantagens por Tipo de Política',
    fw_t33_note: 'Material adaptado de publicações da OMS: adaptado de Davis D, Li W, Oliveira da Silva AL, Krishnan-Sarin S. Flavours in tobacco and nicotine products: new developments, implications and regulation. In: WHO Study Group on Tobacco Product Regulation. Report on the scientific basis of tobacco product regulation: tenth report of a WHO study group. Geneva: World Health Organization. 2025. WHO Technical Report Series No. 1066. Chapter 3, Table 3.3, p. 63–110 (licença da obra original: CC BY-NC-SA 3.0 IGO). Modificações realizadas: tradução para o português, reorganização em tabela interativa e nota indicando que políticas baseadas em Preocupações com a Saúde não constam da tabela original. Licença aplicável a esta adaptação: CC BY-NC-SA 4.0. A OMS não se responsabiliza pelo conteúdo ou exatidão desta adaptação ou tradução.',
    fw_who_note: 'A cobertura é calculada apenas sobre os Estados-Membros da OMS; Bermudas e China - Hong Kong são jurisdições mapeadas, mas não são Estados-Membros, e por isso aparecem em separado.',
    th_policy_type: 'Tipo de Política',
    th_target_audience: 'Público-Alvo',
    th_pros: 'Vantagens',
    th_cons: 'Desvantagens',
    th_comments: 'Comentários e Evidências',
    fw_who_title: 'Cobertura por Região da OMS',
    th_who_region: 'Região OMS',
    th_countries_in_region: 'Países na Região',
    th_mapped_current: 'Jurisdições Mapeadas',
    th_pct_coverage: '% Cobertura',
    radar_title: 'Radar Regulatório Global',
    radar_disclaimer: 'Aviso: As notícias exibidas nesta seção são coletadas e classificadas de forma automatizada. Sua listagem tem caráter exclusivamente informativo e não representa endosso, validação ou recomendação quanto ao conteúdo das reportagens. Todas as informações, bem como a confiabilidade de suas fontes originais, devem ser verificadas de forma independente.',
    radar_langs_heading: 'Monitoramento semanal do tema nos 20 idiomas mais falados e nas línguas das jurisdições listadas no mapa.',
    radar_watchlist_heading: 'Jurisdições em Monitoramento (Potenciais Novas Jurisdições e Mudanças Legislativas)',
    radar_watchlist_sub: 'Países ainda não listados no mapa e países já mapeados com sinais de possível alteração legislativa sobre aditivos (cada país contabilizado uma única vez).',
    btn_jump_watchlist: 'Ir para Jurisdições em Monitoramento ↓',
    btn_back_multilingual: '↑ Voltar para Notícias (20 Idiomas)',
    btn_watchlist_top: '↑ Início de Jurisdições em Monitoramento',
    opt_wl_all: 'Todos os monitorados',
    opt_wl_new: 'Novas jurisdições (não listadas no mapa)',
    opt_wl_change: 'Possíveis mudanças legislativas (já no mapa)',
    th_country: 'País',
    th_watch_type: 'Monitoramento',
    th_mentions: 'Menções / Idiomas',
    th_reg_type: 'Tipo de Regulação',
    th_products: 'Produtos',
    th_stage: 'Estágio',
    th_latest_news: 'Última Atualização',
    radar_search_placeholder: 'Buscar título, fonte ou país...',
    radar_lang_filter_aria: 'Filtrar por idioma',
    opt_radar_lang_all: 'Todos os idiomas',
    radar_prod_filter_aria: 'Filtrar por produto',
    opt_radar_cat_all: 'Todas as categorias regulatórias',
    opt_stage_all: 'Todos os estágios',
    opt_stage_enacted_in_force: 'Lei/Regra promulgada',
    opt_stage_enacted_pending: 'Promulgada (vigência futura)',
    opt_stage_proposed_bill: 'Projeto / Proposta',
    opt_stage_litigation_challenge: 'Litígio / Judicialização',
    opt_stage_reversed_repealed: 'Revogação / Retirada',
    opt_stage_enforcement_update: 'Fiscalização / Atualização',
    opt_stage_product_launch: 'Lançamento de produto (aditivo/sabor)',
    opt_delta_all: 'Todos',
    opt_delta_new: 'Potencial nova jurisdição (não listada no mapa)',
    opt_delta_known: 'Jurisdição já mapeada',
    opt_delta_regional: 'Monitoramento regional/global',
    no_reg: 'Sem regulação identificada',
  },
  en: {
    doc_title: 'Global Observatory on Additives in Tobacco and Nicotine Products',
    app_title: 'Global Observatory on Additives in Tobacco and Nicotine Products',
    nav_aria: 'Main navigation',
    lang_toggle_aria: 'Interface language',
    map_aria: 'Interactive world map of additive regulations',
    proj_aria: 'Map projection',
    export_png_title: 'Export high-resolution PNG',
    export_svg_title: 'Export vector SVG',
    btn_cite_this: 'Cite this',
    reset_zoom_map: 'Reset Zoom',
    cite_btn_title: 'Cite this observatory',
    cite_modal_title: 'Cite this',
    cite_modal_intro: 'Choose a citation format below or click Copy.',
    cite_copy: 'Copy',
    cite_copied: 'Copied!',
    zoom_in: 'Zoom in',
    zoom_out: 'Zoom out',
    legend_enacted_hatch: 'Enacted (not yet in force)',
    legend_litigation_hatch: 'Litigation / Injunctions',
    toggle_sidebar_title: 'Show/hide filters panel',
    drawer_close_aria: 'Close panel',
    drawer_back_directory: '← Directory & Search',
    drawer_back_directory_title: 'Back to Directory & Search',
    btn_authorship: 'About',
    btn_report: 'Report Error / Update',
    btn_references: 'References',
    authorship_title: 'About',
    authorship_dev_heading: 'Author',
    authorship_contact_heading: 'Contact',
    authorship_email: 'Email:',
    authorship_lattes: 'Lattes CV (CNPq):',
    about_dates_heading: 'Publication & Updates',
    date_original_label: 'Original publication',
    date_updated_label: 'Updated on',
    about_sci_bg_heading: 'Scientific background and authorship',
    about_license_heading: 'Licensing',
    license_label: 'Licence',
    about_ref_back_link: 'Scientific background ↑',
    about_who_official_pub: 'WHO official publication ↗',
    dir_export_target_aria: 'Export scope',
    about_methodology_heading: 'Methodological Basis',
    about_methodology_intro: 'This map is based on the data, nomenclature, and classification presented in:',
    btn_all_references: 'References',
    btn_acknowledgements: 'Acknowledgements',
    ack_modal_title: 'Acknowledgements',
    ack_modal_intro: 'We gratefully acknowledge the valuable contributions, insights, and feedback from the following colleagues (in alphabetical order):',
    ack_olalekan: 'Dr. Olalekan Ayo-Yusuf (University of Pretoria)',
    report_title: 'Report Error or Regulatory Update',
    report_intro: 'Found an inaccuracy, broken link, or new additive/flavour regulation? Fill in the fields below and click Send, and your message will be delivered directly to the observatory team.',
    report_type_label: 'Submission type',
    report_opt_error: 'Error / Data correction',
    report_opt_update: 'Regulatory update / New law',
    report_opt_new_jur: 'Missing / New jurisdiction',
    report_country_label: 'Country or jurisdiction (optional)',
    report_country_placeholder: 'e.g., Brazil, California (USA), Japan...',
    report_email_label: 'Your email for a reply (optional)',
    report_email_placeholder: 'you@example.com',
    report_details_label: 'Description of error or update',
    report_details_placeholder: 'Describe what should be corrected or updated (law, effective date, covered products)...',
    report_source_label: 'Official source or reference URL (optional)',
    report_source_placeholder: 'https://...',
    report_btn_submit: 'Send',
    report_sending: 'Sending...',
    report_success: 'Message sent successfully! Thank you for your contribution.',
    report_error_send: 'Could not send right now. Please check your connection and try again.',
    report_err_required: 'Please enter a description before submitting.',
    drawer_report_btn: 'Report error or update for this jurisdiction',
    references_modal_title: 'References',
    references_search_placeholder: 'Filter references by country, year, law or author...',
    references_core_heading: 'Core Methodological Reference',
    references_inventory_heading: 'References',
    references_further_heading: 'Further Reading on Additives in Tobacco and Nicotine Products',
    nav_map: 'Interactive Map',
    nav_directory: 'Directory & Search',
    nav_subnational: 'Subnational',
    nav_framework: 'Classification',
    nav_radar: 'Regulatory Radar',
    kpi_regulated: 'Mapped jurisdictions',
    kpi_in_force: 'Rules in force',
    kpi_menthol: 'Menthol banned (national)',
    kpi_menthol_sub: 'National or regional bloc ban',
    kpi_radar: 'Regulatory Radar Alerts',
    kpi_radar_sub_default: 'Multilingual agents active',
    filters_title: 'Search & Filters',
    reset_filters: 'Reset all',
    search_label: 'Search country, additive, law or city',
    map_search_placeholder: 'e.g., Brazil, menthol, TRPM8, RDC 14, Denver...',
    layer_label: 'Map colour layer',
    opt_layer_taxonomy: 'Regulatory Profile',
    opt_layer_menthol: 'Menthol Status',
    opt_layer_status: 'Legal Status & Litigation',
    opt_layer_updates: '2025–2026 Updates',
    opt_layer_who: 'WHO Region',
    filter_taxonomy: 'Type of Regulation',
    cat_functional: 'Design — Functional',
    cat_sensorial: 'Design — Sensorial',
    cat_health: 'Design — Health Concerns (Toxic/Nicotine)',
    cat_sales: 'Sales Ban',
    cat_packaging: 'Packaging & Labelling',
    filter_menthol: 'Menthol Status',
    opt_all: 'All',
    opt_menthol_banned: 'Banned nationally',
    opt_dir_menthol_all: 'Menthol: All',
    opt_menthol_partial: 'Partial (e-cigarettes / subnational)',
    opt_menthol_exempted: 'Exempted / Allowed',
    opt_menthol_pending: 'Enacted (not yet in force)',
    opt_status_in_force_uncontested: 'In force (without national litigation)',
    opt_usa_cat_phased: 'Phased rollout (education / partial enforcement)',
    filter_who: 'WHO Region',
    opt_who_all: 'All regions',
    opt_who_EUR: 'EUR — European Region',
    opt_who_AFR: 'AFR — African Region',
    opt_who_AMR: 'AMR — Region of the Americas',
    opt_who_EMR: 'EMR — Eastern Mediterranean',
    opt_who_WPR: 'WPR — Western Pacific',
    opt_who_SEAR: 'SEAR — South-East Asia',
    filter_product: 'Product Scope',
    filter_product_mode_aria: 'Product measure type',
    opt_prod_all: 'All products',
    opt_grp_combustible: 'Combustible Tobacco',
    opt_grp_all_combustible: 'All combustible tobacco',
    opt_prod_cigarettes: 'Conventional cigarettes',
    opt_prod_ryo: 'Roll-your-own tobacco (RYO)',
    opt_prod_cigars: 'Cigars / Little cigars',
    opt_prod_pipe_tobacco: 'Pipe tobacco',
    opt_prod_shisha: 'Shisha / Waterpipe',
    opt_grp_heated: 'Heated Products',
    opt_grp_all_heated: 'All heated products',
    opt_prod_htp: 'Heated tobacco products (HTP)',
    opt_prod_heated_herbal: 'Heated herbal products',
    opt_grp_electronic: 'Electronic Cigarettes / Vapes',
    opt_grp_all_electronic: 'All e-cigarettes / vapes',
    opt_prod_e_cigarettes_nicotine: 'E-cigarettes / Vapes (with nicotine)',
    opt_prod_e_cigarettes_nicotine_free: 'E-cigarettes / Vapes (nicotine-free / 0 mg)',
    opt_grp_oral_smokeless: 'Smokeless & Oral Nicotine',
    opt_grp_all_oral_smokeless: 'All smokeless & oral nicotine',
    opt_prod_smokeless_tobacco: 'Smokeless tobacco',
    opt_prod_nicotine_pouches: 'Nicotine pouches',
    opt_prod_other_oral_nicotine: 'Other oral nicotine products',
    opt_grp_herbal_accessories: 'Herbal Smoking & Flavour Accessories',
    opt_grp_all_herbal_accessories: 'All herbal smoking & accessories',
    opt_prod_herbal_smoking: 'Herbal cigarettes',
    opt_prod_flavour_capsules: 'Flavour capsules (in-filter)',
    opt_prod_flavour_accessories_external: 'External flavour accessories (cards/filters/papers)',
    product_match_aria: 'Product match logic',
    pmatch_all: 'All selected (AND)',
    pmatch_any: 'Any selected (OR)',
    pmatch_all_short: 'All (AND)',
    pmatch_any_short: 'Any (OR)',
    product_ms_hint: 'Select 1 or more products',
    product_ms_clear: 'Clear',
    product_ms_remove_aria: 'Remove product',
    opt_pmode_all: 'Measure: Any regulated',
    opt_pmode_in_force: 'Measure: Additive/flavour restriction (in force)',
    opt_pmode_banned: 'Measure: Product banned outright',
    opt_pmode_pending: 'Measure: Enacted / pending / enabling',
    opt_pmode_subnational: 'Measure: Subnational only',
    opt_pmode_exempted: 'Measure: Explicitly exempted',
    include_broad_scope: 'Include broad laws ("all tobacco products")',
    include_broad_scope_short: 'Include broad laws',
    filter_status: 'Legal Status',
    opt_status_all: 'All',
    opt_dir_status_all: 'All legal statuses',
    opt_status_in_force: 'In force',
    opt_status_litigation: 'Litigation / Injunctions',
    opt_status_local_litigation: 'Local Litigation / Injunctions',
    badge_local_litigation: 'Local Litigation / Injunctions',
    opt_status_pending: 'Enacted (not yet in force)',
    opt_status_reversed: 'Reversed',
    only_updates_2025: '2025–2026 updates only',
    reset_zoom: 'Reset zoom',
    filters_toggle: 'Filters',
    dir_title: 'Global Directory & Comparison Matrix (63 Jurisdictions)',
    dir_select_all: 'All',
    dir_select_all_aria: 'Select all jurisdictions',
    dir_search_placeholder: 'Filter table...',
    btn_dir_reset: 'Reset filters',
    btn_export_pdf: 'Export PDF',
    btn_export_pdf_busy: 'Generating PDF...',
    btn_export_csv: 'Export CSV',
    btn_export_json: 'Export JSON',
    export_refresh_note: 'Note: Tobacco and nicotine additive regulations evolve continuously. Always refresh your search at https://androidvx.github.io/tobacco-additives-observatory/ to verify the most up-to-date regulatory status and official sources.',
    th_jurisdiction: 'Jurisdiction',
    th_who: 'WHO',
    th_status: 'Status',
    th_packaging: 'Packaging',
    th_sales: 'Sales Ban',
    th_sensorial: 'Sensorial',
    th_functional: 'Functional',
    th_health: 'Health Concerns',
    th_menthol: 'Menthol',
    th_year: 'Last update',
    th_action: 'Action',
    sub_title: 'Subnational Explorer (USA, Canada & Australia)',
    sub_sub: 'State, provincial and municipal regulations',
    subtab_usa: 'USA (20 States/Groups + 453 Entries)',
    subtab_canada: 'Canada (10 Provinces + 3 Territories)',
    subtab_australia: 'Australia (6 States + 2 Territories)',
    usa_states_heading: 'Consolidated Summary by US State / District (2026)',
    usa_local_heading: 'US State, Local & Tribal Appendix (453 Entries)',
    opt_usa_cat_all: 'All categories',
    opt_usa_cat_comp: 'Comprehensive / No exemptions',
    opt_usa_cat_partial: 'Partial / With exemptions',
    opt_usa_cat_pending: 'Enacted (not yet in force)',
    opt_usa_cat_lit: 'Litigation-contested',
    opt_usa_cat_trigger: 'Blocked by state law (trigger law)',
    usa_local_search_placeholder: 'Search municipality...',
    th_state: 'State',
    th_municipality: 'Municipality / County',
    th_category: 'Category',
    th_source: 'Source',
    th_scope: 'Scope & Notes',
    btn_cat_guide: 'Understand categories',
    btn_cat_guide_short: 'Guide',
    btn_cat_guide_title: 'Open quick guide to regulatory categories',
    tax_guide_modal_title: 'Quick Guide — Regulatory Categories',
    btn_open_full_framework: 'Read full Regulatory Classification Guide →',
    fw_title: 'Regulatory Classification Framework',
    fw_sub: 'Taxonomy proposed by Oliveira da Silva & Bialous (Tobacco Control, 2024) and incorporated in the Tenth Report of the WHO Study Group (2025) to support WHO FCTC Articles 9 & 10.',
    fw_t33_title: 'Advantages & Disadvantages by Policy Type',
    fw_t33_note: 'Material adapted from WHO publications: adapted from Davis D, Li W, Oliveira da Silva AL, Krishnan-Sarin S. Flavours in tobacco and nicotine products: new developments, implications and regulation. In: WHO Study Group on Tobacco Product Regulation. Report on the scientific basis of tobacco product regulation: tenth report of a WHO study group. Geneva: World Health Organization. 2025. WHO Technical Report Series No. 1066. Chapter 3, Table 3.3, p. 63–110 (original work licence: CC BY-NC-SA 3.0 IGO). Modifications made: reorganized for interactive display and noted that Health Concerns-focused policies are not covered in the original table. Licence applicable to this adaptation: CC BY-NC-SA 4.0. WHO is not responsible for the content or accuracy of this adaptation.',
    fw_who_note: 'Coverage is calculated over WHO Member States only; Bermuda and China - Hong Kong are mapped jurisdictions but not WHO Member States, so they are shown separately.',
    th_policy_type: 'Policy Type',
    th_target_audience: 'Target Audience',
    th_pros: 'Advantages',
    th_cons: 'Disadvantages',
    th_comments: 'Comments & Evidence',
    fw_who_title: 'Coverage by WHO Region',
    th_who_region: 'WHO Region',
    th_countries_in_region: 'Countries in Region',
    th_mapped_current: 'Mapped Jurisdictions',
    th_pct_coverage: '% Coverage',
    radar_title: 'Global Regulatory Radar',
    radar_disclaimer: 'Disclaimer: The news items displayed in this section are collected and classified automatically. Their listing is for informational purposes only and does not constitute endorsement, validation, or recommendation of the content of the reports. All information, as well as the reliability of its original sources, should be independently verified.',
    radar_langs_heading: 'Addressing the multilingual limitation noted in Oliveira da Silva & Bialous (2024), news is monitored weekly for updates on additives, flavours, and menthol in tobacco and nicotine products across the 20 most widely spoken languages.',
    radar_watchlist_heading: 'Monitoring Watchlist (Potential New Jurisdictions & Legislative Changes)',
    radar_watchlist_sub: 'Countries not yet mapped and mapped countries showing signals of potential legislative changes on additives (each country counted once).',
    btn_jump_watchlist: 'Go to Monitoring Watchlist ↓',
    btn_back_multilingual: '↑ Back to News (20 Languages)',
    btn_watchlist_top: '↑ Top of Monitoring Watchlist',
    opt_wl_all: 'All monitored',
    opt_wl_new: 'New jurisdictions (not yet mapped)',
    opt_wl_change: 'Potential legislative changes (already mapped)',
    th_country: 'Country',
    th_watch_type: 'Watch Status',
    th_mentions: 'Mentions / Languages',
    th_reg_type: 'Type of Regulation',
    th_products: 'Products',
    th_stage: 'Stage',
    th_latest_news: 'Latest Update',
    radar_search_placeholder: 'Search title, source or country...',
    radar_lang_filter_aria: 'Filter by language',
    opt_radar_lang_all: 'All languages',
    radar_prod_filter_aria: 'Filter by product',
    opt_radar_cat_all: 'All regulatory categories',
    opt_stage_all: 'All stages',
    opt_stage_enacted_in_force: 'Enacted rule / in force',
    opt_stage_enacted_pending: 'Enacted (future effective date)',
    opt_stage_proposed_bill: 'Proposed bill / draft',
    opt_stage_litigation_challenge: 'Litigation / Court challenge',
    opt_stage_reversed_repealed: 'Reversed / Withdrawn',
    opt_stage_enforcement_update: 'Enforcement / Update',
    opt_stage_product_launch: 'Product launch (additive/flavour)',
    opt_delta_all: 'All',
    opt_delta_new: 'Potential new jurisdiction (not yet mapped)',
    opt_delta_known: 'Already mapped jurisdiction',
    opt_delta_regional: 'Regional / Global watch',
    no_reg: 'No regulation identified',
  },
};

const PRODUCT_GROUPS = {
  combustible: ['cigarettes', 'ryo', 'cigars', 'pipe_tobacco', 'shisha'],
  heated: ['htp', 'heated_herbal'],
  electronic: ['e_cigarettes_nicotine', 'e_cigarettes_nicotine_free'],
  oral_smokeless: ['smokeless_tobacco', 'nicotine_pouches', 'other_oral_nicotine'],
  herbal_accessories: ['herbal_smoking', 'flavour_capsules', 'flavour_accessories_external'],
};

const ALL_PRODUCT_KEYS = Object.values(PRODUCT_GROUPS).flat();
const ALL_COMBUSTIBLE_EXPANSION = ['cigarettes', 'ryo', 'cigars', 'pipe_tobacco', 'shisha'];
const ALL_TOBACCO_EXPANSION = ['cigarettes', 'ryo', 'cigars', 'pipe_tobacco', 'shisha', 'smokeless_tobacco'];
const ALL_TOBACCO_AND_NICOTINE_EXPANSION = [
  ...ALL_TOBACCO_EXPANSION,
  'htp',
  'e_cigarettes_nicotine',
  'e_cigarettes_nicotine_free',
  'nicotine_pouches',
  'other_oral_nicotine',
];

const PRODUCT_LABELS = {
  cigarettes: { pt: 'Cigarros', en: 'Cigarettes' },
  ryo: { pt: 'Tabaco para enrolar', en: 'Roll-your-own (RYO)' },
  cigars: { pt: 'Charutos e cigarrilhas', en: 'Cigars / Little cigars' },
  pipe_tobacco: { pt: 'Tabaco para cachimbo', en: 'Pipe tobacco' },
  shisha: { pt: 'Narguilé / Shisha', en: 'Shisha / Waterpipe' },
  htp: { pt: 'Tabaco aquecido (HTP)', en: 'Heated tobacco (HTP)' },
  heated_herbal: { pt: 'Produtos herbais aquecidos', en: 'Heated herbal products' },
  e_cigarettes_nicotine: { pt: 'Vapes com nicotina', en: 'E-cigarettes (with nicotine)' },
  e_cigarettes_nicotine_free: { pt: 'Vapes sem nicotina (0 mg)', en: 'E-cigarettes (0 mg / nicotine-free)' },
  smokeless_tobacco: { pt: 'Tabaco sem fumaça', en: 'Smokeless tobacco' },
  nicotine_pouches: { pt: 'Sachês de nicotina', en: 'Nicotine pouches' },
  other_oral_nicotine: { pt: 'Outros orais de nicotina', en: 'Other oral nicotine' },
  herbal_smoking: { pt: 'Cigarros herbais', en: 'Herbal cigarettes' },
  flavour_capsules: { pt: 'Cápsulas de sabor', en: 'Flavour capsules' },
  flavour_accessories_external: { pt: 'Acessórios externos de sabor', en: 'External flavour accessories' },
  // Legacy aliases for Radar items
  e_cigarettes: { pt: 'Cigarros eletrônicos', en: 'E-cigarettes / Vapes' },
  flavour_accessories: { pt: 'Cápsulas/Acessórios', en: 'Flavour capsules/accessories' },
  smokeless: { pt: 'Tabaco sem fumaça', en: 'Smokeless tobacco' },
  all_tobacco: { pt: 'Todos os produtos de tabaco', en: 'All tobacco products' },
  all_combustible: { pt: 'Todo tabaco combustível', en: 'All combustible tobacco' },
  all_tobacco_and_nicotine: { pt: 'Todos os produtos de tabaco e nicotina', en: 'All tobacco and nicotine products' },
};

const PRODUCT_SCOPE_LABELS = {
  all_tobacco: {
    pt: 'Lei geral: todos os produtos de tabaco',
    en: 'Broad law: all tobacco products',
  },
  all_tobacco_and_nicotine: {
    pt: 'Lei geral: tabaco e produtos de nicotina',
    en: 'Broad law: all tobacco & nicotine products',
  },
  all_combustible: {
    pt: 'Lei geral: todo tabaco combustível',
    en: 'Broad law: all combustible tobacco',
  },
};

const PRODUCT_MEASURE_LABELS = {
  additive_ban_in_force: {
    pt: 'Restrição de aditivos/sabores (em vigor)',
    en: 'Additive/flavour restriction (in force)',
    cls: 'badge-slate',
  },
  product_banned_outright: {
    pt: 'Proibição total do produto',
    en: 'Product banned outright',
    cls: 'badge-red',
  },
  enacted_pending: {
    pt: 'Promulgada / pendente / habilitadora',
    en: 'Enacted / pending / enabling',
    cls: 'badge-purple',
  },
  subnational_only: {
    pt: 'Apenas subnacional',
    en: 'Subnational only',
    cls: 'badge-blue',
  },
  explicitly_exempted: {
    pt: 'Explicitamente isento',
    en: 'Explicitly exempted',
    cls: 'badge-amber',
  },
};

function getJurisdictionProductBuckets(j, includeBroadScope = true) {
  const mat = j.product_matrix || {};
  const buckets = {
    additive_ban_in_force: new Set(mat.additive_ban_in_force || []),
    product_banned_outright: new Set(mat.product_banned_outright || []),
    enacted_pending: new Set(mat.enacted_pending || []),
    subnational_only: new Set(mat.subnational_only || []),
    explicitly_exempted: new Set(mat.explicitly_exempted || []),
  };
  if (includeBroadScope && j.status !== 'reversed' && j.coverage_scope && j.coverage_scope !== 'specific_products') {
    let exp = ALL_TOBACCO_EXPANSION;
    if (j.coverage_scope === 'all_combustible') exp = ALL_COMBUSTIBLE_EXPANSION;
    else if (j.coverage_scope === 'all_tobacco_and_nicotine') exp = ALL_TOBACCO_AND_NICOTINE_EXPANSION;
    const targetBucket = j.status === 'enacted_not_operative' ? 'enacted_pending' : 'additive_ban_in_force';
    for (const p of exp) {
      if (!buckets.explicitly_exempted.has(p)) {
        buckets[targetBucket].add(p);
      }
    }
  }
  return buckets;
}

const PRODUCT_GROUP_ORDER = [
  ['combustible', 'opt_grp_combustible'],
  ['heated', 'opt_grp_heated'],
  ['electronic', 'opt_grp_electronic'],
  ['oral_smokeless', 'opt_grp_oral_smokeless'],
  ['herbal_accessories', 'opt_grp_herbal_accessories'],
];

function resolveProductFilterKeys(productVal) {
  if (!productVal || productVal === 'all') return [];
  if (productVal instanceof Set) return [...productVal];
  if (Array.isArray(productVal)) return productVal.filter((k) => k && k !== 'all');
  if (typeof productVal === 'string' && productVal.startsWith('group:')) {
    return PRODUCT_GROUPS[productVal.slice(6)] || [];
  }
  return [productVal];
}

function matchesProductFilter(j, selectedProducts, measureMode = 'all_regulated', includeBroadScope = true, matchLogic = 'all') {
  const mode = measureMode || 'all_regulated';
  const targets = resolveProductFilterKeys(selectedProducts);
  const buckets = getJurisdictionProductBuckets(j, includeBroadScope);

  if (targets.length === 0) {
    if (mode === 'all_regulated') return true;
    return (buckets[mode]?.size || 0) > 0;
  }

  const hasProduct = (tKey) => {
    if (mode === 'all_regulated') {
      return (
        buckets.additive_ban_in_force.has(tKey) ||
        buckets.product_banned_outright.has(tKey) ||
        buckets.enacted_pending.has(tKey) ||
        buckets.subnational_only.has(tKey)
      );
    }
    return Boolean(buckets[mode]?.has(tKey));
  };

  return matchLogic === 'any' ? targets.some(hasProduct) : targets.every(hasProduct);
}

const PRODUCT_PICKERS = [
  {
    id: 'map',
    rootId: 'map-product-picker',
    btnId: 'filter-product-btn',
    labelId: 'filter-product-label',
    panelId: 'filter-product-panel',
    chipsId: 'filter-product-chips',
    toggleId: 'filter-product-match-toggle',
    getSet: () => state.filters.products,
    getMatch: () => state.filters.productMatch,
    setMatch: (v) => { state.filters.productMatch = v; },
    onChange: () => renderSidebarAndMap(),
  },
  {
    id: 'dir',
    rootId: 'dir-product-picker',
    btnId: 'dir-product-btn',
    labelId: 'dir-product-label',
    panelId: 'dir-product-panel',
    chipsId: 'dir-product-chips',
    toggleId: 'dir-product-match-toggle',
    getSet: () => state.dirProducts,
    getMatch: () => state.dirProductMatch,
    setMatch: (v) => { state.dirProductMatch = v; },
    onChange: () => renderDirectory(),
  },
];

function setProductPickerOpen(cfg, isOpen) {
  const root = document.getElementById(cfg.rootId);
  const btn = document.getElementById(cfg.btnId);
  const panel = document.getElementById(cfg.panelId);
  if (!root || !btn || !panel) return;
  root.classList.toggle('open', isOpen);
  btn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
  panel.hidden = !isOpen;
}

function closeAllProductPickers(onlyPopovers = false) {
  for (const cfg of PRODUCT_PICKERS) {
    const root = document.getElementById(cfg.rootId);
    if (!root) continue;
    if (onlyPopovers && !root.classList.contains('product-ms-popover')) continue;
    setProductPickerOpen(cfg, false);
  }
}

function syncMatchToggleUi(cfg) {
  const toggleEl = document.getElementById(cfg.toggleId);
  if (!toggleEl) return;
  const logic = cfg.getMatch();
  toggleEl.querySelectorAll('.pmatch-btn').forEach((b) => {
    const active = b.dataset.match === logic;
    b.classList.toggle('active', active);
    b.setAttribute('aria-pressed', active ? 'true' : 'false');
  });
}

function syncProductPickerUi(cfg) {
  const selectedSet = cfg.getSet();
  const logic = cfg.getMatch();
  const panel = document.getElementById(cfg.panelId);
  const labelEl = document.getElementById(cfg.labelId);
  const chipsEl = document.getElementById(cfg.chipsId);

  if (panel) {
    panel.querySelectorAll('.pm-item-chk').forEach((chk) => {
      chk.checked = selectedSet.has(chk.dataset.prod);
    });
    panel.querySelectorAll('.pm-grp-chk').forEach((gChk) => {
      const members = PRODUCT_GROUPS[gChk.dataset.grp] || [];
      const count = members.filter((k) => selectedSet.has(k)).length;
      gChk.checked = members.length > 0 && count === members.length;
      gChk.indeterminate = count > 0 && count < members.length;
    });
  }

  if (labelEl) {
    const n = selectedSet.size;
    if (n === 0) {
      labelEl.textContent = t('opt_prod_all');
    } else if (n === 1) {
      const [onlyKey] = selectedSet;
      labelEl.textContent = PRODUCT_LABELS[onlyKey]?.[state.lang] || onlyKey;
    } else {
      const modeTxt = state.lang === 'pt'
        ? (logic === 'any' ? 'OU' : 'E')
        : (logic === 'any' ? 'OR' : 'AND');
      labelEl.textContent = state.lang === 'pt'
        ? `${n} produtos (${modeTxt})`
        : `${n} products (${modeTxt})`;
    }
  }

  if (chipsEl) {
    const items = [...selectedSet];
    if (!items.length) {
      chipsEl.hidden = true;
      chipsEl.innerHTML = '';
    } else {
      chipsEl.hidden = false;
      const remLabel = t('product_ms_remove_aria');
      chipsEl.innerHTML = items
        .map((pKey) => {
          const pName = PRODUCT_LABELS[pKey]?.[state.lang] || pKey;
          return `<span class="product-ms-chip">${escapeHtml(pName)}<button type="button" data-remove-prod="${escapeHtml(pKey)}" aria-label="${escapeHtml(`${remLabel}: ${pName}`)}">×</button></span>`;
        })
        .join('');
      chipsEl.querySelectorAll('button[data-remove-prod]').forEach((btn) => {
        btn.addEventListener('click', () => {
          cfg.getSet().delete(btn.dataset.removeProd);
          syncProductPickerUi(cfg);
          cfg.onChange();
        });
      });
    }
  }

  syncMatchToggleUi(cfg);
}

function renderProductPicker(cfg) {
  const panel = document.getElementById(cfg.panelId);
  if (!panel) return;
  const groupsHtml = PRODUCT_GROUP_ORDER.map(([grpKey, i18nKey]) => {
    const items = (PRODUCT_GROUPS[grpKey] || [])
      .map((pKey) => `
        <label class="product-ms-item">
          <input type="checkbox" class="pm-item-chk" data-prod="${escapeHtml(pKey)}" />
          <span>${escapeHtml(t(`opt_prod_${pKey}`))}</span>
        </label>
      `)
      .join('');
    return `
      <div class="product-ms-group">
        <label class="product-ms-group-hdr">
          <input type="checkbox" class="pm-grp-chk" data-grp="${escapeHtml(grpKey)}" />
          <span>${escapeHtml(t(i18nKey))}</span>
        </label>
        <div class="product-ms-items">${items}</div>
      </div>
    `;
  }).join('');

  panel.innerHTML = `
    <div class="product-ms-panel-hdr">
      <span>${escapeHtml(t('product_ms_hint'))}</span>
      <button type="button" class="product-ms-clear-btn">${escapeHtml(t('product_ms_clear'))}</button>
    </div>
    ${groupsHtml}
  `;

  panel.querySelectorAll('.pm-grp-chk').forEach((gChk) => {
    gChk.addEventListener('change', () => {
      const selectedSet = cfg.getSet();
      const members = PRODUCT_GROUPS[gChk.dataset.grp] || [];
      if (gChk.checked) members.forEach((k) => selectedSet.add(k));
      else members.forEach((k) => selectedSet.delete(k));
      syncProductPickerUi(cfg);
      cfg.onChange();
    });
  });

  panel.querySelectorAll('.pm-item-chk').forEach((chk) => {
    chk.addEventListener('change', () => {
      const selectedSet = cfg.getSet();
      if (chk.checked) selectedSet.add(chk.dataset.prod);
      else selectedSet.delete(chk.dataset.prod);
      syncProductPickerUi(cfg);
      cfg.onChange();
    });
  });

  panel.querySelector('.product-ms-clear-btn')?.addEventListener('click', () => {
    cfg.getSet().clear();
    syncProductPickerUi(cfg);
    cfg.onChange();
  });

  syncProductPickerUi(cfg);
}

function renderAllProductPickers() {
  for (const cfg of PRODUCT_PICKERS) {
    renderProductPicker(cfg);
  }
}

function getJurisdictionProductSearchText(j) {
  const parts = [];
  if (j.status !== 'reversed' && j.coverage_scope && PRODUCT_SCOPE_LABELS[j.coverage_scope]) {
    parts.push(PRODUCT_SCOPE_LABELS[j.coverage_scope].en, PRODUCT_SCOPE_LABELS[j.coverage_scope].pt);
  }
  const mat = j.product_matrix || {};
  for (const mKey of ['additive_ban_in_force', 'product_banned_outright', 'enacted_pending', 'subnational_only']) {
    for (const p of mat[mKey] || []) {
      const lbl = PRODUCT_LABELS[p];
      if (lbl) parts.push(p, lbl.en, lbl.pt);
    }
  }
  return parts.join(' ');
}

const STATUS_LABELS = {
  in_force: { pt: 'Em vigor', en: 'In force', cls: 'badge-green' },
  in_force_litigation: { pt: 'Litígios / Liminares', en: 'Litigation / Injunctions', cls: 'badge-amber' },
  enacted_not_operative: { pt: 'Promulgada, ainda não vigente', en: 'Enacted (not yet in force)', cls: 'badge-purple' },
  reversed: { pt: 'Revogada', en: 'Reversed', cls: 'badge-red' },
};

const MENTHOL_LABELS = {
  banned: { pt: 'Mentol proibido', en: 'Menthol banned', cls: 'badge-green' },
  partial_or_product_specific: { pt: 'Parcial (produto / subnacional)', en: 'Partial (product / subnational)', cls: 'badge-blue' },
  exempted: { pt: 'Mentol isento / permitido', en: 'Menthol exempted / allowed', cls: 'badge-amber' },
  not_applicable: { pt: 'Promulgada, ainda não vigente (mentol proibido)', en: 'Enacted (not yet in force; menthol banned)', cls: 'badge-purple' },
};

function getMentholBadgeInfo(j) {
  if (j.status === 'reversed') {
    return {
      pt: 'Revogada (mentol era isento)',
      en: 'Reversed (menthol previously exempted)',
      cls: 'badge-red',
    };
  }
  if (j.status === 'enacted_not_operative' || j.menthol_status === 'not_applicable') {
    if (j.iso3 === 'HKG') {
      return {
        pt: 'Promulgada, ainda não vigente (mentol em etapa posterior)',
        en: 'Enacted (not yet in force; menthol banned in subsequent phase)',
        cls: 'badge-purple',
      };
    }
    return {
      pt: 'Promulgada, ainda não vigente (mentol proibido)',
      en: 'Enacted (not yet in force; menthol banned)',
      cls: 'badge-purple',
    };
  }
  if (j.iso3 === 'AUS') {
    return {
      pt: 'Mentol proibido (combustíveis; vapes sob regime terapêutico)',
      en: 'Menthol banned (combustibles; e-cigarettes restricted via therapeutic framework)',
      cls: 'badge-green',
    };
  }
  if (j.iso3 === 'DNK') {
    return {
      pt: 'Mentol proibido (cigarros/HTP); tabaco e mentol em sachês de nicotina',
      en: 'Menthol banned (cigarettes/HTP); tobacco & menthol allowed in pouches',
      cls: 'badge-green',
    };
  }
  if (j.iso3 === 'FIN') {
    return {
      pt: 'Mentol proibido (cigarros/HTP); menta e mentol permitidos em sachês',
      en: 'Menthol banned (cigarettes/HTP); mint & menthol positive list in pouches',
      cls: 'badge-green',
    };
  }
  if (j.iso3 === 'BRA') {
    return {
      pt: 'Mentol proibido (parcialmente suspenso por liminares, aguardando STF Tema 1252)',
      en: 'Menthol banned (partially suspended by injunctions pending STF judgment)',
      cls: 'badge-amber',
    };
  }
  if (j.iso3 === 'NLD') {
    return {
      pt: 'Mentol proibido (inclusive como aditivo funcional desde abr/2025)',
      en: 'Menthol banned (including as functional inhalation additive since Apr 2025)',
      cls: 'badge-green',
    };
  }
  if (j.menthol_status === 'partial_or_product_specific') {
    if (j.iso3 === 'CHN') {
      return {
        pt: 'Mentol proibido apenas em cigarros eletrônicos',
        en: 'Menthol banned in e-cigarettes only',
        cls: 'badge-blue',
      };
    }
    if (j.iso3 === 'USA') {
      return {
        pt: 'Mentol proibido (apenas subnacional)',
        en: 'Menthol banned (subnational only)',
        cls: 'badge-blue',
      };
    }
  }
  return MENTHOL_LABELS[j.menthol_status] || { pt: j.menthol_status, en: j.menthol_status, cls: 'badge-slate' };
}

const CATEGORY_SHORT_LABELS = {
  packaging_labelling: { pt: 'Embalagem/Rotulagem', en: 'Packaging/Labelling' },
  sales_ban: { pt: 'Proibição de venda', en: 'Sales ban' },
  design_sensorial: { pt: 'Sensorial', en: 'Sensorial' },
  design_functional: { pt: 'Funcional', en: 'Functional' },
  design_health_concerns: { pt: 'Preocupações com a saúde', en: 'Health concerns' },
};

const STAGE_LABELS = {
  enacted_in_force: { pt: 'Promulgada / em vigor', en: 'Enacted / in force' },
  enacted_pending: { pt: 'Promulgada (vigência futura)', en: 'Enacted (pending)' },
  proposed_bill: { pt: 'Projeto / proposta', en: 'Proposed bill' },
  litigation_challenge: { pt: 'Litígio / judicialização', en: 'Litigation challenge' },
  reversed_repealed: { pt: 'Revogação / retirada', en: 'Reversed / withdrawn' },
  enforcement_update: { pt: 'Fiscalização / atualização', en: 'Enforcement / update' },
  product_launch: { pt: 'Lançamento de produto (aditivo/sabor)', en: 'Product launch (additive/flavour)' },
};

const MENTHOL_SIGNAL_LABELS = {
  banned: { pt: 'proibido', en: 'banned' },
  exempted: { pt: 'isento', en: 'exempted' },
  mentioned: { pt: 'mencionado', en: 'mentioned' },
};

const LAYER_CONFIGS = {
  taxonomy: {
    title_pt: 'Perfil Regulatório',
    title_en: 'Regulatory Profile',
    categories: [
      { key: 'functional', color: '#0f766e', pt: 'Funcional', en: 'Functional' },
      { key: 'sensorial_health', color: '#2563eb', pt: 'Sensorial e Preocupações com a Saúde', en: 'Sensorial and Health Concerns' },
      { key: 'sensorial_sales', color: '#0284c7', pt: 'Sensorial ou Proibição de Venda', en: 'Sensorial or Sales Ban' },
      { key: 'health_only', color: '#d97706', pt: 'Preocupações com a Saúde', en: 'Health Concerns' },
      { key: 'packaging_only', color: '#ea580c', pt: 'Apenas Embalagem e Rotulagem', en: 'Packaging & Labelling Only' },
      { key: 'reversed', color: '#dc2626', pt: 'Política revogada', en: 'Reversed policy' },
    ],
  },
  menthol: {
    title_pt: 'Status do Mentol',
    title_en: 'Menthol Regulation Status',
    categories: [
      { key: 'banned', color: '#0f766e', pt: 'Mentol proibido nacionalmente / por bloco', en: 'Menthol banned nationally / bloc-wide' },
      { key: 'partial_or_product_specific', color: '#2563eb', pt: 'Parcial (cigarros eletrônicos / subnacional)', en: 'Partial (e-cigarettes / subnational)' },
      { key: 'exempted', color: '#d97706', pt: 'Mentol isento / permitido', en: 'Menthol exempted / allowed' },
      { key: 'not_applicable', color: '#7c3aed', hatch: 'enacted', pt: 'Promulgada, ainda não vigente', en: 'Enacted (not yet in force)' },
      { key: 'reversed', color: '#dc2626', pt: 'Regulação revogada', en: 'Regulation reversed' },
    ],
  },
  status: {
    title_pt: 'Vigência Legal e Litígios',
    title_en: 'Legal Status & Litigation',
    categories: [
      { key: 'in_force', color: '#0f766e', pt: 'Em vigor', en: 'In force' },
      { key: 'in_force_litigation', color: '#d97706', hatch: 'litigation', pt: 'Litígios / Liminares', en: 'Litigation / Injunctions' },
      { key: 'enacted_not_operative', color: '#7c3aed', hatch: 'enacted', pt: 'Promulgada, ainda não vigente', en: 'Enacted (not yet in force)' },
      { key: 'reversed', color: '#dc2626', pt: 'Revogada', en: 'Reversed' },
    ],
  },
  updates: {
    title_pt: 'Atualizações Consolidadas 2025–2026',
    title_en: 'Consolidated 2025–2026 Updates',
    categories: [
      { key: 'updated_active', color: '#0284c7', pt: 'Atualizada em 2025–2026', en: 'Updated 2025–2026' },
      { key: 'updated_lit_pending', color: '#7c3aed', hatch: 'litigation', pt: 'Atualizada em 2025–2026 (litígio ou vigência futura)', en: 'Updated 2025–2026 (litigation or future date)' },
      { key: 'baseline_2024', color: '#64748b', pt: 'Mantida da linha de base de 2024', en: 'Unchanged from 2024 baseline' },
    ],
  },
  who_region: {
    title_pt: 'Regiões da OMS',
    title_en: 'WHO Regions',
    categories: [
      { key: 'EUR', color: '#2563eb', pt: 'EUR — Região Europeia', en: 'EUR — European Region' },
      { key: 'AFR', color: '#0f766e', pt: 'AFR — Região Africana', en: 'AFR — African Region' },
      { key: 'AMR', color: '#7c3aed', pt: 'AMR — Américas', en: 'AMR — Region of the Americas' },
      { key: 'EMR', color: '#d97706', pt: 'EMR — Mediterrâneo Oriental', en: 'EMR — Eastern Mediterranean' },
      { key: 'WPR', color: '#0284c7', pt: 'WPR — Pacífico Ocidental', en: 'WPR — Western Pacific' },
      { key: 'SEAR', color: '#db2777', pt: 'SEAR — Sudeste Asiático', en: 'SEAR — South-East Asia' },
    ],
  },
};

function t(key) {
  return (I18N[state.lang] && I18N[state.lang][key]) || I18N.en[key] || I18N.pt[key] || key;
}

function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function formatWithWhoRegion(name, whoRegion) {
  if (!name || !whoRegion) return name || '';
  const suffix = ` (${whoRegion})`;
  return name.endsWith(suffix) ? name : `${name}${suffix}`;
}

function getWhoRegionByIso(iso3) {
  if (!iso3 || iso3 === 'EUR' || iso3 === 'GLOBAL') return '';
  const jur = (state.policies?.jurisdictions || []).find((j) => j.iso3 === iso3);
  if (jur && jur.who_region) return jur.who_region;
  const feat = (state.d3Features || []).find((f) => f.properties?.iso3 === iso3);
  return feat?.properties?.who_region || '';
}

function getJurisdictionBaseName(j) {
  return String(state.lang === 'pt' ? (j?.name_pt || j?.name_en || '') : (j?.name_en || j?.name_pt || '')).trim();
}

function getJurisdictionSortParts(j) {
  const base = getJurisdictionBaseName(j);
  // Always sort mainland China before China - Hong Kong / China (Hong Kong) or any Chinese province/SAR
  if (j?.iso3 === 'CHN' || /^china$/i.test(base)) {
    return { group: 'china', rank: 0, sub: '' };
  }
  const cnSub = base.match(/^china\s*(?:[-–—:]\s*|\()(.+?)\)?$/i);
  if (cnSub || ['HKG', 'MAC', 'TWN'].includes(j?.iso3)) {
    return { group: 'china', rank: 1, sub: (cnSub ? cnSub[1] : base).trim() };
  }
  return { group: base, rank: 0, sub: '' };
}

function compareJurisdictionsByName(a, b, asc = true) {
  const pa = getJurisdictionSortParts(a);
  const pb = getJurisdictionSortParts(b);
  const locale = state.lang === 'pt' ? 'pt-BR' : 'en';
  const gCmp = pa.group.localeCompare(pb.group, locale, { sensitivity: 'base' });
  if (gCmp !== 0) return asc ? gCmp : -gCmp;
  if (pa.rank !== pb.rank) return pa.rank - pb.rank;
  const sCmp = pa.sub.localeCompare(pb.sub, locale, { sensitivity: 'base' });
  return asc ? sCmp : -sCmp;
}

function getJurisdictionName(j) {
  const base = state.lang === 'pt' ? j.name_pt : j.name_en;
  return formatWithWhoRegion(base, j.who_region);
}

function getCategoryKeyForLayer(j, layer) {
  if (layer === 'taxonomy') {
    if (j.status === 'reversed') return 'reversed';
    const tx = j.taxonomy_2024;
    if (tx.design_functional) return 'functional';
    if (tx.design_sensorial && tx.design_health_concerns) return 'sensorial_health';
    if (tx.design_sensorial || tx.sales_ban) return 'sensorial_sales';
    if (tx.design_health_concerns) return 'health_only';
    return 'packaging_only';
  }
  if (layer === 'menthol') {
    if (j.status === 'reversed') return 'reversed';
    return j.menthol_status;
  }
  if (layer === 'status') {
    return j.status;
  }
  if (layer === 'updates') {
    if (!j.has_2025_2026_update) return 'baseline_2024';
    return j.status === 'in_force' ? 'updated_active' : 'updated_lit_pending';
  }
  if (layer === 'who_region') {
    return j.who_region;
  }
  return 'baseline_2024';
}

function getColorForJurisdiction(j) {
  const cfg = LAYER_CONFIGS[state.layer];
  const key = getCategoryKeyForLayer(j, state.layer);
  const found = cfg.categories.find((c) => c.key === key);
  return found ? found.color : '#64748b';
}

const HATCH_PALETTE_COLORS = [
  '#0f766e', '#2563eb', '#0284c7', '#d97706',
  '#ea580c', '#7c3aed', '#dc2626', '#64748b', '#db2777',
];

function getHatchTypeForJurisdiction(j) {
  if (!j) return null;
  if (j.status === 'enacted_not_operative') return 'enacted';
  if (j.status === 'in_force_litigation') return 'litigation';
  return null;
}

function getFillForJurisdiction(j) {
  const hex = getColorForJurisdiction(j);
  const hatch = getHatchTypeForJurisdiction(j);
  if (hatch && HATCH_PALETTE_COLORS.includes(hex)) {
    return hatch === 'enacted'
      ? `url(#hatch-enacted-${hex.slice(1)})`
      : `url(#hatch-lit-${hex.slice(1)})`;
  }
  return hex;
}

function buildSwatchCssStyle(hex, hatchType) {
  if (!hatchType) return `background:${hex};`;
  const isNeutral = !hex;
  const bg = isNeutral ? '#ffffff' : hex;
  const line = isNeutral ? '#334155' : 'rgba(255,255,255,0.78)';
  if (hatchType === 'enacted') {
    return `background:repeating-linear-gradient(0deg, ${bg} 0px, ${bg} 2.5px, ${line} 2.5px, ${line} 4.3px);`;
  }
  return `background:repeating-linear-gradient(-45deg, ${bg} 0px, ${bg} 3px, ${line} 3px, ${line} 4.8px);`;
}

function matchesLegalStatusFilter(j, stFilter) {
  if (!stFilter || stFilter === 'all') return true;
  if (stFilter === 'in_force') {
    return j.status === 'in_force' || j.status === 'in_force_litigation';
  }
  if (stFilter === 'in_force_uncontested') {
    return j.status === 'in_force';
  }
  if (stFilter === 'local_litigation') {
    return Boolean(j.has_local_litigation);
  }
  return j.status === stFilter;
}

function buildJurisdictionSearchBlob(j) {
  const stInfo = STATUS_LABELS[j.status] || { pt: j.status, en: j.status };
  const menInfo = getMentholBadgeInfo(j);
  const measuresTxt = (j.regulatory_measures || [])
    .map((m) => [m.legal_act_en, m.legal_act_pt, m.provision, m.exceptions_en, m.exceptions_pt, (m.products || []).join(' ')].join(' '))
    .join(' ');
  return [
    j.iso3,
    j.name_en,
    j.name_pt,
    j.who_region,
    j.regional_bloc || '',
    stInfo.en || '',
    stInfo.pt || '',
    menInfo.en || '',
    menInfo.pt || '',
    j.national_summary_en || '',
    j.national_summary_pt || '',
    j.regional_baseline_en || '',
    j.regional_baseline_pt || '',
    j.menthol_note_en || '',
    j.menthol_note_pt || '',
    j.update_2025_2026_summary_en || '',
    j.update_2025_2026_summary_pt || '',
    j.legal_notes_en || '',
    j.legal_notes_pt || '',
    j.local_litigation_note_en || '',
    j.local_litigation_note_pt || '',
    j.has_local_litigation ? 'local litigation injunctions litígios liminares locais' : '',
    (j.subnational_entries || []).join(' '),
    (j.subnational_entries_pt || []).join(' '),
    (j.products_covered || []).join(' '),
    getJurisdictionProductSearchText(j),
    j.products_note_en || '',
    j.products_note_pt || '',
    measuresTxt,
  ]
    .join(' ')
    .toLowerCase();
}

function matchesTextSearch(j, rawQuery) {
  const q = String(rawQuery || '').trim().toLowerCase();
  if (!q) return true;
  return buildJurisdictionSearchBlob(j).includes(q);
}

function getProductBreakdownForExport(j, includeBroadScope = true) {
  const explicitBuckets = getJurisdictionProductBuckets(j, false);
  const fullBuckets = getJurisdictionProductBuckets(j, includeBroadScope);
  const unionOf = (b) => {
    const out = new Set();
    for (const k of ['additive_ban_in_force', 'product_banned_outright', 'enacted_pending', 'subnational_only']) {
      for (const p of b[k] || []) out.add(p);
    }
    return out;
  };
  const expSet = unionOf(explicitBuckets);
  const fullSet = unionOf(fullBuckets);
  const inferred = [...fullSet].filter((p) => !expSet.has(p));
  return {
    explicit: [...expSet],
    inferred_broad_scope: inferred,
  };
}

function getRuleBasisSummaryForQuery(j, selectedProducts, measureMode, includeBroadScope) {
  const targets = resolveProductFilterKeys(selectedProducts);
  const measures = Array.isArray(j.regulatory_measures) ? j.regulatory_measures : [];
  const badges = [];
  if (!targets.length) return badges;
  const matchedMeasures = measures.filter((m) => (m.products || []).some((p) => targets.includes(p)));
  for (const m of matchedMeasures) {
    if (m.rule_scope === 'product_category_ban_outright') {
      badges.push({ key: 'outright', pt: 'Proibição integral do produto', en: 'Product banned outright', cls: 'badge-red' });
    } else if (m.rule_scope === 'partial_flavour_restriction_permitting_menthol' || m.menthol_treatment === 'permitted_specific') {
      badges.push({ key: 'menthol_permitted', pt: 'Restrição de sabor (mentol permitido)', en: 'Flavour restriction (menthol permitted)', cls: 'badge-amber' });
    } else if (m.rule_scope === 'additive_flavour_ban') {
      const mTxt = m.menthol_treatment === 'prohibited'
        ? { pt: 'Restrição de aditivos (mentol proibido)', en: 'Additive/flavour ban (menthol prohibited)', cls: 'badge-green' }
        : { pt: 'Restrição de sabores/aditivos', en: 'Additive/flavour restriction', cls: 'badge-blue' };
      badges.push({ key: 'additive_ban_' + m.menthol_treatment, ...mTxt });
    } else if (m.rule_scope === 'packaging_descriptor_restriction') {
      badges.push({ key: 'packaging', pt: 'Restrição de embalagem/descritores', en: 'Packaging/descriptor restriction', cls: 'badge-slate' });
    }
  }
  const brk = getProductBreakdownForExport(j, includeBroadScope);
  if (includeBroadScope && targets.some((t) => brk.inferred_broad_scope.includes(t))) {
    badges.push({ key: 'broad_inferred', pt: 'Incluído por lei geral', en: 'Included via broad law', cls: 'badge-sky' });
  }
  const seen = new Set();
  return badges.filter((b) => {
    if (seen.has(b.key)) return false;
    seen.add(b.key);
    return true;
  });
}

function evaluateMentholProductMatch(j, mentholFilter, selectedProducts, measureMode, includeBroadScope, matchLogic, strictProductMenthol = true) {
  if (mentholFilter !== 'all' && j.menthol_status !== mentholFilter) {
    return { matches: false, excludedByStrictMenthol: false, badges: [] };
  }
  if (!matchesProductFilter(j, selectedProducts, measureMode, includeBroadScope, matchLogic)) {
    return { matches: false, excludedByStrictMenthol: false, badges: [] };
  }
  const targets = resolveProductFilterKeys(selectedProducts);
  const badges = getRuleBasisSummaryForQuery(j, selectedProducts, measureMode, includeBroadScope);

  if (mentholFilter === 'banned' && targets.length > 0 && strictProductMenthol) {
    const measures = Array.isArray(j.regulatory_measures) ? j.regulatory_measures : [];
    const relevant = measures.filter((m) => (m.products || []).some((p) => targets.includes(p)));
    const modeRelevant = measureMode === 'additive_ban_in_force'
      ? relevant.filter((m) => m.rule_scope !== 'product_category_ban_outright')
      : relevant;
    const hasPermittedMenthol = modeRelevant.some(
      (m) => m.menthol_treatment === 'permitted_specific' || m.menthol_treatment === 'exempted' || m.rule_scope === 'partial_flavour_restriction_permitting_menthol'
    );
    const hasProhibitedMenthol = modeRelevant.some((m) => m.menthol_treatment === 'prohibited');
    if (hasPermittedMenthol && !hasProhibitedMenthol) {
      return { matches: false, excludedByStrictMenthol: true, badges };
    }
  }
  return { matches: true, excludedByStrictMenthol: false, badges };
}

function renderMentholProductNotice(containerId, context) {
  const el = document.getElementById(containerId);
  if (!el || !state.policies) return;
  const isMap = context === 'map';
  const mentholVal = isMap ? state.filters.menthol : state.dirMentholFilter;
  const prodSet = isMap ? state.filters.products : state.dirProducts;
  const prodMode = isMap ? state.filters.productMode : state.dirProductMode;
  const broad = isMap ? state.filters.includeBroadScope : state.dirIncludeBroadScope;
  const matchLogic = isMap ? state.filters.productMatch : state.dirProductMatch;
  const strict = isMap ? state.filters.strictProductMenthol : state.dirStrictProductMenthol;

  if (mentholVal === 'all' || prodSet.size === 0) {
    el.hidden = true;
    el.innerHTML = '';
    return;
  }

  const excludedNames = [];
  for (const j of state.policies.jurisdictions) {
    const ev = evaluateMentholProductMatch(j, mentholVal, prodSet, prodMode, broad, matchLogic, true);
    if (ev.excludedByStrictMenthol) {
      excludedNames.push(getJurisdictionName(j));
    }
  }

  const chkId = isMap ? 'map-strict-menthol-chk' : 'dir-strict-menthol-chk';
  const exclText = excludedNames.length
    ? (state.lang === 'pt'
        ? `<div class="mt-4"><strong>Perfis com regra distinta por produto (${excludedNames.length}):</strong> ${escapeHtml(excludedNames.join(', '))} — ex.: proíbe mentol em combustíveis, mas permite mentol em vaporizadores terapêuticos. ${strict ? '<em>Excluído da consulta estrita por produto.</em>' : '<em>Incluído em modo jurisdicional (ver selo de regra).</em>'}</div>`
        : `<div class="mt-4"><strong>Profiles with product-specific exceptions (${excludedNames.length}):</strong> ${escapeHtml(excludedNames.join(', '))} — e.g., bans menthol in combustibles while permitting menthol in therapeutic vapes. ${strict ? '<em>Excluded under strict product-level match.</em>' : '<em>Included at jurisdiction level (see rule badge).</em>'}</div>`)
    : '';

  el.hidden = false;
  el.innerHTML = state.lang === 'pt'
    ? `
      <div class="alert-box alert-warn" style="margin:0;padding:8px 10px;font-size:12px;">
        <strong>Combinação Mentol + Produto:</strong> O filtro de mentol avalia a jurisdição e pode diferir da regra específica de cada produto (proibição integral do dispositivo, restrição de aditivos/sabores ou permissão específica de mentol).
        ${exclText}
        <label class="chk-item mt-6" style="font-size:12px;">
          <input type="checkbox" id="${chkId}" ${strict ? 'checked' : ''} />
          <span>Exigir que a proibição de mentol se aplique especificamente ao(s) produto(s) selecionado(s)</span>
        </label>
      </div>
    `
    : `
      <div class="alert-box alert-warn" style="margin:0;padding:8px 10px;font-size:12px;">
        <strong>Menthol + Product Combination:</strong> Menthol status is a jurisdiction-level indicator and may differ from product-specific rules (outright device ban, additive/flavour restriction, or specific menthol allowance).
        ${exclText}
        <label class="chk-item mt-6" style="font-size:12px;">
          <input type="checkbox" id="${chkId}" ${strict ? 'checked' : ''} />
          <span>Require menthol prohibition specifically on selected product(s)</span>
        </label>
      </div>
    `;

  const chk = document.getElementById(chkId);
  if (chk) {
    chk.addEventListener('change', (e) => {
      if (isMap) {
        state.filters.strictProductMenthol = e.target.checked;
        renderSidebarAndMap();
      } else {
        state.dirStrictProductMenthol = e.target.checked;
        renderDirectory();
      }
    });
  }
}

function matchesFilters(j) {
  const f = state.filters;
  if (!matchesTextSearch(j, f.search)) return false;
  if (f.taxonomy.size > 0) {
    for (const cat of f.taxonomy) {
      if (!j.taxonomy_2024[cat]) return false;
    }
  }
  if (f.who !== 'all' && j.who_region !== f.who) return false;
  const mp = evaluateMentholProductMatch(
    j,
    f.menthol,
    f.products,
    f.productMode,
    f.includeBroadScope,
    f.productMatch,
    f.strictProductMenthol
  );
  if (!mp.matches) return false;
  if (!matchesLegalStatusFilter(j, f.status)) return false;
  if (f.only2025 && !j.has_2025_2026_update) return false;
  if (state.legendFocus) {
    if (state.legendFocus === 'in_force_litigation') {
      if (j.status !== 'in_force_litigation') return false;
    } else if (state.legendFocus === 'enacted_not_operative') {
      if (j.status !== 'enacted_not_operative') return false;
    } else if (getCategoryKeyForLayer(j, state.layer) !== state.legendFocus) {
      return false;
    }
  }
  return true;
}

function getFilteredJurisdictions() {
  if (!state.policies) return [];
  return state.policies.jurisdictions.filter(matchesFilters);
}

/* INIT & DATA LOADING */
async function bootstrap() {
  const [policiesRes, usRes, refsRes, geoRes, newsRes, triageRes] = await Promise.all([
    fetch('data/policies.json', { cache: 'no-cache' }),
    fetch('data/us_local.json', { cache: 'no-cache' }),
    fetch('data/references.json', { cache: 'no-cache' }),
    fetch('data/world.geojson'),
    fetch('data/news_updates.json', { cache: 'no-cache' }).catch(() => null),
    fetch('data/proposal_triage_2026.json', { cache: 'no-cache' }).catch(() => null),
  ]);

  state.policies = await policiesRes.json();
  state.usLocal = await usRes.json();
  const refs = await refsRes.json();
  state.referencesList = [...refs].sort((a, b) => a.id - b.id);
  state.referencesById = Object.fromEntries(refs.map((r) => [r.id, r]));
  state.worldGeo = await geoRes.json();
  if (newsRes && newsRes.ok) {
    state.newsData = await newsRes.json();
  }
  if (triageRes && triageRes.ok) {
    state.triageData = await triageRes.json();
  }

  bindEvents();
  updateKpis();
  initMap();
  applyLanguage();
  resetMapView(false);
}

function updateKpis() {
  if (!state.policies) return;
  const jurs = state.policies.jurisdictions || [];
  const totalN = jurs.length;
  const inForceUncontestedN = jurs.filter((j) => j.status === 'in_force').length;
  const inForceLitN = jurs.filter((j) => j.status === 'in_force_litigation').length;
  const inForceTotalN = inForceUncontestedN + inForceLitN;
  const mentholN = jurs.filter((j) => j.menthol_status === 'banned').length;
  const pendN = jurs.filter((j) => j.status === 'enacted_not_operative').length;
  const revN = jurs.filter((j) => j.status === 'reversed').length;

  document.getElementById('kpi-total').textContent = totalN;
  document.getElementById('kpi-in-force').textContent = inForceTotalN;
  document.getElementById('kpi-menthol').textContent = mentholN;

  const pendingEl = document.getElementById('kpi-pending-note');
  if (pendingEl) {
    pendingEl.textContent =
      state.lang === 'pt'
        ? `${inForceUncontestedN} sem litígio nacional + ${inForceLitN} sob litígio · ${pendN} ${pendN === 1 ? 'promulgada' : 'promulgadas'} · ${revN} ${revN === 1 ? 'revogada' : 'revogadas'}`
        : `${inForceUncontestedN} uncontested + ${inForceLitN} under national litigation · ${pendN} pending · ${revN} reversed`;
  }

  const radarCount = state.newsData ? state.newsData.metadata.total_items : 0;
  document.getElementById('kpi-radar-count').textContent = radarCount;
  document.getElementById('nav-radar-badge').textContent = radarCount;
  if (state.newsData) {
    const yearCounts = {};
    for (const a of state.newsData.articles || []) {
      const yr = (a.published_date || '').slice(0, 4);
      if (/^\d{4}$/.test(yr)) {
        yearCounts[yr] = (yearCounts[yr] || 0) + 1;
      }
    }
    const years = Object.keys(yearCounts).sort((a, b) => a.localeCompare(b));
    const unitFor = (n) =>
      state.lang === 'pt'
        ? (n === 1 ? 'alerta' : 'alertas')
        : (n === 1 ? 'alert' : 'alerts');
    document.getElementById('kpi-radar-sub').textContent = years.length
      ? years.map((yr) => `${yr} - ${yearCounts[yr]} ${unitFor(yearCounts[yr])}`).join(' / ')
      : t('kpi_radar_sub_default');
  } else {
    document.getElementById('kpi-radar-sub').textContent = t('kpi_radar_sub_default');
  }
}

/* D3-GEO CARTOGRAPHIC MAP */
function populateMapDefs(defs) {
  const oceanGrad = defs
    .append('radialGradient')
    .attr('id', 'ocean-grad')
    .attr('cx', '45%')
    .attr('cy', '42%')
    .attr('r', '66%');
  oceanGrad.append('stop').attr('offset', '0%').attr('stop-color', '#edf5fc');
  oceanGrad.append('stop').attr('offset', '100%').attr('stop-color', '#cde0f2');

  const shadow = defs
    .append('filter')
    .attr('id', 'land-shadow')
    .attr('x', '-4%')
    .attr('y', '-4%')
    .attr('width', '108%')
    .attr('height', '108%');
  shadow
    .append('feDropShadow')
    .attr('dx', 0)
    .attr('dy', 1.6)
    .attr('stdDeviation', 1.8)
    .attr('flood-color', '#0f2942')
    .attr('flood-opacity', 0.13);

  for (const hex of HATCH_PALETTE_COLORS) {
    const pLit = defs
      .append('pattern')
      .attr('id', `hatch-lit-${hex.slice(1)}`)
      .attr('width', 7)
      .attr('height', 7)
      .attr('patternUnits', 'userSpaceOnUse')
      .attr('patternTransform', 'rotate(45)');
    pLit.append('rect').attr('width', 7).attr('height', 7).attr('fill', hex);
    pLit.append('line')
      .attr('x1', 0)
      .attr('y1', 0)
      .attr('x2', 0)
      .attr('y2', 7)
      .attr('stroke', '#ffffff')
      .attr('stroke-width', 2.2)
      .attr('stroke-opacity', 0.72);

    const pEnacted = defs
      .append('pattern')
      .attr('id', `hatch-enacted-${hex.slice(1)}`)
      .attr('width', 6)
      .attr('height', 6)
      .attr('patternUnits', 'userSpaceOnUse');
    pEnacted.append('rect').attr('width', 6).attr('height', 6).attr('fill', hex);
    pEnacted.append('line')
      .attr('x1', 0)
      .attr('y1', 3)
      .attr('x2', 6)
      .attr('y2', 3)
      .attr('stroke', '#ffffff')
      .attr('stroke-width', 2)
      .attr('stroke-opacity', 0.78);
  }

  const pLegEnacted = defs
    .append('pattern')
    .attr('id', 'legend-hatch-enacted')
    .attr('width', 6)
    .attr('height', 4.5)
    .attr('patternUnits', 'userSpaceOnUse');
  pLegEnacted.append('rect').attr('width', 6).attr('height', 4.5).attr('fill', '#ffffff');
  pLegEnacted.append('line')
    .attr('x1', 0)
    .attr('y1', 2.25)
    .attr('x2', 6)
    .attr('y2', 2.25)
    .attr('stroke', '#334155')
    .attr('stroke-width', 1.6);

  const pLegLit = defs
    .append('pattern')
    .attr('id', 'legend-hatch-litigation')
    .attr('width', 6)
    .attr('height', 6)
    .attr('patternUnits', 'userSpaceOnUse')
    .attr('patternTransform', 'rotate(45)');
  pLegLit.append('rect').attr('width', 6).attr('height', 6).attr('fill', '#ffffff');
  pLegLit.append('line')
    .attr('x1', 0)
    .attr('y1', 0)
    .attr('x2', 0)
    .attr('y2', 6)
    .attr('stroke', '#334155')
    .attr('stroke-width', 1.6);
}

function getProjectionFactory(type) {
  return type === 'naturalEarth1' ? d3.geoNaturalEarth1 : d3.geoEqualEarth;
}

function computeProjection(width, height, rightPad, topPad = 48, bottomPad = 24) {
  const factory = getProjectionFactory(state.projectionType);
  const fc = { type: 'FeatureCollection', features: state.d3Features };
  return factory()
    .rotate([-10, 0])
    .fitExtent([[18, topPad], [Math.max(width - rightPad, 340), Math.max(height - bottomPad, 220)]], fc);
}

function showMapTooltip(event, html) {
  const tip = document.getElementById('map-tooltip');
  const stage = document.querySelector('.map-stage');
  if (!tip || !stage) return;
  tip.innerHTML = html;
  tip.style.display = 'block';
  const rect = stage.getBoundingClientRect();
  let left = event.clientX - rect.left + 14;
  let top = event.clientY - rect.top - 12;
  if (left + 250 > rect.width) left = event.clientX - rect.left - 255;
  if (top + 80 > rect.height) top = rect.height - 86;
  if (top < 8) top = 8;
  tip.style.left = `${left}px`;
  tip.style.top = `${top}px`;
}

function hideMapTooltip() {
  const tip = document.getElementById('map-tooltip');
  if (tip) tip.style.display = 'none';
}

function initMap() {
  const mapEl = document.getElementById('map');
  state.d3Width = mapEl.clientWidth || 1000;
  state.d3Height = mapEl.clientHeight || 640;

  state.d3Features = (state.worldGeo?.features || []).filter((f) => f.properties.iso3 !== 'ATA');
  state.featuresByIso = Object.fromEntries(state.d3Features.map((f) => [f.properties.iso3, f]));

  const svg = d3.select('#d3-map-svg')
    .attr('viewBox', `0 0 ${state.d3Width} ${state.d3Height}`);
  svg.selectAll('*').remove();

  const defs = svg.append('defs');
  populateMapDefs(defs);

  const rootG = svg.append('g').attr('id', 'd3-zoom-group');
  rootG.append('path').attr('class', 'ocean-sphere').attr('fill', 'url(#ocean-grad)').attr('stroke', '#93b4d4').attr('stroke-width', 1.2);
  rootG.append('path').attr('class', 'map-graticule').attr('fill', 'none').attr('stroke', '#b8d0e6').attr('stroke-width', 0.45).attr('stroke-dasharray', '2,2');
  const landG = rootG.append('g').attr('class', 'land-layer').attr('filter', 'url(#land-shadow)');
  rootG.append('g').attr('class', 'marker-layer');
  rootG.append('g').attr('class', 'selection-layer').attr('pointer-events', 'none');

  const zoom = d3.zoom()
    .scaleExtent([1, 10])
    .on('zoom', (event) => {
      state.d3ZoomK = event.transform.k;
      rootG.attr('transform', event.transform.toString());
      const invSqrt = 1 / Math.pow(state.d3ZoomK, 0.55);
      rootG.selectAll('.land-layer path').attr('stroke-width', function () {
        const base = Number(this.getAttribute('data-base-sw') || 0.7);
        return (base * invSqrt).toFixed(2);
      });
      rootG.selectAll('.marker-layer circle').attr('r', function () {
        const base = Number(this.getAttribute('data-base-r') || 6);
        return (base * invSqrt).toFixed(2);
      }).attr('stroke-width', function () {
        const baseSw = Number(this.getAttribute('data-base-sw') || 1.6);
        return (baseSw * invSqrt).toFixed(2);
      });
      rootG.selectAll('.selection-layer path').attr('stroke-width', function () {
        const baseSw = Number(this.getAttribute('data-base-sw') || 2.5);
        return (baseSw * invSqrt).toFixed(2);
      });
      rootG.selectAll('.selection-layer circle')
        .attr('r', function () {
          const baseR = Number(this.getAttribute('data-base-r') || 14);
          return (baseR * invSqrt).toFixed(2);
        })
        .attr('stroke-width', function () {
          const baseSw = Number(this.getAttribute('data-base-sw') || 2);
          return (baseSw * invSqrt).toFixed(2);
        });
      rootG.selectAll('.selection-layer .selection-beacon-outer')
        .attr('stroke-dasharray', `${(4 * invSqrt).toFixed(2)},${(3 * invSqrt).toFixed(2)}`);
    });

  svg.call(zoom);
  state.d3Svg = svg;
  state.d3RootG = rootG;
  state.d3Zoom = zoom;

  const byIso = Object.fromEntries(state.policies.jurisdictions.map((j) => [j.iso3, j]));

  function resetRestingLandStrokes() {
    const invSqrt = 1 / Math.pow(state.d3ZoomK || 1, 0.55);
    landG.selectAll('path')
      .attr('stroke', (pf) => {
        const pr = byIso[pf.properties.iso3];
        if (!pr) return '#cbd5e1';
        return matchesFilters(pr) ? '#ffffff' : '#94a3b8';
      })
      .attr('stroke-width', function () {
        const baseSw = Number(this.getAttribute('data-base-sw') || 0.7);
        return (baseSw * invSqrt).toFixed(2);
      });
  }

  landG.selectAll('path')
    .data(state.d3Features)
    .join('path')
    .attr('class', (f) => `country-poly iso-${f.properties.iso3}`)
    .attr('stroke-linejoin', 'round')
    .style('cursor', (f) => (byIso[f.properties.iso3] ? 'pointer' : 'default'))
    .on('mouseenter', function (event, f) {
      resetRestingLandStrokes();
      const reg = byIso[f.properties.iso3];
      d3.select(this).attr('stroke', '#0f2942').attr('stroke-width', (1.8 / Math.pow(state.d3ZoomK, 0.55)).toFixed(2)).raise();
      const name = reg
        ? getJurisdictionName(reg)
        : (state.lang === 'pt' ? (f.properties.name_pt || f.properties.name_en) : f.properties.name_en);
      showMapTooltip(event, buildTooltipHtml(reg, name, f.properties.who_region || ''));
    })
    .on('mousemove', (event, f) => {
      const reg = byIso[f.properties.iso3];
      const name = reg
        ? getJurisdictionName(reg)
        : (state.lang === 'pt' ? (f.properties.name_pt || f.properties.name_en) : f.properties.name_en);
      showMapTooltip(event, buildTooltipHtml(reg, name, f.properties.who_region || ''));
    })
    .on('mouseleave', function () {
      resetRestingLandStrokes();
      hideMapTooltip();
    })
    .on('click', (event, f) => {
      const reg = byIso[f.properties.iso3];
      if (reg) openCountryDrawer(reg.iso3);
    });

  if (typeof ResizeObserver !== 'undefined') {
    let resizeRaf = null;
    new ResizeObserver(() => {
      // Defer to the next frame to avoid "ResizeObserver loop completed with undelivered notifications".
      if (resizeRaf) cancelAnimationFrame(resizeRaf);
      resizeRaf = requestAnimationFrame(() => {
        resizeRaf = null;
        if (state.view === 'map') resizeMap();
      });
    }).observe(mapEl);
  }
}

function resizeMap() {
  if (!state.d3Svg || !state.d3Features.length) return;
  const mapEl = document.getElementById('map');
  const w = mapEl.clientWidth || state.d3Width || 1000;
  const h = mapEl.clientHeight || state.d3Height || 640;
  if (w < 100 || h < 100) return;

  state.d3Width = w;
  state.d3Height = h;
  state.d3Svg.attr('viewBox', `0 0 ${w} ${h}`);

  const legendEl = document.getElementById('map-legend');
  const legendW = legendEl ? (legendEl.offsetWidth || 248) : 248;
  const isMobileLegendBelow = window.innerWidth <= 768;
  const rightPad = !isMobileLegendBelow && w > 640 ? legendW + 28 : 16;

  state.d3Projection = computeProjection(w, h, rightPad, isMobileLegendBelow ? 46 : 22, isMobileLegendBelow ? 12 : 20);
  state.d3Path = d3.geoPath(state.d3Projection);

  state.d3RootG.select('.ocean-sphere').datum({ type: 'Sphere' }).attr('d', state.d3Path);
  state.d3RootG.select('.map-graticule').datum(d3.geoGraticule10()).attr('d', state.d3Path);
  state.d3RootG.selectAll('.land-layer path').attr('d', state.d3Path);

  state.d3RootG.selectAll('.marker-layer circle')
    .attr('cx', (j) => (state.d3Projection([j.centroid[1], j.centroid[0]]) || [0, 0])[0])
    .attr('cy', (j) => (state.d3Projection([j.centroid[1], j.centroid[0]]) || [0, 0])[1]);

  updateMapSelectionHighlight();
}

function resetMapView(animate = true) {
  if (!state.d3Svg || !state.d3Zoom) return;
  resizeMap();
  if (animate) {
    state.d3Svg.transition().duration(320).call(state.d3Zoom.transform, d3.zoomIdentity);
  } else {
    state.d3Svg.call(state.d3Zoom.transform, d3.zoomIdentity);
  }
}

function buildTooltipHtml(reg, fallbackName, fallbackWhoRegion = '') {
  if (!reg) {
    return `<strong>${escapeHtml(formatWithWhoRegion(fallbackName, fallbackWhoRegion))}</strong><br/><span>${escapeHtml(t('no_reg'))}</span>`;
  }
  const st = STATUS_LABELS[reg.status]?.[state.lang] || reg.status;
  const stCore = st.replace(/\)+$/, '').trim();
  let men = getMentholBadgeInfo(reg)[state.lang];
  if (stCore && men && men.toLowerCase().startsWith(stCore.toLowerCase())) {
    const rest = men
      .slice(stCore.length)
      .replace(/^[\s;,(]+/, '')
      .replace(/\)+$/, '')
      .trim();
    men = rest ? rest.charAt(0).toUpperCase() + rest.slice(1) : '';
  }
  const subline = men ? `${st} · ${men}` : st;
  return `
    <strong>${escapeHtml(getJurisdictionName(reg))}</strong><br/>
    <span>${escapeHtml(subline)}</span>
  `;
}

function renderSidebarAndMap() {
  if (!state.policies) return;
  const filtered = getFilteredJurisdictions();
  const byIso = Object.fromEntries(
    state.policies.jurisdictions.map((j) => [j.iso3, j])
  );

  renderLegend();
  resizeMap();

  if (state.d3RootG) {
    const invSqrt = 1 / Math.pow(state.d3ZoomK || 1, 0.55);
    state.d3RootG.selectAll('.land-layer path')
      .attr('fill', (f) => {
        const reg = byIso[f.properties.iso3];
        return reg ? getFillForJurisdiction(reg) : '#eef2f6';
      })
      .attr('fill-opacity', (f) => {
        const reg = byIso[f.properties.iso3];
        if (!reg) return 1;
        return matchesFilters(reg) ? 0.96 : 0.22;
      })
      .attr('stroke', (f) => {
        const reg = byIso[f.properties.iso3];
        if (!reg) return '#cbd5e1';
        return matchesFilters(reg) ? '#ffffff' : '#94a3b8';
      })
      .attr('data-base-sw', (f) => {
        const reg = byIso[f.properties.iso3];
        if (!reg) return 0.55;
        return matchesFilters(reg) ? 0.85 : 0.55;
      })
      .attr('stroke-width', function () {
        const base = Number(this.getAttribute('data-base-sw') || 0.6);
        return (base * invSqrt).toFixed(2);
      });

    const markerData = state.policies.jurisdictions.filter((j) => j.needs_marker);
    const markers = state.d3RootG.select('.marker-layer')
      .selectAll('circle')
      .data(markerData, (j) => j.iso3)
      .join('circle')
      .attr('class', (j) => `country-marker iso-marker-${j.iso3}`)
      .style('cursor', 'pointer')
      .on('mouseenter', function (event, j) {
        showMapTooltip(event, buildTooltipHtml(j, getJurisdictionName(j)));
      })
      .on('mousemove', (event, j) => {
        showMapTooltip(event, buildTooltipHtml(j, getJurisdictionName(j)));
      })
      .on('mouseleave', hideMapTooltip)
      .on('click', (event, j) => openCountryDrawer(j.iso3));

    markers
      .attr('cx', (j) => (state.d3Projection([j.centroid[1], j.centroid[0]]) || [0, 0])[0])
      .attr('cy', (j) => (state.d3Projection([j.centroid[1], j.centroid[0]]) || [0, 0])[1])
      .attr('data-base-r', (j) => (matchesFilters(j) ? 5.6 : 4.2))
      .attr('r', (j) => ((matchesFilters(j) ? 5.6 : 4.2) * invSqrt).toFixed(2))
      .attr('fill', (j) => getFillForJurisdiction(j))
      .attr('fill-opacity', (j) => (matchesFilters(j) ? 0.96 : 0.25))
      .attr('stroke', '#ffffff')
      .attr('stroke-width', (1.6 * invSqrt).toFixed(2));
  }

  const totalCount = state.policies.jurisdictions.length;
  const matchText =
    state.lang === 'pt'
      ? `${filtered.length} de ${totalCount} jurisdições`
      : `${filtered.length} of ${totalCount} jurisdictions`;
  document.getElementById('sidebar-match-count').textContent = matchText;
  const mapCountEl = document.getElementById('map-match-count');
  if (mapCountEl) {
    mapCountEl.textContent = matchText;
    mapCountEl.classList.toggle('is-filtered', filtered.length < totalCount);
  }

  renderMentholProductNotice('map-menthol-product-notice', 'map');
  const sortedFiltered = [...filtered].sort((a, b) => compareJurisdictionsByName(a, b, true));
  const listEl = document.getElementById('sidebar-country-list');
  const showRuleBadges = state.filters.products.size > 0;
  listEl.innerHTML = sortedFiltered
    .map((j) => {
      const swStyle = buildSwatchCssStyle(getColorForJurisdiction(j), getHatchTypeForJurisdiction(j));
      const rBadges = showRuleBadges
        ? getRuleBasisSummaryForQuery(j, state.filters.products, state.filters.productMode, state.filters.includeBroadScope)
            .map((b) => `<span class="badge ${b.cls}" style="font-size:10px;padding:1px 5px;margin-top:3px;display:inline-block;">${escapeHtml(b[state.lang])}</span>`)
            .join(' ')
        : '';
      return `
        <li class="country-quick-item${j.iso3 === state.selectedIso ? ' selected' : ''}" data-iso="${j.iso3}">
          <span>
            <span class="legend-swatch" style="display:inline-block;width:10px;height:10px;${swStyle}margin-right:6px;vertical-align:middle;"></span>
            <strong>${escapeHtml(getJurisdictionName(j))}</strong>
            ${rBadges ? `<div style="margin-left:16px;">${rBadges}</div>` : ''}
          </span>
          <span class="badge badge-slate">${j.iso3}</span>
        </li>
      `;
    })
    .join('');

  listEl.querySelectorAll('.country-quick-item').forEach((el) => {
    el.addEventListener('click', () => {
      const iso = el.dataset.iso;
      focusCountryOnMap(iso);
      openCountryDrawer(iso);
    });
  });

  updateMapSelectionHighlight();
}

function renderLegend() {
  const cfg = LAYER_CONFIGS[state.layer];
  const title = state.lang === 'pt' ? cfg.title_pt : cfg.title_en;
  const hint = state.lang === 'pt' ? 'clique para filtrar' : 'click to isolate';
  const el = document.getElementById('map-legend');
  const showOverlayKeys = state.layer === 'taxonomy';
  const legendTipByKey = {
    functional: state.lang === 'pt'
      ? 'Proíbe aditivos pela sua função no produto (ex.: aromatizar ou mascarar sabor), independentemente da concentração percebida.'
      : 'Bans additives by technological function (e.g., flavouring or palatability) regardless of whether taste is noticeable.',
    sensorial_health: state.lang === 'pt'
      ? 'Combina proibição de sabores característicos perceptíveis (Sensorial) com restrições a substâncias tóxicas CMR ou que facilitam absorção de nicotina (Preocupações com a Saúde).'
      : 'Combines bans on noticeable characterizing flavours (Sensorial) with limits on CMR toxicants or nicotine-uptake additives (Health Concerns).',
    sensorial_sales: state.lang === 'pt'
      ? 'Veda produtos com odor/sabor característico perceptível diferente de tabaco e/ou proíbe sua venda no varejo.'
      : 'Prohibits characterizing smells/tastes other than tobacco and/or bans retail sales of flavoured products.',
    health_only: state.lang === 'pt'
      ? 'Restringe aditivos tóxicos (CMR), corantes de emissão, estimulantes ou facilitadores da absorção de nicotina.'
      : 'Restricts CMR toxicants, emission colourants, stimulants, or additives enhancing nicotine uptake.',
    packaging_only: state.lang === 'pt'
      ? 'Proíbe menções ou imagens de sabores apenas na embalagem/rotulagem, sem vetar o ingrediente interno.'
      : 'Prohibits flavour wording or imagery on packaging without banning internal additives.',
  };
  const helpBtnHtml = showOverlayKeys
    ? `<button type="button" class="legend-help-btn" onclick="openTaxonomyGuideModal()">${state.lang === 'pt' ? 'O que significam?' : 'What do these mean?'}</button>`
    : '';

  el.innerHTML = `
    <div class="legend-title">
      <span>${escapeHtml(title)}${helpBtnHtml ? ` · ${helpBtnHtml}` : ''}</span>
      <span class="legend-hint">${hint}</span>
    </div>
    <div class="legend-list">
      ${cfg.categories
        .map((c) => {
          const dimmed = state.legendFocus && state.legendFocus !== c.key ? 'dimmed' : '';
          const tip = legendTipByKey[c.key] ? ` title="${escapeHtml(legendTipByKey[c.key])}"` : '';
          return `
            <div class="legend-item ${dimmed}" data-key="${c.key}"${tip}>
              <span class="legend-swatch" style="${buildSwatchCssStyle(c.color, c.hatch || null)}"></span>
              <span>${escapeHtml(state.lang === 'pt' ? c.pt : c.en)}</span>
            </div>
          `;
        })
        .join('')}
      ${showOverlayKeys ? `
        <div class="legend-item ${state.legendFocus && state.legendFocus !== 'enacted_not_operative' ? 'dimmed' : ''}" data-key="enacted_not_operative">
          <span class="legend-swatch" style="${buildSwatchCssStyle(null, 'enacted')}"></span>
          <span>${escapeHtml(t('legend_enacted_hatch'))}</span>
        </div>
        <div class="legend-item ${state.legendFocus && state.legendFocus !== 'in_force_litigation' ? 'dimmed' : ''}" data-key="in_force_litigation">
          <span class="legend-swatch" style="${buildSwatchCssStyle(null, 'litigation')}"></span>
          <span>${escapeHtml(t('legend_litigation_hatch'))}</span>
        </div>
      ` : ''}
      <div class="legend-item">
        <span class="legend-swatch" style="background:#eef2f6;"></span>
        <span>${escapeHtml(t('no_reg'))}</span>
      </div>
    </div>
  `;

  el.querySelectorAll('.legend-item[data-key]').forEach((item) => {
    item.addEventListener('click', () => {
      const k = item.dataset.key;
      state.legendFocus = state.legendFocus === k ? null : k;
      renderSidebarAndMap();
    });
  });
}

function focusCountryOnMap(iso) {
  const j = state.policies.jurisdictions.find((x) => x.iso3 === iso);
  if (!j || !state.d3Svg || !state.d3Zoom || !state.d3Projection || !state.d3Path) return;

  const legendEl = document.getElementById('map-legend');
  const legendW = legendEl && window.innerWidth > 768 && state.d3Width > 640 ? (legendEl.offsetWidth || 248) : 0;
  const drawerW = window.innerWidth > 768 ? Math.min(500, Math.round(window.innerWidth * 0.42)) : 0;
  const rightPad = Math.max(legendW, drawerW);
  const clearCx = Math.max(90, (state.d3Width - rightPad) * 0.5);
  const clearCy = state.d3Height * 0.5;

  const feature = state.featuresByIso[iso];
  let cx, cy, k;
  if (feature && !j.needs_marker) {
    const [[x0, y0], [x1, y1]] = state.d3Path.bounds(feature);
    const dx = Math.abs(x1 - x0);
    const dy = Math.abs(y1 - y0);
    // Use centroid for trans-antimeridian / scattered overseas polygons (e.g., USA, FRA, RUS, NOR)
    if (dx < state.d3Width * 0.45 && dy < state.d3Height * 0.65 && dx > 1 && dy > 1) {
      cx = (x0 + x1) / 2;
      cy = (y0 + y1) / 2;
      k = Math.min(5, Math.max(2.2, 0.52 / Math.max(dx / state.d3Width, dy / state.d3Height)));
    } else {
      [cx, cy] = state.d3Projection([j.centroid[1], j.centroid[0]]) || [clearCx, clearCy];
      k = 2.6;
    }
  } else {
    [cx, cy] = state.d3Projection([j.centroid[1], j.centroid[0]]) || [clearCx, clearCy];
    k = j.needs_marker ? 5.2 : 3.2;
  }

  const transform = d3.zoomIdentity.translate(clearCx - k * cx, clearCy - k * cy).scale(k);
  state.d3Svg.transition().duration(420).call(state.d3Zoom.transform, transform);
}

function updateMapSelectionHighlight() {
  document.querySelectorAll('#sidebar-country-list .country-quick-item').forEach((el) => {
    el.classList.toggle('selected', el.dataset.iso === state.selectedIso);
  });

  if (!state.d3RootG || !state.policies) return;

  const selectedIso = state.selectedIso;
  const invSqrt = 1 / Math.pow(state.d3ZoomK || 1, 0.55);
  const byIso = Object.fromEntries(state.policies.jurisdictions.map((j) => [j.iso3, j]));

  state.d3RootG.selectAll('.land-layer path')
    .attr('fill-opacity', (f) => {
      const reg = byIso[f.properties.iso3];
      if (!selectedIso) {
        if (!reg) return 1;
        return matchesFilters(reg) ? 0.96 : 0.22;
      }
      if (f.properties.iso3 === selectedIso) return 1;
      if (!reg) return 0.85;
      return matchesFilters(reg) ? 0.48 : 0.16;
    });

  state.d3RootG.selectAll('.marker-layer circle')
    .attr('data-base-r', (j) => {
      if (selectedIso && j.iso3 === selectedIso) return 7.4;
      return matchesFilters(j) ? 5.6 : 4.2;
    })
    .attr('r', (j) => {
      const baseR = selectedIso && j.iso3 === selectedIso ? 7.4 : (matchesFilters(j) ? 5.6 : 4.2);
      return (baseR * invSqrt).toFixed(2);
    })
    .attr('fill-opacity', (j) => {
      if (!selectedIso) return matchesFilters(j) ? 0.96 : 0.25;
      if (j.iso3 === selectedIso) return 1;
      return matchesFilters(j) ? 0.42 : 0.16;
    })
    .attr('stroke', (j) => (selectedIso && j.iso3 === selectedIso ? '#f59e0b' : '#ffffff'))
    .attr('data-base-sw', (j) => (selectedIso && j.iso3 === selectedIso ? 2.4 : 1.6))
    .attr('stroke-width', (j) => ((selectedIso && j.iso3 === selectedIso ? 2.4 : 1.6) * invSqrt).toFixed(2));

  const selG = state.d3RootG.select('.selection-layer');
  selG.selectAll('*').remove();
  if (!selectedIso) return;

  const j = byIso[selectedIso];
  const feat = state.featuresByIso?.[selectedIso];
  if (!j) return;

  if (feat && state.d3Path) {
    const pathD = state.d3Path(feat);
    selG.append('path')
      .attr('class', 'selection-halo')
      .attr('d', pathD)
      .attr('fill', 'none')
      .attr('stroke', '#fbbf24')
      .attr('stroke-opacity', 0.65)
      .attr('stroke-linejoin', 'round')
      .attr('stroke-linecap', 'round')
      .attr('data-base-sw', 8)
      .attr('stroke-width', (8 * invSqrt).toFixed(2));

    selG.append('path')
      .attr('class', 'selection-outline-dark')
      .attr('d', pathD)
      .attr('fill', 'none')
      .attr('stroke', '#0f172a')
      .attr('stroke-linejoin', 'round')
      .attr('stroke-linecap', 'round')
      .attr('data-base-sw', 3.6)
      .attr('stroke-width', (3.6 * invSqrt).toFixed(2));

    selG.append('path')
      .attr('class', 'selection-outline')
      .attr('d', pathD)
      .attr('fill', 'none')
      .attr('stroke', '#f59e0b')
      .attr('stroke-linejoin', 'round')
      .attr('stroke-linecap', 'round')
      .attr('data-base-sw', 2.2)
      .attr('stroke-width', (2.2 * invSqrt).toFixed(2));
  }

  let dx = 0;
  let dy = 0;
  let px = null;
  let py = null;
  if (feat && state.d3Path) {
    const [[x0, y0], [x1, y1]] = state.d3Path.bounds(feat);
    dx = Math.abs(x1 - x0);
    dy = Math.abs(y1 - y0);
    if (!j.needs_marker && dx < state.d3Width * 0.45 && dy < state.d3Height * 0.65 && dx > 1 && dy > 1) {
      const cent = state.d3Path.centroid(feat);
      if (cent && Number.isFinite(cent[0]) && Number.isFinite(cent[1])) {
        [px, py] = cent;
      } else {
        px = (x0 + x1) / 2;
        py = (y0 + y1) / 2;
      }
    }
  }
  if ((px === null || py === null) && state.d3Projection) {
    const projPt = state.d3Projection([j.centroid[1], j.centroid[0]]);
    if (projPt) [px, py] = projPt;
  }

  if (px !== null && py !== null && (j.needs_marker || !feat || Math.max(dx, dy) < 42)) {
    selG.append('circle')
      .attr('class', 'selection-pulse-ring')
      .attr('cx', px)
      .attr('cy', py)
      .attr('data-base-r', 14)
      .attr('r', (14 * invSqrt).toFixed(2))
      .attr('fill', '#f59e0b')
      .attr('fill-opacity', 0.16)
      .attr('stroke', '#f59e0b')
      .attr('data-base-sw', 2.2)
      .attr('stroke-width', (2.2 * invSqrt).toFixed(2));

    selG.append('circle')
      .attr('class', 'selection-beacon-outer')
      .attr('cx', px)
      .attr('cy', py)
      .attr('data-base-r', 20)
      .attr('r', (20 * invSqrt).toFixed(2))
      .attr('fill', 'none')
      .attr('stroke', '#fbbf24')
      .attr('stroke-opacity', 0.85)
      .attr('data-base-sw', 1.6)
      .attr('stroke-width', (1.6 * invSqrt).toFixed(2))
      .attr('stroke-dasharray', `${(4 * invSqrt).toFixed(2)},${(3 * invSqrt).toFixed(2)}`);
  }
}

function buildExportSvgString() {
  const W = 1600;
  const H = 900;
  const byIso = Object.fromEntries(state.policies.jurisdictions.map((j) => [j.iso3, j]));
  const cfg = LAYER_CONFIGS[state.layer];
  const layerTitle = state.lang === 'pt' ? cfg.title_pt : cfg.title_en;
  const appTitle = t('app_title');
  const projLabel = state.projectionType === 'naturalEarth1' ? 'Natural Earth' : 'Equal Earth';

  const proj = getProjectionFactory(state.projectionType)()
    .rotate([-10, 0])
    .fitExtent([[28, 86], [1305, 864]], { type: 'FeatureCollection', features: state.d3Features });
  const pathGen = d3.geoPath(proj);

  const svg = d3.create('svg')
    .attr('xmlns', 'http://www.w3.org/2000/svg')
    .attr('width', W)
    .attr('height', H)
    .attr('viewBox', `0 0 ${W} ${H}`)
    .style('font-family', "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif");

  const defs = svg.append('defs');
  populateMapDefs(defs);

  // Canvas background
  svg.append('rect').attr('width', W).attr('height', H).attr('fill', '#eef5fc');

  // Ocean sphere + graticules
  svg.append('path')
    .datum({ type: 'Sphere' })
    .attr('d', pathGen)
    .attr('fill', 'url(#ocean-grad)')
    .attr('stroke', '#93b4d4')
    .attr('stroke-width', 1.4);

  svg.append('path')
    .datum(d3.geoGraticule10())
    .attr('d', pathGen)
    .attr('fill', 'none')
    .attr('stroke', '#b8d0e6')
    .attr('stroke-width', 0.55)
    .attr('stroke-dasharray', '2,2');

  // Countries
  svg.append('g')
    .attr('filter', 'url(#land-shadow)')
    .selectAll('path')
    .data(state.d3Features)
    .join('path')
    .attr('d', pathGen)
    .attr('fill', (f) => {
      const reg = byIso[f.properties.iso3];
      return reg ? getFillForJurisdiction(reg) : '#eef2f6';
    })
    .attr('fill-opacity', (f) => {
      const reg = byIso[f.properties.iso3];
      return reg && !matchesFilters(reg) ? 0.22 : 1;
    })
    .attr('stroke', (f) => (byIso[f.properties.iso3] ? '#ffffff' : '#cbd5e1'))
    .attr('stroke-width', (f) => (byIso[f.properties.iso3] ? 0.95 : 0.6));

  // Microstates
  const markerG = svg.append('g');
  for (const j of state.policies.jurisdictions) {
    if (!j.needs_marker) continue;
    const pt = proj([j.centroid[1], j.centroid[0]]);
    if (!pt) continue;
    markerG.append('circle')
      .attr('cx', pt[0])
      .attr('cy', pt[1])
      .attr('r', 5.8)
      .attr('fill', getFillForJurisdiction(j))
      .attr('fill-opacity', matchesFilters(j) ? 1 : 0.25)
      .attr('stroke', '#ffffff')
      .attr('stroke-width', 1.8);
  }

  // Title banner
  const headerG = svg.append('g').attr('transform', 'translate(26, 20)');
  headerG.append('rect')
    .attr('width', 680)
    .attr('height', 54)
    .attr('rx', 10)
    .attr('fill', '#0f2942')
    .attr('fill-opacity', 0.93);
  headerG.append('text')
    .attr('x', 16)
    .attr('y', 23)
    .attr('fill', '#ffffff')
    .attr('font-size', 15)
    .attr('font-weight', 700)
    .text(appTitle);
  headerG.append('text')
    .attr('x', 16)
    .attr('y', 42)
    .attr('fill', '#cbd5e1')
    .attr('font-size', 12)
    .text(state.lang === 'pt' ? `${layerTitle} · Projeção ${projLabel}` : `${layerTitle} · ${projLabel} Projection`);

  // Inline SVG legend card
  const legendItems = cfg.categories.map((c) => ({
    label: state.lang === 'pt' ? c.pt : c.en,
    fill: c.hatch === 'enacted'
      ? `url(#hatch-enacted-${c.color.slice(1)})`
      : (c.hatch === 'litigation' ? `url(#hatch-lit-${c.color.slice(1)})` : c.color),
  }));
  if (state.layer === 'taxonomy') {
    legendItems.push({ label: t('legend_enacted_hatch'), fill: 'url(#legend-hatch-enacted)' });
    legendItems.push({ label: t('legend_litigation_hatch'), fill: 'url(#legend-hatch-litigation)' });
  }
  legendItems.push({ label: t('no_reg'), fill: '#eef2f6' });

  const legW = 290;
  const legH = 44 + legendItems.length * 24;
  const legX = W - legW - 24;
  const legY = H - legH - 24;
  const legG = svg.append('g').attr('transform', `translate(${legX}, ${legY})`);
  legG.append('rect')
    .attr('width', legW)
    .attr('height', legH)
    .attr('rx', 10)
    .attr('fill', '#ffffff')
    .attr('fill-opacity', 0.96)
    .attr('stroke', '#cbd5e1')
    .attr('stroke-width', 1.2);
  legG.append('text')
    .attr('x', 14)
    .attr('y', 24)
    .attr('fill', '#0f2942')
    .attr('font-size', 13.5)
    .attr('font-weight', 700)
    .text(layerTitle);

  legendItems.forEach((item, idx) => {
    const y = 38 + idx * 24;
    legG.append('rect')
      .attr('x', 14)
      .attr('y', y)
      .attr('width', 14)
      .attr('height', 14)
      .attr('rx', 3)
      .attr('fill', item.fill)
      .attr('stroke', '#94a3b8')
      .attr('stroke-width', 0.8);
    legG.append('text')
      .attr('x', 36)
      .attr('y', y + 11.5)
      .attr('fill', '#1e293b')
      .attr('font-size', 11.5)
      .text(item.label);
  });

  // Attribution footer
  svg.append('text')
    .attr('x', 28)
    .attr('y', H - 14)
    .attr('fill', '#475569')
    .attr('font-size', 11)
    .text('Oliveira da Silva, 2026');

  return new XMLSerializer().serializeToString(svg.node());
}

function triggerFileDownload(blob, filename) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function exportMapSvg() {
  if (!state.policies || !state.d3Features.length) return;
  const svgStr = '<?xml version="1.0" encoding="UTF-8"?>\n' + buildExportSvgString();
  const blob = new Blob([svgStr], { type: 'image/svg+xml;charset=utf-8' });
  triggerFileDownload(blob, `tobacco_additives_map_${state.layer}_${state.lang}.svg`);
}

function exportMapPng() {
  if (!state.policies || !state.d3Features.length) return;
  const svgStr = buildExportSvgString();
  const svgBlob = new Blob([svgStr], { type: 'image/svg+xml;charset=utf-8' });
  const svgUrl = URL.createObjectURL(svgBlob);
  const img = new Image();
  img.onload = () => {
    const canvas = document.createElement('canvas');
    canvas.width = 3200;
    canvas.height = 1800;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#eef5fc';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
    URL.revokeObjectURL(svgUrl);
    canvas.toBlob((pngBlob) => {
      if (pngBlob) {
        triggerFileDownload(pngBlob, `tobacco_additives_map_${state.layer}_${state.lang}.png`);
      }
    }, 'image/png');
  };
  img.src = svgUrl;
}

/* COUNTRY DETAIL DRAWER */
const EAST_AFRICA_ISOS = new Set(['UGA', 'ETH', 'KEN', 'TZA', 'RWA', 'BDI', 'COD']);

function getCountryRecentAlerts(j) {
  const precomputedAlerts = state.newsData?.country_recent_alerts?.[j.iso3];
  if (Array.isArray(precomputedAlerts) && precomputedAlerts.length) {
    return precomputedAlerts.slice(0, 5);
  }
  return (state.newsData?.articles || [])
    .filter((a) => a.country_iso3 === j.iso3 || (j.regional_bloc === 'EU' && a.country_iso3 === 'EUR'))
    .sort((a, b) => (b.published_date || '').localeCompare(a.published_date || '') || (b.relevance_score || 0) - (a.relevance_score || 0))
    .slice(0, 5);
}

function getCountryRegionalAlerts(j, nationalAlerts = []) {
  const articles = state.newsData?.articles || [];
  const usedUrls = new Set(nationalAlerts.map((a) => a.url).filter(Boolean));
  const deduped = (list) =>
    list
      .filter((a) => !a.url || !usedUrls.has(a.url))
      .sort((a, b) => (b.published_date || '').localeCompare(a.published_date || '') || (b.relevance_score || 0) - (a.relevance_score || 0))
      .slice(0, 4);

  if (EAST_AFRICA_ISOS.has(j.iso3)) {
    return {
      labelPt: 'Radar Regional — África Oriental (Suaíli / Inglês)',
      labelEn: 'Regional Radar — East Africa (Swahili / English)',
      items: deduped(articles.filter((a) => a.country_iso3 && EAST_AFRICA_ISOS.has(a.country_iso3) && a.country_iso3 !== j.iso3)),
    };
  }
  if (j.regional_bloc === 'EU') {
    return {
      labelPt: 'Radar Regional — União Europeia',
      labelEn: 'Regional Radar — European Union',
      items: deduped(articles.filter((a) => a.country_iso3 === 'EUR')),
    };
  }
  return { labelPt: '', labelEn: '', items: [] };
}

function formatDrawerAlertLi(n, includeCountryTag = false) {
  const sourceWord = state.lang === 'pt' ? 'Fonte' : 'Source';
  const langCode = (n.language_code || 'en').toUpperCase();
  const showOriginalPrimary = n.language_code === 'en' || (state.lang === 'pt' && n.language_code === 'pt');
  const title = showOriginalPrimary
    ? (n.title_original || n.title_en || '')
    : (n.title_en || n.title_original || '');
  const srcLabel = n.source ? ` · ${escapeHtml(n.source)}` : '';
  const tagText = includeCountryTag && n.country_iso3
    ? `${n.country_iso3} · ${langCode}`
    : langCode;
  const launchBadge = n.regulatory_stage === 'product_launch'
    ? ` <span class="badge badge-purple">${escapeHtml(state.lang === 'pt' ? 'Lançamento (aditivo/sabor)' : 'Product launch')}</span>`
    : '';
  return `<li><strong>[${escapeHtml(tagText)}]</strong>${launchBadge} ${escapeHtml(title)} (${escapeHtml(n.published_date || '')}${srcLabel}) — <a href="${escapeHtml(n.url)}" target="_blank" rel="noopener">${sourceWord}</a></li>`;
}

const ISO3_TO_ISO2 = {
  ALB: 'al', ATG: 'ag', AUS: 'au', AUT: 'at', BHR: 'bh',
  BEL: 'be', BMU: 'bm', BRA: 'br', BGR: 'bg', CPV: 'cv',
  CAN: 'ca', CHN: 'cn', HKG: 'hk', COG: 'cg', HRV: 'hr',
  CYP: 'cy', CZE: 'cz', DNK: 'dk', EST: 'ee', ETH: 'et',
  FIN: 'fi', FRA: 'fr', DEU: 'de', GRC: 'gr', HUN: 'hu',
  IRN: 'ir', IRL: 'ie', ITA: 'it', KIR: 'ki', KWT: 'kw',
  LVA: 'lv', LTU: 'lt', LUX: 'lu', MLT: 'mt', MRT: 'mr',
  MUS: 'mu', MDA: 'md', MNE: 'me', NLD: 'nl', NER: 'ne',
  NGA: 'ng', NOR: 'no', OMN: 'om', PHL: 'ph', POL: 'pl',
  PRT: 'pt', QAT: 'qa', ROU: 'ro', SAU: 'sa', SEN: 'sn',
  SLE: 'sl', SVK: 'sk', SVN: 'si', ESP: 'es', LKA: 'lk',
  SWE: 'se', TUR: 'tr', UGA: 'ug', UKR: 'ua', ARE: 'ae',
  GBR: 'gb', USA: 'us', URY: 'uy',
  EUR: 'eu', ARG: 'ar', CHL: 'cl', COL: 'co', MEX: 'mx',
  NZL: 'nz', SGP: 'sg', JPN: 'jp', KOR: 'kr', IND: 'in',
  ZAF: 'za', CHE: 'ch', ISL: 'is', THA: 'th', VNM: 'vn',
  IDN: 'id', MYS: 'my', TWN: 'tw', MAC: 'mo', RUS: 'ru',
  ISR: 'il', EGY: 'eg', KEN: 'ke', PER: 'pe', ECU: 'ec',
  CRI: 'cr', PAN: 'pa', SRB: 'rs', BIH: 'ba', MKD: 'mk',
  GEO: 'ge', ARM: 'am', AZE: 'az', KAZ: 'kz', BLR: 'by',
  PRI: 'pr', BGD: 'bd', BOL: 'bo', GHA: 'gh', JOR: 'jo',
  MAR: 'ma', PAK: 'pk', PRY: 'py', TZA: 'tz',
  RWA: 'rw', BDI: 'bi', COD: 'cd',
};

function getCountryFlagUrls(j) {
  const iso2 = (j?.iso2 || ISO3_TO_ISO2[j?.iso3] || '').toLowerCase();
  if (!iso2) return null;
  return {
    iso2,
    primary: `https://cdn.jsdelivr.net/npm/flag-icons@7.2.3/flags/4x3/${iso2}.svg`,
    fallback: `https://flagcdn.com/${iso2}.svg`,
  };
}

function openCountryDrawer(iso) {
  const j = state.policies.jurisdictions.find((x) => x.iso3 === iso);
  if (!j) return;
  const wasAlreadyOpenSameIso =
    state.selectedIso === iso && document.getElementById('country-drawer')?.classList.contains('open');
  state.selectedIso = iso;
  if (!wasAlreadyOpenSameIso) {
    trackAnalyticsEvent(`drawer/${j.iso3}`, `Country Drawer: ${j.name_en || j.iso3} (${j.iso3})`);
  }

  const stInfo = STATUS_LABELS[j.status] || { pt: j.status, en: j.status, cls: 'badge-slate' };
  const menInfo = getMentholBadgeInfo(j);
  const updateBadgeText = state.lang === 'pt' ? 'Atualização 2025–2026' : '2025–2026 Update';
  const blocLabel = j.regional_bloc === 'EU' && state.lang === 'pt' ? 'UE' : j.regional_bloc;

  const jName = getJurisdictionName(j);
  document.getElementById('drawer-title').textContent = `${jName} · ${j.iso3}`;
  const flagEl = document.getElementById('drawer-flag');
  const flagUrls = getCountryFlagUrls(j);
  if (flagEl && flagUrls) {
    flagEl.dataset.fallbackTried = '';
    flagEl.onerror = () => {
      if (!flagEl.dataset.fallbackTried) {
        flagEl.dataset.fallbackTried = '1';
        flagEl.src = flagUrls.fallback;
      } else {
        flagEl.hidden = true;
      }
    };
    flagEl.alt = state.lang === 'pt' ? `Bandeira de ${jName}` : `${jName} flag`;
    flagEl.src = flagUrls.primary;
    flagEl.hidden = false;
  } else if (flagEl) {
    flagEl.onerror = null;
    flagEl.hidden = true;
    flagEl.removeAttribute('src');
    flagEl.alt = '';
  }
  document.getElementById('drawer-badges').innerHTML = `
    <span class="badge badge-navy">${j.who_region}</span>
    ${blocLabel ? `<span class="badge badge-blue">${blocLabel}</span>` : ''}
    <span class="badge ${stInfo.cls}">${escapeHtml(stInfo[state.lang])}</span>
    ${j.has_local_litigation ? `<span class="badge badge-local-lit">${escapeHtml(t('badge_local_litigation'))}</span>` : ''}
    ${j.has_2025_2026_update ? `<span class="badge badge-amber">${updateBadgeText}</span>` : ''}
  `;

  const tx = j.taxonomy_2024;
  const taxItems = [
    ['design_functional', state.lang === 'pt' ? 'Design Funcional' : 'Functional Design'],
    ['design_sensorial', state.lang === 'pt' ? 'Design Sensorial' : 'Sensorial Design'],
    ['design_health_concerns', state.lang === 'pt' ? 'Preocupações com a Saúde' : 'Health Concerns'],
    ['sales_ban', state.lang === 'pt' ? 'Proibição de Venda' : 'Sales Ban'],
    ['packaging_labelling', state.lang === 'pt' ? 'Embalagem/Rotulagem' : 'Packaging/Labelling'],
  ];

  const productsNote = state.lang === 'pt' ? j.products_note_pt : j.products_note_en;
  const scopeInfo = j.coverage_scope && PRODUCT_SCOPE_LABELS[j.coverage_scope];
  const scopeBadgeHtml = scopeInfo
    ? `<div class="drawer-prod-pills"><span class="badge badge-navy">${escapeHtml(scopeInfo[state.lang])}</span></div>`
    : '';
  const mat = j.product_matrix || {};
  const measureOrder = [
    'additive_ban_in_force',
    'product_banned_outright',
    'enacted_pending',
    'subnational_only',
    'explicitly_exempted',
  ];
  const matrixGroupsHtml = measureOrder
    .map((mKey) => {
      const items = mat[mKey] || [];
      if (!items.length) return '';
      const mInfo = PRODUCT_MEASURE_LABELS[mKey];
      const pills = items
        .map((p) => `<span class="badge ${mInfo.cls}">${escapeHtml(PRODUCT_LABELS[p]?.[state.lang] || p)}</span>`)
        .join('');
      return `
        <div class="drawer-prod-group">
          <span class="drawer-prod-group-label">${escapeHtml(mInfo[state.lang])}</span>
          <div class="drawer-prod-pills">${pills}</div>
        </div>
      `;
    })
    .filter(Boolean)
    .join('');
  const productsHtml = `
    <div class="drawer-products-wrap">
      ${scopeBadgeHtml}
      ${matrixGroupsHtml}
      ${productsNote ? `<p class="muted-note mt-4">${escapeHtml(productsNote)}</p>` : ''}
    </div>
  `;

  const matchingNews = getCountryRecentAlerts(j);
  const regionalAlerts = getCountryRegionalAlerts(j, matchingNews);
  const radarUpdatedDate = (state.newsData?.metadata?.generated_at_utc || '').slice(0, 10);

  const refsHtml = (j.reference_ids || [])
    .map((rid) => {
      const r = state.referencesById[rid];
      if (!r) return '';
      const link = r.url ? ` <a href="${escapeHtml(r.url)}" target="_blank" rel="noopener">[link]</a>` : '';
      return `<li><strong>[${r.id}]</strong> ${escapeHtml(citeText(r))}${link}</li>`;
    })
    .join('');

  const subEntries = (state.lang === 'pt' && j.subnational_entries_pt && j.subnational_entries_pt.length)
    ? j.subnational_entries_pt
    : (j.subnational_entries || []);

  const formatChronoParagraphsHtml = (raw) => {
    const lines = String(raw || '')
      .split(/\n+/)
      .map((line) => line.trim())
      .filter(Boolean);
    if (!lines.length) return '';
    return `<div class="drawer-chrono-list">${lines
      .map((line) => {
        const htmlLine = escapeHtml(line).replace(
          /^(\d{4}(?:[–/-]\d{4})?:)\s*/,
          '<span class="chrono-year">$1</span>'
        );
        return `<p class="drawer-para">${htmlLine}</p>`;
      })
      .join('')}</div>`;
  };

  const formatSubnationalDrawerCardHtml = (raw, isUsa) => {
    const text = String(raw || '').trim();
    const sepIdx = text.indexOf(' — ');
    if (sepIdx !== -1) {
      const title = text.slice(0, sepIdx).trim();
      const body = text.slice(sepIdx + 3).trim();
      const bodyHtml = isUsa
        ? body
            .split(/\n+/)
            .map((p) => p.trim())
            .filter(Boolean)
            .map((p) => `<p class="drawer-para">${escapeHtml(p)}</p>`)
            .join('')
        : formatChronoParagraphsHtml(body);
      return `<div class="drawer-sub-card"><div class="drawer-sub-title">${escapeHtml(title)}</div>${bodyHtml}</div>`;
    }
    return `<div class="drawer-sub-card">${isUsa ? `<p class="drawer-para">${escapeHtml(text)}</p>` : formatChronoParagraphsHtml(text)}</div>`;
  };

  const subSectionHtml = subEntries.length
    ? `
      <div class="drawer-section">
        <h3>${state.lang === 'pt' ? 'Nível Subnacional' : 'Subnational Level'} (${subEntries.length})</h3>
        <div class="drawer-sub-grid">
          ${subEntries.slice(0, 6).map((s) => formatSubnationalDrawerCardHtml(s, j.iso3 === 'USA')).join('')}
        </div>
        <button class="btn-secondary mt-8" type="button" onclick="jumpToSubnational('${j.iso3}')">
          ${state.lang === 'pt' ? 'Abrir no Explorador Subnacional →' : 'Open in Subnational Explorer →'}
        </button>
      </div>
    `
    : '';

  const legalNote = state.lang === 'pt' ? (j.legal_notes_pt || j.legal_notes_en) : j.legal_notes_en;
  const updateSummaryText = state.lang === 'pt' ? j.update_2025_2026_summary_pt : j.update_2025_2026_summary_en;
  const nationalSummaryText = state.lang === 'pt' ? j.national_summary_pt : j.national_summary_en;
  const healthDetail = state.lang === 'pt' ? (tx.health_concerns_detail_pt || tx.health_concerns_detail) : tx.health_concerns_detail;
  const regionalBase = state.lang === 'pt' ? (j.regional_baseline_pt || j.regional_baseline_en) : j.regional_baseline_en;

  const MEASURE_GOV_LABELS = {
    national: { pt: 'Nacional', en: 'National' },
    regional_supranational: { pt: 'Regional / Supranacional', en: 'Regional / Supranational' },
    subnational: { pt: 'Subnacional', en: 'Subnational' },
  };
  const MEASURE_SCOPE_LABELS = {
    additive_flavour_ban: { pt: 'Proibição de aditivos/sabores', en: 'Additive/flavour ban' },
    health_hazard_additive_ban: { pt: 'Restrição de aditivos nocivos à saúde', en: 'Health-hazard additive ban' },
    packaging_descriptor_restriction: { pt: 'Restrição de descritores na embalagem', en: 'Packaging descriptor restriction' },
    partial_flavour_restriction_permitting_menthol: { pt: 'Restrição parcial de sabores (permite mentol)', en: 'Partial flavour restriction (permits menthol)' },
    product_category_ban_outright: { pt: 'Proibição total da categoria de produto', en: 'Outright product category ban' },
  };
  const MEASURE_MENTHOL_LABELS = {
    prohibited: { pt: 'Mentol proibido', en: 'Menthol prohibited' },
    exempted: { pt: 'Mentol isento', en: 'Menthol exempted' },
    permitted_specific: { pt: 'Mentol permitido (uso específico)', en: 'Menthol permitted (specific use)' },
    pending: { pt: 'Mentol pendente (vigência futura)', en: 'Menthol pending (future effective date)' },
    device_banned_outright: { pt: 'Dispositivo proibido integralmente', en: 'Device banned outright' },
  };
  const MEASURE_VALIDITY_LABELS = {
    in_force: { pt: 'Em vigor', en: 'In force' },
    enacted_not_operative: { pt: 'Promulgada (ainda não vigente)', en: 'Enacted (not yet in force)' },
    reversed: { pt: 'Revogada', en: 'Reversed' },
  };
  const MEASURE_ENFORCEMENT_LABELS = {
    active_routine: { pt: 'Fiscalização ativa de rotina', en: 'Active routine enforcement' },
    not_applicable: { pt: 'Não aplicável', en: 'Not applicable' },
    partially_suspended_by_injunctions: { pt: 'Parcialmente suspensa por liminares', en: 'Partially suspended by injunctions' },
    pending_effective_date: { pt: 'Aguardando data de vigência', en: 'Pending effective date' },
  };
  const MEASURE_LITIGATION_LABELS = {
    national_constitutional_review_injunctions: { pt: 'Revisão constitucional nacional / liminares', en: 'National constitutional review / injunctions' },
    subnational_preemption_remanded: { pt: 'Preempção subnacional devolvida à 1ª instância', en: 'Subnational preemption remanded' },
  };
  const MEASURE_CONDUCT_LABELS = {
    advertising: { pt: 'publicidade', en: 'advertising' },
    commercial_retail_sale: { pt: 'venda comercial no varejo', en: 'commercial retail sale' },
    commercialization: { pt: 'comercialização', en: 'commercialization' },
    distribution: { pt: 'distribuição', en: 'distribution' },
    import: { pt: 'importação', en: 'import' },
    import_without_licence: { pt: 'importação sem licença', en: 'import without licence' },
    manufacture: { pt: 'fabricação', en: 'manufacture' },
    manufacturer_sale: { pt: 'venda pelo fabricante', en: 'manufacturer sale' },
    packaging_labelling: { pt: 'embalagem e rotulagem', en: 'packaging & labelling' },
    placing_on_market: { pt: 'colocação no mercado', en: 'placing on market' },
    product_standard: { pt: 'padrão de produto', en: 'product standard' },
    promotion: { pt: 'promoção', en: 'promotion' },
    retail_sale: { pt: 'venda no varejo', en: 'retail sale' },
    sale: { pt: 'venda', en: 'sale' },
    storage: { pt: 'armazenamento', en: 'storage' },
    supply_outside_pharmacy: { pt: 'fornecimento fora de farmácia', en: 'supply outside pharmacy' },
    therapeutic_pharmacy_supply: { pt: 'fornecimento terapêutico em farmácia', en: 'therapeutic pharmacy supply' },
    transport: { pt: 'transporte', en: 'transport' },
  };
  const mapMeasureLabel = (dict, code) => (code ? (dict[code]?.[state.lang] || String(code).replace(/_/g, ' ')) : '');

  const measuresList = Array.isArray(j.regulatory_measures) ? j.regulatory_measures : [];
  const measuresHtml = measuresList.length
    ? `
      <div class="drawer-section">
        <h3>${state.lang === 'pt' ? 'Medidas por Produto e Dispositivo Legal' : 'Measures by Product & Legal Provision'} (${measuresList.length})</h3>
        <div class="table-wrap">
          <table class="data-table" style="font-size:12px;">
            <thead>
              <tr>
                <th>${state.lang === 'pt' ? 'Ato / Dispositivo' : 'Act / Provision'}</th>
                <th>${state.lang === 'pt' ? 'Produtos' : 'Products'}</th>
                <th>${state.lang === 'pt' ? 'Escopo · Mentol' : 'Scope · Menthol'}</th>
                <th>${state.lang === 'pt' ? 'Vigência · Fiscalização · Litígio' : 'Validity · Enforcement · Litigation'}</th>
              </tr>
            </thead>
            <tbody>
              ${measuresList.map((m) => {
                const actTitle = state.lang === 'pt' ? (m.legal_act_pt || m.legal_act_en) : m.legal_act_en;
                const excTxt = state.lang === 'pt' ? (m.exceptions_pt || m.exceptions_en) : m.exceptions_en;
                const prodTxt = (m.products || []).map((pk) => PRODUCT_LABELS[pk]?.[state.lang] || pk).join(', ');
                const condTxt = (m.regulated_conduct || []).map((ck) => mapMeasureLabel(MEASURE_CONDUCT_LABELS, ck)).join(', ');
                const govTxt = mapMeasureLabel(MEASURE_GOV_LABELS, m.governance_level);
                const scopeTxt = mapMeasureLabel(MEASURE_SCOPE_LABELS, m.rule_scope);
                const mentholTxt = mapMeasureLabel(MEASURE_MENTHOL_LABELS, m.menthol_treatment);
                const validityTxt = mapMeasureLabel(MEASURE_VALIDITY_LABELS, m.validity_status);
                const enfTxt = mapMeasureLabel(MEASURE_ENFORCEMENT_LABELS, m.enforcement_status);
                const litTxt = m.litigation_status && m.litigation_status !== 'none'
                  ? mapMeasureLabel(MEASURE_LITIGATION_LABELS, m.litigation_status)
                  : '';
                const perTxt = m.period?.effective_from || (m.period?.enacted_year ? String(m.period.enacted_year) : '—');
                return `
                  <tr>
                    <td><strong>${escapeHtml(actTitle)}</strong><br/><span class="muted-note">${escapeHtml(m.provision || '')} · ${escapeHtml(govTxt)} · ${escapeHtml(perTxt)}</span>${excTxt ? `<br/><span class="muted-note"><em>${state.lang === 'pt' ? 'Exceções:' : 'Exceptions:'}</em> ${escapeHtml(excTxt)}</span>` : ''}</td>
                    <td>${escapeHtml(prodTxt || '—')}${condTxt ? `<br/><span class="muted-note">${escapeHtml(condTxt)}</span>` : ''}</td>
                    <td><span class="badge badge-blue" data-code="${escapeHtml(m.rule_scope || '')}">${escapeHtml(scopeTxt)}</span><br/><span class="badge badge-slate mt-4" data-code="${escapeHtml(m.menthol_treatment || '')}">${escapeHtml(mentholTxt)}</span></td>
                    <td><span class="badge badge-green" data-code="${escapeHtml(m.validity_status || '')}">${escapeHtml(validityTxt)}</span><br/><span class="badge badge-amber mt-4" data-code="${escapeHtml(m.enforcement_status || '')}">${escapeHtml(enfTxt)}</span>${litTxt ? `<br/><span class="badge badge-red mt-4" data-code="${escapeHtml(m.litigation_status || '')}">${escapeHtml(litTxt)}</span>` : ''}</td>
                  </tr>
                `;
              }).join('')}
            </tbody>
          </table>
        </div>
      </div>
    `
    : '';

  const datasetVer = state.policies?.metadata?.dataset_version || 'v2026.12.23';
  const profReviewDate = j.last_legal_review_date || getLastLegalReviewDateIso();
  const profReason = state.lang === 'pt' ? (j.last_change_reason_pt || j.last_change_reason_en || '') : (j.last_change_reason_en || '');
  const stableReleaseUrl = `https://github.com/Androidvx/tobacco-additives-observatory/releases/tag/${encodeURIComponent(datasetVer)}`;
  const auditHtml = `
    <div class="drawer-section">
      <div class="alert-box alert-info" style="margin:0;">
        <strong>${state.lang === 'pt' ? 'Auditoria de Revisão e Citação Estável:' : 'Review Audit & Stable Citation:'}</strong>
        <p class="drawer-para mt-4"><strong>${state.lang === 'pt' ? 'Última revisão jurídica desta ficha:' : 'Last legal review of this profile:'}</strong> ${escapeHtml(formatDateLong(profReviewDate, state.lang))} (${escapeHtml(profReviewDate)})</p>
        ${profReason ? `<p class="drawer-para"><strong>${state.lang === 'pt' ? 'Motivo da última alteração:' : 'Reason for latest revision:'}</strong> ${escapeHtml(profReason)}</p>` : ''}
        <p class="drawer-para"><strong>${state.lang === 'pt' ? 'Versão estável para citação:' : 'Stable citation version:'}</strong> <code>${escapeHtml(datasetVer)}</code> · <a href="${stableReleaseUrl}" target="_blank" rel="noopener">${state.lang === 'pt' ? 'Arquivo permanente no GitHub ↗' : 'Permanent GitHub release ↗'}</a> · <a href="#framework-governance-box" onclick="closeCountryDrawer();switchView('framework');setTimeout(()=>document.getElementById('framework-governance-box')?.scrollIntoView({behavior:'smooth'}),120);return false;">${state.lang === 'pt' ? 'Ver regras de classificação e histórico completo →' : 'View classification governance & full review history →'}</a></p>
      </div>
    </div>
  `;

  document.getElementById('drawer-body').innerHTML = `
    ${legalNote ? `<div class="alert-box alert-warn"><strong>${state.lang === 'pt' ? 'Nota Jurídica / Vigência:' : 'Legal / Enforcement Note:'}</strong>${formatChronoParagraphsHtml(legalNote)}</div>` : ''}

    ${j.has_2025_2026_update && updateSummaryText ? `
      <div class="alert-box alert-info">
        <strong>${state.lang === 'pt' ? 'Atualização 2025–2026:' : '2025–2026 Update:'}</strong>
        ${formatChronoParagraphsHtml(updateSummaryText)}
      </div>
    ` : ''}

    <div class="drawer-meta-grid">
      <div class="drawer-meta-card">
        <div class="drawer-heading-row">
          <h3>${state.lang === 'pt' ? 'Taxonomia (Oliveira da Silva & Bialous, 2024)' : 'Taxonomy (Oliveira da Silva & Bialous, 2024)'}</h3>
          <button type="button" class="help-pill-btn" onclick="openTaxonomyGuideModal()" title="${escapeHtml(t('btn_cat_guide_title'))}"><svg class="help-pill-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 4h6a4 4 0 0 1 4 4v12a3 3 0 0 0-3-3H2z"/><path d="M22 4h-6a4 4 0 0 0-4 4v12a3 3 0 0 1 3-3h7z"/></svg><span>${escapeHtml(t('btn_cat_guide_short'))}</span></button>
        </div>
        <div class="tax-grid">
          ${taxItems
            .map(([k, lbl]) => `<div class="tax-pill ${tx[k] ? 'active' : ''}">${tx[k] ? '✓ ' : '— '}${escapeHtml(lbl)}</div>`)
            .join('')}
        </div>
        ${healthDetail ? `<p class="muted-note mt-8"><strong>${state.lang === 'pt' ? 'Foco de Preocupações com a Saúde:' : 'Health Concern Focus:'}</strong> ${escapeHtml(healthDetail)}</p>` : ''}
      </div>

      <div class="drawer-meta-stack">
        <div class="drawer-meta-card">
          <h3>${state.lang === 'pt' ? 'Status do Mentol' : 'Menthol Status'}</h3>
          <span class="badge ${menInfo.cls}">${escapeHtml(menInfo[state.lang])}</span>
          <p class="drawer-para mt-6">${escapeHtml(state.lang === 'pt' ? j.menthol_note_pt : j.menthol_note_en)}</p>
        </div>

        <div class="drawer-meta-card">
          <h3>${state.lang === 'pt' ? 'Produtos Abrangidos' : 'Products Covered'}</h3>
          ${productsHtml}
        </div>
      </div>
    </div>

    ${measuresHtml}

    <div class="drawer-section">
      <h3>${(j.iso3 === 'HKG' || j.iso3 === 'BMU') ? (state.lang === 'pt' ? 'Regulação Territorial' : 'Territory-wide Regulation') : (state.lang === 'pt' ? 'Regulação Nacional' : 'National Regulation')} (${j.year_first_implemented === j.last_update_year ? j.year_first_implemented : `${j.year_first_implemented}–${j.last_update_year}`})</h3>
      ${formatChronoParagraphsHtml(nationalSummaryText)}
      ${regionalBase ? `<p class="muted-note mt-8"><strong>${state.lang === 'pt' ? 'Base Regional:' : 'Regional Baseline:'}</strong> ${escapeHtml(regionalBase)}</p>` : ''}
    </div>

    ${subSectionHtml}

    ${auditHtml}

    <div class="drawer-section">
      <h3>${state.lang === 'pt'
        ? `Alertas Recentes do Radar Regulatório${radarUpdatedDate ? ` (coleta em ${radarUpdatedDate})` : ''}`
        : `Recent Regulatory Radar Alerts${radarUpdatedDate ? ` (scanned ${radarUpdatedDate})` : ''}`}</h3>
      <p class="muted-note" style="margin-bottom:6px;">${state.lang === 'pt'
        ? 'Notícias automatizadas em triagem — não alteram a ficha normativa até revisão humana com fonte primária.'
        : 'Automated media signals pending human triage — do not alter normative profiles until verified against a primary act.'}</p>
      ${matchingNews.length ? `
        <ul class="ref-list">
          ${matchingNews.slice(0, 5).map((n) => formatDrawerAlertLi(n, false)).join('')}
        </ul>
      ` : `
        <p class="muted-note">${state.lang === 'pt'
          ? 'Nenhum alerta regulatório recente identificado no monitoramento desde 2025.'
          : 'No recent regulatory alerts identified since 2025.'}</p>
      `}
      ${regionalAlerts.items.length ? `
        <div class="drawer-regional-alerts mt-12">
          <h4 class="drawer-regional-heading">${escapeHtml(state.lang === 'pt' ? regionalAlerts.labelPt : regionalAlerts.labelEn)}</h4>
          <ul class="ref-list">
            ${regionalAlerts.items.map((n) => formatDrawerAlertLi(n, true)).join('')}
          </ul>
        </div>
      ` : ''}
    </div>

    <div class="drawer-section" style="border-bottom:none;">
      <h3>${state.lang === 'pt' ? 'Referências Bibliográficas' : 'References'}</h3>
      <ol class="ref-list">${refsHtml}</ol>
      <div class="mt-16">
        <button class="btn-secondary" type="button" onclick="openReportModal('${escapeHtml(`${getJurisdictionName(j)} · ${j.iso3}`).replace(/'/g, "\\'")}')">
          ${escapeHtml(t('drawer_report_btn'))}
        </button>
      </div>
    </div>
  `;

  document.getElementById('country-drawer').classList.add('open');
  document.getElementById('country-drawer').setAttribute('aria-hidden', 'false');
  updateMapSelectionHighlight();
}

function closeCountryDrawer() {
  document.getElementById('country-drawer').classList.remove('open');
  document.getElementById('country-drawer').setAttribute('aria-hidden', 'true');
  state.selectedIso = null;
  updateMapSelectionHighlight();
}

window.jumpToSubnational = function (iso) {
  closeCountryDrawer();
  switchView('subnational');
  const mapSub = { USA: 'usa', CAN: 'canada', AUS: 'australia' };
  activateSubtab(mapSub[iso] || 'usa');
};

/* DIRECTORY */
function getDirectoryFilteredRows() {
  if (!state.policies) return [];
  const stFilter = state.dirStatusFilter || 'all';
  const rows = [...state.policies.jurisdictions].filter((j) => {
    if (!matchesLegalStatusFilter(j, stFilter)) return false;
    const mp = evaluateMentholProductMatch(
      j,
      state.dirMentholFilter || 'all',
      state.dirProducts,
      state.dirProductMode,
      state.dirIncludeBroadScope,
      state.dirProductMatch,
      state.dirStrictProductMenthol
    );
    if (!mp.matches) return false;
    if (!matchesTextSearch(j, state.dirSearch)) return false;
    return true;
  });
  const { key, asc } = state.dirSort;
  rows.sort((a, b) => {
    if (key === 'name') {
      return compareJurisdictionsByName(a, b, asc);
    }
    const va = a[key];
    const vb = b[key];
    if (typeof va === 'string' && typeof vb === 'string') {
      const cmp = asc ? va.localeCompare(vb) : vb.localeCompare(va);
      return cmp !== 0 ? cmp : compareJurisdictionsByName(a, b, true);
    }
    if (va < vb) return asc ? -1 : 1;
    if (va > vb) return asc ? 1 : -1;
    return compareJurisdictionsByName(a, b, true);
  });
  return rows;
}

function updateDirectorySelectionUi() {
  const visible = state.dirVisibleIsos || [];
  const selectedInVisible = visible.filter((iso) => state.dirSelectedIsos.has(iso)).length;
  const totalSelected = state.dirSelectedIsos.size;
  const selectAllEl = document.getElementById('dir-select-all');
  if (selectAllEl) {
    selectAllEl.checked = visible.length > 0 && selectedInVisible === visible.length;
    selectAllEl.indeterminate = selectedInVisible > 0 && selectedInVisible < visible.length;
  }
  const pillEl = document.getElementById('dir-selected-count');
  if (pillEl) {
    if (totalSelected > 0) {
      const visNote = selectedInVisible < totalSelected
        ? (state.lang === 'pt' ? ` (${selectedInVisible} visíveis)` : ` (${selectedInVisible} visible)`)
        : '';
      pillEl.textContent = state.lang === 'pt'
        ? `${totalSelected} ${totalSelected === 1 ? 'selecionado' : 'selecionados'}${visNote}`
        : `${totalSelected} selected${visNote}`;
    } else {
      pillEl.textContent = state.lang === 'pt'
        ? `Filtrados (${visible.length})`
        : `Filtered (${visible.length})`;
    }
  }
  const targetSel = document.getElementById('dir-export-target');
  if (targetSel) {
    const optFiltered = targetSel.querySelector('option[value="filtered"]');
    const optSelected = targetSel.querySelector('option[value="selected"]');
    if (optFiltered) {
      optFiltered.textContent = state.lang === 'pt'
        ? `Exportar resultados filtrados (${visible.length})`
        : `Export filtered results (${visible.length})`;
    }
    if (optSelected) {
      optSelected.textContent = state.lang === 'pt'
        ? `Exportar selecionados (${totalSelected})`
        : `Export selected (${totalSelected})`;
      optSelected.disabled = totalSelected === 0;
    }
    if (totalSelected === 0 && state.dirExportTarget === 'selected') {
      state.dirExportTarget = 'filtered';
    }
    targetSel.value = state.dirExportTarget;
  }
}

function renderDirectory() {
  if (!state.policies) return;
  renderMentholProductNotice('dir-menthol-product-notice', 'dir');
  const rows = getDirectoryFilteredRows();
  state.dirVisibleIsos = rows.map((r) => r.iso3);

  const yesTxt = state.lang === 'pt' ? 'Sim' : 'Yes';
  const detailsTxt = state.lang === 'pt' ? 'Detalhes' : 'Details';
  const mark = (v) => (v ? `<span class="badge badge-green">${yesTxt}</span>` : '<span style="color:#94a3b8">—</span>');
  const tbody = document.getElementById('directory-tbody');
  tbody.innerHTML = rows
    .map((j) => {
      const tx = j.taxonomy_2024;
      const st = STATUS_LABELS[j.status] || { pt: j.status, en: j.status, cls: 'badge-slate' };
      const men = getMentholBadgeInfo(j);
      const blocLabel = j.regional_bloc === 'EU' && state.lang === 'pt' ? 'UE' : j.regional_bloc;
      const isChecked = state.dirSelectedIsos.has(j.iso3);
      const jurName = getJurisdictionName(j);
      const chkAria = state.lang === 'pt' ? `Selecionar ${jurName}` : `Select ${jurName}`;
      return `
        <tr class="${isChecked ? 'row-selected' : ''}">
          <td class="td-select-col">
            <input type="checkbox" class="dir-row-chk" data-iso="${escapeHtml(j.iso3)}" aria-label="${escapeHtml(chkAria)}" ${isChecked ? 'checked' : ''} />
          </td>
          <td><strong>${escapeHtml(jurName)}</strong><br/><span class="muted-note">${j.iso3}${blocLabel ? ' · ' + blocLabel : ''}</span></td>
          <td>${j.who_region}</td>
          <td>${j.has_local_litigation
            ? `<div class="status-badge-stack"><span class="badge ${st.cls}">${escapeHtml(st[state.lang])}</span><span class="badge badge-local-lit">${escapeHtml(t('badge_local_litigation'))}</span></div>`
            : `<span class="badge ${st.cls}">${escapeHtml(st[state.lang])}</span>`}</td>
          <td>${mark(tx.packaging_labelling)}</td>
          <td>${mark(tx.sales_ban)}</td>
          <td>${mark(tx.design_sensorial)}</td>
          <td>${mark(tx.design_functional)}</td>
          <td>${mark(tx.design_health_concerns)}</td>
          <td><span class="badge ${men.cls}">${escapeHtml(men[state.lang])}</span></td>
          <td>${j.last_update_year}</td>
          <td><button class="btn-text" type="button" onclick="inspectFromDirectory('${j.iso3}')">${detailsTxt}</button></td>
        </tr>
      `;
    })
    .join('');

  tbody.querySelectorAll('.dir-row-chk').forEach((chk) => {
    chk.addEventListener('change', () => {
      const iso = chk.dataset.iso;
      if (chk.checked) {
        state.dirSelectedIsos.add(iso);
        state.dirExportTarget = 'selected';
      } else {
        state.dirSelectedIsos.delete(iso);
        if (state.dirSelectedIsos.size === 0) state.dirExportTarget = 'filtered';
      }
      const tr = chk.closest('tr');
      if (tr) tr.classList.toggle('row-selected', chk.checked);
      updateDirectorySelectionUi();
    });
  });

  updateDirectorySelectionUi();
}

window.inspectFromDirectory = function (iso) {
  switchView('map');
  setTimeout(() => {
    resizeMap();
    focusCountryOnMap(iso);
    openCountryDrawer(iso);
  }, 60);
};

function getLocalIsoDate() {
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, '0');
  const d = String(now.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
}

function getExportTargetJurisdictions(explicitScope) {
  const scope = explicitScope || state.dirExportTarget || 'filtered';
  if (scope === 'selected') {
    if (state.dirSelectedIsos.size === 0) return [];
    const { key, asc } = state.dirSort;
    return state.policies.jurisdictions
      .filter((j) => state.dirSelectedIsos.has(j.iso3))
      .sort((a, b) => {
        if (key === 'name') return compareJurisdictionsByName(a, b, asc);
        const va = a[key];
        const vb = b[key];
        if (typeof va === 'string' && typeof vb === 'string') {
          const cmp = asc ? va.localeCompare(vb) : vb.localeCompare(va);
          return cmp !== 0 ? cmp : compareJurisdictionsByName(a, b, true);
        }
        if (va < vb) return asc ? -1 : 1;
        if (va > vb) return asc ? 1 : -1;
        return compareJurisdictionsByName(a, b, true);
      });
  }
  return getDirectoryFilteredRows();
}

function formatVancouverDownloadDate(isoDate, lang) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(isoDate || '');
  if (!m) return isoDate || '';
  const year = Number(m[1]);
  const monthIdx = Number(m[2]) - 1;
  const day = Number(m[3]);
  const ptAbbr = ['jan.', 'fev.', 'mar.', 'abr.', 'mai.', 'jun.', 'jul.', 'ago.', 'set.', 'out.', 'nov.', 'dez.'];
  const enAbbr = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  if (lang === 'pt') return `${day} ${ptAbbr[monthIdx] || ''} ${year}`;
  return `${year} ${enAbbr[monthIdx] || ''} ${day}`;
}

function buildExportPayload(rows) {
  const lang = state.lang;
  const isPt = lang === 'pt';
  const todayIso = getLocalIsoDate();
  const lastUpdatedIso = getLastUpdatedDateIso();
  const radarUpdatedDate = (state.newsData?.metadata?.generated_at_utc || '').slice(0, 10);
  const bibMap = new Map();

  const jurisdictions = rows.map((j) => {
    const tx = j.taxonomy_2024;
    const stInfo = STATUS_LABELS[j.status] || { pt: j.status, en: j.status };
    const menInfo = getMentholBadgeInfo(j);
    const legalNote = (isPt ? (j.legal_notes_pt || j.legal_notes_en) : j.legal_notes_en) || '';
    const localLitNote = (isPt ? (j.local_litigation_note_pt || j.local_litigation_note_en) : j.local_litigation_note_en) || '';
    const updateSummary = j.has_2025_2026_update
      ? ((isPt ? j.update_2025_2026_summary_pt : j.update_2025_2026_summary_en) || '')
      : '';
    const healthDetail = (isPt ? (tx.health_concerns_detail_pt || tx.health_concerns_detail) : tx.health_concerns_detail) || '';
    const nationalSummary = (isPt ? j.national_summary_pt : j.national_summary_en) || '';
    const regionalBaseline = (isPt ? (j.regional_baseline_pt || j.regional_baseline_en) : j.regional_baseline_en) || '';
    const mentholNote = (isPt ? j.menthol_note_pt : j.menthol_note_en) || '';
    const productsNote = (isPt ? (j.products_note_pt || j.products_note_en) : (j.products_note_en || j.products_note_pt)) || '';
    const coverageScopeLabel = j.coverage_scope && PRODUCT_SCOPE_LABELS[j.coverage_scope]
      ? PRODUCT_SCOPE_LABELS[j.coverage_scope][lang]
      : '';
    const products = [];
    if (coverageScopeLabel) {
      products.push(coverageScopeLabel);
    }
    const mat = j.product_matrix || {};
    const productMatrixEntries = [];
    for (const mKey of ['additive_ban_in_force', 'product_banned_outright', 'enacted_pending', 'subnational_only', 'explicitly_exempted']) {
      const lst = mat[mKey] || [];
      if (lst.length) {
        const namesList = lst.map((p) => PRODUCT_LABELS[p]?.[lang] || p);
        products.push(`${PRODUCT_MEASURE_LABELS[mKey][lang]}: ${namesList.join(', ')}`);
        productMatrixEntries.push({
          measure_key: mKey,
          measure_label: PRODUCT_MEASURE_LABELS[mKey][lang],
          products: namesList,
        });
      }
    }
    const productMatrixFormatted = Object.fromEntries(
      Object.entries(mat).map(([k, lst]) => [k, (lst || []).map((p) => PRODUCT_LABELS[p]?.[lang] || p)])
    );
    const subnational = ((isPt && j.subnational_entries_pt && j.subnational_entries_pt.length)
      ? j.subnational_entries_pt
      : (j.subnational_entries || [])).map((s) => String(s || '').trim()).filter(Boolean);
    const recentAlerts = getCountryRecentAlerts(j).map((n) => {
      const showOrig = n.language_code === 'en' || (isPt && n.language_code === 'pt');
      return {
        language_code: (n.language_code || 'en').toUpperCase(),
        title: showOrig ? (n.title_original || n.title_en || '') : (n.title_en || n.title_original || ''),
        published_date: n.published_date || '',
        source: n.source || '',
        url: n.url || '',
      };
    });
    const resolvedRefs = (j.reference_ids || [])
      .map((rid) => state.referencesById[rid])
      .filter(Boolean)
      .map((r) => {
        if (!bibMap.has(r.id)) {
          bibMap.set(r.id, { id: r.id, citation: citeText(r), url: r.url || '' });
        }
        return { id: r.id, citation: citeText(r), url: r.url || '' };
      });

    const prodBreakdown = getProductBreakdownForExport(j, state.dirIncludeBroadScope);
    return {
      iso3: j.iso3,
      name: getJurisdictionName(j),
      name_en: j.name_en,
      name_pt: j.name_pt,
      who_region: j.who_region,
      regional_bloc: j.regional_bloc || '',
      governance_levels: Array.isArray(j.governance_levels) ? j.governance_levels : [],
      status: j.status,
      has_local_litigation: Boolean(j.has_local_litigation),
      status_label: j.has_local_litigation
        ? `${stInfo[lang] || j.status} · ${t('badge_local_litigation')}`
        : (stInfo[lang] || j.status),
      year_first_implemented: j.year_first_implemented,
      last_update_year: j.last_update_year,
      last_legal_review_date: j.last_legal_review_date || getLastLegalReviewDateIso(),
      last_change_reason: isPt ? (j.last_change_reason_pt || j.last_change_reason_en || '') : (j.last_change_reason_en || ''),
      has_2025_2026_update: Boolean(j.has_2025_2026_update),
      legal_note: legalNote,
      local_litigation_note: localLitNote,
      update_2025_2026_summary: updateSummary,
      taxonomy_2024: {
        packaging_labelling: Boolean(tx.packaging_labelling),
        sales_ban: Boolean(tx.sales_ban),
        design_sensorial: Boolean(tx.design_sensorial),
        design_functional: Boolean(tx.design_functional),
        design_health_concerns: Boolean(tx.design_health_concerns),
        health_concerns_detail: healthDetail,
      },
      menthol_status: j.menthol_status,
      menthol_badge: menInfo[lang] || j.menthol_status,
      menthol_note: mentholNote,
      national_summary: nationalSummary,
      regional_baseline: regionalBaseline,
      coverage_scope: j.coverage_scope || 'specific_products',
      coverage_scope_label: coverageScopeLabel,
      products_covered: products,
      products_explicit: prodBreakdown.explicit.map((p) => PRODUCT_LABELS[p]?.[lang] || p),
      products_explicit_keys: prodBreakdown.explicit,
      products_inferred_broad_scope: prodBreakdown.inferred_broad_scope.map((p) => PRODUCT_LABELS[p]?.[lang] || p),
      products_inferred_broad_scope_keys: prodBreakdown.inferred_broad_scope,
      products_note: productsNote,
      product_matrix: productMatrixFormatted,
      product_matrix_entries: productMatrixEntries,
      regulatory_measures: Array.isArray(j.regulatory_measures) ? j.regulatory_measures : [],
      subnational_entries: subnational,
      recent_radar_alerts: recentAlerts,
      reference_ids: resolvedRefs.map((r) => r.id),
      references: resolvedRefs,
    };
  });

  const bibliography = [...bibMap.values()].sort((a, b) => a.id - b.id);
  const formats = getCitationFormats(lang);
  const vancouverRaw = formats.find((f) => f.style.startsWith('Vancouver'))?.plain || '';
  const vancouverCite = isPt
    ? vancouverRaw.replace('[citado em data]', `[citado em ${formatVancouverDownloadDate(todayIso, 'pt')}]`)
    : vancouverRaw.replace('[cited date]', `[cited ${formatVancouverDownloadDate(todayIso, 'en')}]`);

  const updatedIso = getLastUpdatedDateIso();
  const datasetVersion = state.policies?.metadata?.dataset_version || 'v2026.12.23';
  const exportScope = state.dirExportTarget || 'filtered';

  return {
    export_metadata: {
      title: t('app_title'),
      author: 'André Luiz Oliveira da Silva, Ph.D.',
      observatory_url: OBSERVATORY_URL,
      dataset_version: datasetVersion,
      language: lang,
      downloaded_at_iso: todayIso,
      downloaded_at_formatted: formatDateLong(todayIso, lang),
      original_publication_date: ORIGINAL_PUBLICATION_DATE,
      original_publication_formatted: formatDateLong(ORIGINAL_PUBLICATION_DATE, lang),
      last_updated_date: updatedIso,
      last_updated_formatted: formatDateLong(updatedIso, lang),
      license: lang === 'pt'
        ? 'Dados originais do Observatório: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) | Código-fonte: MIT License | Nota: esta exportação contém apenas dados originais do Observatório e referências factuais, não incluindo material adaptado do WHO TRS 1066 (Tabela 3.3).'
        : 'Original Observatory data: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) | Source code: MIT License | Note: this export contains only original Observatory data and factual references; it does not include adapted material from WHO TRS 1066 (Table 3.3).',
      update_recommendation: t('export_refresh_note'),
      export_scope: exportScope,
      jurisdictions_count: jurisdictions.length,
      references_count: bibliography.length,
      reproducibility: {
        dataset_version: datasetVersion,
        last_updated_date: updatedIso,
        exported_at_iso: todayIso,
        language: lang,
        export_scope: exportScope,
        search_query: state.dirSearch || '',
        legal_status_filter: state.dirStatusFilter || 'all',
        menthol_filter: state.dirMentholFilter || 'all',
        strict_product_menthol: Boolean(state.dirStrictProductMenthol),
        product_filter: {
          products_keys: [...state.dirProducts],
          products_labels: [...state.dirProducts].map((p) => PRODUCT_LABELS[p]?.[lang] || p),
          match_logic: state.dirProductMatch,
          measure_mode: state.dirProductMode,
          include_broad_scope: Boolean(state.dirIncludeBroadScope),
        },
        sort_order: { ...state.dirSort },
      },
      ...(state.dirProducts.size > 0 ? {
        product_filter: {
          match_logic: state.dirProductMatch,
          measure_mode: state.dirProductMode,
          include_broad_scope: state.dirIncludeBroadScope,
          products: [...state.dirProducts].map((p) => PRODUCT_LABELS[p]?.[lang] || p),
        },
      } : {}),
      core_methodological_reference:
        'Oliveira da Silva AL, Bialous S. Global landscape of nicotine and tobacco products additives policies. Tob Control. 2024 Oct 14:tc-2024-058622. doi:10.1136/tc-2024-058622. PMID: 39401890; PMCID: PMC12116206.',
      suggested_citation_vancouver: vancouverCite,
    },
    jurisdictions,
    bibliography,
  };
}

function csvCell(val) {
  const s = String(val ?? '').replace(/\r\n|\r|\n/g, ' ');
  return `"${s.replace(/"/g, '""')}"`;
}

let pdfMakeLoaderPromise = null;
function loadScriptOnce(src) {
  return new Promise((resolve, reject) => {
    const existing = document.querySelector(`script[src="${src}"]`);
    if (existing) {
      if (existing.dataset.loaded === '1') {
        resolve();
        return;
      }
      existing.addEventListener('load', () => resolve(), { once: true });
      existing.addEventListener('error', () => reject(new Error(`Failed to load ${src}`)), { once: true });
      return;
    }
    const script = document.createElement('script');
    script.src = src;
    script.crossOrigin = 'anonymous';
    script.onload = () => {
      script.dataset.loaded = '1';
      resolve();
    };
    script.onerror = () => reject(new Error(`Failed to load ${src}`));
    document.head.appendChild(script);
  });
}

async function ensurePdfMakeLoaded() {
  if (window.pdfMake && window.pdfMake.vfs) return window.pdfMake;
  if (!pdfMakeLoaderPromise) {
    pdfMakeLoaderPromise = (async () => {
      await loadScriptOnce('https://cdn.jsdelivr.net/npm/pdfmake@0.2.12/build/pdfmake.min.js');
      await loadScriptOnce('https://cdn.jsdelivr.net/npm/pdfmake@0.2.12/build/vfs_fonts.js');
      if (!window.pdfMake || !window.pdfMake.vfs) {
        throw new Error('pdfMake failed to initialize');
      }
      return window.pdfMake;
    })();
  }
  return pdfMakeLoaderPromise;
}

function buildPdfDocDefinition(payload) {
  const m = payload.export_metadata;
  const isPt = m.language === 'pt';
  const yesNo = (v) => (v ? (isPt ? 'Sim' : 'Yes') : '—');
  const lbl = isPt
    ? {
        metaTitle: 'Metadados da Exportação e Rastreabilidade Temporal',
        dlDate: 'Data do download',
        origDate: 'Publicação original',
        updDate: 'Atualizado em',
        jurCount: 'Jurisdições incluídas',
        refCount: 'Referências bibliográficas',
        sourceUrl: 'Endereço oficial',
        citeHeading: 'Como citar este observatório',
        matrixHeading: 'Matriz Comparativa Resumida',
        profilesHeading: 'Perfis Regulatórios Detalhados (Informações Completas da Gaveta)',
        bibHeading: 'Referências Bibliográficas',
        coreRef: 'Referência Metodológica Central:',
        legalNote: 'Nota Jurídica / Vigência',
        localLit: 'Litígios / Liminares Locais',
        update2526: 'Atualização 2025–2026',
        govLevels: 'Níveis de Governança',
        taxonomy: 'Taxonomia (Oliveira da Silva & Bialous, 2024)',
        healthFocus: 'Foco de Preocupações com a Saúde',
        menthol: 'Status do Mentol',
        nationalReg: 'Regulação Nacional',
        territoryReg: 'Regulação Territorial',
        regionalBase: 'Base Regional',
        products: 'Produtos Abrangidos',
        productsNote: 'Observação sobre Produtos',
        subnational: 'Nível Subnacional',
        radarAlerts: 'Alertas Recentes do Radar Regulatório',
        noAlerts: 'Nenhum alerta regulatório recente identificado no monitoramento desde 2025.',
        activeFilter: 'Filtro de produtos ativo',
        refsTag: 'Referências citadas',
        pageWord: 'Página',
      }
    : {
        metaTitle: 'Export Metadata & Temporal Traceability',
        dlDate: 'Download date',
        origDate: 'Original publication',
        updDate: 'Updated on',
        jurCount: 'Included jurisdictions',
        refCount: 'Bibliographic references',
        sourceUrl: 'Official URL',
        citeHeading: 'How to cite this observatory',
        matrixHeading: 'Summary Comparison Matrix',
        profilesHeading: 'Detailed Jurisdiction Profiles (Complete Country Drawer Details)',
        bibHeading: 'Bibliographic References',
        coreRef: 'Core Methodological Reference:',
        legalNote: 'Legal / Enforcement Note',
        localLit: 'Local Litigation / Injunctions',
        update2526: '2025–2026 Update',
        govLevels: 'Governance Levels',
        taxonomy: 'Taxonomy (Oliveira da Silva & Bialous, 2024)',
        healthFocus: 'Health Concern Focus',
        menthol: 'Menthol Status',
        nationalReg: 'National Regulation',
        territoryReg: 'Territory-wide Regulation',
        regionalBase: 'Regional Baseline',
        products: 'Products Covered',
        productsNote: 'Products Note',
        subnational: 'Subnational Level',
        radarAlerts: 'Recent Regulatory Radar Alerts',
        noAlerts: 'No recent regulatory alerts identified since 2025.',
        activeFilter: 'Active product filter',
        refsTag: 'Cited references',
        pageWord: 'Page',
      };

  const matrixBody = [
    [
      { text: isPt ? 'Jurisdição' : 'Jurisdiction', style: 'tblHead' },
      { text: isPt ? 'OMS' : 'WHO', style: 'tblHead' },
      { text: isPt ? 'Vigência' : 'Status', style: 'tblHead' },
      { text: isPt ? 'Emb.' : 'Pack', style: 'tblHead', alignment: 'center' },
      { text: isPt ? 'Venda' : 'Sale', style: 'tblHead', alignment: 'center' },
      { text: 'Sens.', style: 'tblHead', alignment: 'center' },
      { text: 'Func.', style: 'tblHead', alignment: 'center' },
      { text: isPt ? 'Saúde' : 'Health', style: 'tblHead', alignment: 'center' },
      { text: isPt ? 'Mentol' : 'Menthol', style: 'tblHead' },
      { text: isPt ? 'Atualiz.' : 'Updated', style: 'tblHead', alignment: 'center' },
    ],
    ...payload.jurisdictions.map((j) => [
      { text: `${j.name} (${j.iso3})`, style: 'tblCell', bold: true },
      { text: j.who_region, style: 'tblCell' },
      { text: j.status_label, style: 'tblCell' },
      { text: yesNo(j.taxonomy_2024.packaging_labelling), style: 'tblCell', alignment: 'center' },
      { text: yesNo(j.taxonomy_2024.sales_ban), style: 'tblCell', alignment: 'center' },
      { text: yesNo(j.taxonomy_2024.design_sensorial), style: 'tblCell', alignment: 'center' },
      { text: yesNo(j.taxonomy_2024.design_functional), style: 'tblCell', alignment: 'center' },
      { text: yesNo(j.taxonomy_2024.design_health_concerns), style: 'tblCell', alignment: 'center' },
      { text: j.menthol_badge, style: 'tblCell' },
      { text: String(j.last_update_year), style: 'tblCell', alignment: 'center' },
    ]),
  ];

  const govLabels = {
    national: isPt ? 'Nacional' : 'National',
    regional: 'Regional',
    subnational: isPt ? 'Subnacional' : 'Subnational',
    territory: isPt ? 'Territorial' : 'Territory-wide',
  };
  const measureColors = {
    additive_ban_in_force: '#0f2942',
    product_banned_outright: '#991b1b',
    enacted_pending: '#6b21a8',
    subnational_only: '#0369a1',
    explicitly_exempted: '#92400e',
  };
  const buildChronoTextNodes = (raw, extraStyle = {}) =>
    String(raw || '')
      .split(/\n+/)
      .map((line) => line.trim())
      .filter(Boolean)
      .map((line) => {
        const yrMatch = /^(\d{4}(?:[–/-]\d{4})?:)\s*(.*)$/.exec(line);
        if (yrMatch) {
          return {
            text: [{ text: `${yrMatch[1]} `, bold: true }, yrMatch[2]],
            ...extraStyle,
          };
        }
        return { text: line, ...extraStyle };
      });

  const profileBlocks = [];
  payload.jurisdictions.forEach((j, idx) => {
    const yearsSpan = j.year_first_implemented === j.last_update_year
      ? String(j.year_first_implemented)
      : `${j.year_first_implemented}–${j.last_update_year}`;
    const taxActive = [
      j.taxonomy_2024.design_functional ? (isPt ? 'Design Funcional' : 'Functional Design') : null,
      j.taxonomy_2024.design_sensorial ? (isPt ? 'Design Sensorial' : 'Sensorial Design') : null,
      j.taxonomy_2024.design_health_concerns ? (isPt ? 'Preocupações com a Saúde' : 'Health Concerns') : null,
      j.taxonomy_2024.sales_ban ? (isPt ? 'Proibição de Venda' : 'Sales Ban') : null,
      j.taxonomy_2024.packaging_labelling ? (isPt ? 'Embalagem/Rotulagem' : 'Packaging/Labelling') : null,
    ].filter(Boolean);
    const updateTag = j.has_2025_2026_update ? ` · ${isPt ? 'Atualização 2025–2026' : '2025–2026 Update'}` : '';

    const cardItems = [
      {
        text: `${idx + 1}. ${j.name} · ${j.iso3} · ${j.who_region}${j.regional_bloc ? ' · ' + (j.regional_bloc === 'EU' && isPt ? 'UE' : j.regional_bloc) : ''} — ${j.status_label}${updateTag} (${yearsSpan})`,
        style: 'countryHeading',
        margin: [0, idx === 0 ? 4 : 12, 0, 4],
      },
    ];

    if (j.governance_levels && j.governance_levels.length) {
      const govStr = j.governance_levels.map((g) => govLabels[g] || g).join(' · ');
      cardItems.push({
        text: [{ text: `${lbl.govLevels}: `, bold: true }, govStr],
        style: 'mutedText',
      });
    }

    if (j.legal_note) {
      const legalParas = buildChronoTextNodes(j.legal_note, { fontSize: 8.5, color: '#78350f', margin: [0, 1, 0, 1] });
      cardItems.push({
        table: {
          widths: ['*'],
          body: [[{
            stack: [{ text: `${lbl.legalNote}:`, bold: true, fontSize: 8.5, color: '#92400e', margin: [0, 0, 0, 2] }, ...legalParas],
            fillColor: '#fffbeb',
            margin: [6, 4, 6, 4],
          }]],
        },
        layout: { hLineColor: '#fcd34d', vLineColor: '#fcd34d', hLineWidth: () => 0.6, vLineWidth: () => 0.6 },
        margin: [0, 2, 0, 4],
      });
    }

    if (j.local_litigation_note && j.local_litigation_note !== j.legal_note) {
      const litParas = buildChronoTextNodes(j.local_litigation_note, { fontSize: 8.5, color: '#7c2d12', margin: [0, 1, 0, 1] });
      cardItems.push({
        table: {
          widths: ['*'],
          body: [[{
            stack: [{ text: `${lbl.localLit}:`, bold: true, fontSize: 8.5, color: '#9a3412', margin: [0, 0, 0, 2] }, ...litParas],
            fillColor: '#fff7ed',
            margin: [6, 4, 6, 4],
          }]],
        },
        layout: { hLineColor: '#fdba74', vLineColor: '#fdba74', hLineWidth: () => 0.6, vLineWidth: () => 0.6 },
        margin: [0, 2, 0, 4],
      });
    }

    if (j.has_2025_2026_update && j.update_2025_2026_summary) {
      const updParas = buildChronoTextNodes(j.update_2025_2026_summary, { fontSize: 8.5, color: '#0c4a6e', margin: [0, 1, 0, 1] });
      cardItems.push({
        table: {
          widths: ['*'],
          body: [[{
            stack: [{ text: `${lbl.update2526}:`, bold: true, fontSize: 8.5, color: '#0369a1', margin: [0, 0, 0, 2] }, ...updParas],
            fillColor: '#f0f9ff',
            margin: [6, 4, 6, 4],
          }]],
        },
        layout: { hLineColor: '#bae6fd', vLineColor: '#bae6fd', hLineWidth: () => 0.6, vLineWidth: () => 0.6 },
        margin: [0, 2, 0, 4],
      });
    }

    cardItems.push({
      text: [
        { text: `${lbl.taxonomy}: `, bold: true },
        taxActive.length ? taxActive.join(' · ') : '—',
      ],
      style: 'bodyText',
    });

    if (j.taxonomy_2024.health_concerns_detail) {
      cardItems.push({
        text: [{ text: `${lbl.healthFocus}: `, bold: true }, j.taxonomy_2024.health_concerns_detail],
        style: 'bodyText',
      });
    }

    cardItems.push({
      text: [
        { text: `${lbl.menthol}: `, bold: true },
        `${j.menthol_badge}. ${j.menthol_note}`,
      ],
      style: 'bodyText',
    });

    cardItems.push({ text: `${lbl.products}:`, style: 'subHead' });
    if (j.coverage_scope_label) {
      cardItems.push({
        text: j.coverage_scope_label,
        fontSize: 8.5,
        bold: true,
        color: '#0f2942',
        margin: [4, 0, 0, 2],
      });
    }
    if (j.product_matrix_entries && j.product_matrix_entries.length) {
      cardItems.push({
        ul: j.product_matrix_entries.map((entry) => ({
          text: [
            { text: `${entry.measure_label}: `, bold: true, color: measureColors[entry.measure_key] || '#0f2942' },
            entry.products.join(', '),
          ],
          fontSize: 8.2,
          margin: [0, 1, 0, 1],
        })),
        margin: [8, 1, 0, 3],
      });
    } else if (!j.coverage_scope_label) {
      cardItems.push({ text: '—', style: 'bodyText' });
    }
    if (j.products_inferred_broad_scope && j.products_inferred_broad_scope.length) {
      cardItems.push({
        text: [
          { text: `${isPt ? 'Produtos incluídos por lei geral' : 'Products inferred via broad law'}: `, bold: true, color: '#0369a1' },
          j.products_inferred_broad_scope.join(', '),
        ],
        style: 'mutedText',
      });
    }
    if (j.products_note) {
      cardItems.push({
        text: [{ text: `${lbl.productsNote}: `, bold: true }, j.products_note],
        style: 'mutedText',
      });
    }
    if (j.last_legal_review_date) {
      cardItems.push({
        text: [
          { text: `${isPt ? 'Última revisão jurídica da ficha' : 'Profile last legal review'}: `, bold: true },
          `${j.last_legal_review_date}${j.last_change_reason ? ' — ' + j.last_change_reason : ''}`,
        ],
        style: 'mutedText',
      });
    }

    const regTitle = (j.iso3 === 'HKG' || j.iso3 === 'BMU') ? lbl.territoryReg : lbl.nationalReg;
    cardItems.push({ text: `${regTitle} (${yearsSpan}):`, style: 'subHead' });
    cardItems.push(...buildChronoTextNodes(j.national_summary, { style: 'bodyText', margin: [4, 1, 0, 1.5] }));

    if (j.regional_baseline) {
      cardItems.push({
        text: [{ text: `${lbl.regionalBase}: `, bold: true }, j.regional_baseline],
        style: 'mutedText',
      });
    }

    if (j.subnational_entries.length) {
      cardItems.push({ text: `${lbl.subnational} (${j.subnational_entries.length}):`, style: 'subHead' });
      cardItems.push({
        ul: j.subnational_entries.map((entry) => ({ text: entry.replace(/\n+/g, ' '), fontSize: 8, margin: [0, 1, 0, 1] })),
        margin: [8, 1, 0, 4],
      });
    }

    const radarHeading = m.radar_updated_date
      ? `${lbl.radarAlerts} (${isPt ? 'atualizado em' : 'updated'} ${m.radar_updated_date}):`
      : `${lbl.radarAlerts}:`;
    cardItems.push({ text: radarHeading, style: 'subHead' });
    if (j.recent_radar_alerts.length) {
      cardItems.push({
        ul: j.recent_radar_alerts.map((n) => ({
          text: [
            { text: `[${n.language_code}] ${n.title} `, fontSize: 8 },
            { text: `(${n.published_date}${n.source ? ' · ' + n.source : ''})`, fontSize: 8, color: '#475569' },
            ...(n.url ? [{ text: ' [link]', link: n.url, color: '#0369a1', decoration: 'underline', fontSize: 8 }] : []),
          ],
          margin: [0, 1, 0, 1],
        })),
        margin: [8, 1, 0, 4],
      });
    } else {
      cardItems.push({ text: lbl.noAlerts, style: 'mutedText' });
    }

    if (j.reference_ids.length) {
      cardItems.push({
        text: [{ text: `${lbl.refsTag}: `, bold: true }, j.reference_ids.map((id) => `[${id}]`).join(', ')],
        style: 'mutedText',
      });
    }

    profileBlocks.push(...cardItems);
  });

  const bibContent = [
    {
      text: [
        { text: `${lbl.coreRef} `, bold: true },
        m.core_methodological_reference,
      ],
      fontSize: 8.5,
      margin: [0, 0, 0, 6],
    },
    ...payload.bibliography.map((r) => ({
      text: [
        { text: `[${r.id}] `, bold: true, color: '#0f2942' },
        { text: r.citation },
        ...(r.url ? [{ text: ` (${r.url})`, link: r.url, color: '#0369a1', decoration: 'underline' }] : []),
      ],
      fontSize: 8,
      margin: [0, 2, 0, 2],
    })),
  ];

  return {
    pageSize: 'A4',
    pageMargins: [34, 46, 34, 42],
    info: {
      title: m.title,
      author: m.author,
      subject: `${lbl.dlDate}: ${m.downloaded_at_formatted}`,
    },
    header: (currentPage) => (currentPage === 1 ? null : {
      text: `${m.title} — ${lbl.dlDate}: ${m.downloaded_at_formatted}`,
      fontSize: 7.5,
      color: '#64748b',
      margin: [34, 18, 34, 0],
    }),
    footer: (currentPage, pageCount) => ({
      columns: [
        { text: `${lbl.dlDate}: ${m.downloaded_at_iso} · ${isPt ? 'CC BY 4.0 (Dados) / MIT (Código)' : 'CC BY 4.0 (Data) / MIT (Code)'} · ${m.observatory_url}`, fontSize: 7.2, color: '#64748b' },
        { text: `${lbl.pageWord} ${currentPage} / ${pageCount}`, fontSize: 7.5, color: '#64748b', alignment: 'right' },
      ],
      margin: [34, 10, 34, 0],
    }),
    content: [
      { text: m.title, fontSize: 15, bold: true, color: '#0f2942', margin: [0, 0, 0, 2] },
      {
        text: [
          { text: `${m.author} · `, fontSize: 9, color: '#334155' },
          { text: m.observatory_url, link: m.observatory_url, color: '#0369a1', decoration: 'underline', fontSize: 9 },
        ],
        margin: [0, 0, 0, 8],
      },
      {
        table: {
          widths: ['*', '*'],
          body: [
            [
              { text: [{ text: `${lbl.dlDate}: `, bold: true }, m.downloaded_at_formatted], fontSize: 8.5, fillColor: '#f8fafc', margin: [6, 4, 6, 4] },
              { text: [{ text: `${lbl.jurCount}: `, bold: true }, String(m.jurisdictions_count)], fontSize: 8.5, fillColor: '#f8fafc', margin: [6, 4, 6, 4] },
            ],
            [
              { text: [{ text: `${lbl.origDate}: `, bold: true }, m.original_publication_formatted], fontSize: 8.5, fillColor: '#f8fafc', margin: [6, 4, 6, 4] },
              { text: [{ text: `${lbl.updDate}: `, bold: true }, `${m.last_updated_formatted} (${m.last_updated_date})`], fontSize: 8.5, fillColor: '#f8fafc', margin: [6, 4, 6, 4] },
            ],
            [
              {
                colSpan: 2,
                text: [
                  { text: `${isPt ? 'Parâmetros de reprodutibilidade' : 'Reproducibility parameters'}: `, bold: true },
                  `version=${m.dataset_version || 'v2026.12.23'} | lang=${m.language} | scope=${m.export_scope || 'filtered'} | search="${m.reproducibility?.search_query || ''}" | status=${m.reproducibility?.legal_status_filter || 'all'} | menthol=${m.reproducibility?.menthol_filter || 'all'} | strict_menthol=${m.reproducibility?.strict_product_menthol} | broad_laws=${m.reproducibility?.product_filter?.include_broad_scope} | match=${m.reproducibility?.product_filter?.match_logic || 'all'} | mode=${m.reproducibility?.product_filter?.measure_mode || 'all_regulated'}`,
                ],
                fontSize: 7.8,
                fillColor: '#f8fafc',
                margin: [6, 4, 6, 4],
              },
              {},
            ],
            ...(m.product_filter ? [[
              {
                colSpan: 2,
                text: [
                  { text: `${lbl.activeFilter}: `, bold: true },
                  `${m.product_filter.products.join(', ')} (${isPt ? (m.product_filter.match_logic === 'any' ? 'Qualquer um / OU' : 'Todos marcados / E') : (m.product_filter.match_logic === 'any' ? 'Any / OR' : 'All / AND')} · ${PRODUCT_MEASURE_LABELS[m.product_filter.measure_mode]?.[m.language] || m.product_filter.measure_mode})`,
                ],
                fontSize: 8.5,
                fillColor: '#f0f9ff',
                margin: [6, 4, 6, 4],
              },
              {},
            ]] : []),
          ],
        },
        layout: { hLineColor: '#cbd5e1', vLineColor: '#cbd5e1', hLineWidth: () => 0.6, vLineWidth: () => 0.6 },
        margin: [0, 0, 0, 6],
      },
      {
        table: {
          widths: ['*'],
          body: [[{
            text: m.update_recommendation,
            fontSize: 8.5,
            bold: true,
            color: '#92400e',
            fillColor: '#fffbeb',
            margin: [8, 6, 8, 6],
          }]],
        },
        layout: { hLineColor: '#f59e0b', vLineColor: '#f59e0b', hLineWidth: () => 0.8, vLineWidth: () => 0.8 },
        margin: [0, 0, 0, 8],
      },
      { text: lbl.citeHeading, style: 'sectionHeading' },
      { text: [{ text: 'Vancouver: ', bold: true }, m.suggested_citation_vancouver], fontSize: 8, color: '#334155', margin: [0, 0, 0, 10] },
      { text: lbl.matrixHeading, style: 'sectionHeading' },
      {
        table: { headerRows: 1, widths: ['*', 26, 56, 22, 22, 22, 22, 24, 66, 24], body: matrixBody },
        layout: 'lightHorizontalLines',
        margin: [0, 2, 0, 12],
      },
      { text: lbl.profilesHeading, style: 'sectionHeading' },
      ...profileBlocks,
      { text: `${lbl.bibHeading} (${m.references_count})`, style: 'sectionHeading', margin: [0, 14, 0, 6] },
      ...bibContent,
    ],
    styles: {
      sectionHeading: { fontSize: 11, bold: true, color: '#0f2942', margin: [0, 6, 0, 4] },
      countryHeading: { fontSize: 10.5, bold: true, color: '#0f2942', decoration: 'underline' },
      subHead: { fontSize: 8.5, bold: true, color: '#1e293b', margin: [0, 3, 0, 1] },
      bodyText: { fontSize: 8.5, color: '#1e293b', lineHeight: 1.25, margin: [0, 1.5, 0, 1.5] },
      mutedText: { fontSize: 8, color: '#475569', lineHeight: 1.2, margin: [0, 1.5, 0, 2] },
      tblHead: { fontSize: 7.5, bold: true, color: '#0f2942', fillColor: '#e2e8f0' },
      tblCell: { fontSize: 7.5, color: '#1e293b' },
    },
    defaultStyle: { font: 'Roboto' },
  };
}

function openPrintablePdfFallback(payload) {
  const m = payload.export_metadata;
  const win = window.open('', '_blank', 'width=960,height=720');
  if (!win) return;
  const isPt = m.language === 'pt';
  const rowsHtml = payload.jurisdictions.map((j) => `
    <section style="margin:14px 0;padding:10px;border:1px solid #cbd5e1;border-radius:6px;page-break-inside:avoid;">
      <h3 style="margin:0 0 6px;">${escapeHtml(j.name)} (${escapeHtml(j.iso3)} · ${escapeHtml(j.who_region)}) — ${escapeHtml(j.status_label)}</h3>
      ${j.legal_note ? `<p><strong>${isPt ? 'Nota Jurídica:' : 'Legal Note:'}</strong> ${escapeHtml(j.legal_note)}</p>` : ''}
      ${j.local_litigation_note && j.local_litigation_note !== j.legal_note ? `<p><strong>${isPt ? 'Litígios / Liminares Locais:' : 'Local Litigation / Injunctions:'}</strong> ${escapeHtml(j.local_litigation_note)}</p>` : ''}
      ${j.update_2025_2026_summary ? `<p><strong>${isPt ? 'Atualização 2025–2026:' : '2025–2026 Update:'}</strong> ${escapeHtml(j.update_2025_2026_summary)}</p>` : ''}
      ${j.taxonomy_2024.health_concerns_detail ? `<p><strong>${isPt ? 'Foco de Preocupações com a Saúde:' : 'Health Concern Focus:'}</strong> ${escapeHtml(j.taxonomy_2024.health_concerns_detail)}</p>` : ''}
      <p><strong>${isPt ? 'Mentol:' : 'Menthol:'}</strong> ${escapeHtml(j.menthol_badge)} — ${escapeHtml(j.menthol_note)}</p>
      <p><strong>${isPt ? 'Produtos Abrangidos:' : 'Products Covered:'}</strong> ${escapeHtml(j.products_covered.join(' | ') || '—')}${j.products_note ? ` (${escapeHtml(j.products_note)})` : ''}</p>
      <p><strong>${isPt ? 'Regulação:' : 'Regulation:'}</strong> ${escapeHtml(j.national_summary)}</p>
      ${j.regional_baseline ? `<p><strong>${isPt ? 'Base Regional:' : 'Regional Baseline:'}</strong> ${escapeHtml(j.regional_baseline)}</p>` : ''}
      ${j.subnational_entries.length ? `<p><strong>${isPt ? 'Nível Subnacional:' : 'Subnational Level:'}</strong> ${escapeHtml(j.subnational_entries.join(' | '))}</p>` : ''}
      ${j.recent_radar_alerts.length ? `<p><strong>${isPt ? 'Radar:' : 'Radar:'}</strong> ${escapeHtml(j.recent_radar_alerts.map((n) => `[${n.language_code}] ${n.title} (${n.published_date})`).join(' | '))}</p>` : ''}
      <p><strong>${isPt ? 'Referências:' : 'References:'}</strong> ${j.reference_ids.map((id) => `[${id}]`).join(', ')}</p>
    </section>
  `).join('');
  const refsHtml = payload.bibliography.map((r) => `<li><strong>[${r.id}]</strong> ${escapeHtml(r.citation)}</li>`).join('');
  const repMeta = m.reproducibility || {};
  const repPf = repMeta.product_filter || {};
  const repLine = `${isPt ? 'Reprodutibilidade' : 'Reproducibility'}: version=${m.dataset_version || 'v2026.12.23'} | updated_on=${m.last_updated_date} | scope=${m.export_scope || 'filtered'} | lang=${m.language} | search="${repMeta.search_query || ''}" | status=${repMeta.legal_status_filter || 'all'} | menthol=${repMeta.menthol_filter || 'all'} | products=[${(repPf.products_keys || []).join(',')}] (${repPf.match_logic || 'all'}, ${repPf.measure_mode || 'all_regulated'}, broad=${repPf.include_broad_scope})`;
  win.document.write(`<!DOCTYPE html><html><head><meta charset="utf-8"><title>${escapeHtml(m.title)}</title></head><body style="font-family:sans-serif;padding:24px;"><h1>${escapeHtml(m.title)}</h1><p><strong>Download:</strong> ${escapeHtml(m.downloaded_at_formatted)} | <strong>${isPt ? 'Atualizado em' : 'Updated on'}:</strong> ${escapeHtml(m.last_updated_formatted)}</p><p style="font-size:12px;color:#334155;"><code>${escapeHtml(repLine)}</code></p><p><strong>Vancouver:</strong> ${escapeHtml(m.suggested_citation_vancouver)}</p><p style="background:#fffbeb;padding:8px;border:1px solid #f59e0b;">${escapeHtml(m.update_recommendation)}</p>${rowsHtml}<h2>${isPt ? 'Referências' : 'References'}</h2><ol>${refsHtml}</ol></body></html>`);
  win.document.close();
  win.focus();
  win.print();
}

async function exportDirectory(format) {
  const rows = getExportTargetJurisdictions();
  if (!rows.length) return;
  const payload = buildExportPayload(rows);
  const m = payload.export_metadata;
  const baseName = `tobacco_additives_observatory_${m.downloaded_at_iso}`;

  if (format === 'pdf') {
    const pdfBtn = document.getElementById('btn-export-pdf');
    if (pdfBtn) {
      pdfBtn.disabled = true;
      pdfBtn.textContent = t('btn_export_pdf_busy');
    }
    try {
      const pdfMake = await ensurePdfMakeLoaded();
      const docDef = buildPdfDocDefinition(payload);
      pdfMake.createPdf(docDef).download(`${baseName}.pdf`);
    } catch (err) {
      console.warn('pdfMake unavailable, falling back to print dialog:', err);
      openPrintablePdfFallback(payload);
    } finally {
      if (pdfBtn) {
        pdfBtn.disabled = false;
        pdfBtn.textContent = t('btn_export_pdf');
      }
    }
    return;
  }

  let blob, filename;
  if (format === 'json') {
    blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json;charset=utf-8' });
    filename = `${baseName}.json`;
  } else {
    const rep = m.reproducibility || {};
    const pf = rep.product_filter || {};
    const metaLines = [
      `# ${m.title} (${m.observatory_url})`,
      `# Dataset version: ${m.dataset_version || 'v2026.12.23'} | Language: ${m.language} | Export scope: ${m.export_scope || 'filtered'}`,
      `# Download date: ${m.downloaded_at_iso} (${m.downloaded_at_formatted})`,
      `# Updated on: ${m.last_updated_date} (${m.last_updated_formatted}) | Original publication: ${m.original_publication_date}`,
      `# Query reproducibility: search="${rep.search_query || ''}" | status=${rep.legal_status_filter || 'all'} | menthol=${rep.menthol_filter || 'all'} | strict_product_menthol=${rep.strict_product_menthol} | products=[${(pf.products_keys || []).join(';')}] | match_logic=${pf.match_logic || 'all'} | measure_mode=${pf.measure_mode || 'all_regulated'} | include_broad_scope=${pf.include_broad_scope}`,
      `# ${m.license}`,
      `# Citation (Vancouver): ${m.suggested_citation_vancouver}`,
      `# ${m.update_recommendation}`,
      `# Jurisdictions exported: ${m.jurisdictions_count} | References cited: ${m.references_count}`,
    ];
    const header = [
      'iso3', 'name_en', 'name_pt', 'who_region', 'regional_bloc', 'status', 'has_local_litigation', 'status_label',
      'year_first_implemented', 'last_update_year', 'last_legal_review_date', 'has_2025_2026_update',
      'packaging_labelling', 'sales_ban', 'design_sensorial', 'design_functional', 'design_health_concerns',
      'health_concerns_detail', 'menthol_status', 'menthol_badge', 'menthol_note',
      'legal_note', 'local_litigation_note', 'update_2025_2026_summary', 'national_summary', 'regional_baseline',
      'coverage_scope', 'products_covered', 'products_explicit', 'products_inferred_broad_scope', 'products_note',
      'subnational_entries', 'recent_radar_alerts', 'references',
      'downloaded_at', 'update_recommendation',
    ];
    const lines = [...metaLines, header.map(csvCell).join(',')];
    for (const j of payload.jurisdictions) {
      const alertsStr = j.recent_radar_alerts
        .map((n) => `[${n.language_code}] ${n.title} (${n.published_date}${n.source ? ' - ' + n.source : ''}) ${n.url}`)
        .join(' | ');
      const refsStr = j.references
        .map((r) => `[${r.id}] ${r.citation}${r.url ? ' (' + r.url + ')' : ''}`)
        .join(' | ');
      lines.push([
        j.iso3, j.name_en, j.name_pt, j.who_region, j.regional_bloc, j.status, j.has_local_litigation, j.status_label,
        j.year_first_implemented, j.last_update_year, j.last_legal_review_date || '', j.has_2025_2026_update,
        j.taxonomy_2024.packaging_labelling, j.taxonomy_2024.sales_ban, j.taxonomy_2024.design_sensorial,
        j.taxonomy_2024.design_functional, j.taxonomy_2024.design_health_concerns,
        j.taxonomy_2024.health_concerns_detail, j.menthol_status, j.menthol_badge, j.menthol_note,
        j.legal_note, j.local_litigation_note, j.update_2025_2026_summary, j.national_summary, j.regional_baseline,
        j.coverage_scope || 'specific_products', j.products_covered.join('; '),
        (j.products_explicit || []).join('; '), (j.products_inferred_broad_scope || []).join('; '),
        j.products_note || '', j.subnational_entries.join(' | '), alertsStr, refsStr,
        m.downloaded_at_iso, m.update_recommendation,
      ].map(csvCell).join(','));
    }
    blob = new Blob(['\uFEFF' + lines.join('\r\n')], { type: 'text/csv;charset=utf-8;' });
    filename = `${baseName}.csv`;
  }
  triggerFileDownload(blob, filename);
}

/* SUBNATIONAL */
function renderSubnational() {
  if (!state.usLocal || !state.policies) return;
  const us = state.usLocal;
  const totalEntries = us.local_jurisdictions.length;
  const stateGroupCount = us.surveillance_totals?.states_districts_covered || us.states.length || 19;
  const subtabUsaBtn = document.getElementById('subtab-btn-usa');
  if (subtabUsaBtn) {
    subtabUsaBtn.textContent = state.lang === 'pt'
      ? `EUA (${stateGroupCount} Estados/Grupos + ${totalEntries} Registros)`
      : `USA (${stateGroupCount} States/Groups + ${totalEntries} Entries)`;
  }
  const localHeadingEl = document.getElementById('usa-local-heading');
  if (localHeadingEl) {
    localHeadingEl.textContent = state.lang === 'pt'
      ? `Apêndice Estadual, Local e Tribal dos EUA (${totalEntries} Registros)`
      : `US State, Local & Tribal Appendix (${totalEntries} Entries)`;
  }

  document.getElementById('usa-methodology-alert').innerHTML =
    `<strong>${state.lang === 'pt' ? 'Nota Metodológica:' : 'Methodological Note:'}</strong> ` +
    escapeHtml(state.lang === 'pt' ? us.methodology_note_pt : us.methodology_note_en);

  const st = us.surveillance_totals;
  document.getElementById('usa-acronyms-box').innerHTML = state.lang === 'pt'
    ? `
      <div class="acronyms-title">Significado das Siglas</div>
      <div class="acronyms-grid">
        <div><strong>CTFK:</strong> Campaign for Tobacco-Free Kids</div>
        <div><strong>ANRF:</strong> American Nonsmokers' Rights Foundation</div>
        <div><strong>PHLC:</strong> Public Health Law Center</div>
        <div><strong>Truth Initiative:</strong> Flavored Tobacco Policy Tracker (monitoramento de restrições abrangentes de sabores nos EUA)</div>
        <div><strong>FDA:</strong> U.S. Food and Drug Administration</div>
        <div><strong>ENDS:</strong> Electronic Nicotine Delivery Systems (cigarros eletrônicos / vapes)</div>
        <div><strong>SLATI:</strong> State Legislated Actions on Tobacco Issues (American Lung Association)</div>
      </div>
    `
    : `
      <div class="acronyms-title">Acronyms &amp; Abbreviations</div>
      <div class="acronyms-grid">
        <div><strong>CTFK:</strong> Campaign for Tobacco-Free Kids</div>
        <div><strong>ANRF:</strong> American Nonsmokers' Rights Foundation</div>
        <div><strong>PHLC:</strong> Public Health Law Center</div>
        <div><strong>Truth Initiative:</strong> Flavored Tobacco Policy Tracker (tracking comprehensive US flavour restrictions)</div>
        <div><strong>FDA:</strong> U.S. Food and Drug Administration</div>
        <div><strong>ENDS:</strong> Electronic Nicotine Delivery Systems (e-cigarettes / vapes)</div>
        <div><strong>SLATI:</strong> State Legislated Actions on Tobacco Issues (American Lung Association)</div>
      </div>
    `;

  document.getElementById('usa-surveillance-cards').innerHTML = state.lang === 'pt'
    ? `
      <div class="kpi-card"><span class="kpi-label">Truth Initiative (2026)</span><strong class="kpi-value">${st.truth_q2_2026_total}</strong><span class="kpi-foot">${st.truth_statewide} estados + localidades</span></div>
      <div class="kpi-card"><span class="kpi-label">CTFK — Campaign for Tobacco-Free Kids (mai/2026)</span><strong class="kpi-value">${state.lang === 'pt' ? String(st.ctfk_2026).replace('listed', 'listadas') : st.ctfk_2026}</strong><span class="kpi-foot">Critérios distintos</span></div>
      <div class="kpi-card"><span class="kpi-label">ANRF — American Nonsmokers' Rights Foundation (jul/2026)</span><strong class="kpi-value">${st.anrf_total}</strong><span class="kpi-foot">${st.anrf_no_exemptions} sem exceções</span></div>
      <div class="kpi-card"><span class="kpi-label">Apêndice Nominal</span><strong class="kpi-value">${st.appendix_named_rows}</strong><span class="kpi-foot">Registros na tabela abaixo</span></div>
    `
    : `
      <div class="kpi-card"><span class="kpi-label">Truth Initiative (2026)</span><strong class="kpi-value">${st.truth_q2_2026_total}</strong><span class="kpi-foot">${st.truth_statewide} states + localities</span></div>
      <div class="kpi-card"><span class="kpi-label">CTFK — Campaign for Tobacco-Free Kids (May 2026)</span><strong class="kpi-value">${state.lang === 'pt' ? String(st.ctfk_2026).replace('listed', 'listadas') : st.ctfk_2026}</strong><span class="kpi-foot">Distinct criteria</span></div>
      <div class="kpi-card"><span class="kpi-label">ANRF — American Nonsmokers' Rights Foundation (Jul 2026)</span><strong class="kpi-value">${st.anrf_total}</strong><span class="kpi-foot">${st.anrf_no_exemptions} no exemptions</span></div>
      <div class="kpi-card"><span class="kpi-label">Named Appendix</span><strong class="kpi-value">${st.appendix_named_rows}</strong><span class="kpi-foot">Entries in table below</span></div>
    `;
  const ctxText = state.lang === 'pt' ? (st.context_text_pt || st.context_text || '') : (st.context_text || '');
  let ctxEl = document.getElementById('usa-totals-context');
  if (!ctxEl) {
    ctxEl = document.createElement('p');
    ctxEl.id = 'usa-totals-context';
    ctxEl.className = 'muted-note mt-8';
    document.getElementById('usa-surveillance-cards')?.insertAdjacentElement('afterend', ctxEl);
  }
  ctxEl.textContent = ctxText;

  const cleanUsSummary = (txt) =>
    String(txt || '')
      .replace(/^(?:2026 CONSOLIDATED STATUS|STATUS CONSOLIDADO 2026):\s*/i, '')
      .replace(/\s*\(see methodology;\s*non-comparable to 2024 baseline and ANRF\)\.?/gi, '')
      .replace(/\s*Truth Initiative Q2 2026 jurisdiction count:\s*[^.\n]+(?:\[[^\]]+\])?/gi, '')
      .replace(/\s+\./g, '.')
      .trim();

  document.getElementById('usa-states-grid').innerHTML = us.states
    .map(
      (s) => `
      <div class="info-card">
        <h4><span>${escapeHtml(usStateLabel(s.state))}</span></h4>
        <p>${escapeHtml(state.lang === 'pt' ? (s.summary_pt || cleanUsSummary(s.summary)) : cleanUsSummary(s.summary))}</p>
      </div>
    `
    )
    .join('');

  const statesList = [...new Set(us.local_jurisdictions.map((r) => r.state))].sort();
  const stateSelect = document.getElementById('usa-state-filter');
  const prevState = stateSelect.value || 'all';
  const allStatesLabel = state.lang === 'pt'
    ? `Todos os estados (${statesList.length})`
    : `All states (${statesList.length})`;
  stateSelect.innerHTML = `<option value="all">${allStatesLabel}</option>` +
    statesList.map((stName) => `<option value="${escapeHtml(stName)}">${escapeHtml(usStateLabel(stName))}</option>`).join('');
  stateSelect.value = statesList.includes(prevState) ? prevState : 'all';

  renderUsaLocalTable();

  const can = state.policies.jurisdictions.find((j) => j.iso3 === 'CAN');
  const aus = state.policies.jurisdictions.find((j) => j.iso3 === 'AUS');

  const renderYearParagraphs = (body) =>
    String(body || '')
      .split(/\n+/)
      .filter((p) => p.trim())
      .map((para) => {
        const safe = escapeHtml(para.trim());
        const withBoldYear = safe.replace(
          /^(\d{4}(?:[–-]\d{4})?(?:\s*\/\s*\d{4})?:)/,
          '<strong>$1</strong>'
        );
        return `<p class="sub-year-para">${withBoldYear}</p>`;
      })
      .join('');

  const renderSubCard = (entry) => {
    const sepIdx = entry.indexOf(' — ');
    if (sepIdx !== -1) {
      const title = entry.slice(0, sepIdx);
      const body = entry.slice(sepIdx + 3);
      return `<div class="info-card"><h4><span>${escapeHtml(title)}</span></h4>${renderYearParagraphs(body)}</div>`;
    }
    return `<div class="info-card">${renderYearParagraphs(entry)}</div>`;
  };

  const canEntries = (state.lang === 'pt' && can.subnational_entries_pt && can.subnational_entries_pt.length)
    ? can.subnational_entries_pt
    : can.subnational_entries;
  const ausEntries = (state.lang === 'pt' && aus.subnational_entries_pt && aus.subnational_entries_pt.length)
    ? aus.subnational_entries_pt
    : aus.subnational_entries;

  const canLitAudit = state.lang === 'pt'
    ? 'Verificação de Litígios Locais (dez/2026): Não há liminares judiciais ativas suspendendo proibições provinciais ou territoriais de sabores no Canadá (pedidos liminares anteriores na Nova Escócia e em New Brunswick foram negados pelos tribunais; as ações recentes concentram-se em responsabilidade civil / ressarcimento ao sistema de saúde contra fabricantes).'
    : 'Local Litigation Audit (Dec 2026): No active judicial injunctions suspend provincial or territorial flavour bans in Canada (prior injunction requests in Nova Scotia and New Brunswick were denied by courts; active litigation involves class-action and healthcare cost-recovery suits rather than injunctions blocking flavour bans).';

  const ausLitAudit = state.lang === 'pt'
    ? 'Verificação de Litígios Subnacionais (dez/2026): Não há liminares judiciais ativas suspendendo proibições federais, estaduais ou territoriais de aromatizantes e mentol na Austrália; os conflitos recentes envolvem fiscalização administrativa e policial contra o comércio ilícito.'
    : 'Subnational Litigation Audit (Dec 2026): No active judicial injunctions suspend federal, state, or territory flavour or menthol bans in Australia; recent disputes center on administrative and law-enforcement crackdowns against the illicit market.';

  document.getElementById('canada-sub-content').innerHTML = `
    <div class="alert-box alert-info">${escapeHtml(state.lang === 'pt' ? can.update_2025_2026_summary_pt : can.update_2025_2026_summary_en)}</div>
    <div class="alert-box alert-info" style="margin-top:8px;">${escapeHtml(canLitAudit)}</div>
    <div class="cards-grid">
      ${canEntries.map(renderSubCard).join('')}
    </div>
  `;

  document.getElementById('australia-sub-content').innerHTML = `
    <div class="alert-box alert-info">${escapeHtml(state.lang === 'pt' ? aus.update_2025_2026_summary_pt : aus.update_2025_2026_summary_en)}</div>
    <div class="alert-box alert-info" style="margin-top:8px;">${escapeHtml(ausLitAudit)}</div>
    <div class="cards-grid">
      ${ausEntries.map(renderSubCard).join('')}
    </div>
  `;
}

const US_STATE_PT = {
  California: 'Califórnia', Georgia: 'Geórgia', Hawaii: 'Havaí', 'New Jersey': 'Nova Jersey',
  'New York': 'Nova York', 'North Dakota': 'Dakota do Norte', 'Tribal Nations (Sovereign)': 'Nações Tribais (Soberanas)',
};

function usStateLabel(name) {
  return state.lang === 'pt' ? (US_STATE_PT[name] || name) : name;
}

function usMunicipalityLabel(r) {
  if (state.lang !== 'pt') return r.municipality;
  return String(r.municipality || '').replace(r.state, usStateLabel(r.state)).replace('(Statewide)', '(estadual)');
}

function resolveUsaLocalEntryForDate(r, isoDate = getLocalIsoDate()) {
  if (Array.isArray(r.rollout_schedule) && r.rollout_schedule.length) {
    for (const ph of r.rollout_schedule) {
      const afterStart = !ph.from || isoDate >= ph.from;
      const beforeEnd = !ph.until_exclusive || isoDate < ph.until_exclusive;
      if (afterStart && beforeEnd) {
        return {
          phase_id: ph.phase_id,
          category: ph.category,
          badge_en: ph.badge_en,
          badge_pt: ph.badge_pt,
          badge_cls: ph.badge_cls || 'badge-amber',
          description_en: ph.description_en || r.description,
          description_pt: ph.description_pt || r.description_pt || r.description,
        };
      }
    }
  }
  const cat = (r.effective_date && r.category_after_effective_date && isoDate >= r.effective_date)
    ? r.category_after_effective_date
    : r.category;
  return {
    phase_id: null,
    category: cat,
    badge_en: null,
    badge_pt: null,
    badge_cls: null,
    description_en: r.description,
    description_pt: r.description_pt || r.description,
  };
}

function getEffectiveUsaLocalCategory(r, isoDate = getLocalIsoDate()) {
  return resolveUsaLocalEntryForDate(r, isoDate).category;
}

function renderUsaLocalTable() {
  const stFilter = document.getElementById('usa-state-filter').value;
  const catFilter = document.getElementById('usa-cat-filter').value;
  const q = document.getElementById('usa-local-search').value.toLowerCase();

  const catLabels = {
    comprehensive_no_exemption: { pt: 'Abrangente / Sem exceções', en: 'Comprehensive / No exemptions', cls: 'badge-green' },
    phased_implementation: { pt: 'Implementação escalonada (educação / inspeção parcial)', en: 'Phased rollout (education / partial enforcement)', cls: 'badge-amber' },
    partial_exemptions: { pt: 'Parcial / Exceções', en: 'Partial / Exemptions', cls: 'badge-amber' },
    enacted_not_operative: { pt: 'Promulgada, ainda não vigente (2027)', en: 'Enacted (not yet in force — 2027)', cls: 'badge-purple' },
    litigation_contested: { pt: 'Em litígio', en: 'Litigation-contested', cls: 'badge-red' },
    trigger_law_preempted: { pt: 'Bloqueada por lei estadual (lei gatilho)', en: 'Blocked by state law (trigger law)', cls: 'badge-slate' },
  };

  const levelBadge = (lvl) => {
    if (lvl === 'state') {
      return ` <span class="badge badge-sky">${state.lang === 'pt' ? 'Estadual' : 'Statewide'}</span>`;
    }
    if (lvl === 'tribal') {
      return ` <span class="badge badge-navy">${state.lang === 'pt' ? 'Tribal' : 'Tribal'}</span>`;
    }
    return '';
  };

  const todayIso = getLocalIsoDate();
  const rows = state.usLocal.local_jurisdictions.filter((r) => {
    const resolved = resolveUsaLocalEntryForDate(r, todayIso);
    if (stFilter !== 'all' && r.state !== stFilter) return false;
    if (catFilter !== 'all' && resolved.category !== catFilter) return false;
    if (q && !`${r.state} ${usStateLabel(r.state)} ${r.municipality} ${r.jurisdiction_level || ''} ${r.source || ''} ${resolved.description_en} ${resolved.description_pt}`.toLowerCase().includes(q)) return false;
    return true;
  });

  document.getElementById('usa-local-count').textContent =
    state.lang === 'pt'
      ? `Exibindo ${rows.length} de ${state.usLocal.local_jurisdictions.length} registros subnacionais`
      : `Showing ${rows.length} of ${state.usLocal.local_jurisdictions.length} subnational entries`;

  document.getElementById('usa-local-tbody').innerHTML = rows
    .map((r) => {
      const resolved = resolveUsaLocalEntryForDate(r, todayIso);
      const catInfo = catLabels[resolved.category] || { pt: resolved.category, en: resolved.category, cls: 'badge-slate' };
      const badgeLabel = state.lang === 'pt' ? (resolved.badge_pt || catInfo.pt) : (resolved.badge_en || catInfo.en);
      const badgeCls = resolved.badge_cls || catInfo.cls;
      const descText = state.lang === 'pt' ? resolved.description_pt : resolved.description_en;
      return `
        <tr>
          <td>${r.id}</td>
          <td><strong>${escapeHtml(usStateLabel(r.state))}</strong></td>
          <td>${escapeHtml(usMunicipalityLabel(r))}${levelBadge(r.jurisdiction_level)}</td>
          <td><span class="badge ${badgeCls}">${escapeHtml(badgeLabel)}</span></td>
          <td>${escapeHtml(r.source)}</td>
          <td>${escapeHtml(descText)}</td>
        </tr>
      `;
    })
    .join('');
}

function activateSubtab(tabId) {
  const prevBtn = document.querySelector('.subtab-btn.active');
  const prevTab = prevBtn ? prevBtn.dataset.subtab : null;
  document.querySelectorAll('.subtab-btn').forEach((b) => b.classList.toggle('active', b.dataset.subtab === tabId));
  document.querySelectorAll('.subtab-pane').forEach((p) => p.classList.toggle('active', p.id === `subtab-${tabId}`));
  if (prevTab !== tabId) {
    trackAnalyticsEvent(`subtab/${tabId}`, SUBTAB_ANALYTICS_TITLES[tabId] || `Subnational Tab: ${tabId}`);
  }
}

/* FRAMEWORK (2024 ARTICLE + WHO TRS 1066) */
function renderFramework() {
  if (!state.policies) return;
  const fw = state.policies.metadata.framework;
  const cards = [
    {
      badge_pt: '1 · Embalagem e Rotulagem',
      badge_en: '1 · Packaging & Labelling',
      title_pt: 'Embalagem e Rotulagem',
      title_en: 'Packaging & Labelling',
      desc_pt: 'Proíbe menção ou imagens de sabores/alimentos na embalagem sem vetar o aditivo no produto.',
      desc_en: 'Prohibits text or imagery referencing flavours/foods on packaging without banning the internal additive.',
    },
    {
      badge_pt: '2 · Proibições de Venda',
      badge_en: '2 · Sales Bans',
      title_pt: 'Proibições de Venda',
      title_en: 'Sales Bans',
      desc_pt: 'Veda a comercialização no varejo de produtos com sabores característicos; normalmente aplicada em proibições locais ou subnacionais (como estados, províncias e municípios).',
      desc_en: 'Prohibits retail outlets from selling products with characterizing flavours; typically implemented as local or subnational bans (e.g., states, provinces, and municipalities).',
    },
    {
      badge_pt: '3A · Design (Funcional)',
      badge_en: '3A · Product Design (Functional)',
      title_pt: 'Design do Produto — Funcional',
      title_en: 'Product Design — Functional',
      desc_pt: 'Proíbe aditivos pela função aromatizante/atrativa em qualquer concentração, inclusive subliminar.',
      desc_en: 'Bans additives by function regardless of concentration, closing subliminal loopholes.',
    },
    {
      badge_pt: '3B · Design (Sensorial)',
      badge_en: '3B · Product Design (Sensorial)',
      title_pt: 'Design do Produto — Sensorial',
      title_en: 'Product Design — Sensorial',
      desc_pt: 'Veda odor ou sabor característico claramente perceptível diferente de tabaco.',
      desc_en: 'Prohibits clearly noticeable smell or taste other than tobacco.',
    },
    {
      badge_pt: '3C · Design (Preocupações com a Saúde)',
      badge_en: '3C · Product Design (Health)',
      title_pt: 'Design do Produto — Preocupações com a Saúde',
      title_en: 'Product Design — Health Concerns',
      desc_pt: 'Restringe compostos CMR, facilitadores da absorção de nicotina (como amônia), corantes de emissão e estimulantes.',
      desc_en: 'Restricts CMR additives, nicotine-uptake enhancers (such as ammonia), emission colourants, and stimulants.',
    },
  ];

  document.getElementById('framework-taxonomy-cards').innerHTML = cards
    .map(
      (c) => `
      <div class="info-card">
        <span class="badge badge-navy">${escapeHtml(state.lang === 'pt' ? c.badge_pt : c.badge_en)}</span>
        <h4 class="mt-8">${escapeHtml(state.lang === 'pt' ? c.title_pt : c.title_en)}</h4>
        <p>${escapeHtml(state.lang === 'pt' ? c.desc_pt : c.desc_en)}</p>
      </div>
    `
    )
    .join('');

  const deepGuideEl = document.getElementById('framework-deep-guide');
  if (deepGuideEl) {
    deepGuideEl.innerHTML = buildFrameworkDeepGuideHtml(state.lang);
  }

  document.getElementById('table-3-3-tbody').innerHTML = fw.table_3_3_comparison
    .map((row) => {
      const pros = state.lang === 'pt' ? row.pros_pt : row.pros_en;
      const cons = state.lang === 'pt' ? row.cons_pt : row.cons_en;
      const targetText = state.lang === 'pt'
        ? (row.target_pt || row.target || '')
        : (row.target_en || row.target || '');
      return `
        <tr>
          <td><strong>${escapeHtml(state.lang === 'pt' ? row.policy_type_pt : row.policy_type_en)}</strong></td>
          <td>${escapeHtml(targetText)}</td>
          <td><ul class="ref-list">${pros.map((x) => `<li>${escapeHtml(x)}</li>`).join('')}</ul></td>
          <td><ul class="ref-list">${cons.map((x) => `<li>${escapeHtml(x)}</li>`).join('')}</ul></td>
          <td>${escapeHtml(state.lang === 'pt' ? row.comments_pt : row.comments_en)}</td>
        </tr>
      `;
    })
    .join('');

  const NON_MEMBER_TERRITORIES = new Set(['BMU', 'HKG']);
  const byWho2026 = {};
  const byWhoTerr = {};
  for (const j of state.policies.jurisdictions) {
    if (NON_MEMBER_TERRITORIES.has(j.iso3)) byWhoTerr[j.who_region] = (byWhoTerr[j.who_region] || 0) + 1;
    else byWho2026[j.who_region] = (byWho2026[j.who_region] || 0) + 1;
  }
  const terrNote = (n) => (n
    ? ` <span class="muted-note">(+${n} ${state.lang === 'pt' ? (n === 1 ? 'território' : 'territórios') : (n === 1 ? 'territory' : 'territories')})</span>`
    : '');
  let totalTerr = 0;

  const formatBaselineMonthYear = (isoDate, lang) => {
    if (!isoDate) return '';
    const parts = String(isoDate).split('-');
    if (parts.length < 2) return isoDate;
    const year = parts[0];
    const monthIdx = Number(parts[1]) - 1;
    const monthsEn = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    const monthsPt = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];
    if (monthIdx < 0 || monthIdx > 11) return isoDate;
    return lang === 'pt' ? `${monthsPt[monthIdx]}/${year}` : `${monthsEn[monthIdx]} ${year}`;
  };

  const thMappedEl = document.getElementById('th-who-mapped');
  if (thMappedEl) {
    const monthYear = formatBaselineMonthYear(state.policies.metadata.baseline_date, state.lang);
    thMappedEl.textContent = monthYear ? `${t('th_mapped_current')} (${monthYear})` : t('th_mapped_current');
  }

  const whoRows = fw.who_region_stats || fw.who_region_stats_2024_baseline || [];
  let totalCountries = 0;
  let totalMapped = 0;

  const regionHtml = whoRows
    .map((r) => {
      const mapped = byWho2026[r.region] || 0;
      const terr = byWhoTerr[r.region] || 0;
      totalTerr += terr;
      const pct = (r.total ? ((mapped / r.total) * 100).toFixed(1) : '0.0').replace('.', state.lang === 'pt' ? ',' : '.');
      totalCountries += Number(r.total || 0);
      totalMapped += mapped;
      return `
      <tr>
        <td><strong>${escapeHtml(state.lang === 'pt' ? r.name_pt : r.name_en)}</strong></td>
        <td>${r.total}</td>
        <td><strong>${mapped}</strong>${terrNote(terr)}</td>
        <td>${pct}%</td>
      </tr>
    `;
    })
    .join('');

  const totalPct = (totalCountries ? ((totalMapped / totalCountries) * 100).toFixed(1) : '0.0').replace('.', state.lang === 'pt' ? ',' : '.');
  const totalLabel = state.lang === 'pt' ? 'Total' : 'Total';
  const totalRowHtml = `
    <tr>
      <td><strong>${totalLabel}</strong></td>
      <td><strong>${totalCountries}</strong></td>
      <td><strong>${totalMapped}</strong>${terrNote(totalTerr)}</td>
      <td><strong>${totalPct}%</strong></td>
    </tr>
  `;

  document.getElementById('who-region-tbody').innerHTML = regionHtml + totalRowHtml;
  renderGovernanceSection();

  const fwAcronymsEl = document.getElementById('framework-acronyms-box');
  if (fwAcronymsEl) {
    fwAcronymsEl.innerHTML = state.lang === 'pt'
      ? `
        <div class="acronyms-title">Glossário de Siglas</div>
        <div class="acronyms-grid">
          <div><strong>CMR:</strong> Substâncias Carcinogênicas, Mutagênicas ou Tóxicas à Reprodução</div>
          <div><strong>CQCT / FCTC:</strong> Convenção-Quadro para o Controle do Tabaco da OMS</div>
          <div><strong>EUTPD:</strong> European Union Tobacco Products Directive (Diretiva 2014/40/UE)</div>
          <div><strong>FEMA:</strong> Flavour and Extract Manufacturers Association</div>
          <div><strong>GCC / GSO:</strong> Conselho de Cooperação do Golfo / Organização de Padronização do Golfo</div>
          <div><strong>HTP:</strong> Heated Tobacco Products (Produtos de Tabaco Aquecido)</div>
          <div><strong>JECFA:</strong> Comitê Conjunto FAO/OMS de Especialistas em Aditivos Alimentares</div>
          <div><strong>RYO:</strong> Roll-Your-Own (Tabaco para enrolar)</div>
          <div><strong>TRPM8:</strong> Receptor sensorial de frio (alvo de agentes refrescantes sintéticos)</div>
          <div><strong>WHO TobReg:</strong> Grupo de Estudos da OMS sobre Regulação de Produtos de Tabaco</div>
          <div><strong>CTFK / ANRF / PHLC:</strong> Campaign for Tobacco-Free Kids / American Nonsmokers' Rights Foundation / Public Health Law Center</div>
          <div><strong>ENDS:</strong> Electronic Nicotine Delivery Systems (cigarros eletrônicos / vapes)</div>
        </div>
      `
      : `
        <div class="acronyms-title">Glossary of Acronyms</div>
        <div class="acronyms-grid">
          <div><strong>CMR:</strong> Carcinogenic, Mutagenic or Reprotoxic substances</div>
          <div><strong>FCTC:</strong> WHO Framework Convention on Tobacco Control</div>
          <div><strong>EUTPD:</strong> European Union Tobacco Products Directive (2014/40/EU)</div>
          <div><strong>FEMA:</strong> Flavour and Extract Manufacturers Association</div>
          <div><strong>GCC / GSO:</strong> Gulf Cooperation Council / GCC Standardization Organization</div>
          <div><strong>HTP:</strong> Heated Tobacco Products</div>
          <div><strong>JECFA:</strong> Joint FAO/WHO Expert Committee on Food Additives</div>
          <div><strong>RYO:</strong> Roll-Your-Own tobacco</div>
          <div><strong>TRPM8:</strong> Cold-sensing receptor (targeted by synthetic cooling agents)</div>
          <div><strong>WHO TobReg:</strong> WHO Study Group on Tobacco Product Regulation</div>
          <div><strong>CTFK / ANRF / PHLC:</strong> Campaign for Tobacco-Free Kids / American Nonsmokers' Rights Foundation / Public Health Law Center</div>
          <div><strong>ENDS:</strong> Electronic Nicotine Delivery Systems (e-cigarettes / vapes)</div>
        </div>
      `;
  }
}

function buildFrameworkDeepGuideHtml(lang) {
  if (lang === 'pt') {
    return `
      <div class="fw-intro-box">
        <p><strong>Classificação das abordagens regulatórias de aditivos em produtos de tabaco e nicotina:</strong> a regulação de aditivos constitui uma estratégia central de saúde pública para reduzir a atratividade dos produtos, prevenir a iniciação ao consumo e limitar o desenvolvimento e a manutenção da dependência de nicotina.</p>
        <p>As políticas regulatórias podem atuar sobre a <strong>rotulagem e apresentação dos produtos</strong> (comunicação com o consumidor), as <strong>condições de comercialização</strong> (proibições de venda no varejo) e a própria <strong>composição e concepção dos produtos (<em>product design</em>)</strong>, que interfere diretamente nas características físicas e químicas do produto e em seu processo de fabricação.</p>
        <p>Conforme a taxonomia proposta por <strong>Oliveira da Silva &amp; Bialous (2024)</strong> e incorporada ao décimo relatório do Grupo de Estudos da OMS sobre Regulação de Produtos de Tabaco (<strong>WHO TobReg, 2025</strong>, <em>WHO Technical Report Series 1066</em>), as políticas voltadas ao <em>product design</em> dividem-se em três abordagens principais, <strong>Funcional</strong>, <strong>Sensorial</strong> e baseada em <strong>Preocupações com a Saúde</strong>, que são distintas, complementares e frequentemente combinadas em um mesmo marco legal [1, 2].</p>
      </div>

      <div class="fw-scheme-block">
        <h3>Abordagens de Concepção do Produto (<em>Product Design</em>)</h3>
        <div class="fw-scheme-grid">
          <div class="fw-scheme-card">
            <div class="fw-scheme-card-title">1. Funcional</div>
            <div class="fw-scheme-card-focus">Função do aditivo</div>
            <div class="fw-scheme-card-q">“O que a substância faz no produto?”</div>
          </div>
          <div class="fw-scheme-card">
            <div class="fw-scheme-card-title">2. Sensorial</div>
            <div class="fw-scheme-card-focus">Percepção do consumidor</div>
            <div class="fw-scheme-card-q">“Qual sabor ou aroma é percebido?”</div>
          </div>
          <div class="fw-scheme-card">
            <div class="fw-scheme-card-title">3. Preocupações com a Saúde</div>
            <div class="fw-scheme-card-focus">Efeitos sobre a saúde</div>
            <div class="fw-scheme-card-q">“Quais riscos a substância apresenta?”</div>
          </div>
        </div>
        <p class="fw-caption">Abordagens regulatórias distintas, complementares e não mutuamente excludentes. Elaboração com base em Oliveira da Silva &amp; Bialous (2024)</p>
      </div>

      <div class="fw-approach-grid">
        <article class="fw-approach-card">
          <h4>1. Abordagem Funcional (<em>Function-focused</em>)</h4>
          <p>Fundamenta-se na função desempenhada pelo aditivo no produto, independentemente da quantidade utilizada ou da capacidade de o consumidor perceber sua presença.</p>
          <p>Restringe ou proíbe categorias de substâncias em razão de suas propriedades para conferir, modificar, intensificar ou melhorar o sabor e o aroma, aumentar a palatabilidade ou tornar o consumo mais agradável, podendo apoiar-se em listas técnicas como as do <strong>JECFA</strong> (Comitê Conjunto FAO/OMS de Aditivos Alimentares) e da <strong>FEMA</strong> (lista de substâncias aromatizantes).</p>
          <p>Por não depender de um sabor característico no produto final, alcança substâncias aromatizantes, como o <strong>mentol</strong>, mesmo em concentrações subliminares, abaixo do limiar de percepção, que reduzem a irritação e suavizam o tabaco.</p>
          <p><strong>Desafios:</strong> exige elevada capacidade técnico-científica para identificar aditivos e funções e mitigar declarações de fabricantes que atribuam outra função tecnológica a um aromatizante.</p>
          <div class="fw-principle-box"><strong>Princípio central:</strong> regula-se o que o aditivo faz ou pode fazer no produto, e não apenas aquilo que o consumidor consegue perceber.</div>
        </article>

        <article class="fw-approach-card">
          <h4>2. Abordagem Sensorial (<em>Sensory-focused</em>)</h4>
          <p>Fundamenta-se nas características perceptíveis do produto final, especialmente na presença de um <strong>sabor ou aroma característico</strong> claramente identificável e distinto do tabaco, antes ou durante o consumo (ex.: frutas, baunilha ou mentol).</p>
          <p>Diferentemente da abordagem funcional, a simples presença da substância não configura infração se não houver efeito sensorial identificável; assim, concentrações abaixo do limiar de percepção podem permanecer permitidas e continuar alterando a palatabilidade.</p>
          <p><strong>Desafios:</strong> variabilidade individual e cultural na percepção sensorial, necessidade de painéis e infraestrutura laboratorial, além de inovações como <strong>agentes refrescantes sintéticos</strong> (ex.: agonistas de TRPM8) que causam sensação de frescor sem aroma ou sabor tradicional.</p>
          <div class="fw-principle-box"><strong>Princípio central:</strong> regula-se o resultado sensorial produzido pelo aditivo ou pela combinação de aditivos no produto final.</div>
        </article>

        <article class="fw-approach-card">
          <h4>3. Preocupações com a Saúde (<em>Health concerns</em>)</h4>
          <p>Fundamenta-se nas propriedades toxicológicas das substâncias e em seus potenciais efeitos nocivos e sobre a dependência de nicotina, independentemente de conferirem sabor ou aroma. Abrange especialmente:</p>
          <ul>
            <li>Substâncias <strong>carcinogênicas</strong>, <strong>mutagênicas</strong> e <strong>tóxicas à reprodução (CMR)</strong>, incluindo efeitos teratogênicos;</li>
            <li>Aditivos que <strong>aumentam a absorção de nicotina</strong> (ex.: compostos alcalinizantes/amônia) ou reforçam o potencial de dependência.</li>
          </ul>
          <p>Alcança compostos prejudiciais antes mesmo da combustão, mas, isoladamente, pode não restringir aditivos que elevam a atratividade e a iniciação sem aumento direto de toxicidade demonstrada.</p>
          <div class="fw-principle-box"><strong>Princípio central:</strong> regula-se o aditivo em razão de suas propriedades prejudiciais à saúde ou de sua contribuição para a absorção de nicotina.</div>
        </article>
      </div>

      <div>
        <h3 class="fw-sub-block-title">Quadro 1 — Comparação Didática entre as Três Abordagens de Design</h3>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Característica</th>
                <th>Funcional</th>
                <th>Sensorial</th>
                <th>Preocupações com a Saúde</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>Objeto principal</strong></td>
                <td>Função do aditivo</td>
                <td>Características sensoriais do produto final</td>
                <td>Propriedades e efeitos sobre a saúde</td>
              </tr>
              <tr>
                <td><strong>Critério de restrição</strong></td>
                <td>Propriedades e funções da substância</td>
                <td>Presença de sabor ou aroma característico</td>
                <td>Toxicidade ou aumento da absorção de nicotina</td>
              </tr>
              <tr>
                <td><strong>Dependência da percepção do consumidor</strong></td>
                <td>Não</td>
                <td>Sim, na abordagem tradicional</td>
                <td>Não</td>
              </tr>
              <tr>
                <td><strong>Restrição em concentrações não perceptíveis</strong></td>
                <td>Sim</td>
                <td>Geralmente não</td>
                <td>Sim, quando atendidos os critérios de saúde</td>
              </tr>
              <tr>
                <td><strong>Necessidade de demonstrar toxicidade</strong></td>
                <td>Não</td>
                <td>Não</td>
                <td>Depende do fundamento (pode envolver absorção de nicotina)</td>
              </tr>
              <tr>
                <td><strong>Foco predominante</strong></td>
                <td>Atratividade e palatabilidade</td>
                <td>Sabores e aromas característicos</td>
                <td>Toxicidade e dependência</td>
              </tr>
              <tr>
                <td><strong>Principal desafio</strong></td>
                <td>Identificação das substâncias e de suas funções</td>
                <td>Determinação objetiva do sabor característico</td>
                <td>Identificação e avaliação dos efeitos prejudiciais à saúde</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div>
        <h3 class="fw-sub-block-title">Exemplo Prático — Aplicação das Três Abordagens ao Mentol</h3>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th style="width:220px;">Abordagem</th>
                <th>Aplicação ao Mentol</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>Funcional</strong></td>
                <td>Pode proibir sua adição em qualquer concentração, em razão de suas propriedades aromatizantes e modificadoras da experiência de consumo.</td>
              </tr>
              <tr>
                <td><strong>Sensorial</strong></td>
                <td>Pode proibir seu uso quando confere ao produto um sabor ou aroma característico de mentol, sem necessariamente restringir concentrações inferiores ao limiar de percepção.</td>
              </tr>
              <tr>
                <td><strong>Preocupações com a Saúde</strong></td>
                <td>Uma eventual restrição dependerá de suas propriedades e efeitos se enquadrarem nos critérios toxicológicos ou de facilitação de inalação/nicotina definidos na norma.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="fw-summary-box">
        <h3 class="fw-sub-block-title">Complementaridade, Abrangência e Recomendações do WHO TobReg (2025)</h3>
        <p>As três abordagens não são mutuamente excludentes nem representam uma hierarquia rígida: podem ser combinadas em um mesmo marco regulatório. Além do tipo de restrição, a efetividade depende da abrangência sobre todas as categorias de produtos de tabaco e nicotina e sobre formas alternativas de incorporação, como <strong>cápsulas, filtros, papéis aromatizados e acessórios adicionados posteriormente pelo consumidor</strong>.</p>
        <p>O relatório <strong>WHO TobReg (2025)</strong> recomenda definições amplas o suficiente para acompanhar inovações tecnológicas, incluindo substâncias sintéticas e análogos que produzem efeitos sensoriais sem aroma ou sabor tradicional, e preconiza a <strong>proibição abrangente de sabores (exceto tabaco)</strong> em todos os produtos de tabaco, nicotina e relacionados, abrangendo acessórios aromatizantes. Em síntese, a regulação eficaz deve integrar três dimensões: <strong>atratividade</strong>, <strong>dependência</strong> e <strong>toxicidade</strong>, especialmente para prevenir a iniciação entre crianças e adolescentes.</p>
        <ol class="fw-refs-list">
          <li>Oliveira da Silva AL, Bialous S. Global landscape of nicotine and tobacco products additives policies. <em>Tobacco Control</em>. 2024. <a href="https://doi.org/10.1136/tc-2024-058622" target="_blank" rel="noopener">doi:10.1136/tc-2024-058622</a> (pp. 2–4 e Tabela 3).</li>
          <li>Davis D, Li W, Oliveira da Silva AL, Krishnan-Sarin S. Flavours in tobacco and nicotine products: new developments, implications and regulation. In: WHO Study Group on Tobacco Product Regulation. <em>Report on the scientific basis of tobacco product regulation: tenth report of a WHO study group</em>. Geneva: World Health Organization; 2025. WHO Technical Report Series No. 1066. Chapter 3 (pp. 63–110, seções 3.4, 3.7, 3.8 e 3.10). <a href="https://www.who.int/publications/i/item/9789240117488" target="_blank" rel="noopener">Publicação oficial da OMS ↗</a></li>
        </ol>
      </div>
    `;
  }

  return `
    <div class="fw-intro-box">
      <p><strong>Classification of regulatory approaches to additives in tobacco and nicotine products:</strong> regulating additives is a core public health strategy to reduce product attractiveness, prevent initiation, and curb the development and maintenance of nicotine dependence.</p>
      <p>Regulatory policies act across three complementary domains: <strong>packaging and labelling</strong> (consumer communication), <strong>retail sales conditions</strong> (sales bans), and <strong>product composition and design</strong> (directly shaping physical/chemical properties and manufacturing). While the first two target commercial presentation and availability, product design interventions modify the product itself.</p>
      <p>Following the taxonomy proposed by <strong>Oliveira da Silva &amp; Bialous (2024)</strong> and incorporated in the Tenth Report of the WHO Study Group on Tobacco Product Regulation (<strong>WHO TobReg, 2025</strong>, <em>WHO Technical Report Series 1066</em>), product design measures fall into three primary approaches, <strong>Functional</strong>, <strong>Sensorial</strong>, and <strong>Health Concerns</strong>, which are distinct, complementary, and frequently combined within the same legal framework [1, 2].</p>
    </div>

    <div class="fw-scheme-block">
      <h3>Product Design Regulatory Approaches</h3>
      <div class="fw-scheme-grid">
        <div class="fw-scheme-card">
          <div class="fw-scheme-card-title">1. Functional</div>
          <div class="fw-scheme-card-focus">Additive function</div>
          <div class="fw-scheme-card-q">“What does the substance do in the product?”</div>
        </div>
        <div class="fw-scheme-card">
          <div class="fw-scheme-card-title">2. Sensorial</div>
          <div class="fw-scheme-card-focus">Consumer perception</div>
          <div class="fw-scheme-card-q">“Which taste or aroma is perceived?”</div>
        </div>
        <div class="fw-scheme-card">
          <div class="fw-scheme-card-title">3. Health Concerns</div>
          <div class="fw-scheme-card-focus">Health &amp; toxicity effects</div>
          <div class="fw-scheme-card-q">“What harms or risks does the substance pose?”</div>
        </div>
      </div>
      <p class="fw-caption">Distinct, complementary, and non-mutually exclusive regulatory approaches. Based on Oliveira da Silva &amp; Bialous (2024)</p>
    </div>

    <div class="fw-approach-grid">
      <article class="fw-approach-card">
        <h4>1. Function-Focused Regulation (<em>Functional</em>)</h4>
        <p>Based on the technological role an additive plays in the product, regardless of the quantity used or whether the consumer can consciously detect it.</p>
        <p>Regulations restrict or prohibit substance classes defined by their properties to impart, modify, enhance, or improve flavour/aroma, increase palatability, or make use more pleasant, often referencing authoritative lists such as <strong>JECFA</strong> (FAO/WHO food additives committee) and <strong>FEMA</strong> (flavouring substances list).</p>
        <p>Because prohibition does not require a noticeable characterizing flavour in the finished product, compounds such as <strong>menthol</strong> are captured even at subliminal levels below human sensory detection where they still mask harshness and modify tobacco taste.</p>
        <p><strong>Challenges:</strong> requires substantial technical-scientific capacity to verify additive identity and function and prevent manufacturers from declaring flavouring agents under alternative functional purposes.</p>
        <div class="fw-principle-box"><strong>Core principle:</strong> regulates what the additive does or can do in the product, not merely what consumers perceive.</div>
      </article>

      <article class="fw-approach-card">
        <h4>2. Sensory-Focused Regulation (<em>Sensorial</em>)</h4>
        <p>Based on perceptible sensory attributes of the finished product, notably the presence of a clearly noticeable <strong>characterizing flavour or aroma</strong> other than tobacco, before or during consumption (e.g., fruit, vanilla, or menthol).</p>
        <p>Unlike functional bans, merely adding a flavouring substance does not necessarily breach the rule unless a recognizable sensory effect is produced; consequently, subliminal concentrations may remain permitted while still improving palatability.</p>
        <p><strong>Challenges:</strong> subjective sensory perception across individuals and populations requiring specialized testing panels and laboratories, plus technological workarounds such as <strong>synthetic cooling agents</strong> (e.g., TRPM8 agonists) that impart cooling sensations without traditional aroma or taste.</p>
        <div class="fw-principle-box"><strong>Core principle:</strong> regulates the perceptible sensory outcome produced by the additive or additive blend in the final product.</div>
      </article>

      <article class="fw-approach-card">
        <h4>3. Health Concerns-Focused Regulation (<em>Health Concerns</em>)</h4>
        <p>Based on the toxicological properties of substances and their harmful health impacts or contribution to nicotine dependence, irrespective of flavouring effects. It specifically covers:</p>
        <ul>
          <li>Substances with <strong>carcinogenic, mutagenic, or reprotoxic (CMR)</strong> properties, including teratogenic effects;</li>
          <li>Additives that <strong>facilitate or increase nicotine uptake</strong> (e.g., ammonia/alkalinizing agents) and dependence potential.</li>
        </ul>
        <p>Captures unburnt toxicants even prior to combustion, though relying exclusively on toxicological endpoints may miss compounds that drive initiation by increasing product appeal without demonstrated direct toxicity.</p>
        <div class="fw-principle-box"><strong>Core principle:</strong> regulates additives due to their harmful health properties or their contribution to nicotine delivery and dependence.</div>
      </article>
    </div>

    <div>
      <h3 class="fw-sub-block-title">Table 1 — Side-by-Side Comparison of the Three Product Design Approaches</h3>
      <div class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>Dimension</th>
              <th>Functional</th>
              <th>Sensorial</th>
              <th>Health Concerns</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>Primary object</strong></td>
              <td>Function of the additive</td>
              <td>Sensory traits of the finished product</td>
              <td>Health properties and biological effects</td>
            </tr>
            <tr>
              <td><strong>Restriction criterion</strong></td>
              <td>Properties and functions of the substance</td>
              <td>Presence of characterizing taste or aroma</td>
              <td>Toxicity (CMR) or enhanced nicotine uptake</td>
            </tr>
            <tr>
              <td><strong>Relies on consumer perception</strong></td>
              <td>No</td>
              <td>Yes (traditional approach)</td>
              <td>No</td>
            </tr>
            <tr>
              <td><strong>Captures sub-threshold levels</strong></td>
              <td>Yes</td>
              <td>Generally no</td>
              <td>Yes (when health criteria are met)</td>
            </tr>
            <tr>
              <td><strong>Requires proving additive toxicity</strong></td>
              <td>No</td>
              <td>No</td>
              <td>Depends on legal basis (may rely on nicotine uptake)</td>
            </tr>
            <tr>
              <td><strong>Predominant focus</strong></td>
              <td>Attractiveness &amp; palatability</td>
              <td>Characterizing flavours &amp; aromas</td>
              <td>Toxicity &amp; addictiveness</td>
            </tr>
            <tr>
              <td><strong>Key enforcement challenge</strong></td>
              <td>Identifying substances and declared functions</td>
              <td>Objective determination of characterizing flavour</td>
              <td>Evaluating toxicological &amp; health effects</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div>
      <h3 class="fw-sub-block-title">Practical Example — Applying the Three Approaches to Menthol</h3>
      <div class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th style="width:220px;">Approach</th>
              <th>Application to Menthol</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>Functional</strong></td>
              <td>Prohibits addition of menthol at any concentration due to its flavouring, soothing, and sensory-modifying properties.</td>
            </tr>
            <tr>
              <td><strong>Sensorial</strong></td>
              <td>Prohibits menthol when it imparts a clearly noticeable characterizing menthol taste or smell, without necessarily banning subliminal levels.</td>
            </tr>
            <tr>
              <td><strong>Health Concerns</strong></td>
              <td>Restriction depends on whether menthol's biological properties meet statutory criteria (e.g., inhalation facilitation or toxicological thresholds).</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="fw-summary-box">
      <h3 class="fw-sub-block-title">Complementarity, Scope &amp; WHO TobReg (2025) Recommendations</h3>
      <p>These approaches are neither mutually exclusive nor strictly hierarchical and are often combined in comprehensive tobacco control laws. Beyond design rules, effectiveness relies on covering all tobacco and nicotine product categories as well as delivery workarounds, including <strong>flavour capsules, flavoured filters/papers, and post-purchase flavour accessories</strong>.</p>
      <p>The <strong>WHO TobReg (2025)</strong> report recommends adopting broad, future-proof legal definitions covering synthetic coolants and chemical analogues that create sensory sensations without traditional flavours, and advocates a <strong>comprehensive ban on all flavours (except tobacco)</strong> across tobacco, nicotine, and related products, including flavour accessories. Overall, additive regulation must address three core dimensions, <strong>attractiveness</strong>, <strong>addictiveness</strong>, and <strong>toxicity</strong>, particularly to prevent youth initiation.</p>
      <ol class="fw-refs-list">
        <li>Oliveira da Silva AL, Bialous S. Global landscape of nicotine and tobacco products additives policies. <em>Tobacco Control</em>. 2024. <a href="https://doi.org/10.1136/tc-2024-058622" target="_blank" rel="noopener">doi:10.1136/tc-2024-058622</a> (pp. 2–4 &amp; Table 3).</li>
        <li>Davis D, Li W, Oliveira da Silva AL, Krishnan-Sarin S. Flavours in tobacco and nicotine products: new developments, implications and regulation. In: WHO Study Group on Tobacco Product Regulation. <em>Report on the scientific basis of tobacco product regulation: tenth report of a WHO study group</em>. Geneva: World Health Organization; 2025. WHO Technical Report Series No. 1066. Chapter 3 (pp. 63–110, Sections 3.4, 3.7, 3.8 &amp; 3.10). <a href="https://www.who.int/publications/i/item/9789240117488" target="_blank" rel="noopener">WHO official publication ↗</a></li>
      </ol>
    </div>
  `;
}

function renderTaxonomyGuideModal() {
  const bodyEl = document.getElementById('taxonomy-guide-body');
  if (!bodyEl) return;
  const isPt = state.lang === 'pt';
  bodyEl.innerHTML = isPt
    ? `
      <p class="guide-lead">
        Guia rápido das categorias regulatórias.
      </p>
      <div class="guide-quick-grid">
        <div class="guide-quick-card">
          <span class="badge badge-slate">1 · Comunicação</span>
          <h4>Embalagem e Rotulagem</h4>
          <p>Proíbe palavras, imagens ou descritores de sabores/alimentos na embalagem e no rótulo, sem necessariamente proibir o ingrediente dentro do produto.</p>
        </div>
        <div class="guide-quick-card">
          <span class="badge badge-green">2 · Comércio / Varejo</span>
          <h4>Proibição de Venda</h4>
          <p>Veda que lojas e pontos de venda comercializem produtos aromatizados ao consumidor (modelo muito comum em leis estaduais e municipais, como nos EUA e Canadá).</p>
          <p class="guide-quick-q">Foco: disponibilidade comercial no varejo.</p>
        </div>
        <div class="guide-quick-card">
          <span class="badge badge-navy">3A · Design do Produto</span>
          <h4>Funcional</h4>
          <p>Proíbe o aditivo pela sua <strong>função</strong> (dar sabor, suavizar ou melhorar a palatabilidade), <strong>mesmo em doses baixas/imperceptíveis</strong> (subliminares).</p>
          <p class="guide-quick-q">Pergunta-chave: o que a substância faz no produto?</p>
        </div>
        <div class="guide-quick-card">
          <span class="badge badge-blue">3B · Design do Produto</span>
          <h4>Sensorial</h4>
          <p>Proíbe produtos com <strong>sabor ou aroma característico claramente perceptível</strong> diferente de tabaco (ex.: frutas, baunilha, mentol perceptível).</p>
          <p class="guide-quick-q">Pergunta-chave: qual sabor ou aroma é percebido?</p>
        </div>
        <div class="guide-quick-card" style="grid-column: 1 / -1;">
          <span class="badge badge-amber">3C · Design do Produto</span>
          <h4>Preocupações com a Saúde</h4>
          <p>Restringe compostos <strong>carcinogênicos/mutagênicos/tóxicos à reprodução (CMR)</strong>, corantes de emissão, estimulantes ou aditivos que <strong>aumentam a absorção de nicotina</strong>.</p>
          <p class="guide-quick-q">Pergunta-chave: quais riscos tóxicos ou de dependência apresenta?</p>
        </div>
      </div>
      <div class="guide-map-note">
        <strong>Como ler as cores do mapa (“Perfil Regulatório”):</strong> como um mesmo país pode adotar várias medidas, o mapa colore cada jurisdição pela camada mais abrangente em vigor (ex.: <em>Funcional</em> supera <em>Sensorial</em>, pois bloqueia também concentrações subliminares), enquanto a gaveta do país e o Diretório mostram todas as 5 marcações individuais.
      </div>
      <div class="guide-cta-bar">
        <span class="muted-note">Quer ver a explicação científica completa, matriz comparativa, exemplos, tabela de vantagens/desvantagens, citações e referências?</span>
        <button id="btn-go-full-framework" class="btn-primary" type="button" onclick="jumpToFullFramework()">
          ${escapeHtml(t('btn_open_full_framework'))}
        </button>
      </div>
    `
    : `
      <p class="guide-lead">
        Quick guide to regulatory categories.
      </p>
      <div class="guide-quick-grid">
        <div class="guide-quick-card">
          <span class="badge badge-slate">1 · Consumer Communication</span>
          <h4>Packaging &amp; Labelling</h4>
          <p>Prohibits flavour wording, imagery, or descriptors on packs and labels without necessarily banning the internal additive itself.</p>
        </div>
        <div class="guide-quick-card">
          <span class="badge badge-green">2 · Retail Sales</span>
          <h4>Sales Ban</h4>
          <p>Prohibits retailers from selling flavoured products to consumers (especially common in state, provincial, and city laws in countries such as the US and Canada).</p>
          <p class="guide-quick-q">Focus: commercial retail availability.</p>
        </div>
        <div class="guide-quick-card">
          <span class="badge badge-navy">3A · Product Design</span>
          <h4>Functional</h4>
          <p>Bans additives by what they <strong>do</strong> (impart flavour, enhance palatability, reduce harshness), capturing even <strong>imperceptible / subliminal doses</strong>.</p>
          <p class="guide-quick-q">Core question: what does the substance do in the product?</p>
        </div>
        <div class="guide-quick-card">
          <span class="badge badge-blue">3B · Product Design</span>
          <h4>Sensorial</h4>
          <p>Bans products with a <strong>clearly noticeable characterizing taste or aroma</strong> other than tobacco (e.g., fruit, vanilla, or noticeable menthol).</p>
          <p class="guide-quick-q">Core question: which taste or aroma is perceived?</p>
        </div>
        <div class="guide-quick-card" style="grid-column: 1 / -1;">
          <span class="badge badge-amber">3C · Product Design</span>
          <h4>Health Concerns</h4>
          <p>Restricts <strong>carcinogenic, mutagenic, or reprotoxic (CMR)</strong> chemicals, emission colourants, stimulants, or additives that <strong>boost nicotine uptake</strong>.</p>
          <p class="guide-quick-q">Core question: what toxic or dependence risks does it pose?</p>
        </div>
      </div>
      <div class="guide-map-note">
        <strong>How to read the Map (“Regulatory Profile”):</strong> because countries frequently combine policies, each country is coloured on the map by its broadest active layer (e.g., <em>Functional</em> blocks even subliminal levels, whereas <em>Sensorial</em> targets noticeable flavours). Open any country drawer or the Directory to see all five categories individually.
      </div>
      <div class="guide-cta-bar">
        <span class="muted-note">Need the full scientific explanation, comparison matrix, examples, pros/cons table, citations, and references?</span>
        <button id="btn-go-full-framework" class="btn-primary" type="button" onclick="jumpToFullFramework()">
          ${escapeHtml(t('btn_open_full_framework'))}
        </button>
      </div>
    `;
}

window.openTaxonomyGuideModal = function () {
  const modal = document.getElementById('taxonomy-guide-modal');
  if (!modal) return;
  renderTaxonomyGuideModal();
  modal.classList.add('open');
  modal.setAttribute('aria-hidden', 'false');
};

window.closeTaxonomyGuideModal = function () {
  const modal = document.getElementById('taxonomy-guide-modal');
  if (!modal) return;
  modal.classList.remove('open');
  modal.setAttribute('aria-hidden', 'true');
};

window.jumpToFullFramework = function () {
  window.closeTaxonomyGuideModal();
  const drawer = document.getElementById('country-drawer');
  if (drawer && drawer.classList.contains('open')) {
    closeCountryDrawer();
  }
  switchView('framework');
  window.scrollTo({ top: 0, behavior: 'smooth' });
};

/* 20-LANGUAGE RADAR */
function getMonitoringWatchlist() {
  if (!state.newsData) return [];
  if (Array.isArray(state.newsData.monitoring_watchlist)) {
    return state.newsData.monitoring_watchlist;
  }
  if (Array.isArray(state.newsData.potential_new_jurisdictions)) {
    return state.newsData.potential_new_jurisdictions.map((w) => ({
      ...w,
      watch_type: w.watch_type || 'new_jurisdiction',
    }));
  }
  return [];
}

function getFilteredWatchlist() {
  const wl = getMonitoringWatchlist();
  const typeFilter = document.getElementById('watchlist-type-filter')?.value || 'all';
  const filtered = typeFilter === 'all' ? wl : wl.filter((w) => w.watch_type === typeFilter);
  return [...filtered].sort(
    (a, b) =>
      (b.latest_date || '').localeCompare(a.latest_date || '') ||
      (b.max_relevance_score || 0) - (a.max_relevance_score || 0) ||
      (b.articles_count || 0) - (a.articles_count || 0) ||
      compareJurisdictionsByName(
        { iso3: a.iso3, name_en: a.country_name_en, name_pt: a.country_name_pt },
        { iso3: b.iso3, name_en: b.country_name_en, name_pt: b.country_name_pt },
        true
      )
  );
}

function renderWatchlistTable() {
  const tbody = document.getElementById('radar-watchlist-tbody');
  if (!tbody) return;
  const filteredWl = getFilteredWatchlist();
  if (!filteredWl.length) {
    tbody.innerHTML = `<tr><td colspan="8" class="muted-note">${state.lang === 'pt' ? 'Nenhuma jurisdição encontrada para este filtro.' : 'No jurisdictions found for this filter.'}</td></tr>`;
    return;
  }

  const mentionsUnit = (n) => (state.lang === 'pt' ? (n === 1 ? '1 notícia' : `${n} notícias`) : (n === 1 ? '1 article' : `${n} articles`));
  const viewBtnLabel = state.lang === 'pt' ? 'Ver notícias' : 'View articles';
  const sourceTxt = state.lang === 'pt' ? 'Fonte' : 'Source';
  const watchLabels = {
    new_jurisdiction: { pt: 'Nova (fora do mapa)', en: 'New (not yet mapped)', cls: 'badge-amber' },
    potential_legislative_change: { pt: 'Possível mudança legislativa', en: 'Potential legislative change', cls: 'badge-purple' },
  };

  tbody.innerHTML = filteredWl
    .map((w) => {
      const rawCountryName = state.lang === 'pt' ? (w.country_name_pt || w.country_name_en) : (w.country_name_en || w.country_name_pt);
      const countryName = formatWithWhoRegion(rawCountryName, getWhoRegionByIso(w.iso3));
      const wInfo = watchLabels[w.watch_type] || { pt: w.watch_type, en: w.watch_type, cls: 'badge-slate' };
      const langs = (w.languages || [])
        .map((c) => `<span class="badge badge-navy">${escapeHtml(c.toUpperCase())}</span>`)
        .join(' ');
      const cats = (w.policy_categories || [])
        .map((c) => `<span class="badge badge-blue">${escapeHtml(CATEGORY_SHORT_LABELS[c]?.[state.lang] || c)}</span>`)
        .join(' ');
      const prods = (w.products || [])
        .slice(0, 3)
        .map((p) => `<span class="badge badge-slate">${escapeHtml(PRODUCT_LABELS[p]?.[state.lang] || p)}</span>`)
        .join(' ');
      const stages = (w.stages || [])
        .map((s) => `<span class="badge badge-amber">${escapeHtml(STAGE_LABELS[s]?.[state.lang] || s)}</span>`)
        .join(' ');
      const isSelected = state.radarCountryIso === w.iso3;

      return `
        <tr>
          <td><strong>${escapeHtml(countryName)}</strong><br/><span class="muted-note">${escapeHtml(w.iso3)}</span></td>
          <td><span class="badge ${wInfo.cls}">${escapeHtml(wInfo[state.lang])}</span></td>
          <td><strong>${mentionsUnit(w.articles_count)}</strong><div class="mt-6" style="display:flex;gap:4px;flex-wrap:wrap;">${langs}</div></td>
          <td><div style="display:flex;gap:4px;flex-wrap:wrap;">${cats}</div></td>
          <td><div style="display:flex;gap:4px;flex-wrap:wrap;">${prods}</div></td>
          <td><div style="display:flex;gap:4px;flex-wrap:wrap;">${stages}</div></td>
          <td>
            <div style="font-weight:600;color:var(--navy);">${escapeHtml(w.top_headline_en || w.top_headline_original)}</div>
            <div class="muted-note">${escapeHtml(w.latest_date)} · ${escapeHtml(w.top_source || '')}${w.top_url ? ` · <a href="${escapeHtml(w.top_url)}" target="_blank" rel="noopener">${sourceTxt} ↗</a>` : ''}</div>
          </td>
          <td>
            <button class="btn-secondary" type="button" onclick="filterRadarByCountry('${escapeHtml(w.iso3)}')">
              ${isSelected ? (state.lang === 'pt' ? 'Filtrando ✓' : 'Filtering ✓') : viewBtnLabel}
            </button>
          </td>
        </tr>
      `;
    })
    .join('');
}

window.filterRadarByCountry = function (iso) {
  state.radarCountryIso = state.radarCountryIso === iso ? null : iso;
  renderRadar();
  if (state.radarCountryIso) {
    document.getElementById('radar-result-count')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
};

function exportWatchlistCsv() {
  const watchlist = getFilteredWatchlist();
  const header = ['iso3', 'country_en', 'country_pt', 'watch_type', 'articles_count', 'languages', 'policy_categories', 'products', 'stages', 'latest_date', 'top_headline_en', 'top_url'];
  const lines = [header.join(',')];
  for (const w of watchlist) {
    lines.push([
      w.iso3,
      `"${(w.country_name_en || '').replace(/"/g, '""')}"`,
      `"${(w.country_name_pt || '').replace(/"/g, '""')}"`,
      w.watch_type || 'new_jurisdiction',
      w.articles_count,
      `"${(w.languages || []).join(';')}"`,
      `"${(w.policy_categories || []).join(';')}"`,
      `"${(w.products || []).join(';')}"`,
      `"${(w.stages || []).join(';')}"`,
      w.latest_date,
      `"${(w.top_headline_en || '').replace(/"/g, '""')}"`,
      `"${w.top_url || ''}"`,
    ].join(','));
  }
  const blob = new Blob([lines.join('\n')], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'regulatory_monitoring_watchlist.csv';
  a.click();
  URL.revokeObjectURL(url);
}

function getNormalizedRadarArticleProducts(a) {
  const out = new Set();
  for (const raw of a?.products || []) {
    if (raw === 'e_cigarettes') {
      out.add('e_cigarettes_nicotine');
    } else if (raw === 'smokeless') {
      out.add('smokeless_tobacco');
    } else if (raw === 'flavour_accessories') {
      out.add('flavour_capsules');
      out.add('flavour_accessories_external');
    } else if (raw === 'all_combustible') {
      ALL_COMBUSTIBLE_EXPANSION.forEach((p) => out.add(p));
    } else if (raw === 'all_tobacco') {
      ALL_TOBACCO_EXPANSION.forEach((p) => out.add(p));
    } else if (raw === 'all_tobacco_and_nicotine') {
      ALL_TOBACCO_AND_NICOTINE_EXPANSION.forEach((p) => out.add(p));
    } else if (raw) {
      out.add(raw);
    }
  }
  return out;
}

function articleMatchesRadarProduct(a, prodFilter) {
  if (!prodFilter || prodFilter === 'all') return true;
  const pset = getNormalizedRadarArticleProducts(a);
  if (prodFilter.startsWith('group:')) {
    const members = PRODUCT_GROUPS[prodFilter.slice(6)] || [];
    return members.some((m) => pset.has(m));
  }
  return pset.has(prodFilter);
}

function formatRadarLanguageLabel(ls) {
  const native = (ls.native_name || ls.code || '').trim();
  const localizedRaw = state.lang === 'pt'
    ? (ls.name_pt || ls.name_en || ls.code)
    : (ls.name_en || ls.name_pt || ls.code);
  const localized = localizedRaw.replace(/\s*\(([^)]+)\)/g, ' - $1').trim();
  const countSuffix = typeof ls.items_count === 'number' ? ` · ${ls.items_count}` : '';
  return `${native} (${localized})${countSuffix}`;
}

function renderRadar() {
  if (!state.newsData) {
    document.getElementById('radar-cards-grid').innerHTML =
      state.lang === 'pt'
        ? '<p class="muted-note">Execute <code>python -m agents.orchestrator</code> para gerar <code>web/data/news_updates.json</code>.</p>'
        : '<p class="muted-note">Run <code>python -m agents.orchestrator</code> to generate <code>web/data/news_updates.json</code>.</p>';
    return;
  }
  const meta = state.newsData.metadata;
  const watchlist = getMonitoringWatchlist();
  const uniqueNewCount = watchlist.filter((w) => w.watch_type === 'new_jurisdiction').length;
  const uniqueChangesCount = watchlist.filter((w) => w.watch_type === 'potential_legislative_change').length;
  const productLaunchCount = (state.newsData.articles || []).filter(
    (a) => a.regulatory_stage === 'product_launch'
  ).length;
  const newJurisdictionsPill = state.lang === 'pt'
    ? (uniqueNewCount === 1 ? '1 potencial nova jurisdição' : `${uniqueNewCount} potenciais novas jurisdições`)
    : (uniqueNewCount === 1 ? '1 potential new jurisdiction' : `${uniqueNewCount} potential new jurisdictions`);
  const changesPill = state.lang === 'pt'
    ? (uniqueChangesCount === 1 ? '1 possível mudança legislativa' : `${uniqueChangesCount} possíveis mudanças legislativas`)
    : (uniqueChangesCount === 1 ? '1 potential legislative change' : `${uniqueChangesCount} potential legislative changes`);
  const productLaunchPill = state.lang === 'pt'
    ? (productLaunchCount === 1 ? '1 lançamento de produto' : `${productLaunchCount} lançamentos de produto`)
    : (productLaunchCount === 1 ? '1 product release' : `${productLaunchCount} product releases`);

  const minYear = (meta.min_date || '2025-01-01').slice(0, 4);
  const sinceBadgePt = `Desde ${escapeHtml(minYear)}`;
  const sinceBadgeEn = `Since ${escapeHtml(minYear)}`;

  const coveragePillPt = meta.mapped_jurisdictions_with_news != null
    ? `<span class="badge badge-blue">Alertas para ${meta.mapped_jurisdictions_with_news} de ${meta.mapped_jurisdictions_total || 63} jurisdições mapeadas</span>`
    : '';
  const coveragePillEn = meta.mapped_jurisdictions_with_news != null
    ? `<span class="badge badge-blue">Alerts for ${meta.mapped_jurisdictions_with_news} of ${meta.mapped_jurisdictions_total || 63} mapped jurisdictions</span>`
    : '';

  const langsConf = meta.languages_configured || 20;
  const langsHits = meta.languages_with_hits != null ? meta.languages_with_hits : (meta.languages_succeeded || langsConf);
  document.getElementById('radar-meta-pills').innerHTML = state.lang === 'pt'
    ? `
      <span class="badge badge-navy">${langsConf} idiomas configurados · ${langsHits} com itens</span>
      ${coveragePillPt}
      <span class="badge badge-green">${meta.total_items} notícias em triagem</span>
      <span class="badge badge-amber">${newJurisdictionsPill}</span>
      <span class="badge badge-purple">${changesPill}</span>
      <span class="badge badge-sky">${productLaunchPill}</span>
      <span class="badge badge-slate">${sinceBadgePt}</span>
    `
    : `
      <span class="badge badge-navy">${langsConf} languages configured · ${langsHits} returning items</span>
      ${coveragePillEn}
      <span class="badge badge-green">${meta.total_items} media signals</span>
      <span class="badge badge-amber">${newJurisdictionsPill}</span>
      <span class="badge badge-purple">${changesPill}</span>
      <span class="badge badge-sky">${productLaunchPill}</span>
      <span class="badge badge-slate">${sinceBadgeEn}</span>
    `;

  const allTitle = state.lang === 'pt' ? 'Todos' : 'All';
  const allSub = state.lang === 'pt' ? 'Visão global' : 'Global view';
  const matrix = document.getElementById('radar-lang-matrix');
  matrix.innerHTML =
    `<button class="lang-chip ${state.radarLang === 'all' ? 'active' : ''}" data-code="all" type="button">
       <span><strong>${allTitle}</strong><br/><span class="muted-note">${allSub}</span></span>
       <span class="badge badge-navy">${meta.total_items}</span>
     </button>` +
    state.newsData.language_stats
      .map(
        (ls) => `
        <button class="lang-chip ${state.radarLang === ls.code ? 'active' : ''}" data-code="${ls.code}" type="button">
          <span><strong>${escapeHtml(ls.native_name)}</strong><br/><span class="muted-note">${escapeHtml(state.lang === 'pt' ? ls.name_pt : ls.name_en)} (${ls.code.toUpperCase()})</span></span>
          <span class="badge ${ls.items_count > 0 ? 'badge-blue' : 'badge-slate'}">${ls.items_count}</span>
        </button>
      `
      )
      .join('');

  matrix.querySelectorAll('.lang-chip').forEach((btn) => {
    btn.addEventListener('click', () => {
      const code = btn.dataset.code;
      state.radarLang = (code !== 'all' && state.radarLang === code) ? 'all' : code;
      state.radarYear = state.radarLang === 'all' ? null : 'all';
      renderRadar();
    });
  });

  const langSelect = document.getElementById('radar-lang-filter');
  if (langSelect) {
    const langCount = (state.newsData.language_stats || []).length;
    const allLangsTxt = `${t('opt_radar_lang_all')} (${langCount}) · ${meta.total_items}`;
    langSelect.innerHTML =
      `<option value="all">${escapeHtml(allLangsTxt)}</option>` +
      state.newsData.language_stats
        .map(
          (ls) =>
            `<option value="${escapeHtml(ls.code)}">${escapeHtml(formatRadarLanguageLabel(ls))}</option>`
        )
        .join('');
    langSelect.value = state.radarLang || 'all';
  }

  const prodSelect = document.getElementById('radar-product-filter');
  if (prodSelect) {
    const articles = state.newsData.articles || [];
    const prodCounts = {};
    for (const art of articles) {
      for (const p of getNormalizedRadarArticleProducts(art)) {
        prodCounts[p] = (prodCounts[p] || 0) + 1;
      }
    }
    const allPrefix = state.lang === 'pt' ? 'Todos — ' : 'All — ';
    const groupsHtml = PRODUCT_GROUP_ORDER.map(([grpKey, i18nKey]) => {
      const members = PRODUCT_GROUPS[grpKey] || [];
      const grpLabel = t(i18nKey);
      const grpCount = articles.filter((art) => {
        const pset = getNormalizedRadarArticleProducts(art);
        return members.some((m) => pset.has(m));
      }).length;
      const itemsHtml = members
        .map((p) => {
          const pLabel = PRODUCT_LABELS[p]?.[state.lang] || p;
          const cnt = prodCounts[p] || 0;
          return `<option value="${escapeHtml(p)}">${escapeHtml(pLabel)} · ${cnt}</option>`;
        })
        .join('');
      return `
        <optgroup label="${escapeHtml(grpLabel)}">
          <option value="group:${escapeHtml(grpKey)}">${escapeHtml(`${allPrefix}${grpLabel}`)} · ${grpCount}</option>
          ${itemsHtml}
        </optgroup>
      `;
    }).join('');
    prodSelect.innerHTML = `<option value="all">${escapeHtml(`${t('opt_prod_all')} · ${articles.length}`)}</option>${groupsHtml}`;
    prodSelect.value = state.radarProduct || 'all';
  }

  renderWatchlistTable(watchlist);
  renderRadarCards();
}

window.setRadarYear = function (year, scrollToTop = false) {
  state.radarYear = year;
  renderRadarCards();
  if (scrollToTop) {
    document.getElementById('radar-year-tabs')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
};

function renderRadarCards() {
  if (!state.newsData) return;
  const q = document.getElementById('radar-search').value.toLowerCase();
  const cat = document.getElementById('radar-cat-filter').value;
  const stage = document.getElementById('radar-stage-filter').value;
  const delta = document.getElementById('radar-delta-filter').value;

  const items = state.newsData.articles
    .filter((a) => {
      if (state.radarLang !== 'all' && a.language_code !== state.radarLang) return false;
      if (!articleMatchesRadarProduct(a, state.radarProduct)) return false;
      if (state.radarCountryIso && a.country_iso3 !== state.radarCountryIso) return false;
      if (cat !== 'all' && !(a.policy_categories || []).includes(cat)) return false;
      if (stage !== 'all' && a.regulatory_stage !== stage) return false;
      if (delta !== 'all') {
        if (delta === 'potential_new_jurisdiction' && a.regulatory_stage === 'product_launch') return false;
        if (a.baseline_delta !== delta) return false;
      }
      if (q) {
        const prodSearchText = [...getNormalizedRadarArticleProducts(a)]
          .map((p) => `${PRODUCT_LABELS[p]?.en || ''} ${PRODUCT_LABELS[p]?.pt || ''}`)
          .join(' ');
        const blob = `${a.title_original} ${a.title_en} ${a.title_pt} ${a.source} ${a.country_name_en} ${a.country_name_pt} ${prodSearchText}`.toLowerCase();
        if (!blob.includes(q)) return false;
      }
      return true;
    })
    .sort((a, b) => (b.published_date || '').localeCompare(a.published_date || '') || (b.relevance_score || 0) - (a.relevance_score || 0));

  const yearCounts = {};
  for (const a of items) {
    const yr = (a.published_date || '').slice(0, 4) || 'Other';
    yearCounts[yr] = (yearCounts[yr] || 0) + 1;
  }
  const availableYears = Object.keys(yearCounts).sort((a, b) => b.localeCompare(a));
  const activeYear =
    state.radarYear === 'all'
      ? 'all'
      : state.radarYear && yearCounts[state.radarYear]
      ? state.radarYear
      : availableYears[0] || 'all';

  const visibleItems =
    activeYear === 'all'
      ? items
      : items.filter((a) => ((a.published_date || '').slice(0, 4) || 'Other') === activeYear);

  const yearTabsEl = document.getElementById('radar-year-tabs');
  if (yearTabsEl) {
    if (availableYears.length > 0) {
      const allYearsLbl = state.lang === 'pt' ? 'Todos os anos' : 'All years';
      const tabsHtml = availableYears
        .map(
          (yr) => `<button class="radar-year-btn${activeYear === yr ? ' active' : ''}" type="button" onclick="setRadarYear('${escapeHtml(yr)}')">${escapeHtml(yr)} (${yearCounts[yr]})</button>`
        )
        .join('');
      const allTabHtml =
        availableYears.length > 1
          ? `<button class="radar-year-btn${activeYear === 'all' ? ' active' : ''}" type="button" onclick="setRadarYear('all')">${escapeHtml(allYearsLbl)} (${items.length})</button>`
          : '';
      yearTabsEl.innerHTML = tabsHtml + allTabHtml;
    } else {
      yearTabsEl.innerHTML = '';
    }
  }

  const activeBar = document.getElementById('radar-active-country-bar');
  if (activeBar) {
    if (state.radarCountryIso) {
      const wlMatch = getMonitoringWatchlist().find((w) => w.iso3 === state.radarCountryIso);
      const jurMatch = (state.policies?.jurisdictions || []).find((j) => j.iso3 === state.radarCountryIso);
      const rawCountryDisplay = wlMatch
        ? (state.lang === 'pt' ? (wlMatch.country_name_pt || wlMatch.country_name_en) : (wlMatch.country_name_en || wlMatch.country_name_pt))
        : (jurMatch ? getJurisdictionName(jurMatch) : state.radarCountryIso);
      const countryDisplay = formatWithWhoRegion(rawCountryDisplay, getWhoRegionByIso(state.radarCountryIso));
      const fullCountryLabel = countryDisplay && countryDisplay !== state.radarCountryIso
        ? `${countryDisplay} · ${state.radarCountryIso}`
        : state.radarCountryIso;
      const label = state.lang === 'pt'
        ? `Filtrando notícias do país: ${fullCountryLabel}`
        : `Filtering articles by country: ${fullCountryLabel}`;
      const clearTxt = state.lang === 'pt' ? 'Limpar filtro de país' : 'Clear country filter';
      activeBar.innerHTML = `<div class="alert-box alert-info mt-8" style="display:flex;justify-content:space-between;align-items:center;"><span><strong>${escapeHtml(label)}</strong></span><button class="btn-text" type="button" onclick="filterRadarByCountry('${escapeHtml(state.radarCountryIso)}')">${clearTxt}</button></div>`;
    } else {
      activeBar.innerHTML = '';
    }
  }

  document.getElementById('radar-result-count').textContent =
    state.lang === 'pt'
      ? (activeYear === 'all'
          ? `Exibindo ${visibleItems.length} de ${state.newsData.articles.length} atualizações classificadas (mais recentes primeiro)`
          : `Exibindo ${visibleItems.length} reportagens de ${activeYear} (${items.length} no filtro · mais recentes primeiro)`)
      : (activeYear === 'all'
          ? `Showing ${visibleItems.length} of ${state.newsData.articles.length} classified updates (newest first)`
          : `Showing ${visibleItems.length} ${activeYear} articles (${items.length} matching filter · newest first)`);

  const deltaBadges = {
    potential_new_jurisdiction: { pt: 'Potencial Nova Jurisdição', en: 'Potential New Jurisdiction', cls: 'badge-amber' },
    known_jurisdiction_update: { pt: 'Jurisdição Mapeada', en: 'Mapped Jurisdiction', cls: 'badge-green' },
    regional_watch: { pt: 'Monitoramento Regional', en: 'Regional Watch', cls: 'badge-slate' },
  };

  const stagePrefix = state.lang === 'pt' ? 'Estágio' : 'Stage';
  const mentholPrefix = state.lang === 'pt' ? 'Mentol' : 'Menthol';
  const scorePrefix = state.lang === 'pt' ? 'Relevância' : 'Score';
  const openLinkText = state.lang === 'pt' ? 'Abrir notícia ↗' : 'Open article ↗';
  const countryPrefix = state.lang === 'pt' ? 'País' : 'Country';
  const scopePrefix = state.lang === 'pt' ? 'Região / Escopo' : 'Region / Scope';
  const mapLinkLabel = state.lang === 'pt' ? 'Ver no mapa' : 'View on map';
  const mappedIsoSet = new Set((state.policies?.jurisdictions || []).map((j) => j.iso3));

  const cardsEl = document.getElementById('radar-cards-grid');
  if (!visibleItems.length) {
    cardsEl.innerHTML = `<p class="muted-note">${state.lang === 'pt' ? 'Nenhuma reportagem encontrada para os filtros selecionados.' : 'No articles found for the selected filters.'}</p>`;
  } else {
    cardsEl.innerHTML = visibleItems
      .map((a) => {
        const dInfo = deltaBadges[a.baseline_delta] || { pt: a.baseline_delta, en: a.baseline_delta, cls: 'badge-slate' };
        const cats = (a.policy_categories || [])
          .map((c) => `<span class="badge badge-blue">${escapeHtml(CATEGORY_SHORT_LABELS[c]?.[state.lang] || c)}</span>`)
          .join(' ');
        const prods = (a.products || [])
          .slice(0, 3)
          .map((p) => `<span class="badge badge-slate">${escapeHtml(PRODUCT_LABELS[p]?.[state.lang] || p)}</span>`)
          .join(' ');
        const rawCountryLabel = state.lang === 'pt'
          ? (a.country_name_pt || a.country_name_en)
          : (a.country_name_en || a.country_name_pt);
        const countryLabel = formatWithWhoRegion(rawCountryLabel, getWhoRegionByIso(a.country_iso3));
        const isSpecificCountry = Boolean(a.country_iso3 && a.country_iso3 !== 'EUR' && a.country_iso3 !== 'GLOBAL');
        const geoPrefix = isSpecificCountry ? countryPrefix : scopePrefix;
        const stageLabel = STAGE_LABELS[a.regulatory_stage]?.[state.lang] || a.regulatory_stage;
        const mentholLabel = MENTHOL_SIGNAL_LABELS[a.menthol_signal]?.[state.lang] || a.menthol_signal;
        const showOriginalPrimary = a.language_code === 'en' || (state.lang === 'pt' && a.language_code === 'pt');
        const hasEnTranslation = !showOriginalPrimary && a.title_en && a.title_en.trim() !== a.title_original.trim();
        const headline = hasEnTranslation ? a.title_en : a.title_original;
        const originalLine = hasEnTranslation
          ? `<p class="muted-note"><strong>Original (${a.language_code.toUpperCase()}):</strong> ${escapeHtml(a.title_original)}</p>`
          : '';

        const hidePotentialNewForLaunch =
          a.regulatory_stage === 'product_launch' && a.baseline_delta === 'potential_new_jurisdiction';

        const verBadge = a.verification_status === 'official_judicial_or_regulator_notice'
          ? `<span class="badge badge-green">${escapeHtml(state.lang === 'pt' ? 'Fonte oficial / judicial' : 'Official / judicial notice')}</span>`
          : `<span class="badge badge-amber">${escapeHtml(state.lang === 'pt' ? 'Notícia em triagem · não altera ficha' : 'Unverified signal · does not alter profile')}</span>`;

        return `
          <article class="radar-card">
            <div class="radar-card-top">
              <div>
                <span class="badge badge-navy">${a.language_code.toUpperCase()} · ${escapeHtml(a.language_native)}</span>
                ${!hidePotentialNewForLaunch ? `<span class="badge ${dInfo.cls}">${escapeHtml(dInfo[state.lang])}</span>` : ''}
                ${verBadge}
                ${a.regulatory_stage === 'product_launch' ? `<span class="badge badge-purple">${escapeHtml(state.lang === 'pt' ? 'Lançamento (aditivo/sabor)' : 'Product launch')}</span>` : ''}
              </div>
              <span class="badge badge-slate">${scorePrefix} ${a.relevance_score}</span>
            </div>
            <div class="radar-card-country${isSpecificCountry ? '' : ' radar-card-country-scope'}">
              <span class="radar-card-country-main">
                <span class="radar-card-country-label">${escapeHtml(geoPrefix)}:</span>
                <strong>${escapeHtml(countryLabel)}</strong>
                ${isSpecificCountry ? `<span class="radar-card-iso">${escapeHtml(a.country_iso3)}</span>` : ''}
              </span>
              ${mappedIsoSet.has(a.country_iso3) ? `<button class="btn-text radar-card-map-btn" type="button" onclick="inspectFromDirectory('${escapeHtml(a.country_iso3)}')">${escapeHtml(mapLinkLabel)} ↗</button>` : ''}
            </div>
            <h4>${escapeHtml(headline)}</h4>
            ${originalLine}
            <p>${stagePrefix}: <code>${escapeHtml(stageLabel)}</code>${a.menthol_signal !== 'none' ? ` · ${mentholPrefix}: <code>${escapeHtml(mentholLabel)}</code>` : ''}</p>
            <div style="display:flex;gap:5px;flex-wrap:wrap;">${cats} ${prods}</div>
            <div class="radar-card-footer">
              <span>${escapeHtml(a.source)} · ${escapeHtml(a.published_date)}</span>
              <a href="${escapeHtml(a.url)}" target="_blank" rel="noopener">${openLinkText}</a>
            </div>
          </article>
        `;
      })
      .join('');
  }

  const topNavEl = document.getElementById('radar-year-nav-top');
  const footerEl = document.getElementById('radar-year-nav-footer');
  const buildYearNavButtons = (scrollOnClick) => {
    if (activeYear === 'all' || availableYears.length <= 1) return { newerBtn: '', olderBtn: '', idx: -1 };
    const idx = availableYears.indexOf(activeYear);
    const newerYear = idx > 0 ? availableYears[idx - 1] : null;
    const olderYear = idx >= 0 && idx < availableYears.length - 1 ? availableYears[idx + 1] : null;
    const newerBtn = newerYear
      ? `<button class="radar-year-nav-link" type="button" onclick="setRadarYear('${escapeHtml(newerYear)}', ${scrollOnClick})">← ${state.lang === 'pt' ? `Ver reportagens de ${escapeHtml(newerYear)} (${yearCounts[newerYear]})` : `View ${escapeHtml(newerYear)} articles (${yearCounts[newerYear]})`}</button>`
      : '';
    const olderBtn = olderYear
      ? `<button class="radar-year-nav-link" type="button" onclick="setRadarYear('${escapeHtml(olderYear)}', ${scrollOnClick})">${state.lang === 'pt' ? `Ver reportagens de ${escapeHtml(olderYear)} (${yearCounts[olderYear]})` : `View ${escapeHtml(olderYear)} articles (${yearCounts[olderYear]})`} →</button>`
      : '';
    return { newerBtn, olderBtn, idx };
  };

  if (topNavEl) {
    const { newerBtn, olderBtn } = buildYearNavButtons(false);
    topNavEl.innerHTML = `${newerBtn}${olderBtn}`;
    topNavEl.style.display = (newerBtn || olderBtn) ? 'flex' : 'none';
  }

  if (footerEl) {
    if (activeYear !== 'all' && availableYears.length > 1) {
      const { newerBtn, olderBtn } = buildYearNavButtons(true);
      const endMsg = state.lang === 'pt' ? `Fim das reportagens de ${activeYear}` : `End of ${activeYear} articles`;
      footerEl.innerHTML = `<span class="muted-note">${escapeHtml(endMsg)}</span><div class="radar-year-nav-actions">${newerBtn}${olderBtn}</div>`;
      footerEl.style.display = 'flex';
    } else {
      footerEl.innerHTML = '';
      footerEl.style.display = 'none';
    }
  }
}

/* UI EVENTS & LANGUAGE */
const VIEW_ANALYTICS_TITLES = {
  map: 'Tab: Interactive Map',
  directory: 'Tab: Directory & Search',
  subnational: 'Tab: Subnational Explorer',
  framework: 'Tab: Regulatory Classification',
  radar: 'Tab: Regulatory Radar',
};

const SUBTAB_ANALYTICS_TITLES = {
  usa: 'Subnational Tab: USA',
  canada: 'Subnational Tab: Canada',
  australia: 'Subnational Tab: Australia',
};

function trackAnalyticsEvent(path, title) {
  try {
    if (window.goatcounter && typeof window.goatcounter.count === 'function') {
      window.goatcounter.count({ path, title, event: true });
    } else {
      setTimeout(() => {
        if (window.goatcounter && typeof window.goatcounter.count === 'function') {
          window.goatcounter.count({ path, title, event: true });
        }
      }, 700);
    }
  } catch (_) {
    /* ignore analytics blockers */
  }
}

function switchView(viewId) {
  const prevView = state.view;
  state.view = viewId;
  document.querySelectorAll('.nav-btn').forEach((b) => b.classList.toggle('active', b.dataset.view === viewId));
  document.querySelectorAll('.view-section').forEach((s) => s.classList.toggle('active', s.id === `view-${viewId}`));
  if (prevView !== viewId) {
    trackAnalyticsEvent(`tab/${viewId}`, VIEW_ANALYTICS_TITLES[viewId] || `Tab: ${viewId}`);
  }
  if (viewId === 'map') {
    setTimeout(() => resizeMap(), 60);
  }
}

function applyLanguage() {
  document.documentElement.lang = state.lang === 'pt' ? 'pt-BR' : 'en';
  document.title = t('doc_title');
  document.getElementById('app-title').textContent = t('app_title');

  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const key = el.dataset.i18n;
    if (key === 'nav_radar') {
      const badge = document.getElementById('nav-radar-badge');
      el.childNodes[0].textContent = t('nav_radar') + ' ';
      if (badge) el.appendChild(badge);
    } else {
      el.textContent = t(key);
    }
  });

  document.querySelectorAll('[data-i18n-placeholder]').forEach((el) => {
    el.placeholder = t(el.dataset.i18nPlaceholder);
  });

  document.querySelectorAll('[data-i18n-html]').forEach((el) => {
    el.innerHTML = t(el.dataset.i18nHtml);
  });

  document.querySelectorAll('[data-i18n-title]').forEach((el) => {
    el.title = t(el.dataset.i18nTitle);
  });

  document.querySelectorAll('[data-i18n-aria]').forEach((el) => {
    el.setAttribute('aria-label', t(el.dataset.i18nAria));
  });

  document.querySelectorAll('[data-i18n-label]').forEach((el) => {
    el.setAttribute('label', t(el.dataset.i18nLabel));
  });

  document.getElementById('btn-lang-pt').classList.toggle('active', state.lang === 'pt');
  document.getElementById('btn-lang-en').classList.toggle('active', state.lang === 'en');

  updateKpis();
  renderAllProductPickers();
  renderSidebarAndMap();
  renderDirectory();
  renderSubnational();
  renderFramework();
  renderRadar();
  renderAllReferencesModal();
  renderFurtherReadingList();
  renderSiteDates();
  renderCiteModal();
  if (document.getElementById('taxonomy-guide-modal')?.classList.contains('open')) {
    renderTaxonomyGuideModal();
  }
  if (state.selectedIso && document.getElementById('country-drawer').classList.contains('open')) {
    openCountryDrawer(state.selectedIso);
  }
}

function normalizeSearchText(s) {
  return String(s || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase();
}

// Accent-insensitive search that also matches the other-language country name
// (e.g. "Brazil" finds "Brasil" and vice-versa), built from the jurisdiction names.
function expandSearchVariants(query) {
  const q = normalizeSearchText(query).trim();
  const variants = new Set([q]);
  if (q.length >= 3 && state.policies) {
    for (const j of state.policies.jurisdictions) {
      const ne = normalizeSearchText(j.name_en);
      const np = normalizeSearchText(j.name_pt);
      if (ne === np) continue;
      if (ne.includes(q)) variants.add(np);
      if (np.includes(q)) variants.add(ne);
    }
  }
  return [...variants];
}

function renderAllReferencesModal() {
  const listEl = document.getElementById('references-modal-list');
  const countEl = document.getElementById('references-count');
  if (!listEl) return;
  const q = (document.getElementById('references-search')?.value || '').trim();
  const variants = q ? expandSearchVariants(q) : [];
  const filtered = state.referencesList.filter((r) => {
    if (!q) return true;
    const hay = normalizeSearchText(`${r.id} ${r.citation || ''} ${r.url || ''}`);
    return variants.some((v) => hay.includes(v));
  });

  if (countEl) {
    countEl.textContent =
      state.lang === 'pt'
        ? `${filtered.length} de ${state.referencesList.length} referências`
        : `${filtered.length} of ${state.referencesList.length} references`;
  }

  if (!filtered.length) {
    listEl.innerHTML = `<li class="muted-note">${state.lang === 'pt' ? 'Nenhuma referência encontrada para este filtro.' : 'No references found for this filter.'}</li>`;
    return;
  }

  listEl.innerHTML = filtered
    .map((r) => {
      const link = r.url ? `<a href="${escapeHtml(r.url)}" target="_blank" rel="noopener">[link]</a>` : '';
      return `<li value="${r.id}">${escapeHtml(citeText(r))}${link}</li>`;
    })
    .join('');
}

const OBSERVATORY_URL = 'https://androidvx.github.io/tobacco-additives-observatory/';
const ORIGINAL_PUBLICATION_DATE = '2026-11-27';

const PT_MONTHS_TO_EN = {
  janeiro: 'Jan', fevereiro: 'Feb', 'março': 'Mar', abril: 'Apr', maio: 'May', junho: 'Jun',
  julho: 'Jul', agosto: 'Aug', setembro: 'Sep', outubro: 'Oct', novembro: 'Nov', dezembro: 'Dec',
};

const PT_MONTHS_ABBR_TO_EN = {
  jan: 'Jan', fev: 'Feb', mar: 'Mar', abr: 'Apr', mai: 'May', jun: 'Jun',
  jul: 'Jul', ago: 'Aug', set: 'Sep', out: 'Oct', nov: 'Nov', dez: 'Dec',
};

function citeText(r) {
  const raw = (r && r.citation) || '';
  if (state.lang !== 'en') return raw;
  return raw
    .replace(/\[Internet\]\.\s*(jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez),?\s*(\d{4})/gi,
      (m, mo, y) => `[Internet]. ${PT_MONTHS_ABBR_TO_EN[mo.toLowerCase()]} ${y}`)
    .replace(/\[citado (\d{1,2}) de ([a-zç]+) de (\d{4})\]/gi, (m, d, mo, y) => {
      const en = PT_MONTHS_TO_EN[mo.toLowerCase()];
      return en ? `[cited ${y} ${en} ${d}]` : m;
    })
    .replace(/Disponível em:/g, 'Available from:')
    .replace(/(janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro) de (\d{4})/gi,
      (m, mo, y) => `${PT_MONTHS_TO_EN[mo.toLowerCase()]} ${y}`);
}

function renderFurtherReadingList() {
  const el = document.getElementById('references-further-list');
  if (!el) return;
  const isPt = state.lang === 'pt';
  const cited = isPt ? '[citado em 27 nov. 2026]' : '[cited 2026 Nov 27]';
  const avail = isPt ? 'Disponível em:' : 'Available from:';
  const fullTxt = isPt ? 'Texto completo:' : 'Full text:';
  el.innerHTML = `
    <li>World Health Organization. Information sheet: the role of flavours in increasing the appeal of tobacco, nicotine and related products [Internet]. Geneva: World Health Organization; 2025 ${cited}. ${avail} <a href="https://www.who.int/publications/m/item/information-sheet--the-role-of-flavours-in-increasing-the-appeal-of-tobacco--nicotine-and-related-products" target="_blank" rel="noopener">https://www.who.int/publications/m/item/information-sheet--the-role-of-flavours-in-increasing-the-appeal-of-tobacco--nicotine-and-related-products</a></li>
    <li>Davis D, Li W, Oliveira da Silva AL, Krishnan-Sarin S. Flavours in tobacco and nicotine products: new developments, implications and regulation. In: WHO Study Group on Tobacco Product Regulation. Report on the scientific basis of tobacco product regulation: tenth report of a WHO study group [Internet]. Geneva: World Health Organization; 2025 ${cited}. (WHO Technical Report Series; No. 1066). Chapter 3. p. 63–110. ${avail} <a href="https://www.who.int/publications/i/item/9789240117488" target="_blank" rel="noopener">https://www.who.int/publications/i/item/9789240117488</a></li>
    <li>Huang LL, Baker HM, Meernik C, Ranney LM, Richardson A, Goldstein AO. Impact of non-menthol flavours in tobacco products on perceptions and use among youth, young adults and adults: a systematic review. <em>Tob Control.</em> 2017;26(6):709-19. doi: <a href="https://doi.org/10.1136/tobaccocontrol-2016-053196" target="_blank" rel="noopener">10.1136/tobaccocontrol-2016-053196</a> · PubMed: <a href="https://pubmed.ncbi.nlm.nih.gov/27872344/" target="_blank" rel="noopener">27872344</a></li>
    <li>Rabinoff M, Caskey N, Rissling A, Park C. Pharmacological and chemical effects of cigarette additives. <em>Am J Public Health.</em> 2007 Nov;97(11):1981-91. doi: <a href="https://doi.org/10.2105/AJPH.2005.078014" target="_blank" rel="noopener">10.2105/AJPH.2005.078014</a>. Epub 2007 Jul 31. PMID: <a href="https://pubmed.ncbi.nlm.nih.gov/17666709/" target="_blank" rel="noopener">17666709</a>; PMCID: <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC2040350/" target="_blank" rel="noopener">PMC2040350</a>.</li>
    <li>Pepper JK, Ribisl KM, Brewer NT. Adolescents' interest in trying flavoured e-cigarettes. <em>Tob Control.</em> 2016;25(Suppl 2):ii62-6. doi: <a href="https://doi.org/10.1136/tobaccocontrol-2016-053174" target="_blank" rel="noopener">10.1136/tobaccocontrol-2016-053174</a> · ${fullTxt} <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC5125087/" target="_blank" rel="noopener">PMC5125087</a></li>
    <li>Oliveira da Silva AL, Lempert LK, Glantz SA. More than a "characterizing flavor": menthol at subliminal levels in tobacco products. <em>Drug Alcohol Depend.</em> 2024;261:111346. doi: <a href="https://doi.org/10.1016/j.drugalcdep.2024.111346" target="_blank" rel="noopener">10.1016/j.drugalcdep.2024.111346</a> · ${fullTxt} <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC11251543/" target="_blank" rel="noopener">PMC11251543</a></li>
    <li>Villanti AC, Collins LK, Niaura RS, Gagosian SY, Abrams DB. Menthol cigarettes and the public health standard: a systematic review. <em>BMC Public Health.</em> 2017;17(1):983. doi: <a href="https://doi.org/10.1186/s12889-017-4987-z" target="_blank" rel="noopener">10.1186/s12889-017-4987-z</a> · ${fullTxt} <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC5747135/" target="_blank" rel="noopener">PMC5747135</a></li>
    <li>Nonnemaker J, Hersey J, Homsi G, Busey A, Allen J, Vallone D. Initiation with menthol cigarettes and youth smoking uptake. <em>Addiction.</em> 2013;108(1):171-8. doi: <a href="https://doi.org/10.1111/j.1360-0443.2012.04045.x" target="_blank" rel="noopener">10.1111/j.1360-0443.2012.04045.x</a> · PubMed: <a href="https://pubmed.ncbi.nlm.nih.gov/22862154/" target="_blank" rel="noopener">22862154</a></li>
    <li>Talhout R, Leventhal AM. Coolants, organic acids, flavourings and other additives that facilitate inhalation of tobacco and nicotine products: implications for regulation. <em>Tob Control.</em> 2026;35(1):110-6. doi: <a href="https://doi.org/10.1136/tc-2024-058738" target="_blank" rel="noopener">10.1136/tc-2024-058738</a> · ${fullTxt} <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC12911559/" target="_blank" rel="noopener">PMC12911559</a></li>
    <li>Havermans A, Pauwels CGGM, Bakker-'t Hart IME, Fayokun R, van Nierop LE, Hellmich IM, Talhout R. Across the world availability of flavour accessories for tobacco products. <em>Tob Control.</em> 2025 Jul 31;34(4):532-538. doi: <a href="https://doi.org/10.1136/tc-2023-058255" target="_blank" rel="noopener">10.1136/tc-2023-058255</a>. PMID: <a href="https://pubmed.ncbi.nlm.nih.gov/38580443/" target="_blank" rel="noopener">38580443</a>; PMCID: <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC12322433/" target="_blank" rel="noopener">PMC12322433</a>.</li>
  `;
}

function getLastLegalReviewDateIso() {
  const candidates = [
    (state.policies?.metadata?.last_legal_review_date || '').slice(0, 10),
    (state.policies?.metadata?.content_updated || '').slice(0, 10),
    (state.policies?.metadata?.baseline_date || '2026-12-02').slice(0, 10),
  ].filter((d) => /^\d{4}-\d{2}-\d{2}$/.test(d));
  candidates.sort();
  return candidates[candidates.length - 1] || '2026-12-25';
}

function getLatestNewsScanDateIso() {
  const d = (state.newsData?.metadata?.generated_at_utc || '').slice(0, 10);
  return /^\d{4}-\d{2}-\d{2}$/.test(d) ? d : '';
}

function getLastUpdatedDateIso() {
  const candidates = [
    getLastLegalReviewDateIso(),
    getLatestNewsScanDateIso(),
  ].filter((d) => /^\d{4}-\d{2}-\d{2}$/.test(d));
  candidates.sort();
  return candidates[candidates.length - 1] || '2026-12-25';
}

function formatDateLong(isoDate, lang) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(isoDate || '');
  if (!m) return isoDate || '';
  const year = Number(m[1]);
  const monthIdx = Number(m[2]) - 1;
  const day = Number(m[3]);
  const ptMonths = [
    'janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho',
    'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro',
  ];
  const enMonths = [
    'January', 'February', 'March', 'April', 'May', 'June',
    'July', 'August', 'September', 'October', 'November', 'December',
  ];
  if (lang === 'pt') {
    return `${day} de ${ptMonths[monthIdx]} de ${year}`;
  }
  return `${enMonths[monthIdx]} ${day}, ${year}`;
}

const REPO_LICENSE_URL = 'https://github.com/Androidvx/tobacco-additives-observatory/blob/main/LICENSE';
const CC_BY_URL = 'https://creativecommons.org/licenses/by/4.0/';
const WHO_CC_BY_NC_SA_URL = 'https://creativecommons.org/licenses/by-nc-sa/3.0/igo/';
const CC_BY_NC_SA_4_URL = 'https://creativecommons.org/licenses/by-nc-sa/4.0/';
const REF_2024_DOI_URL = 'https://doi.org/10.1136/tc-2024-058622';
const WHO_TRS_1066_URL = 'https://www.who.int/publications/i/item/9789240117488';

function renderSiteDates() {
  const origLabel = t('date_original_label');
  const updatedLabel = t('date_updated_label');
  const licLabel = t('license_label');
  const origFormatted = formatDateLong(ORIGINAL_PUBLICATION_DATE, state.lang);
  const updatedFormatted = formatDateLong(getLastUpdatedDateIso(), state.lang);

  const footerEl = document.getElementById('site-footer-dates');
  if (footerEl) {
    footerEl.innerHTML = `
      <span class="site-footer-item"><strong>${escapeHtml(origLabel)}:</strong> ${escapeHtml(origFormatted)}</span>
      <span class="site-footer-item"><strong>${escapeHtml(updatedLabel)}:</strong> ${escapeHtml(updatedFormatted)}</span>
      <span class="site-footer-item">${
        state.lang === 'pt'
          ? `Conteúdo original: <a href="${CC_BY_URL}" target="_blank" rel="noopener">CC BY 4.0</a> · Código-fonte: <a href="${REPO_LICENSE_URL}" target="_blank" rel="noopener">MIT</a> · <a href="#about-licensing-section" data-open-licensing="true">Detalhes do licenciamento</a>`
          : `Original content: <a href="${CC_BY_URL}" target="_blank" rel="noopener">CC BY 4.0</a> · Source code: <a href="${REPO_LICENSE_URL}" target="_blank" rel="noopener">MIT</a> · <a href="#about-licensing-section" data-open-licensing="true">Licensing details</a>`
      }</span>
    `;
  }

  const aboutListEl = document.getElementById('about-dates-list');
  if (aboutListEl) {
    aboutListEl.innerHTML = `
      <li><strong>${escapeHtml(origLabel)}:</strong> ${escapeHtml(origFormatted)}</li>
      <li><strong>${escapeHtml(updatedLabel)}:</strong> ${escapeHtml(updatedFormatted)}</li>
    `;
  }

  const aboutSciBgEl = document.getElementById('about-sci-bg-content');
  if (aboutSciBgEl) {
    aboutSciBgEl.innerHTML = state.lang === 'pt'
      ? `
        <p class="about-citation-intro">O Observatório fundamenta-se em pesquisas anteriores desenvolvidas por seu criador, André Luiz Oliveira da Silva, incluindo a revisão global das políticas sobre aditivos em produtos de tabaco e nicotina publicada na revista <em>Tobacco Control</em> (<a href="${REF_2024_DOI_URL}" target="_blank" rel="noopener">Oliveira da Silva e Bialous, 2024</a>) e sua contribuição como coautor do capítulo 3 do décimo relatório do Grupo de Estudos da OMS sobre Regulação de Produtos de Tabaco (<a href="${WHO_TRS_1066_URL}" target="_blank" rel="noopener">Davis et al., 2025</a>).</p>
        <p class="about-citation-intro mt-6">O Observatório amplia essa linha de pesquisa por meio do monitoramento contínuo, da classificação e da atualização de informações regulatórias sobre aditivos em produtos de tabaco e nicotina em diferentes jurisdições.</p>
        <p class="about-citation-intro mt-6">A plataforma transforma as abordagens regulatórias examinadas nessas publicações em um recurso interativo destinado a pesquisadores, formuladores de políticas públicas, autoridades reguladoras e profissionais de saúde pública.</p>
        <p class="about-citation-intro mt-6">O Observatório é uma iniciativa independente. Seu conteúdo e suas atualizações posteriores não refletem necessariamente as opiniões ou posições da Organização Mundial da Saúde ou das instituições às quais seu criador está vinculado. O autor é o único responsável pelo conteúdo, expressando suas opiniões e análises com base nas evidências científicas disponíveis até o momento, o que não reflete qualquer diretriz ou opinião institucional da Anvisa, do Ministério da Saúde ou do Governo Brasileiro.</p>
      `
      : `
        <p class="about-citation-intro">The Observatory builds upon previous research conducted by its creator, André Luiz Oliveira da Silva, including the global review of tobacco and nicotine product additive policies published in <em>Tobacco Control</em> (<a href="${REF_2024_DOI_URL}" target="_blank" rel="noopener">Oliveira da Silva and Bialous, 2024</a>) and his contribution as co-author of Chapter 3 of the tenth report of the WHO Study Group on Tobacco Product Regulation (<a href="${WHO_TRS_1066_URL}" target="_blank" rel="noopener">Davis et al., 2025</a>).</p>
        <p class="about-citation-intro mt-6">The Observatory extends this research through the continuous monitoring, classification and updating of regulatory information on tobacco and nicotine product additives across jurisdictions.</p>
        <p class="about-citation-intro mt-6">It translates the regulatory approaches examined in these publications into an interactive resource for researchers, policymakers, regulators and public health professionals.</p>
        <p class="about-citation-intro mt-6">The Observatory is an independent initiative. Its content and subsequent updates do not necessarily reflect the views or positions of the World Health Organization or the institutions with which its creator is affiliated. The author is solely responsible for the content, expressing opinions and analyses based on the scientific evidence available to date, which do not reflect any guideline or institutional opinion of Anvisa, the Ministry of Health, or the Brazilian Government.</p>
      `;
  }

  const aboutLicenseEl = document.getElementById('about-license-list');
  if (aboutLicenseEl) {
    aboutLicenseEl.innerHTML = state.lang === 'pt'
      ? `
        <p class="about-citation-intro"><strong>Dados e conteúdo originais</strong><br>Os conjuntos de dados originais, perfis regulatórios e conteúdos analíticos desenvolvidos para o Observatório são disponibilizados sob a licença <a href="${CC_BY_URL}" target="_blank" rel="noopener">Creative Commons Atribuição 4.0 Internacional (CC BY 4.0)</a>, salvo indicação em contrário.</p>
        <p class="about-citation-intro mt-6"><strong>Código-fonte</strong><br>O código-fonte do Observatório é distribuído sob a <a href="${REPO_LICENSE_URL}" target="_blank" rel="noopener">licença MIT</a> (Copyright &copy; 2026 André Luiz Oliveira da Silva).</p>
        <p class="about-citation-intro mt-6"><strong>Material adaptado</strong><br>Quando expressamente identificado, o material adaptado de publicações da OMS, especificamente o capítulo 3 do <a href="${WHO_TRS_1066_URL}" target="_blank" rel="noopener">WHO Technical Report Series No. 1066 (Davis et al., 2025)</a>, que tem o criador do Observatório entre seus coautores, está sujeito aos requisitos de atribuição e licenciamento aplicáveis (<a href="${WHO_CC_BY_NC_SA_URL}" target="_blank" rel="noopener">CC BY-NC-SA 3.0 IGO</a> na obra original; adaptação sob <a href="${CC_BY_NC_SA_4_URL}" target="_blank" rel="noopener">CC BY-NC-SA 4.0</a>). A OMS não se responsabiliza pelo conteúdo ou exatidão desta adaptação ou tradução.</p>
      `
      : `
        <p class="about-citation-intro"><strong>Original data and content</strong><br>Original datasets, regulatory profiles and analytical content developed for the Observatory are licensed under the <a href="${CC_BY_URL}" target="_blank" rel="noopener">Creative Commons Attribution 4.0 International licence (CC BY 4.0)</a>, except where otherwise indicated.</p>
        <p class="about-citation-intro mt-6"><strong>Source code</strong><br>The Observatory's source code is distributed under the <a href="${REPO_LICENSE_URL}" target="_blank" rel="noopener">MIT License</a> (Copyright &copy; 2026 André Luiz Oliveira da Silva).</p>
        <p class="about-citation-intro mt-6"><strong>Adapted material</strong><br>Where explicitly identified, material adapted from WHO publications, specifically Chapter 3 of <a href="${WHO_TRS_1066_URL}" target="_blank" rel="noopener">WHO Technical Report Series No. 1066 (Davis et al., 2025)</a>, co-authored by the Observatory's creator, is subject to the applicable attribution and licensing requirements (<a href="${WHO_CC_BY_NC_SA_URL}" target="_blank" rel="noopener">CC BY-NC-SA 3.0 IGO</a> for the original work; adaptation under <a href="${CC_BY_NC_SA_4_URL}" target="_blank" rel="noopener">CC BY-NC-SA 4.0</a>). WHO is not responsible for the content or accuracy of this adaptation.</p>
      `;
  }

  const citeMetaEl = document.getElementById('cite-dates-meta');
  if (citeMetaEl) {
    citeMetaEl.innerHTML = `
      <span class="cite-date-pill"><strong>${escapeHtml(origLabel)}:</strong> ${escapeHtml(origFormatted)}</span>
      <span class="cite-date-pill"><strong>${escapeHtml(updatedLabel)}:</strong> ${escapeHtml(updatedFormatted)}</span>
      <span class="cite-date-pill"><strong>${escapeHtml(licLabel)}:</strong> ${
        state.lang === 'pt'
          ? `Conteúdo original: <a href="${CC_BY_URL}" target="_blank" rel="noopener">CC BY 4.0</a> · Código-fonte: <a href="${REPO_LICENSE_URL}" target="_blank" rel="noopener">MIT</a>`
          : `Original content: <a href="${CC_BY_URL}" target="_blank" rel="noopener">CC BY 4.0</a> · Source code: <a href="${REPO_LICENSE_URL}" target="_blank" rel="noopener">MIT</a>`
      }</span>
    `;
  }
}

function getCitationFormats(lang) {
  const urlLink = `<a href="${OBSERVATORY_URL}" target="_blank" rel="noopener">${OBSERVATORY_URL}</a>`;
  if (lang === 'pt') {
    const bibtexPt = [
      '@misc{oliveiradasilva2026_tobacco_observatory,',
      "  author       = {{Oliveira da Silva}, Andr{\\'e} Luiz},",
      "  title        = {Observat{\\'o}rio Global de Aditivos em Produtos de Tabaco e de Nicotina},",
      '  year         = {2026},',
      '  month        = nov,',
      '  howpublished = {\\url{' + OBSERVATORY_URL + '}},',
      '  note         = {Publicado em: 27 nov. 2026; Acesso em: [data]}',
      '}',
    ].join('\n');
    return [
      {
        style: 'APA (7ª edição)',
        plain: `Oliveira da Silva, A. L. (2026, 27 de novembro). Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina. ${OBSERVATORY_URL}`,
        html: `Oliveira da Silva, A. L. (2026, 27 de novembro). <em>Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina</em>. ${urlLink}`,
      },
      {
        style: 'Vancouver (Saúde Pública / Medicina)',
        plain: `Oliveira da Silva AL. Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina [Internet]. 27 nov. 2026 [citado em data]. Disponível em: ${OBSERVATORY_URL}`,
        html: `Oliveira da Silva AL. Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina [Internet]. 27 nov. 2026 [citado em data]. Disponível em: ${urlLink}`,
      },
      {
        style: 'AMA (11ª edição)',
        plain: `Oliveira da Silva AL. Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina. Publicado em 27 de novembro de 2026. Acesso em [data]. ${OBSERVATORY_URL}`,
        html: `Oliveira da Silva AL. Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina. Publicado em 27 de novembro de 2026. Acesso em [data]. ${urlLink}`,
      },
      {
        style: 'Chicago (Autor-Data, 17ª edição)',
        plain: `Oliveira da Silva, André Luiz. 2026. "Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina." 27 de novembro de 2026. ${OBSERVATORY_URL}.`,
        html: `Oliveira da Silva, André Luiz. 2026. &ldquo;Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina.&rdquo; 27 de novembro de 2026. ${urlLink}.`,
      },
      {
        style: 'MLA (9ª edição)',
        plain: `Oliveira da Silva, André Luiz. Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina. 27 nov. 2026, androidvx.github.io/tobacco-additives-observatory/. Acesso em [data].`,
        html: `Oliveira da Silva, André Luiz. <em>Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina</em>. 27 nov. 2026, androidvx.github.io/tobacco-additives-observatory/. Acesso em [data].`,
      },
      {
        style: 'IEEE',
        plain: `A. L. Oliveira da Silva, "Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina," 27 nov. 2026. [Online]. Disponível em: ${OBSERVATORY_URL}. [Acesso em: data].`,
        html: `A. L. Oliveira da Silva, &ldquo;Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina,&rdquo; 27 nov. 2026. [Online]. Disponível em: ${urlLink}. [Acesso em: data].`,
      },
      {
        style: 'ABNT (NBR 6023)',
        plain: `OLIVEIRA DA SILVA, André Luiz. Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina. 27 nov. 2026. Disponível em: ${OBSERVATORY_URL}. Acesso em: [data].`,
        html: `OLIVEIRA DA SILVA, André Luiz. <strong>Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina</strong>. 27 nov. 2026. Disponível em: ${urlLink}. Acesso em: [data].`,
      },
      {
        style: 'BibTeX',
        plain: bibtexPt,
        isCode: true,
      },
    ];
  }

  const bibtexEn = [
    '@misc{oliveiradasilva2026_tobacco_observatory,',
    "  author       = {{Oliveira da Silva}, Andr{\\'e} Luiz},",
    '  title        = {Global Observatory on Additives in Tobacco and Nicotine Products},',
    '  year         = {2026},',
    '  month        = nov,',
    '  howpublished = {\\url{' + OBSERVATORY_URL + '}},',
    '  note         = {Published: Nov. 27, 2026; Accessed: [date]}',
    '}',
  ].join('\n');
  return [
    {
      style: 'APA (7th edition)',
      plain: `Oliveira da Silva, A. L. (2026, November 27). Global Observatory on Additives in Tobacco and Nicotine Products. ${OBSERVATORY_URL}`,
      html: `Oliveira da Silva, A. L. (2026, November 27). <em>Global Observatory on Additives in Tobacco and Nicotine Products</em>. ${urlLink}`,
    },
    {
      style: 'Vancouver (Public Health / Medicine)',
      plain: `Oliveira da Silva AL. Global Observatory on Additives in Tobacco and Nicotine Products [Internet]. 2026 Nov 27 [cited date]. Available from: ${OBSERVATORY_URL}`,
      html: `Oliveira da Silva AL. Global Observatory on Additives in Tobacco and Nicotine Products [Internet]. 2026 Nov 27 [cited date]. Available from: ${urlLink}`,
    },
    {
      style: 'AMA (11th edition)',
      plain: `Oliveira da Silva AL. Global Observatory on Additives in Tobacco and Nicotine Products. Published November 27, 2026. Accessed [date]. ${OBSERVATORY_URL}`,
      html: `Oliveira da Silva AL. Global Observatory on Additives in Tobacco and Nicotine Products. Published November 27, 2026. Accessed [date]. ${urlLink}`,
    },
    {
      style: 'Chicago (Author-Date, 17th edition)',
      plain: `Oliveira da Silva, André Luiz. 2026. "Global Observatory on Additives in Tobacco and Nicotine Products." November 27, 2026. ${OBSERVATORY_URL}.`,
      html: `Oliveira da Silva, André Luiz. 2026. &ldquo;Global Observatory on Additives in Tobacco and Nicotine Products.&rdquo; November 27, 2026. ${urlLink}.`,
    },
    {
      style: 'MLA (9th edition)',
      plain: `Oliveira da Silva, André Luiz. Global Observatory on Additives in Tobacco and Nicotine Products. 27 Nov. 2026, androidvx.github.io/tobacco-additives-observatory/. Accessed [date].`,
      html: `Oliveira da Silva, André Luiz. <em>Global Observatory on Additives in Tobacco and Nicotine Products</em>. 27 Nov. 2026, androidvx.github.io/tobacco-additives-observatory/. Accessed [date].`,
    },
    {
      style: 'IEEE',
      plain: `A. L. Oliveira da Silva, "Global Observatory on Additives in Tobacco and Nicotine Products," Nov. 27, 2026. [Online]. Available: ${OBSERVATORY_URL}. [Accessed: date].`,
      html: `A. L. Oliveira da Silva, &ldquo;Global Observatory on Additives in Tobacco and Nicotine Products,&rdquo; Nov. 27, 2026. [Online]. Available: ${urlLink}. [Accessed: date].`,
    },
    {
      style: 'ABNT (NBR 6023)',
      plain: `OLIVEIRA DA SILVA, André Luiz. Global Observatory on Additives in Tobacco and Nicotine Products. 27 Nov. 2026. Available from: ${OBSERVATORY_URL}. Accessed: [date].`,
      html: `OLIVEIRA DA SILVA, André Luiz. <strong>Global Observatory on Additives in Tobacco and Nicotine Products</strong>. 27 Nov. 2026. Available from: ${urlLink}. Accessed: [date].`,
    },
    {
      style: 'BibTeX',
      plain: bibtexEn,
      isCode: true,
    },
  ];
}

function copyCitationText(text, btn) {
  const markCopied = () => {
    if (!btn) return;
    btn.classList.add('copied');
    btn.textContent = t('cite_copied');
    if (btn._copyTimer) clearTimeout(btn._copyTimer);
    btn._copyTimer = setTimeout(() => {
      btn.classList.remove('copied');
      btn.textContent = t('cite_copy');
    }, 1800);
  };
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(markCopied).catch(() => {
      fallbackCopyText(text);
      markCopied();
    });
  } else {
    fallbackCopyText(text);
    markCopied();
  }
}

function fallbackCopyText(text) {
  const ta = document.createElement('textarea');
  ta.value = text;
  ta.setAttribute('readonly', '');
  ta.style.position = 'fixed';
  ta.style.opacity = '0';
  document.body.appendChild(ta);
  ta.select();
  try {
    document.execCommand('copy');
  } catch (_e) {
    /* ignore */
  }
  document.body.removeChild(ta);
}

function renderCiteModal() {
  renderSiteDates();
  const listEl = document.getElementById('cite-formats-list');
  if (!listEl) return;
  const formats = getCitationFormats(state.lang);
  listEl.innerHTML = formats
    .map((f, idx) => {
      const body = f.isCode
        ? `<pre class="cite-code"><code>${escapeHtml(f.plain)}</code></pre>`
        : `<p class="cite-text">${f.html}</p>`;
      return `
        <div class="cite-card">
          <div class="cite-card-header">
            <span class="cite-style-name">${escapeHtml(f.style)}</span>
            <button type="button" class="cite-copy-btn" data-cite-idx="${idx}">${escapeHtml(t('cite_copy'))}</button>
          </div>
          ${body}
        </div>
      `;
    })
    .join('');

  listEl.querySelectorAll('.cite-copy-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const item = formats[Number(btn.dataset.citeIdx)];
      if (item) copyCitationText(item.plain, btn);
    });
  });
}

function bindEvents() {
  document.querySelectorAll('.nav-btn').forEach((btn) => {
    btn.addEventListener('click', () => switchView(btn.dataset.view));
  });

  document.getElementById('btn-lang-pt').addEventListener('click', () => {
    state.lang = 'pt';
    applyLanguage();
  });
  document.getElementById('btn-lang-en').addEventListener('click', () => {
    state.lang = 'en';
    applyLanguage();
  });

  document.getElementById('btn-toggle-sidebar').addEventListener('click', () => {
    document.getElementById('map-sidebar').classList.toggle('collapsed');
    setTimeout(() => resizeMap(), 230);
  });

  document.getElementById('btn-zoom-in').addEventListener('click', () => {
    if (state.d3Svg && state.d3Zoom) state.d3Svg.transition().duration(220).call(state.d3Zoom.scaleBy, 1.45);
  });
  document.getElementById('btn-zoom-out').addEventListener('click', () => {
    if (state.d3Svg && state.d3Zoom) state.d3Svg.transition().duration(220).call(state.d3Zoom.scaleBy, 1 / 1.45);
  });
  document.getElementById('proj-select').addEventListener('change', (e) => {
    state.projectionType = e.target.value;
    resetMapView(false);
  });
  document.getElementById('btn-export-map-png').addEventListener('click', exportMapPng);
  document.getElementById('btn-export-map-svg').addEventListener('click', exportMapSvg);

  document.getElementById('map-search-input').addEventListener('input', (e) => {
    state.filters.search = e.target.value.trim();
    renderSidebarAndMap();
  });

  document.getElementById('layer-select').addEventListener('change', (e) => {
    state.layer = e.target.value;
    state.legendFocus = null;
    renderSidebarAndMap();
  });

  document.querySelectorAll('#filter-taxonomy-group input').forEach((chk) => {
    chk.addEventListener('change', () => {
      if (chk.checked) state.filters.taxonomy.add(chk.value);
      else state.filters.taxonomy.delete(chk.value);
      renderSidebarAndMap();
    });
  });

  document.getElementById('filter-menthol').addEventListener('change', (e) => {
    state.filters.menthol = e.target.value;
    renderSidebarAndMap();
  });
  document.getElementById('filter-who').addEventListener('change', (e) => {
    state.filters.who = e.target.value;
    renderSidebarAndMap();
  });
  for (const cfg of PRODUCT_PICKERS) {
    document.getElementById(cfg.btnId)?.addEventListener('click', (e) => {
      e.stopPropagation();
      const panel = document.getElementById(cfg.panelId);
      const willOpen = panel ? panel.hidden : false;
      if (document.getElementById(cfg.rootId)?.classList.contains('product-ms-popover') && willOpen) {
        closeAllProductPickers(true);
      }
      setProductPickerOpen(cfg, willOpen);
    });
    document.getElementById(cfg.toggleId)?.querySelectorAll('.pmatch-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const val = btn.dataset.match || 'all';
        if (cfg.getMatch() === val) return;
        cfg.setMatch(val);
        syncProductPickerUi(cfg);
        cfg.onChange();
      });
    });
  }
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.product-ms-popover')) {
      closeAllProductPickers(true);
    }
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      closeAllProductPickers(false);
    }
  });
  document.getElementById('filter-product-mode').addEventListener('change', (e) => {
    state.filters.productMode = e.target.value;
    renderSidebarAndMap();
  });
  document.getElementById('filter-include-broad-scope').addEventListener('change', (e) => {
    state.filters.includeBroadScope = e.target.checked;
    renderSidebarAndMap();
  });
  document.getElementById('filter-status').addEventListener('change', (e) => {
    state.filters.status = e.target.value;
    renderSidebarAndMap();
  });
  document.getElementById('filter-only-2025').addEventListener('change', (e) => {
    state.filters.only2025 = e.target.checked;
    renderSidebarAndMap();
  });

  document.getElementById('btn-reset-filters').addEventListener('click', () => {
    state.filters.search = '';
    state.filters.taxonomy.clear();
    state.filters.menthol = 'all';
    state.filters.who = 'all';
    state.filters.products.clear();
    state.filters.productMatch = 'all';
    state.filters.productMode = 'all_regulated';
    state.filters.includeBroadScope = true;
    state.filters.status = 'all';
    state.filters.only2025 = false;
    state.legendFocus = null;
    document.getElementById('map-search-input').value = '';
    document.querySelectorAll('#filter-taxonomy-group input').forEach((c) => (c.checked = false));
    document.getElementById('filter-menthol').value = 'all';
    document.getElementById('filter-who').value = 'all';
    document.getElementById('filter-product-mode').value = 'all_regulated';
    document.getElementById('filter-include-broad-scope').checked = true;
    document.getElementById('filter-status').value = 'all';
    document.getElementById('filter-only-2025').checked = false;
    const mapPicker = PRODUCT_PICKERS.find((c) => c.id === 'map');
    if (mapPicker) {
      setProductPickerOpen(mapPicker, false);
      syncProductPickerUi(mapPicker);
    }
    renderSidebarAndMap();
  });

  document.getElementById('btn-fit-results').addEventListener('click', () => {
    resetMapView();
  });

  document.getElementById('btn-reset-zoom-map').addEventListener('click', () => {
    resetMapView();
  });

  document.getElementById('drawer-close').addEventListener('click', closeCountryDrawer);
  document.getElementById('drawer-back-directory')?.addEventListener('click', () => {
    closeCountryDrawer();
    switchView('directory');
  });

  document.getElementById('dir-search').addEventListener('input', (e) => {
    state.dirSearch = e.target.value;
    renderDirectory();
  });
  document.getElementById('dir-product-mode').addEventListener('change', (e) => {
    state.dirProductMode = e.target.value;
    renderDirectory();
  });
  document.getElementById('dir-include-broad-scope').addEventListener('change', (e) => {
    state.dirIncludeBroadScope = e.target.checked;
    renderDirectory();
  });
  document.getElementById('dir-menthol-filter')?.addEventListener('change', (e) => {
    state.dirMentholFilter = e.target.value;
    renderDirectory();
  });
  document.getElementById('dir-status-filter').addEventListener('change', (e) => {
    state.dirStatusFilter = e.target.value;
    renderDirectory();
  });
  document.getElementById('dir-export-target')?.addEventListener('change', (e) => {
    state.dirExportTarget = e.target.value;
  });
  document.getElementById('btn-reset-dir-filters')?.addEventListener('click', () => {
    state.dirSearch = '';
    state.dirProducts.clear();
    state.dirProductMatch = 'all';
    state.dirProductMode = 'all_regulated';
    state.dirIncludeBroadScope = true;
    state.dirMentholFilter = 'all';
    state.dirStrictProductMenthol = true;
    state.dirStatusFilter = 'all';
    document.getElementById('dir-search').value = '';
    document.getElementById('dir-product-mode').value = 'all_regulated';
    document.getElementById('dir-include-broad-scope').checked = true;
    const dmf = document.getElementById('dir-menthol-filter');
    if (dmf) dmf.value = 'all';
    document.getElementById('dir-status-filter').value = 'all';
    const dirPicker = PRODUCT_PICKERS.find((c) => c.id === 'dir');
    if (dirPicker) {
      setProductPickerOpen(dirPicker, false);
      syncProductPickerUi(dirPicker);
    }
    renderDirectory();
  });
  document.querySelectorAll('#directory-table th[data-sort]').forEach((th) => {
    th.addEventListener('click', () => {
      const k = th.dataset.sort;
      state.dirSort = { key: k, asc: state.dirSort.key === k ? !state.dirSort.asc : true };
      renderDirectory();
    });
  });
  document.getElementById('dir-select-all').addEventListener('change', (e) => {
    const checked = e.target.checked;
    (state.dirVisibleIsos || []).forEach((iso) => {
      if (checked) state.dirSelectedIsos.add(iso);
      else state.dirSelectedIsos.delete(iso);
    });
    document.querySelectorAll('#directory-tbody .dir-row-chk').forEach((chk) => {
      chk.checked = checked;
      const tr = chk.closest('tr');
      if (tr) tr.classList.toggle('row-selected', checked);
    });
    updateDirectorySelectionUi();
  });
  document.getElementById('btn-export-pdf').addEventListener('click', () => exportDirectory('pdf'));
  document.getElementById('btn-export-csv').addEventListener('click', () => exportDirectory('csv'));
  document.getElementById('btn-export-json').addEventListener('click', () => exportDirectory('json'));

  document.querySelectorAll('.subtab-btn').forEach((btn) => {
    btn.addEventListener('click', () => activateSubtab(btn.dataset.subtab));
  });
  document.getElementById('usa-state-filter').addEventListener('change', renderUsaLocalTable);
  document.getElementById('usa-cat-filter').addEventListener('change', renderUsaLocalTable);
  document.getElementById('usa-local-search').addEventListener('input', renderUsaLocalTable);

  document.getElementById('radar-search').addEventListener('input', renderRadarCards);
  document.getElementById('radar-lang-filter')?.addEventListener('change', (e) => {
    state.radarLang = e.target.value || 'all';
    state.radarYear = state.radarLang === 'all' ? null : 'all';
    renderRadar();
  });
  document.getElementById('radar-product-filter')?.addEventListener('change', (e) => {
    state.radarProduct = e.target.value || 'all';
    renderRadarCards();
  });
  document.getElementById('radar-cat-filter').addEventListener('change', renderRadarCards);
  document.getElementById('radar-stage-filter').addEventListener('change', renderRadarCards);
  document.getElementById('radar-delta-filter').addEventListener('change', renderRadarCards);
  document.getElementById('watchlist-type-filter').addEventListener('change', () => renderWatchlistTable());
  document.getElementById('btn-export-watchlist').addEventListener('click', exportWatchlistCsv);
  const scrollToWatchlist = () => {
    document.getElementById('radar-watchlist-section')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  };
  const scrollToMultilingual = () => {
    document.getElementById('radar-multilingual-heading')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  };
  document.getElementById('btn-jump-watchlist')?.addEventListener('click', scrollToWatchlist);
  document.getElementById('btn-watchlist-top')?.addEventListener('click', scrollToWatchlist);
  document.getElementById('btn-back-multilingual-top')?.addEventListener('click', scrollToMultilingual);
  document.getElementById('btn-back-multilingual-bottom')?.addEventListener('click', scrollToMultilingual);

  const authorshipModal = document.getElementById('authorship-modal');
  const ackModal = document.getElementById('acknowledgements-modal');
  const referencesModal = document.getElementById('references-modal');
  const reportModal = document.getElementById('report-modal');
  const citeModal = document.getElementById('cite-modal');
  const taxonomyGuideModal = document.getElementById('taxonomy-guide-modal');
  const openAuthorship = () => {
    authorshipModal.classList.add('open');
    authorshipModal.setAttribute('aria-hidden', 'false');
  };
  const closeAuthorship = () => {
    authorshipModal.classList.remove('open');
    authorshipModal.setAttribute('aria-hidden', 'true');
  };
  const openAckModal = () => {
    if (!ackModal) return;
    ackModal.classList.add('open');
    ackModal.setAttribute('aria-hidden', 'false');
  };
  const closeAckModal = () => {
    if (!ackModal) return;
    ackModal.classList.remove('open');
    ackModal.setAttribute('aria-hidden', 'true');
  };
  const openReferences = () => {
    renderAllReferencesModal();
    referencesModal.classList.add('open');
    referencesModal.setAttribute('aria-hidden', 'false');
  };
  const closeReferences = () => {
    referencesModal.classList.remove('open');
    referencesModal.setAttribute('aria-hidden', 'true');
  };
  const closeReportModal = () => {
    reportModal.classList.remove('open');
    reportModal.setAttribute('aria-hidden', 'true');
  };
  const openCiteModal = () => {
    renderCiteModal();
    citeModal.classList.add('open');
    citeModal.setAttribute('aria-hidden', 'false');
  };
  const closeCiteModal = () => {
    citeModal.classList.remove('open');
    citeModal.setAttribute('aria-hidden', 'true');
  };
  const setReportStatus = (msg, kind = '') => {
    const stEl = document.getElementById('report-status');
    if (!stEl) return;
    stEl.textContent = msg;
    stEl.classList.remove('is-error', 'is-success');
    if (kind === 'error') stEl.classList.add('is-error');
    if (kind === 'success') stEl.classList.add('is-success');
  };
  window.openReportModal = (prefillCountry = '') => {
    setReportStatus('');
    const cEl = document.getElementById('report-country');
    if (cEl && prefillCountry) cEl.value = prefillCountry;
    reportModal.classList.add('open');
    reportModal.setAttribute('aria-hidden', 'false');
  };
  const REPORT_ENDPOINT = 'https://formsubmit.co/ajax/androidvx@gmail.com';
  const submitReport = async () => {
    const submitBtn = document.getElementById('btn-report-submit');
    const typeVal = document.getElementById('report-type')?.value || 'error';
    const countryVal = (document.getElementById('report-country')?.value || '').trim();
    const replyEmail = (document.getElementById('report-reply-email')?.value || '').trim();
    const detailsVal = (document.getElementById('report-details')?.value || '').trim();
    const sourceVal = (document.getElementById('report-source')?.value || '').trim();
    const honeyVal = document.getElementById('report-honey')?.value || '';

    if (!detailsVal) {
      setReportStatus(t('report_err_required'), 'error');
      document.getElementById('report-details')?.focus();
      return;
    }

    const typeTagMap = {
      error: '[Error / Correction]',
      update: '[Regulatory Update]',
      new_jurisdiction: '[New Jurisdiction]',
    };
    const titlePrefix = typeTagMap[typeVal] || '[Feedback]';
    const subject = `${titlePrefix}${countryVal ? ' ' + countryVal : ''} — Observatory Report`;
    const payload = {
      _subject: subject,
      _template: 'table',
      _captcha: 'false',
      _honey: honeyVal,
      type: typeVal,
      jurisdiction: countryVal || 'Not specified',
      language: state.lang.toUpperCase(),
      description: detailsVal,
      official_source: sourceVal || 'Not provided',
    };
    if (replyEmail) {
      payload.email = replyEmail;
      payload._replyto = replyEmail;
    }

    setReportStatus('');
    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.textContent = t('report_sending');
    }
    try {
      const resp = await fetch(REPORT_ENDPOINT, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Accept: 'application/json',
        },
        body: JSON.stringify(payload),
      });
      const data = await resp.json().catch(() => ({}));
      if (resp.ok && (data.success === true || data.success === 'true')) {
        setReportStatus(t('report_success'), 'success');
        const dEl = document.getElementById('report-details');
        const sEl = document.getElementById('report-source');
        if (dEl) dEl.value = '';
        if (sEl) sEl.value = '';
      } else {
        setReportStatus(t('report_error_send'), 'error');
      }
    } catch (_err) {
      setReportStatus(t('report_error_send'), 'error');
    } finally {
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.textContent = t('report_btn_submit');
      }
    }
  };
  document.getElementById('btn-authorship').addEventListener('click', openAuthorship);
  document.addEventListener('click', (e) => {
    const licTrigger = e.target.closest('[data-open-licensing]');
    if (licTrigger) {
      e.preventDefault();
      openAuthorship();
      requestAnimationFrame(() => {
        document.getElementById('about-licensing-section')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
      return;
    }
    const scrollTrigger = e.target.closest('[data-scroll-about]');
    if (scrollTrigger) {
      e.preventDefault();
      const targetId = scrollTrigger.getAttribute('data-scroll-about');
      document.getElementById(targetId)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  });
  document.getElementById('authorship-close').addEventListener('click', closeAuthorship);
  document.getElementById('btn-open-all-refs').addEventListener('click', () => {
    closeAuthorship();
    openReferences();
  });
  document.getElementById('btn-open-cite-about').addEventListener('click', () => {
    closeAuthorship();
    openCiteModal();
  });
  document.getElementById('btn-open-ack-about')?.addEventListener('click', () => {
    closeAuthorship();
    openAckModal();
  });
  document.getElementById('ack-close')?.addEventListener('click', closeAckModal);
  document.getElementById('references-close').addEventListener('click', closeReferences);
  document.getElementById('references-search').addEventListener('input', renderAllReferencesModal);
  document.getElementById('btn-report').addEventListener('click', () => window.openReportModal());
  document.getElementById('report-close').addEventListener('click', closeReportModal);
  document.getElementById('btn-report-submit').addEventListener('click', submitReport);
  document.getElementById('btn-cite-map').addEventListener('click', openCiteModal);
  document.getElementById('cite-close').addEventListener('click', closeCiteModal);
  document.getElementById('btn-help-taxonomy-sidebar')?.addEventListener('click', window.openTaxonomyGuideModal);
  document.getElementById('btn-help-taxonomy-dir')?.addEventListener('click', window.openTaxonomyGuideModal);
  document.getElementById('taxonomy-guide-close')?.addEventListener('click', window.closeTaxonomyGuideModal);
  taxonomyGuideModal?.addEventListener('click', (e) => {
    if (e.target === taxonomyGuideModal) window.closeTaxonomyGuideModal();
  });
  authorshipModal.addEventListener('click', (e) => {
    if (e.target === authorshipModal) closeAuthorship();
  });
  ackModal?.addEventListener('click', (e) => {
    if (e.target === ackModal) closeAckModal();
  });
  referencesModal.addEventListener('click', (e) => {
    if (e.target === referencesModal) closeReferences();
  });
  reportModal.addEventListener('click', (e) => {
    if (e.target === reportModal) closeReportModal();
  });
  citeModal.addEventListener('click', (e) => {
    if (e.target === citeModal) closeCiteModal();
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      if (referencesModal.classList.contains('open')) closeReferences();
      if (authorshipModal.classList.contains('open')) closeAuthorship();
      if (ackModal?.classList.contains('open')) closeAckModal();
      if (reportModal.classList.contains('open')) closeReportModal();
      if (citeModal.classList.contains('open')) closeCiteModal();
      if (taxonomyGuideModal?.classList.contains('open')) window.closeTaxonomyGuideModal();
    }
  });
}

function renderGovernanceSection() {
  const el = document.getElementById('framework-governance-box');
  if (!el) return;
  const isPt = state.lang === 'pt';
  const ver = state.policies?.metadata?.dataset_version || 'v2026.12.23';
  const triageItems = state.triageData?.proposals || [];

  const triageRows = triageItems.length
    ? triageItems.map((p) => `
      <tr>
        <td><strong>${escapeHtml(p.iso3)}</strong> · ${escapeHtml(isPt ? (p.jurisdiction_pt || p.jurisdiction_en) : p.jurisdiction_en)}</td>
        <td><code>${escapeHtml(p.proposal_type)}</code></td>
        <td><span class="badge badge-slate">${escapeHtml(p.decision)}</span></td>
        <td>${escapeHtml(p.triage_date)}</td>
        <td>${escapeHtml(isPt ? p.justification_pt : p.justification_en)}</td>
      </tr>
    `).join('')
    : '';

  el.innerHTML = isPt
    ? `
      <h3 class="section-heading">Governança Editorial, Regras de Classificação e Histórico de Revisão (${escapeHtml(ver)})</h3>
      <div class="cards-grid">
        <div class="info-card">
          <h4>Quem revisa e como as fontes são escolhidas</h4>
          <p>A curadoria jurídica e científica é conduzida por <strong>André Luiz Oliveira da Silva, Ph.D.</strong> Agentes automatizados em 20 idiomas atuam exclusivamente como camada de triagem (<em>human-in-the-loop</em>) e nunca alteram fichas normativas sem verificação humana de fonte primária.</p>
          <p class="mt-6"><strong>Hierarquia de fontes:</strong> (1) diários oficiais, leis consolidadas e acórdãos judiciais; (2) comunicados oficiais de autoridades sanitárias e bases jurídicas reconhecidas (OMS, CTFK, ANRF, Truth Initiative, PHLC, NSRA); (3) reportagens jornalísticas restritas ao Radar.</p>
        </div>
        <div class="info-card">
          <h4>Resolução de divergências e reporte de correções</h4>
          <p>Em divergências entre bases ou reportagens, prevalece o texto legal primário e a decisão judicial vigente. O escopo substantivo da norma (ex.: lista sem exceções da ANRF) é mantido separado de vigência, fase de fiscalização e litígio ativo.</p>
          <p class="mt-6"><strong>Reportar correção:</strong> abra um chamado no <a href="https://github.com/Androidvx/tobacco-additives-observatory/issues" target="_blank" rel="noopener">GitHub Issues ↗</a> ou envie o link do ato oficial para <code>andre.sp.ensp@gmail.com</code>.</p>
        </div>
        <div class="info-card">
          <h4>Sobreposição de categorias e limites de cobertura</h4>
          <p>As 5 categorias de Oliveira da Silva &amp; Bialous (2024) são complementares e não mutuamente exclusivas. A cor do mapa destaca a camada mais abrangente, enquanto as gavetas e o Diretório detalham cada categoria e medida por produto.</p>
          <p class="mt-6"><strong>Cobertura:</strong> 61 Estados-Membros da OMS + 2 territórios não soberanos (Bermudas e China - Hong Kong) com políticas de aditivos/sabores/mentol, além do Explorador Subnacional (EUA, Canadá e Austrália). Países com proibição exclusiva de dispositivos sem regulação de aditivos em tabaco convencional (ex.: Vietnã) permanecem fora do inventário de aditivos.</p>
        </div>
        <div class="info-card">
          <h4>Material adaptado de publicações da OMS e Licenças</h4>
          <p>Dados originais e textos do observatório são licenciados sob <a href="${CC_BY_URL}" target="_blank" rel="noopener">CC BY 4.0</a>; código-fonte sob <a href="${REPO_LICENSE_URL}" target="_blank" rel="noopener">MIT</a>. Quando expressamente identificado, o material adaptado de publicações da OMS — especificamente a Tabela 3.3 do Capítulo 3 (<a href="${WHO_TRS_1066_URL}" target="_blank" rel="noopener"><strong>Davis et al., 2025</strong></a>, <em>WHO Technical Report Series No. 1066</em>, p. 63–110) — está sujeito à licença <a href="${WHO_CC_BY_NC_SA_URL}" target="_blank" rel="noopener">CC BY-NC-SA 3.0 IGO</a> na obra original e à licença <a href="${CC_BY_NC_SA_4_URL}" target="_blank" rel="noopener">CC BY-NC-SA 4.0</a> nesta adaptação. A OMS não se responsabiliza pelo conteúdo ou exatidão desta adaptação ou tradução.</p>
        </div>
      </div>
      ${triageRows ? `
        <h4 class="section-heading mt-24">Registro de Triagem — Proposta nº 2 do Radar (${triageItems.length} itens · 23/12/2026)</h4>
        <div class="table-wrap">
          <table class="data-table" style="font-size:12px;">
            <thead>
              <tr><th>Jurisdição</th><th>Tipo</th><th>Decisão</th><th>Data</th><th>Justificativa e Verificação de Fonte Primária</th></tr>
            </thead>
            <tbody>${triageRows}</tbody>
          </table>
        </div>
      ` : ''}
    `
    : `
      <h3 class="section-heading">Editorial Governance, Classification Rules &amp; Review History (${escapeHtml(ver)})</h3>
      <div class="cards-grid">
        <div class="info-card">
          <h4>Reviewers &amp; Source Hierarchy</h4>
          <p>Legal and scientific curation is conducted by <strong>André Luiz Oliveira da Silva, Ph.D.</strong> Automated 20-language monitoring agents serve exclusively as a human-in-the-loop triage layer and never alter normative profiles without human verification against primary sources.</p>
          <p class="mt-6"><strong>Source hierarchy:</strong> (1) primary official gazettes, consolidated statutes, and court slip opinions; (2) official regulator notices and established legal trackers (WHO, CTFK, ANRF, Truth Initiative, PHLC, NSRA); (3) media reports restricted to the Radar.</p>
        </div>
        <div class="info-card">
          <h4>Discrepancy Resolution &amp; Reporting Corrections</h4>
          <p>When sources conflict, primary statutory text and binding judicial rulings prevail. Substantive rule scope (e.g., ANRF no-exception ordinances) is recorded separately from legal validity, phased enforcement, and active litigation.</p>
          <p class="mt-6"><strong>Report a correction:</strong> open a ticket on <a href="https://github.com/Androidvx/tobacco-additives-observatory/issues" target="_blank" rel="noopener">GitHub Issues ↗</a> or email the primary act link to <code>andre.sp.ensp@gmail.com</code>.</p>
        </div>
        <div class="info-card">
          <h4>Category Overlap &amp; Coverage Boundaries</h4>
          <p>The 5 Oliveira da Silva &amp; Bialous (2024) categories are complementary and non-mutually exclusive. Map colours show the broadest active layer, while Country Drawers and the Directory display every active category and per-product measure.</p>
          <p class="mt-6"><strong>Coverage:</strong> 61 WHO Member States + 2 non-sovereign territories (Bermuda; China - Hong Kong) with additive/flavour/menthol rules, plus Subnational Explorers (USA, Canada, Australia). Countries with outright device bans alone and no additive/flavour rules on conventional tobacco (e.g., Vietnam) are tracked on the watchlist rather than counted as additive policies.</p>
        </div>
        <div class="info-card">
          <h4>Material adapted from WHO publications &amp; Licences</h4>
          <p>Original observatory data and texts are licensed under <a href="${CC_BY_URL}" target="_blank" rel="noopener">CC BY 4.0</a>; source code under <a href="${REPO_LICENSE_URL}" target="_blank" rel="noopener">MIT</a>. Where explicitly identified, material adapted from WHO publications — specifically Table 3.3 of Chapter 3 (<a href="${WHO_TRS_1066_URL}" target="_blank" rel="noopener"><strong>Davis et al., 2025</strong></a>, <em>WHO Technical Report Series No. 1066</em>, p. 63–110) — is subject to the original <a href="${WHO_CC_BY_NC_SA_URL}" target="_blank" rel="noopener">CC BY-NC-SA 3.0 IGO</a> licence and licensed as an adaptation under <a href="${CC_BY_NC_SA_4_URL}" target="_blank" rel="noopener">CC BY-NC-SA 4.0</a>. WHO is not responsible for the content or accuracy of this adaptation.</p>
        </div>
      </div>
      ${triageRows ? `
        <h4 class="section-heading mt-24">Triage Log — Radar Proposal #2 (${triageItems.length} items · 2026-12-23)</h4>
        <div class="table-wrap">
          <table class="data-table" style="font-size:12px;">
            <thead>
              <tr><th>Jurisdiction</th><th>Type</th><th>Decision</th><th>Date</th><th>Justification &amp; Primary Source Check</th></tr>
            </thead>
            <tbody>${triageRows}</tbody>
          </table>
        </div>
      ` : ''}
    `;
}

document.addEventListener('DOMContentLoaded', bootstrap);
