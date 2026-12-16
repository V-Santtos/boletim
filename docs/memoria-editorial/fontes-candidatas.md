# Fontes do Attlas — sondagem de 16/12/2026

**Status:** proposta. Pela regra da memória editorial, fonte nova só entra no coletor depois de aprovação explícita dos sócios. As **correções** das fontes que já existiam foram aplicadas (seção 2).

## 1. Método

O problema: muitas fontes "não abriam". X/Twitter não entrega nada sem login, blogs pessoais e páginas de status vinham registrados em `fontesIndisponiveis`, e três fontes do próprio coletor voltavam vazias toda semana.

Em vez de escolher por reputação, cada candidata foi **aberta de verdade** a partir do runner do GitHub Actions (internet aberta, mesmo cliente `requests` e mesmo User-Agent do coletor). Para cada uma, `scripts/sondar_fontes.py` mede:

| Medida | Por que importa |
|---|---|
| Página responde (status HTTP) | 403/401/429 = Cloudflare, paywall ou limite de taxa |
| Feed RSS/Atom (informado ou anunciado na página) | título, link e data estruturados: o jeito mais estável de coletar |
| Itens nos últimos 30 dias e data do mais recente | feed parado não serve para boletim semanal |
| Palavras de texto na matéria mais recente (≥ 250) | texto montado no navegador ou atrás de paywall chega vazio |
| `og:image` | etapa 2 do pipeline (fotos) |
| `robots.txt` para `Claude-User` e `ChatGPT-User` | se um agente de LLM pode ler a página respeitando o site |

Resultado bruto: `docs/memoria-editorial/sondagem-fontes.json`. Para refazer, rode o workflow **Sondar fontes candidatas** ou `python scripts/sondar_fontes.py`. Para entender por que uma página falha: `python scripts/sondar_fontes.py --diagnosticar <url>`.

**Placar:** 106 fontes testadas — 57 prontas, 17 só com feed, 9 legíveis sem feed, 13 fracas, 10 bloqueadas.

## 2. Correções já aplicadas no coletor

Antes, na coleta de 15/12: 3 das 12 fontes voltavam vazias. Depois: **12 de 12 coletando**.

| Fonte | Problema encontrado | Correção |
|---|---|---|
| Claude (blog) | `claude.com/blog` redireciona para `/resources/articles`; o padrão `/blog/` não achava nada | página nova + feed `claude.com/resources/articles/rss.xml` (48 itens) |
| OpenAI Developers | a página do changelog mudou para `/api/docs/changelog` e é montada no navegador; o fallback recolhia o **menu da documentação** como notícia | lê `developers.openai.com/api/docs/changelog.md`, a versão Markdown que a OpenAI publica para LLMs |
| Gemini API | `ai.google.dev` redireciona para `aistudio.google.com`, cujo HTML chega com 0 palavras | lê `aistudio.google.com/docs/changelog.md` |
| Claude Platform | funcionava pelo HTML (1,1 MB) | lê primeiro `overview.md`; o HTML fica de reserva |
| Google DeepMind | varredura de HTML trazia 1 item | feed `deepmind.google/blog/rss.xml` (100 itens) |
| Sequoia | 16 registros de indisponível nas edições | feed `sequoiacap.com/feed/` |
| Anthropic | o feed configurado (`rss.xml`) responde 404 | removido; a listagem em HTML é o caminho (a Anthropic não publica feed) |
| Qualquer changelog | sem entradas, caía na varredura genérica do HTML | passa a falhar à vista: melhor zero itens que menu virando notícia |
| Datas ISO | parser só reconhecia "December 14, 2026" | também `2026-12-14` (formato do changelog da DeepSeek) |

## 3. Soluções para o que "não abria"

**A regra que resolve quase tudo é a ordem de acesso:**

