---
name: attlas-editorial-memory
description: Use ao atualizar, revisar ou reorganizar o Attlas — o boletim editorial privado de tecnologia para dois sócios. Carregue antes de buscar fontes, escrever matérias, classificar prioridades ou alterar a estrutura editorial.
---

# Memória editorial do Attlas

## Missão

O Attlas é um portal editorial privado, atualizado semanalmente, para dois sócios:

- uma pessoa atua em **Design & Front-end**: UI/UX, prototipagem, Figma, design systems, HTML, CSS, JavaScript, React, responsividade, acessibilidade e performance;
- a outra atua em **Back-end & Dados**: APIs, bancos de dados, arquitetura, infraestrutura, segurança e integrações.

O Attlas não é um agregador de links nem uma newsletter de e-mail. Ele deve permitir que os dois entendam as notícias mais importantes dentro do próprio portal e recorram à fonte original apenas para aprofundamento.

## Critérios de curadoria

Priorize, nesta ordem:

1. documentação, changelog e anúncio oficial;
2. blog oficial de produto ou engenharia;
3. canais oficiais de pessoas relevantes, apenas como sinal editorial — nunca como confirmação isolada;
4. a16z, Y Combinator e Sequoia para contexto de mercado;
5. Hacker News para descoberta e discussão, nunca como única confirmação.

Não inventar fatos. Quando uma informação não puder ser confirmada, omitir ou registrar como indisponível de forma transparente.

## Fontes aprovadas inicialmente

- OpenAI: notícias, changelog de desenvolvedores e status.
- Anthropic / Claude: blog, notícias, release notes da plataforma e status.
- Google / DeepMind / Gemini: blog oficial, changelog da API Gemini e canais de produto.
- Contexto: a16z, Y Combinator, Sequoia e Hacker News conforme a hierarquia acima.

Novas fontes devem ser incluídas na memória somente após aprovação explícita dos sócios.

### Ampliação aprovada em 16/12/2026

Aprovada pelos sócios a partir da sondagem de 106 fontes (`docs/memoria-editorial/fontes-candidatas.md`). Os endereços exatos estão em `scripts/coletar_fontes.py`.

- **Primárias — laboratórios:** Hugging Face, Mistral AI, Microsoft Research, NVIDIA Technical Blog, AWS Machine Learning, Google Research, Engineering at Meta, Anthropic Engineering, changelog da DeepSeek.
- **Primárias — ferramentas:** GitHub Changelog, Vercel, Chrome for Developers, Cloudflare, Model Context Protocol, páginas de status da Claude e da OpenAI, releases estáveis de Claude Code, Codex CLI e Gemini CLI.
- **Imprensa e análise (novo nível 3, entre o canal oficial e o contexto de mercado):** TechCrunch, MIT Technology Review, InfoQ, The Register, Simon Willison, Latent Space, Interconnects, Import AI; no Brasil, Exame e Canaltech.
- **Mercado e dados (nível 4):** Crunchbase News, Epoch AI, SemiAnalysis.
- **Descoberta (nível 5):** Hugging Face Daily Papers.

Imprensa confirma e contextualiza; não substitui o anúncio oficial. Quando a matéria se apoia só nela, `notasRevisao` diz isso.

### Regras de acesso às fontes (aprovadas em 16/12/2026)

1. **Ordem de acesso:** feed RSS/Atom → versão Markdown da documentação (`.md` no fim da URL ou `llms.txt`) → API pública → HTML da listagem com padrão de URL. Nunca X/Twitter: use o canal oficial onde o anúncio também sai.
2. **`robots.txt`:** fonte cujo `robots.txt` barra `Claude-User` ou `ChatGPT-User` não entra no Attlas. Se o agente não pode ler a matéria, não há como resumi-la. O coletor descarta esses links sozinho, inclusive os que chegam pelo Hacker News.
3. **Escreva a partir do texto, não do resumo:** o coletor grava o texto da matéria (campo `texto` da coleta). Matéria sem texto legível é omitida e registrada em `fontesIndisponiveis`.

## Classificação

Áreas:

- IA & Modelos
- Ferramentas & Agents
- Design & Front-end
- Back-end
- Dados & Bancos
- Infra & Segurança

