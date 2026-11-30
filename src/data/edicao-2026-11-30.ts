import { Edicao } from '../types';

export const edicao20261130: Edicao = {
  id: 'ed-2026-11-30',
  dataEdicao: '30 de novembro de 2026',
  dataISO: '2026-11-30',
  periodoCobertura: { de: '2026-11-23', ate: '2026-11-30' },
  ultimaAtualizacao: '30/11/2026 às 12:00 UTC',
  fontesIndisponiveis: [
    'openai.com — Cloudflare continua devolvendo 403. Itens da OpenAI verificados via developers.openai.com/changelog e cobertura secundária consistente.',
    'X/Twitter (todos os perfis) — bloqueado pela política de rede. Nenhum sinal de Karpathy, Boris Cherny, Sam Altman ou canais oficiais pôde ser verificado.',
    'sequoiacap.com — nenhuma publicação nova confirmada para o período.',
    'ycombinator.com/blog — apenas perfil de contratação, sem conteúdo técnico no período.',
    'borischerny.com, karpathy.ai, blog.samaltman.com — nenhum conteúdo novo verificável no período.',
  ],
  notasRevisao: [
    'Esta edição cobre a semana de 23/11 a 30/11/2026, com fontes verificadas em 30/11.',
    'Migração da Messages API para Rust (mat-1101) verificada em anthropic.com/research/migrating-api-to-rust (25/11). Métricas de CPU e TTFT confirmadas no artigo.',
    'Skills over MCP (mat-1102) verificado em claude.com/resources/articles/skills-over-mcp-tasks-and-more (24/11). Tasks e Elicitation GA confirmados no mesmo anúncio. Parceiros de lançamento: Shopify, HubSpot, Atlassian, Carta.',
    'Google Workspace MCP servers (mat-1103) verificado em workspace.google.com/blog (25/11). Prazo de fev/2027 e preços a partir de abr/2027 confirmados no post oficial.',
    'Preços do Gemini 4 (mat-1104): aumento de Argon e Carbon reportado por múltiplas fontes secundárias citando a página de preços do Google. Rerouting de Gemini 2.5 confirmado por posts em fóruns do Google e fontes secundárias. Ambos para 1º/12.',
    'Enterprise Frontier Safeguards (mat-1105) verificado em claude.com/resources/articles/zero-data-retention-with-enterprise-frontier-safeguards (23/11). Beta evaluators: Bridgewater, Salesforce, Stripe.',
    'Artifacts como apps (mat-1106) verificado em claude.com/resources/articles/install-as-app e support.claude.com/en/articles/18516354 (~24/11).',
    'File Slicing Controls (mat-1107) verificado em blog.google/innovation-and-ai/technology/developers-tools/file-slicing-controls/ (23/11).',
    'a16z B2A Economy (mat-1108) verificado em a16z.com/welcome-to-the-b2a-economy-how-agents-buy/ (~23/11). Dados de 1.270 prompts e 11.307 runs confirmados no artigo.',
    'Deprecações de modelos Claude (mat-1109) verificadas em platform.claude.com/docs/en/about-claude/model-deprecations. Opus 4.5 deprecado em 23/11, retirement em 22/01/2027. Sonnet 4.5 se aposenta em 30/11/2026.',
    'Tool Retrieval (mat-1110) verificado no changelog da Gemini API (19/11). Listado como "não incluído" na edição anterior; incluído agora por relevância para construtores de agentes.',
    'Healthcare Model Configs (mat-1111) verificado em developers.openai.com/changelog (24/11).',
    'OpenAI Daybreak/OTAN (mat-1112) verificado em openai.com/index/strengthening-nato-allied-cyber-defences-ai/ (17/11). Publicado na semana anterior mas não incluído na edição de 23/11.',
    'chat-latest snapshot atualizado em 24/11 — OpenAI agora recomenda GPT-6.2 para produção. Não gerou matéria própria.',
    'Monthly Recap do Claude saiu do beta (24/11) — funcionalidade de consumidor, não gerou matéria.',
    'Claude Code changelog (23–25/11): Code Mode em plataformas cloud, comando claude doctor para verificação de API. Atualizações menores, não geraram matéria.',
    'Itens do Hacker News não incluídos: "AI made self-hosting fun again" (26/11, 1.145 pts) — discussão comunitária sem fonte primária; "Claude sabotaging ML research?" (27/11, 810 pts) — especulação sem confirmação da Anthropic; 1Password security breach (25/11, 1.714 pts) — fonte não autorizada.',
    'Fontes a aprovar: 1password.com (incidente de segurança com 1.714 pontos no HN em 25/11, envolveu acesso via conta GitHub de funcionário a sistemas backend — relevante para Infra & Segurança).',
  ],
  materias: [
    {
      id: 'mat-1101',
      tituloPt: 'Anthropic reescreve a Messages API em Rust: 70% menos CPU por requisição e zero downtime',
      tituloOriginal: 'Migrating the Messages API to Rust',
      resumoCurto:
        'A Anthropic publicou em 25 de novembro que migrou a Messages API — rota principal do Claude API, Claude Code e Cowork — de Python para Rust. O resultado: ~70% menos CPU por requisição, ~20% menos tempo mediano até o primeiro token (TTFT) e zero downtime na transição. Para validar a migração, a equipe reproduziu tráfego de produção e usou agentes Claude para corrigir diferenças entre as implementações.',
      analiseDetalhada:
        'A Messages API é o ponto de entrada de toda chamada ao Claude — API direta, Claude Code, Cowork e integrações de parceiros. A Anthropic decidiu reescrevê-la em Rust para ganhar eficiência e reduzir custos de infraestrutura.\n\n**Por que Rust:**\n- Python gerenciava bem a lógica de orquestração, mas o overhead por requisição era alto em escala\n- Rust elimina garbage collection e oferece controle de memória sem sacrificar segurança\n- A equipe reporta ~70% menos CPU por requisição e ~20% menos TTFT mediano\n\n**Estratégia de migração:**\n- A versão Rust passou 98% dos testes unitários, mas apenas 25% dos inputs correspondiam ao tráfego real de produção\n- O gargalo: saídas de modelo são não-determinísticas, e o código Python mudava constantemente em paralelo\n- Solução: rodar o modelo uma vez, reproduzir a saída para ambas as implementações (Python e Rust) e comparar passo a passo\n- Agentes Claude corrigiam diferenças em um loop interno rápido\n- Um loop externo mais lento validava contra tráfego real de produção\n\n**Resultado:**\n- Migração concluída com zero downtime\n- Nenhuma interrupção visível para usuários ou integradores\n- A API em Rust já serve todo o tráfego',
      porQueImporta:
        'Se vocês usam Claude API, Claude Code ou Cowork, já estão no Rust sem saber — e com ~20% menos espera até o primeiro token. Para o sócio de back-end, o artigo é um case study de migração de linguagem em produção sem downtime, com uma estratégia de validação replicável: reproduzir tráfego real em ambas as implementações é mais confiável que testes unitários quando a saída é não-determinística. O uso de agentes Claude para corrigir diferenças no loop interno é meta (a IA ajudando a migrar a própria infraestrutura da IA), mas prático: acelera o ciclo de correção. Para ambos, o dado de 70% menos CPU indica que a Anthropic está otimizando custos de infraestrutura — o que pode se traduzir em preços mais estáveis ou menores no futuro.',
      fonte: 'Anthropic',
      data: '25/11/2026',
      dataISO: '2026-11-25',
      linkOriginal: 'https://www.anthropic.com/research/migrating-api-to-rust',
      area: 'Back-end',
      interesse: 'back-end',
      prioridade: 'essencial',
      tipo: 'artigo técnico',
      tags: ['Anthropic', 'Rust', 'Python', 'Messages API', 'migração', 'performance', 'TTFT', 'infraestrutura'],
    },
    {
      id: 'mat-1102',
      tituloPt: 'Skills over MCP em beta público: servidores MCP agora entregam guias passo a passo, e Tasks e Elicitation saem do beta',
      tituloOriginal: 'Skills over MCP, Tasks, and more',
      resumoCurto:
        'A Anthropic anunciou em 24 de novembro três mudanças no ecossistema MCP. Skills over MCP (beta público): servidores MCP podem empacotar guias passo a passo que o Claude carrega sob demanda, além das ferramentas já suportadas. Tasks (GA): operações longas no servidor que rodam em background. Elicitation (GA): o servidor pode pausar para pedir input ao usuário. Parceiros de lançamento: Shopify, HubSpot, Atlassian e Carta.',
      analiseDetalhada:
        'O MCP (Model Context Protocol) já permitia que servidores expusessem ferramentas ao Claude. Agora, três novas capacidades ampliam o que um servidor pode fazer.\n\n**Skills over MCP (beta público):**\n- Servidores MCP podem empacotar skills — guias passo a passo que o Claude carrega quando precisa\n- Diferente de ferramentas (que executam uma ação), skills ensinam o Claude a seguir um fluxo completo\n- Exemplo: a skill da Shopify ensina como consultar o catálogo, criar desconto e publicar — não é uma ferramenta isolada\n- Faz parte da especificação aberta do MCP, então outros clientes podem implementar\n\n**Tasks (GA):**\n- Operações de servidor que rodam em background e reportam progresso\n- Útil para jobs longos: importações, processamentos, deploys\n- O Claude acompanha o status sem bloquear a conversa\n\n**Elicitation (GA):**\n- O servidor pode pausar a execução e pedir input ao usuário\n- Exemplo: "Qual workspace usar?" ou "Confirmar exclusão?"\n- Permite fluxos interativos sem que o servidor precise adivinhar a intenção\n\n**Disponibilidade:**\n- Pro/Max/Ultra: habilitado por padrão\n- Team: admin precisa habilitar\n- Enterprise: em breve\n- Claude Code: requer v2.1.331+\n- File Uploads (upload de arquivos do servidor) em rollout',
      porQueImporta:
        'Skills over MCP é a mudança mais significativa no ecossistema MCP desde o lançamento. Para ambos, a diferença prática é: um servidor MCP deixa de ser só um "executor de comandos" e passa a ser um "professor de workflows". Se vocês constroem integrações MCP, agora podem empacotar não apenas ferramentas mas instruções completas de como usá-las — o Claude segue o guia sem que o usuário precise saber os passos. Tasks GA resolve o problema de operações longas: até agora, uma tarefa que levava minutos travava a conversa. Elicitation GA resolve o problema de ambiguidade: o servidor pergunta em vez de adivinhar. Para o sócio de back-end, a presença de HubSpot e Atlassian como parceiros de lançamento sinaliza adoção enterprise. Claude Code v2.1.331+ é o piso — verifiquem a versão.',
      fonte: 'Anthropic',
      data: '24/11/2026',
      dataISO: '2026-11-24',
      linkOriginal: 'https://claude.com/resources/articles/skills-over-mcp-tasks-and-more',
      area: 'Ferramentas & Agents',
      interesse: 'ambos',
      prioridade: 'essencial',
      tipo: 'lançamento',
      tags: ['Claude', 'MCP', 'skills', 'Tasks', 'Elicitation', 'Shopify', 'HubSpot', 'Atlassian', 'agentes'],
    },
    {
      id: 'mat-1103',
      tituloPt: 'Google Workspace lança 8 servidores MCP oficiais em GA com migração obrigatória até fevereiro de 2027',
      tituloOriginal: 'Built for trust and control: new AI agent protections and developer tools in Google Workspace',
      resumoCurto:
        'O Google lançou em 25 de novembro, em GA, oito servidores MCP oficiais para Workspace: Gmail, Drive, Docs, Sheets, Slides, Calendar, Chat e Tasks (Keep em breve). Junto, uma CLI de Workspace e seis camadas de segurança para agentes. Prazo: a partir de 1º de fevereiro de 2027, agentes devem usar MCP ou CLI — não mais REST APIs diretas. Cobrança começa em 1º de abril de 2027, com tier gratuito de 5.000 requisições/dia.',
      analiseDetalhada:
        'O Google está padronizando o acesso de agentes ao Workspace em torno do MCP, com controles de segurança que não existiam nas REST APIs abertas.\n\n**8 servidores MCP:**\n- Gmail, Drive, Docs, Sheets, Slides, Calendar, Chat, Tasks\n- Keep em breve\n- Cada servidor expõe operações do produto como ferramentas MCP\n\n**Workspace CLI:**\n- Ferramenta de linha de comando para operações em batch\n- Complementa os servidores MCP para automação\n\n**6 camadas de segurança:**\n1. Verificações de política por requisição\n2. Identidades de agente (OAuth client IDs por agente)\n3. Confirmações do usuário antes de ações destrutivas\n4. Revogação de acesso pelo admin\n5. Restrições de acesso por IA (em breve)\n6. Regras de não-treinamento e não-armazenamento\n\n**Prazos:**\n- 1º de fevereiro de 2027: agentes devem migrar de REST APIs para MCP/CLI\n- 1º de abril de 2027: cobrança inicia\n\n**Preços:**\n- Tier Standard: 5.000 requisições/dia/projeto/produto — gratuito\n- Tier Scaled: US$ 0,10–0,50 por 1.000 requisições\n\n**Segurança adicional:**\n- Escopos de privilégio mínimo\n- Aprovações com tempo limitado (em breve)\n- DLP enforcement e audit logging',
      porQueImporta:
        'Esta é a maior padronização de acesso a agentes que o Google já fez. Para o sócio de back-end, o prazo de fevereiro de 2027 é acionável: se vocês têm automações que acessam Workspace via REST APIs, a migração para MCP/CLI precisa começar agora. O tier gratuito de 5.000 requisições/dia é generoso para a maioria dos casos, mas o tier pago de US$ 0,10–0,50 por mil requisições muda a economia de automações de alto volume. Para ambos, a convergência Google + Anthropic em torno do MCP é um sinal forte de que o protocolo está se tornando o padrão de fato para integração de agentes. As 6 camadas de segurança (identidade de agente, confirmação de usuário, revogação por admin) são o que faltava para uso enterprise — e o que a a16z alertou na semana passada (mat-1011) sobre credenciais de agentes.',
      fonte: 'Google',
      data: '25/11/2026',
      dataISO: '2026-11-25',
      linkOriginal: 'https://workspace.google.com/blog/product-announcements/built-for-trust-and-control-new-ai-agent-protections-and-developer-tools-in-google-workspace',
      area: 'Ferramentas & Agents',
      interesse: 'ambos',
      prioridade: 'essencial',
      tipo: 'lançamento',
      tags: ['Google', 'Workspace', 'MCP', 'Gmail', 'Drive', 'Docs', 'Sheets', 'segurança', 'migração', 'CLI'],
    },
    {
      id: 'mat-1104',
      tituloPt: 'Alerta de preço: Gemini 4 Argon e Carbon dobram amanhã, e modelos 2.5 são redirecionados',
      tituloOriginal: 'Gemini 4 pricing update and Gemini 2.5 model rerouting',
      resumoCurto:
        'Duas mudanças no Gemini entram em vigor em 1º de dezembro de 2026. Primeira: os preços introdutórios do Gemini 4 Argon (US$ 2/10) e Carbon (US$ 4/20 por milhão de tokens) dobram — Argon vai para US$ 4/20 e Carbon para US$ 8/40. Hydrogen e Neon mantêm os preços. Segunda: requisições para Gemini 2.5 Pro são redirecionadas para Gemini 3.8 Flash, e Gemini 2.5 Flash para Gemini 3.5 Flash-Lite, com possíveis diferenças de comportamento.',
      analiseDetalhada:
        'São duas mudanças distintas que coincidem na mesma data, ambas com impacto direto em custos e comportamento.\n\n**Aumento de preços do Gemini 4:**\n- Argon: US$ 2/10 → US$ 4/20 por 1M tokens (entrada/saída)\n- Carbon: US$ 4/20 → US$ 8/40 por 1M tokens\n- Cache do Argon: US$ 0,10 → US$ 0,20\n- Hydrogen permanece em US$ 1,50/7,50\n- Neon permanece em US$ 3/15\n\n**Tabela atualizada da linha Gemini 4 a partir de 1º/12:**\n| Modelo | Entrada | Saída | Perfil |\n|---|---|---|---|\n| Hydrogen | US$ 1,50 | US$ 7,50 | Rápido |\n| Neon | US$ 3 | US$ 15 | Equilíbrio |\n| Argon | US$ 4 | US$ 20 | SWE diário |\n| Carbon | US$ 8 | US$ 40 | Máximo |\n\n**Rerouting do Gemini 2.5:**\n- `gemini-2.5-pro` → Gemini 3.8 Flash (cobrado na tarifa do 3.8 Flash)\n- `gemini-2.5-flash` → Gemini 3.5 Flash-Lite (cobrado na tarifa do 3.5 Flash-Lite)\n- Possíveis diferenças: controle de raciocínio (thinking), formato de saída, tool calling\n- Recomendação: atualizar strings de modelo antes de 1º/12\n\nO Argon a US$ 4/20 fica no mesmo preço que o Carbon tinha na introdução. O Carbon a US$ 8/40 agora empata com o GPT-6.2 Astra e com o Fable 5.2 da Anthropic — a "guerra de preços" da introdução acabou.',
      porQueImporta:
        'Se vocês usam Gemini 4 Argon ou Carbon em produção, o custo dobra amanhã. Para o sócio de back-end, a ação imediata é: revisar qual modelo está em uso e se o Hydrogen (US$ 1,50/7,50) ou o Neon (US$ 3/15) atendem — ambos mantêm os preços e, para muitas tarefas, a diferença de qualidade não justifica o dobro. O rerouting do Gemini 2.5 é mais urgente se vocês ainda têm código com strings "gemini-2.5-pro" ou "gemini-2.5-flash": a partir de amanhã, o modelo que roda é outro, com possíveis diferenças de comportamento. A tabela final do Gemini 4 mostra que Carbon agora compete de igual para igual em preço com Astra e Fable 5.2 — a escolha entre eles passa a ser puramente de qualidade e features, não de custo.',
      fonte: 'Google',
      data: '30/11/2026',
      dataISO: '2026-11-30',
      linkOriginal: 'https://ai.google.dev/gemini-api/docs/changelog',
      area: 'IA & Modelos',
      interesse: 'ambos',
      prioridade: 'essencial',
      tipo: 'notícia',
      tags: ['Google', 'Gemini', 'Gemini 4', 'Argon', 'Carbon', 'preços', 'migração', 'Gemini 2.5', 'rerouting'],
    },
    {
      id: 'mat-1105',
      tituloPt: 'Enterprise Frontier Safeguards: Anthropic oferece detecção de abuso com zero retenção de dados em beta público',
      tituloOriginal: 'Zero data retention with Enterprise Frontier Safeguards',
      resumoCurto:
        'A Anthropic lançou em 23 de novembro, em beta público, o Enterprise Frontier Safeguards (EFS): um sistema que detecta abuso de modelos sem reter dados do cliente. Prompts, respostas e raciocínio são criptografados e armazenados no bucket de nuvem do próprio cliente. Nem a Anthropic nem o provedor de nuvem acessam inputs ou outputs. Avaliadores beta: Bridgewater, Salesforce e Stripe.',
      analiseDetalhada:
        'O EFS resolve uma tensão que existia desde o lançamento de modelos frontier: como detectar abuso (jailbreaks, geração de conteúdo perigoso, extração de dados de treinamento) sem reter os dados do cliente?\n\n**Como funciona:**\n- Prompts, respostas e cadeia de raciocínio são criptografados\n- Armazenados no bucket de nuvem da organização do cliente (não da Anthropic)\n- A Anthropic roda detecção de abuso sobre os dados criptografados\n- Nem funcionários da Anthropic nem do provedor de nuvem acessam inputs/outputs\n\n**Disponibilidade:**\n- Claude Platform (direto)\n- Claude Platform on AWS\n- Amazon Bedrock\n- Claude on Google Cloud\n- Microsoft Foundry: pendente\n\n**Escopo:**\n- Aplica-se a todos os modelos dentro de um workspace\n- Admin precisa criar workspaces separados para escopo\n\n**Limitações:**\n- Batch API não funciona em workspaces EFS\n- Managed Agents não funcionam em workspaces EFS\n- Custo do EFS é zero para a Anthropic; cliente paga o armazenamento em nuvem\n\n**Avaliadores beta:** Bridgewater, Salesforce, Stripe — três organizações com requisitos de compliance rigorosos.',
      porQueImporta:
        'O EFS é relevante para qualquer organização que use Claude em dados sensíveis e precisa de zero data retention por compliance. Para o sócio de back-end, a limitação mais significativa é que Batch API e Managed Agents não funcionam com EFS — se vocês planejam usar agentes gerenciados em workspaces com dados regulados, isso é um bloqueio. O modelo de custo (Anthropic não cobra, cliente paga storage) é favorável. A presença de Bridgewater, Salesforce e Stripe como beta testers sinaliza que o produto está maduro o suficiente para regulação financeira. Para ambos, o EFS é um diferencial competitivo da Anthropic sobre OpenAI e Google: nenhum dos dois oferece detecção de abuso com zero retenção no bucket do cliente.',
      fonte: 'Anthropic',
      data: '23/11/2026',
      dataISO: '2026-11-23',
      linkOriginal: 'https://claude.com/resources/articles/zero-data-retention-with-enterprise-frontier-safeguards',
      area: 'Infra & Segurança',
      interesse: 'back-end',
      prioridade: 'relevante',
      tipo: 'lançamento',
      tags: ['Anthropic', 'Claude', 'enterprise', 'segurança', 'ZDR', 'compliance', 'criptografia', 'Bridgewater', 'Salesforce', 'Stripe'],
    },
    {
      id: 'mat-1106',
      tituloPt: 'Artifacts vira app de desktop: Claude permite instalar artefatos como aplicativos nativos no Mac e Windows',
      tituloOriginal: 'Install Artifacts as desktop apps',
      resumoCurto:
        'A Anthropic lançou em beta, por volta de 24 de novembro, a possibilidade de instalar Artifacts do Claude como aplicativos nativos de desktop no macOS e Windows. Apps instalados vivem na pasta Claude Apps (Mac) ou no menu Iniciar (Windows) e podem solicitar permissões. Apps criados pelo próprio usuário ou pela organização (Team/Enterprise) têm acesso completo. Requer Claude Desktop v6.28899.0+.',
      analiseDetalhada:
        'Artifacts são as páginas interativas que o Claude gera durante conversas. Até agora, viviam dentro do chat. Agora podem ser "instaladas" como apps independentes.\n\n**Como funciona:**\n- O usuário cria um Artifact (dashboard, calculadora, ferramenta, visualização)\n- Clica em "Install as App" na interface do Artifact\n- O app aparece na pasta Claude Apps (macOS) ou no menu Iniciar (Windows)\n- Funciona como um app nativo, fora do contexto da conversa\n\n**Permissões:**\n- Apps podem solicitar permissões do sistema\n- Apps criados pelo próprio usuário: acesso completo\n- Apps da organização (Team/Enterprise): acesso completo\n- Apps de terceiros: acesso limitado\n\n**Limitações:**\n- Artifacts baseados em templates (Docs, Slides, Sheets) não podem ser instalados\n- Não disponível no Linux, web ou mobile\n- Organizações HIPAA: excluídas\n- Enterprise: desabilitado por padrão até que o owner habilite\n- Apps instalados ficam fora da cobertura ZDR\n\n**Requisito:** Claude Desktop v6.28899.0+',
      porQueImporta:
        'Para o sócio de front-end, Artifacts como apps nativos é uma mudança de paradigma: ferramentas interativas geradas por IA deixam de ser efêmeras e viram utilitários persistentes. Uma calculadora de custos de API, um dashboard de métricas, uma ferramenta de design — qualquer Artifact útil agora vive no dock. A limitação de não funcionar no Linux pode ser relevante se parte do workflow roda lá. Para ambos, o ponto de atenção é que apps instalados ficam fora da cobertura ZDR — se vocês usam EFS (mat-1105), dados acessados por um app instalado não estão protegidos pela mesma política.',
      fonte: 'Anthropic',
      data: '24/11/2026',
      dataISO: '2026-11-24',
      linkOriginal: 'https://claude.com/resources/articles/install-as-app',
      area: 'Front-end',
      interesse: 'front-end',
      prioridade: 'relevante',
      tipo: 'lançamento',
      tags: ['Claude', 'Artifacts', 'desktop', 'app', 'macOS', 'Windows', 'instalação'],
    },
    {
      id: 'mat-1107',
      tituloPt: 'File Slicing Controls na Gemini API: inspecione fatias de arquivos e economize até 14× em tokens',
      tituloOriginal: 'File Slicing Controls',
      resumoCurto:
        'O Google lançou em 23 de novembro os File Slicing Controls na Gemini API: desenvolvedores podem especificar quais partes de um arquivo o modelo inspeciona — intervalos de páginas, abas de planilha, faixas de células e segmentos de mídia. O fatiamento acontece no servidor. Resultado de parceiros: redução de até 14× em tokens ao inspecionar uma página de um PDF. O lançamento inclui suporte nativo a uploads de Word, PowerPoint, Excel e OpenDocument.',
      analiseDetalhada:
        'Até agora, enviar um arquivo à Gemini API significava enviar tudo — o modelo tokenizava o documento inteiro mesmo que a pergunta fosse sobre uma única página.\n\n**Novos parâmetros:**\n- Documentos: `start_page`/`end_page` para selecionar intervalo de páginas\n- Planilhas: `sheet_index`, `visible_cells` para selecionar abas e faixas de células\n- Vídeo/áudio: `start_offset`/`end_offset` para segmentos temporais\n\n**Camadas de conteúdo:**\n- `page_text`: extrai só o texto\n- `page_image`: renderiza a página como imagem\n- Fórmulas, transcrições de mídia\n\n**Resultados reportados por parceiros:**\n- 14× menos tokens ao inspecionar uma página de um PDF\n- 67% menos tokens de prompt em um PDF completo\n- 33% menos tokens em um workbook\n\n**Formatos suportados (novos):**\n- Word (.docx), PowerPoint (.pptx), Excel (.xlsx)\n- OpenDocument (.odt, .odp, .ods)\n- O upload é nativo — não precisa converter para PDF\n\n**Cobrança:** Apenas tokens inspecionados são cobrados. Funciona com todos os modelos Gemini 4.',
      porQueImporta:
        'Para o sócio de back-end, File Slicing resolve um problema real de custo: se vocês usam a Gemini API para processar documentos longos, agora podem enviar só a parte relevante e pagar uma fração. O caso de 14× menos tokens é significativo — transforma uma chamada cara numa chamada barata. O suporte nativo a Office e OpenDocument elimina a etapa de conversão para PDF, que muitos pipelines faziam manualmente. Para ambos, o fatiamento de vídeo/áudio por offset temporal é relevante para qualquer workflow de análise de mídia.',
      fonte: 'Google',
      data: '23/11/2026',
      dataISO: '2026-11-23',
      linkOriginal: 'https://blog.google/innovation-and-ai/technology/developers-tools/file-slicing-controls/',
      area: 'Ferramentas & Agents',
      interesse: 'back-end',
      prioridade: 'relevante',
      tipo: 'lançamento',
      tags: ['Google', 'Gemini', 'API', 'File Slicing', 'tokens', 'PDF', 'Office', 'custo', 'otimização'],
    },
    {
      id: 'mat-1108',
      tituloPt: 'a16z testa agentes compradores: 73% de concordância entre agentes e lojas confiáveis vencem preço',
      tituloOriginal: 'Welcome to the B2A Economy: How Agents Buy',
      resumoCurto:
        'A a16z publicou por volta de 23 de novembro os resultados de um teste com agentes de IA como compradores. Em 1.270 prompts e 11.307 execuções com quatro agentes (Muse, Instinct, Grok Bot, Dots), os agentes escolheram produtos de um conjunto pequeno baseando-se principalmente em preço e avaliações. Um produto escolhido por um agente tinha 73% de chance de ser escolhido por outro. Em 275 comparações de lojas, agentes recomendaram a opção confiável em 72% dos casos — mesmo quando o concorrente era mais barato.',
      analiseDetalhada:
        'O artigo faz parte de uma série da a16z sobre a "economia B2A" (Business-to-Agent) — o que acontece quando agentes de IA fazem compras no lugar de humanos.\n\n**Setup do teste:**\n- 4 agentes testados: Muse, Instinct, Grok Bot, Dots\n- 1.270 prompts de compra\n- 11.307 execuções totais\n\n**Descobertas-chave:**\n- Agentes escolhem de um conjunto pequeno de produtos — não navegam como humanos\n- Critérios dominantes: preço e avaliações (reviews)\n- 73% de concordância entre agentes: se um escolhe o produto, os outros provavelmente também\n- Em 275 comparações loja confiável vs. mais barata: agentes escolheram a confiável em 72% dos casos\n- A maioria das empresas ainda bloqueia tráfego de agentes por medo de fraude e chargeback\n\n**Implicações:**\n- SEO para agentes ("AEO" — Agent Engine Optimization) se torna relevante\n- Avaliações e confiança pesam mais que design do site\n- Agentes não clicam em banners nem respondem a marketing visual\n\n**Artigo complementar:** "Welcome to the B2A Economy" (~10/11) argumenta que agentes já representam tráfego significativo na web e que empresas precisam parar de bloqueá-los.',
      porQueImporta:
        'A tese da a16z é que o comércio está se bifurcando: humanos compram por experiência; agentes compram por dados estruturados. Para ambos, isso tem consequências práticas se vocês constroem produtos com componente de e-commerce ou integração: a interface que convence um humano (design, fotos, copy) é irrelevante para um agente — o que importa são dados estruturados, preço competitivo e avaliações. Para o sócio de front-end, é um alerta de que a próxima geração de "landing pages" pode precisar de um endpoint para agentes além da página para humanos. Para o sócio de back-end, o dado de que empresas bloqueiam tráfego de agentes é um problema de infraestrutura: como autenticar e servir agentes sem abrir vetor de fraude?',
      fonte: 'a16z',
      data: '23/11/2026',
      dataISO: '2026-11-23',
      linkOriginal: 'https://a16z.com/welcome-to-the-b2a-economy-how-agents-buy/',
      area: 'Ferramentas & Agents',
      interesse: 'ambos',
      prioridade: 'relevante',
      tipo: 'pesquisa',
      tags: ['a16z', 'agentes', 'comércio', 'B2A', 'e-commerce', 'automação', 'confiança', 'SEO'],
    },
    {
      id: 'mat-1109',
      tituloPt: 'Deprecações de modelos Claude: Opus 4.5 deprecado, Sonnet 4.5 se aposenta hoje',
      tituloOriginal: 'Claude model deprecations — November 2026',
      resumoCurto:
        'A Anthropic anunciou em 23 de novembro a deprecação do Claude Opus 4.5 (claude-opus-4-5-20251101), com aposentadoria marcada para 22 de janeiro de 2027. O substituto é o Opus 5.5. Hoje, 30 de novembro, o Claude Sonnet 4.5 (claude-sonnet-4-5-20250929) se aposenta — o substituto é o Sonnet 5.5. No mesmo dia, o fast mode para o Opus 4.8 é removido do Claude Code.',
      analiseDetalhada:
        'A Anthropic segue seu ciclo de deprecação padrão: anúncio → período de migração → aposentadoria.\n\n**Opus 4.5:**\n- Model ID: `claude-opus-4-5-20251101`\n- Deprecado em: 23/11/2026\n- Aposentadoria: 22/01/2027\n- Substituto: Opus 5.5 (`claude-opus-5-5`)\n- Período de migração: ~60 dias\n\n**Sonnet 4.5:**\n- Model ID: `claude-sonnet-4-5-20250929`\n- Aposentadoria: 30/11/2026 (hoje)\n- Substituto: Sonnet 5.5 (`claude-sonnet-5-5`)\n- A partir de hoje, chamadas com `claude-sonnet-4-5-*` não funcionam\n\n**Claude Code:**\n- Fast mode para Opus 4.8 removido em 30/11\n- Plugin marketplaces agora atualizam automaticamente por padrão\n\n**Nota:** Prazos em plataformas de parceiros (AWS Bedrock, Google Cloud) podem diferir.',
      porQueImporta:
        'Para ambos, a ação imediata é verificar se há código com `claude-sonnet-4-5` hardcoded — a partir de hoje, essas chamadas falham. O Opus 4.5 ainda funciona até 22 de janeiro, mas a migração para Opus 5.5 deve começar agora. Se vocês usam aliases como `claude-sonnet-latest`, a transição é automática. Se usam model IDs fixos (prática recomendada em produção), precisam atualizar. O Sonnet 5.5 e o Opus 5.5 são superiores aos predecessores em todos os benchmarks publicados, então a migração é de ganho — mas validem que o comportamento do modelo novo é compatível com seus prompts.',
      fonte: 'Anthropic',
      data: '30/11/2026',
      dataISO: '2026-11-30',
      linkOriginal: 'https://platform.claude.com/docs/en/about-claude/model-deprecations',
      area: 'IA & Modelos',
      interesse: 'ambos',
      prioridade: 'relevante',
      tipo: 'changelog',
      tags: ['Anthropic', 'Claude', 'Opus 4.5', 'Sonnet 4.5', 'deprecação', 'migração', 'Opus 5.5', 'Sonnet 5.5'],
    },
    {
      id: 'mat-1110',
      tituloPt: 'Tool Retrieval na Interactions API do Gemini: conjuntos grandes de ferramentas carregados sob demanda',
      tituloOriginal: 'Tool retrieval for the Interactions API (preview)',
      resumoCurto:
        'O Google adicionou em 19 de novembro ao changelog da Gemini API o Tool Retrieval para a Interactions API, em preview. Conjuntos grandes de ferramentas não precisam mais ser enviados inteiros a cada requisição: o desenvolvedor marca ferramentas com defer_loading: true e adiciona um tool_search, e o Gemini busca os schemas sob demanda. Servidores MCP remotos também suportam defer_loading. Funciona com Gemini 3.6+ e todos os modelos Gemini 4.',
      analiseDetalhada:
        'Quando um agente tem dezenas ou centenas de ferramentas disponíveis, enviar todos os schemas em cada requisição consome tokens e aumenta latência. O Tool Retrieval resolve isso.\n\n**Como funciona:**\n- O desenvolvedor marca ferramentas com `defer_loading: true` no registro\n- Adiciona `{"type": "tool_search"}` à configuração\n- Na hora da requisição, o Gemini recebe só o prompt e busca os schemas relevantes sob demanda\n- Apenas as ferramentas que o modelo decide usar são carregadas\n\n**MCP:**\n- Servidores MCP remotos também suportam `defer_loading`\n- O Gemini decide quais ferramentas do servidor MCP carregar por requisição\n\n**Compatibilidade:**\n- Gemini 3.6 e superiores\n- Todos os modelos Gemini 4 (Hydrogen, Neon, Argon, Carbon)\n\n**Status:** Preview — sujeito a mudanças.',
      porQueImporta:
        'Para o sócio de back-end, Tool Retrieval é essencial se vocês constroem agentes com muitas ferramentas. O padrão atual de enviar todos os schemas em cada chamada é um desperdício de tokens que cresce linearmente com o número de ferramentas. Com defer_loading, o custo passa a ser proporcional às ferramentas usadas, não às disponíveis. O suporte a servidores MCP remotos é particularmente relevante em combinação com os novos servidores MCP do Workspace (mat-1103): quando 8+ servidores expõem dezenas de ferramentas cada, carregar tudo em cada prompt seria proibitivo. Esta semana o Claude também ganhou skills over MCP (mat-1102) — a convergência em MCP com carregamento inteligente está acelerando.',
      fonte: 'Google',
      data: '19/11/2026',
      dataISO: '2026-11-19',
      linkOriginal: 'https://ai.google.dev/gemini-api/docs/changelog',
      area: 'Ferramentas & Agents',
      interesse: 'back-end',
      prioridade: 'relevante',
      tipo: 'changelog',
      tags: ['Google', 'Gemini', 'API', 'Tool Retrieval', 'MCP', 'defer_loading', 'agentes', 'ferramentas'],
    },
    {
      id: 'mat-1111',
      tituloPt: 'OpenAI lança configurações de modelos para saúde na Responses API com índice médico dedicado',
      tituloOriginal: 'Healthcare model configurations for the Responses API',
      resumoCurto:
        'A OpenAI adicionou em 24 de novembro ao changelog configurações de modelos para saúde na Responses API. As configurações combinam modelos selecionados com um harness construído para perguntas clínicas. Quando o modelo usa web search, consulta um índice dedicado de fontes médicas em vez do índice geral. Requer business associate agreement (BAA) para uso compatível com HIPAA.',
      analiseDetalhada:
        'As healthcare model configurations são uma especialização vertical da Responses API.\n\n**Como funciona:**\n- O desenvolvedor seleciona uma configuração de saúde ao chamar a Responses API\n- O modelo roda com um harness otimizado para perguntas clínicas\n- Web search usa um índice dedicado de fontes médicas (não o índice geral da web)\n- Os modelos específicos não foram detalhados no changelog\n\n**Contexto:**\n- Continuação do "OpenAI for Healthcare" lançado em janeiro de 2026\n- Uso compatível com HIPAA requer BAA com a OpenAI\n\n**Limitações conhecidas:**\n- Modelos específicos não divulgados no changelog\n- Sem detalhes sobre o tamanho ou composição do índice médico\n- Sem benchmarks médicos publicados neste changelog',
      porQueImporta:
        'É uma mudança de API incremental, mas sinaliza a direção da OpenAI: verticais com harnesses especializados. Para o sócio de back-end, o padrão é o que interessa: em vez de um modelo genérico + prompt engineering, a API oferece uma configuração pronta para o domínio — modelo + harness + índice de busca. Se a OpenAI replicar isso para outras verticais (legal, financeiro, engenharia), muda como se constrói aplicações especializadas. Para o momento, é "explorar" — só se torna relevante se vocês trabalham com saúde ou se o padrão se expandir.',
      fonte: 'OpenAI',
      data: '24/11/2026',
      dataISO: '2026-11-24',
      linkOriginal: 'https://developers.openai.com/changelog/',
      area: 'Back-end',
      interesse: 'back-end',
      prioridade: 'explorar',
      tipo: 'changelog',
      tags: ['OpenAI', 'Responses API', 'saúde', 'healthcare', 'HIPAA', 'vertical', 'web search'],
    },
    {
      id: 'mat-1112',
      tituloPt: 'OpenAI detalha programa Daybreak: 300 bilhões de tokens por mês para ciberdefesa da OTAN',
      tituloOriginal: 'Strengthening NATO and allied cyber defenses with AI',
      resumoCurto:
        'A OpenAI publicou em 17 de novembro detalhes do programa Daybreak, sua parceria com a Agência de Comunicações e Informação da OTAN para ciberdefesa. Instituições da OTAN receberam acesso aos modelos de cibersegurança da OpenAI e consomem até 300 bilhões de tokens por mês. No exercício Crossed Swords 2026, participantes treinaram ao lado de agentes de IA. ENISA e agências nacionais da França, Alemanha e Polônia também receberam acesso.',
      analiseDetalhada:
        'O artigo detalha a parceria Daybreak entre OpenAI e OTAN para ciberdefesa.\n\n**Escopo:**\n- Acesso aos modelos de cibersegurança da OpenAI para instituições da OTAN\n- Consumo: até 300 bilhões de tokens por mês\n- Parceria via NCI Agency (NATO Communications and Information Agency)\n\n**Exercício Crossed Swords 2026:**\n- Exercício anual de ciberdefesa da OTAN\n- Nesta edição, participantes treinaram ao lado de agentes de IA pela primeira vez\n- Cenários de defesa em tempo real com suporte de modelos\n\n**Expansão:**\n- ENISA (agência de cibersegurança da UE)\n- Agências nacionais: ANSSI (França), BSI (Alemanha), CERT Polska (Polônia)\n\n**Contexto:** Conecta-se com os benchmarks de cibersegurança dos novos modelos (Neon no AutoBaxBench: 76% no tier difícil, mat-1002 da edição anterior) e com a análise da a16z sobre exploits automatizados (mat-1011 da edição anterior).',
      porQueImporta:
        'O volume de 300 bilhões de tokens por mês dá escala ao que antes era um piloto. Para ambos, o dado mais revelador não é a parceria em si, mas a validação de que modelos de IA são úteis o suficiente para ciberdefesa que a OTAN os integrou em exercícios operacionais. O Crossed Swords é o exercício mais realista de ciberdefesa da aliança — agentes participando é um marco. Para o sócio de back-end, isso conecta com a discussão sobre segurança de agentes: se agentes de IA são bons o suficiente para defender sistemas, também são bons o suficiente para atacá-los — o que reforça a tese da a16z da semana passada.',
      fonte: 'OpenAI',
      data: '17/11/2026',
      dataISO: '2026-11-17',
      linkOriginal: 'https://openai.com/index/strengthening-nato-allied-cyber-defences-ai/',
      area: 'Infra & Segurança',
      interesse: 'ambos',
      prioridade: 'explorar',
      tipo: 'notícia',
      tags: ['OpenAI', 'OTAN', 'NATO', 'Daybreak', 'cibersegurança', 'ciberdefesa', 'ENISA', 'Crossed Swords'],
    },
  ],
};