1. **Feed RSS/Atom** — quase todo blog oficial tem, mesmo sem anunciar.
2. **Versão Markdown da documentação** (`.md` no fim da URL, ou `llms.txt`) — as docs de OpenAI, Google (AI Studio), Anthropic e Z.ai publicam isso **para LLMs**. Não depende de JavaScript nem de layout.
3. **API pública** — Hugging Face (`huggingface.co/api/daily_papers`), GitHub (`/releases.atom`).
4. **HTML da listagem** — só com padrão de URL definido.
5. **Nunca X/Twitter.** O que sai lá sai também num blog, changelog ou release oficial, e é essa a fonte a usar.

| Fonte que falhava | Situação | Saída |
|---|---|---|
| X/Twitter (posts de pesquisadores, lançamentos) | sem login, não entrega conteúdo | usar o canal oficial onde o anúncio também sai (tabelas abaixo) |
| Andrej Karpathy | `karpathy.ai` era só página pessoal | blog em `karpathy.bearblog.dev`, com feed (último post 31/10) |
| Sam Altman | estava em `fontesIndisponiveis` | `blog.samaltman.com/posts.atom` abre (último post 10/04) |
| Boris Cherny | idem | `borischerny.com` abre com texto, sem feed (HTML) |
| Status OpenAI / Claude | 7 registros de indisponível cada | feeds `status.openai.com/feed.rss` e `status.claude.com/history.rss` |
| Z.ai | site montado no navegador | `docs.z.ai/*.md` abre, mas o changelog não tem datas. Para lançamentos GLM, usar Hugging Face/GitHub da `zai-org` |
| Qwen | `qwen.ai` montado no navegador | `qwenlm.github.io/blog` tem feed, mas está **parado desde 09/2025**. Lançamentos saem no Hugging Face (`Qwen`) |
| DeepSeek | — | changelog `api-docs.deepseek.com/updates` com texto no HTML e datas ISO, que o coletor agora lê |
| Meta AI Blog | `ai.meta.com/blog` responde 400 | Meta Newsroom (`about.fb.com/feed/`) e Engineering at Meta (`engineering.fb.com/feed/`) |

## 4. Fontes recomendadas

Ordenadas pela hierarquia da memória editorial: **primeiro onde a notícia nasce**, depois quem a confirma e contextualiza. "30d" = itens nos últimos 30 dias.

### 4.1 Primárias — laboratórios e empresas de IA (nível 1–2)

| Fonte | Acesso | 30d | Interesse |
|---|---|---|---|
| Hugging Face Blog | feed `huggingface.co/blog/feed.xml` | 34 | modelos abertos, bibliotecas — Ambos |
| Mistral AI | feed `mistral.ai/news/rss` | 6 | modelos — Back-end |
| Microsoft Research Blog | feed `microsoft.com/en-us/research/feed/` | 5 | pesquisa |
| NVIDIA Newsroom | feed `nvidianews.nvidia.com/releases.xml` | 20 | chips, infra, mercado |
| NVIDIA Technical Blog | feed `developer.nvidia.com/blog/feed` | 44 | inferência, infra — Back-end |
| AWS Machine Learning Blog | feed `aws.amazon.com/blogs/machine-learning/feed/` | 20 | Bedrock, infra — Back-end |
| Apple Machine Learning Research | feed `machinelearning.apple.com/rss.xml` | 10 | pesquisa, on-device |
| Google Research | feed `research.google/blog/rss/` | 10 | pesquisa |
| Meta Newsroom / Engineering at Meta | feeds `about.fb.com/feed/`, `engineering.fb.com/feed/` | 10 / 9 | Llama, infra |
| Anthropic Engineering | HTML `anthropic.com/engineering` — abre com títulos e datas a partir do sandbox, mas no runner a listagem veio vazia: conferir na primeira coleta | — | agentes, infra — Back-end |
| xAI · Cohere | HTML `x.ai/news` · `cohere.com/blog` (sem feed, texto abre) | — | modelos |
| DeepSeek (changelog) | HTML `api-docs.deepseek.com/updates` | — | modelos, preço de API |

### 4.2 Primárias — ferramentas, plataformas e automação