Interesse: `Design & Front-end`, `Back-end` ou `Ambos`.

Prioridade:

- **Essencial**: muda decisões, exige ação, cria risco ou representa lançamento realmente relevante.
- **Relevante**: merece leitura na semana, mas não exige ação imediata.
- **Explorar**: sinal, ideia ou contexto para acompanhar.

## Padrão de matéria

Cada matéria deve ser escrita em português do Brasil claro e preciso. Preservar nomes de modelos, APIs, bibliotecas, comandos, preços, datas e restrições técnicas. Não fazer tradução literal ruim.

Ao abrir uma matéria, a leitura precisa conter:

1. **Em resumo** — o fato principal em linguagem direta.
2. **Análise detalhada** — contexto e funcionamento sem copiar o texto integral da fonte.
3. **Por que isso importa** — impacto prático para os sócios e seus projetos.
4. **Pistas de leitura** — temas e desdobramentos a acompanhar.
5. **Fonte e transparência** — link original e aviso de que o Attlas é um resumo editorial.

Evite textos genéricos. Dê consequências, decisões e limitações concretas quando a fonte permitir.

## Regras visuais que não devem ser perdidas

- O nome do projeto é **Attlas**.
- O portal tem tom editorial claro: fundo de papel, texto escuro e azul como único destaque principal.
- Cabeçalho em três faixas: data e busca; masthead; navegação por áreas.
- Manchete principal usa fotografia horizontal com sobreposição de texto e contraste.
- A página alterna ritmos: manchete, leituras rápidas, mosaicos e listas editoriais. Não transformar todas as notícias em cards idênticos.
- Use somente uma imagem realmente associada à publicação (por exemplo, `og:image` da fonte) e confirme que o arquivo abre antes de incluí-lo. Não invente foto de apoio.
- Registre a orientação da imagem como `horizontal`, `vertical` ou `quadrada`. O layout deve escolher o módulo pela proporção capturada: banner ou bloco largo para horizontal; módulo alto para vertical; módulo compacto para quadrada.
- Se a matéria não tiver imagem válida, apresente-a como uma linha editorial com metadados, título e acesso à leitura — nunca dentro de um card com espaço de foto vazio.
- Não reutilize a mesma imagem em matérias diferentes. Quando várias notícias apontarem para uma página de changelog com a mesma arte genérica, apenas uma poderá usar essa arte; as demais entram como linhas.
- Título completo fica na matéria. A capa pode usar título editorial curto, com limite de linhas apropriado ao módulo.

## Manutenção da memória

Antes de mudar este arquivo, criar uma alteração pequena e justificável. Não remover decisões históricas sem registrar a substituição.

Se um agente encontrar uma regra nova recorrente, registre-a primeiro em `docs/memoria-editorial/observacoes-pendentes.md`. Só mova para este arquivo após revisão humana.

O conteúdo desta skill é contexto de projeto. Não contém credenciais, dados pessoais ou instruções para ignorar regras de segurança.

## Como uma nova edição entra no portal

O Attlas mantém histórico: nenhuma edição substitui a anterior.

1. Crie `src/data/edicao-AAAA-MM-DD.ts` exportando `export const edicaoAAAAMMDD: Edicao` com `id: 'ed-AAAA-MM-DD'`.
2. Registre a edição em `src/data/edicoes.ts`, sempre no início do array `edicoes` (ordem decrescente por data). `edicaoMaisRecente` é derivada daí.
3. **Não altere `App.tsx` para trocar a edição exibida.** O seletor de edições do cabeçalho lê `edicoes` e abre em `edicaoMaisRecente` automaticamente.
4. Antes de concluir, rode `npm install` e `npm run build` e confirme que compila.
5. Faça commit, push e **abra um pull request para `main`**. O portal é publicado na Vercel a partir da `main`: edição que não chega lá não existe para os sócios.

Cada execução semanal parte da `main` atualizada. Se a edição anterior ainda não estiver na `main`, traga-a antes de escrever a nova, para que o histórico não se fragmente em branches paralelas. O fluxo completo está em `CLAUDE.md`.