| Fonte | Acesso | 30d | Interesse |
|---|---|---|---|
| GitHub Changelog | feed `github.blog/changelog/feed/` | 10 | Copilot, Actions — Ambos |
| Vercel (blog + changelog) | feed `vercel.com/atom` | 100 | AI SDK, AI Gateway, Next.js — Design & Front-end |
| Chrome for Developers | feed `developer.chrome.com/static/blog/feed.xml` | 6 | IA no navegador, CSS, APIs web — Design & Front-end |
| Cloudflare Blog | feed `blog.cloudflare.com/rss/` | 20 | Workers AI, segurança — Back-end |
| Model Context Protocol | feed `blog.modelcontextprotocol.io/index.xml` | 1 | agentes — Ambos |
| Cursor (changelog) | HTML `cursor.com/changelog` | — | ferramentas — Ambos |
| Ollama | feed `ollama.com/blog/rss.xml` | 0 (último 16/11) | modelos locais |
| n8n · Zapier | feeds `blog.n8n.io/rss/` · `zapier.com/blog/feeds/latest/` | 15 · 25 | automação. O Zapier mistura muito conteúdo de SEO: filtrar por agentes/IA |
| Releases no GitHub | `github.com/<org>/<repo>/releases.atom` — Claude Code, Codex CLI, Gemini CLI, vLLM, Ollama, Transformers | 7–10 | onde a versão nasce. Notas curtas: servem de gatilho, não de matéria |
| Status Claude / OpenAI | feeds de status (seção 3) | 15 / 27 | incidentes — Infra & Segurança |

O **Figma Blog** tem feed (13 itens/30d), mas a matéria é montada no navegador e o `robots.txt` barra agentes de LLM. Use só o título do feed como sinal.

### 4.3 Imprensa consolidada (EUA/Reino Unido) — confirmação e contexto (nível 3, novo)

| Fonte | Feed | 30d | Observação |
|---|---|---|---|
| TechCrunch — IA | `techcrunch.com/category/artificial-intelligence/feed/` | 20 | lançamentos, rodadas de investimento |
| MIT Technology Review — IA | `technologyreview.com/topic/artificial-intelligence/feed` | 10 | análise; texto abre |
| Ars Technica — IA | `arstechnica.com/ai/feed/` | 20 | `robots.txt` barra `Claude-User` |
| The Verge — IA | `theverge.com/rss/ai-artificial-intelligence/index.xml` | 10 | barra `Claude-User` e `ChatGPT-User` |
| Wired — IA | `wired.com/feed/tag/ai/latest/rss` | 10 | barra `Claude-User` |
| The Register — IA/ML | `theregister.com/software/ai_ml/headlines.atom` | 4 | tom crítico, segurança |
| InfoQ — IA, ML e dados | `feed.infoq.com/ai-ml-data-eng/` | 15 | engenharia — Back-end |
| The New Stack — IA | `thenewstack.io/feed/` | 26 | engenharia, infra — Back-end |
| SiliconANGLE — IA | `siliconangle.com/category/ai/feed/` | 30 | mercado corporativo |
| CNBC — Tecnologia | feed de busca da CNBC | 30 | mercado; barra agentes de LLM |

**Sobre `robots.txt`:** Verge, Wired, Ars, CNBC, Folha e Núcleo não querem agentes de LLM lendo as matérias. Proposta: usar o **feed** delas (título, resumo, link) como sinal e confirmação, e escrever a matéria do Attlas a partir da fonte primária.

### 4.4 Mercado e dados (nível 4)

| Fonte | Acesso | 30d | Observação |
|---|---|---|---|
| Crunchbase News — IA | feed `news.crunchbase.com/sections/ai/feed/` | 10 | rodadas e rankings de investimento |
| SemiAnalysis | feed `newsletter.semianalysis.com/feed` | 7 | chips, data centers, economia de inferência (parte paga) |
| Epoch AI | feed `epoch.ai/atom.xml` | 10 | dados de compute, custos e tendências |
| Stratechery | feed `stratechery.com/feed/` | 10 | estratégia; a maior parte é paga, então só sinal |

### 4.5 Análise independente de especialistas (nível 3)

| Fonte | Feed | 30d |
|---|---|---|
| Simon Willison | `simonwillison.net/atom/everything/` | 30 |
| Latent Space | `latent.space/feed` | 20 |
| Interconnects (Nathan Lambert) | `interconnects.ai/feed` | 6 |
| Import AI (Jack Clark) | `jack-clark.net/feed/` (o Substack responde 403) | 4 |
| Understanding AI (Timothy B. Lee) | `understandingai.org/feed` | 6 |
| One Useful Thing (Ethan Mollick) | `oneusefulthing.org/feed` | 1 |
| Ahead of AI (Sebastian Raschka) | `magazine.sebastianraschka.com/feed` | 1 |

### 4.6 Pesquisa e comunidade (nível 5 — descoberta, nunca confirmação)

| Fonte | Acesso | Observação |
|---|---|---|
| Hugging Face Daily Papers | API JSON `huggingface.co/api/daily_papers` | curadoria diária de papers; a página é montada no navegador, a API não |
| Lobsters — tag ai | feed `lobste.rs/t/ai.rss` | 21 itens/30d, discussão técnica |
| arXiv cs.AI | feed `rss.arxiv.org/rss/cs.AI` | 751 itens/30d: volume inviável, prefira o Daily Papers |

### 4.7 Brasil

| Fonte | Acesso | Observação |
|---|---|---|
| Olhar Digital | feed `olhardigital.com.br/feed/` | barra `ChatGPT-User` |
| Canaltech — IA | o feed de IA está parado desde 07/2026; usar o geral `feeds2.feedburner.com/canaltechbr` filtrando `/inteligencia-artificial/` | |
| Exame — IA | HTML `exame.com/inteligencia-artificial/` (sem feed) | texto abre |
| Folha — Tec | feed `feeds.folha.uol.com.br/tec/rss091.xml` | barra agentes de LLM: só sinal |
| Núcleo Jornalismo | feed `nucleo.jor.br/feed/` | barra agentes de LLM; bom para regulação de IA no Brasil |
| Convergência Digital | feed `convergenciadigital.com.br/feed/` | telecom, regulação; texto curto no HTML |

## 5. Testadas e descartadas

| Fonte | Motivo |
|---|---|
| Reuters | 401 |
| AP News | 403 |
| Axios | 403 |
| VentureBeat | 429 (limite de taxa) no runner |
| Bloomberg, New York Times, The Information | feed abre, matéria fechada (403/paywall); NYT e Bloomberg barram agentes de LLM |
| Fortune | feed 404 |
| Perplexity, The Batch (DeepLearning.AI), Tecnoblog | 403 (Cloudflare) |
| Reddit r/LocalLLaMA | 403 |
| Meta AI Blog | 400 (alternativas na seção 3) |
| Microsoft Source (IA), GitHub Blog (IA & ML), IEEE Spectrum | feed abre, matéria chega quase sem texto |
| CB Insights, Stanford HAI, Menlo Ventures, LMArena, página do HF Papers | montadas no navegador, sem feed |
| FTC, NIST, Comissão Europeia | feed 404 ou vazio. Regulação: acompanhar pela imprensa (Núcleo, The Register) |
| Qwen blog, Z.ai | ver seção 3 |

## 6. Decisão pedida aos sócios

1. Aprovar a **ordem de acesso** da seção 3 como regra da skill editorial.
2. Escolher quais fontes das seções 4.1–4.7 entram no coletor. Sugestão inicial, por equilíbrio entre volume e relevância:
   - **Primárias:** Hugging Face, Mistral, NVIDIA Technical Blog, AWS ML, Google Research, Meta Engineering, Anthropic Engineering, DeepSeek, GitHub Changelog, Vercel, Chrome for Developers, Cloudflare, MCP, os dois status e as releases de Claude Code, Codex CLI e Gemini CLI.
   - **Imprensa:** TechCrunch, MIT Technology Review, InfoQ e The New Stack.
   - **Mercado:** Crunchbase News, Epoch AI e SemiAnalysis.
   - **Análise:** Simon Willison, Latent Space e Interconnects.
   - **Descoberta:** HF Daily Papers.
3. Decidir se a imprensa cujo `robots.txt` barra agentes de LLM entra só como sinal (proposta) ou fica de fora.
