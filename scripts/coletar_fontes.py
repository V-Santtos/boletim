#!/usr/bin/env python3
"""
Coleta as fontes autorizadas do Attlas e grava a matéria-prima em src/data/coleta/.

Roda no GitHub Actions, que tem internet aberta. O sandbox onde a edição é escrita
não alcança as fontes primárias (o portão de saída bloqueia), então a coleta e a
curadoria vivem em máquinas diferentes: aqui se colhe, lá se decide.

Estratégia por fonte, na ordem:
  1. feed RSS/Atom, quando existe — título, link e data vêm estruturados e confiáveis;
  2. varredura do HTML da listagem, como alternativa.
Depois abre cada matéria para pegar og:image, og:description e data de publicação,
e só registra a imagem se ela realmente responder como imagem.

Uso:
    python scripts/coletar_fontes.py --dias 10
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree

import requests
from bs4 import BeautifulSoup

try:
    from scrapling.fetchers import Fetcher as _Scrapling
except ImportError:  # o runner instala; localmente pode não existir
    _Scrapling = None

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"
TIMEOUT = 30
# Cloudflare devolve 403 a cliente sem impressão digital de navegador (openai.com faz isso).
# A ordem importa: safari passa onde chrome apanha.
IMPERSONACOES = ("safari", "chrome", "firefox")
SAIDA = Path("src/data/coleta")


@dataclass
class Fonte:
    nome: str
    pagina: str
    feed: str | None = None
    # Só links que batem com este padrão contam como matéria na varredura de HTML.
    padrao: str | None = None
    nivel: int = 1  # hierarquia de confiança do Attlas: 1 = canônica
    # Página cujas entradas datadas moram nela mesma, sem uma URL por matéria.
    changelog: bool = False
    # Versão Markdown do changelog, que as docs modernas publicam para LLMs (acrescentar .md à
    # URL). Lida antes do HTML: não depende de JavaScript nem de mudança de layout.
    markdown: str | None = None
    # Só itens do feed cujo link bate com este padrão (feed geral de um site, por exemplo).
    filtro: str | None = None
    # Fonte cujas entradas não têm foto própria (status, releases): a og:image é a mesma para todas.
    semImagem: bool = False
    # Fonte servida por API JSON em vez de feed ou HTML ("hf-papers").
    api: str | None = None
    # Teto de itens desta fonte, abaixo do --por-fonte geral, para fontes de muito volume.
    teto: int | None = None


GH = "https://github.com/{}/releases"

# Endereços conferidos pela sondagem de 16/12/2026 (scripts/sondar_fontes.py), a partir do runner.
FONTES = [
    Fonte("Claude Platform", "https://platform.claude.com/docs/en/release-notes/overview", changelog=True,
          markdown="https://platform.claude.com/docs/en/release-notes/overview.md"),
    # A Anthropic não publica feed (rss.xml responde 404): a listagem em HTML é o caminho.
    Fonte("Anthropic", "https://www.anthropic.com/news", padrao=r"/news/"),
    # O blog saiu de claude.com/blog (redireciona) para /resources/articles, agora com feed.
    Fonte("Claude", "https://claude.com/resources/articles", feed="https://claude.com/resources/articles/rss.xml",
          padrao=r"/resources/articles/"),
    Fonte("OpenAI", "https://openai.com/news/", feed="https://openai.com/news/rss.xml", padrao=r"/index/"),
    # A página do changelog é montada no navegador; a versão .md traz as entradas.
    Fonte("OpenAI Developers", "https://developers.openai.com/api/docs/changelog", changelog=True,
          markdown="https://developers.openai.com/api/docs/changelog.md"),
    Fonte("Google AI", "https://blog.google/technology/ai/", feed="https://blog.google/technology/ai/rss/", padrao=r"/technology/ai/"),
    Fonte("Google DeepMind", "https://deepmind.google/blog/", feed="https://deepmind.google/blog/rss.xml", padrao=r"/blog/"),
    # ai.google.dev redireciona para o AI Studio, cujo HTML chega sem texto; o .md tem tudo.
    Fonte("Gemini API", "https://aistudio.google.com/docs/changelog", changelog=True,
          markdown="https://aistudio.google.com/docs/changelog.md"),
    Fonte("a16z", "https://a16z.com/news-content/", feed="https://a16z.com/feed/", nivel=4),
    Fonte("Y Combinator", "https://www.ycombinator.com/blog", feed="https://www.ycombinator.com/blog/rss", nivel=4),
    Fonte("Sequoia", "https://www.sequoiacap.com/stories/", feed="https://www.sequoiacap.com/feed/", nivel=4),
    Fonte("Hacker News", "https://news.ycombinator.com/", feed="https://news.ycombinator.com/rss", nivel=5),

    # ── Ampliação aprovada em 16/12/2026 (docs/memoria-editorial/fontes-candidatas.md) ──────────
    # Primárias: laboratórios e empresas de IA.
    Fonte("Hugging Face", "https://huggingface.co/blog", feed="https://huggingface.co/blog/feed.xml", teto=8),
    Fonte("Mistral AI", "https://mistral.ai/news", feed="https://mistral.ai/news/rss"),
    Fonte("Microsoft Research", "https://www.microsoft.com/en-us/research/blog/",
          feed="https://www.microsoft.com/en-us/research/feed/", teto=6),
    Fonte("NVIDIA Technical Blog", "https://developer.nvidia.com/blog/", feed="https://developer.nvidia.com/blog/feed", teto=6),
    Fonte("AWS Machine Learning", "https://aws.amazon.com/blogs/machine-learning/",
          feed="https://aws.amazon.com/blogs/machine-learning/feed/", teto=6),
    Fonte("Google Research", "https://research.google/blog/", feed="https://research.google/blog/rss/", teto=6),
    Fonte("Engineering at Meta", "https://engineering.fb.com/", feed="https://engineering.fb.com/feed/", teto=6),
    Fonte("Anthropic Engineering", "https://www.anthropic.com/engineering", padrao=r"/engineering/[a-z0-9-]+$"),
    Fonte("DeepSeek API", "https://api-docs.deepseek.com/updates/", changelog=True),
    # Primárias: ferramentas e plataformas.
    Fonte("GitHub Changelog", "https://github.blog/changelog/", feed="https://github.blog/changelog/feed/", teto=8),
    Fonte("Vercel", "https://vercel.com/blog", feed="https://vercel.com/atom", teto=8),
    Fonte("Chrome for Developers", "https://developer.chrome.com/blog",
          feed="https://developer.chrome.com/static/blog/feed.xml", teto=6),
    Fonte("Cloudflare", "https://blog.cloudflare.com/", feed="https://blog.cloudflare.com/rss/", teto=6),
    Fonte("Model Context Protocol", "https://blog.modelcontextprotocol.io/", feed="https://blog.modelcontextprotocol.io/index.xml"),
    Fonte("Status Claude", "https://status.claude.com/", feed="https://status.claude.com/history.rss", semImagem=True, teto=6),
    Fonte("Status OpenAI", "https://status.openai.com/", feed="https://status.openai.com/feed.rss", semImagem=True, teto=6),
    # Releases: onde a versão nasce. Só versões estáveis (as noturnas e alfas ficam de fora).
    Fonte("Claude Code", GH.format("anthropics/claude-code"), feed=GH.format("anthropics/claude-code") + ".atom",
          filtro=r"/tag/v\d+\.\d+\.\d+$", semImagem=True, teto=3),
    Fonte("Codex CLI", GH.format("openai/codex"), feed=GH.format("openai/codex") + ".atom",
          filtro=r"/tag/rust-v\d+\.\d+\.\d+$", semImagem=True, teto=3),
    Fonte("Gemini CLI", GH.format("google-gemini/gemini-cli"), feed=GH.format("google-gemini/gemini-cli") + ".atom",
          filtro=r"/tag/v\d+\.\d+\.\d+$", semImagem=True, teto=3),
    # Imprensa consolidada e análise independente (nível 3). Só quem deixa agente de LLM ler.
    Fonte("TechCrunch", "https://techcrunch.com/category/artificial-intelligence/",
          feed="https://techcrunch.com/category/artificial-intelligence/feed/", nivel=3, teto=10),
    Fonte("MIT Technology Review", "https://www.technologyreview.com/topic/artificial-intelligence/",
          feed="https://www.technologyreview.com/topic/artificial-intelligence/feed", nivel=3, teto=8),
    Fonte("InfoQ", "https://www.infoq.com/ai-ml-data-eng/", feed="https://feed.infoq.com/ai-ml-data-eng/", nivel=3, teto=8),
    Fonte("The Register", "https://www.theregister.com/software/ai_ml/",
          feed="https://www.theregister.com/software/ai_ml/headlines.atom", nivel=3, teto=6),
    Fonte("Simon Willison", "https://simonwillison.net/", feed="https://simonwillison.net/atom/everything/", nivel=3, teto=6),
    Fonte("Latent Space", "https://www.latent.space/", feed="https://www.latent.space/feed", nivel=3, teto=6),
    Fonte("Interconnects", "https://www.interconnects.ai/", feed="https://www.interconnects.ai/feed", nivel=3),
    Fonte("Import AI", "https://jack-clark.net/", feed="https://jack-clark.net/feed/", nivel=3),
    # Brasil.
    Fonte("Exame", "https://exame.com/inteligencia-artificial/", padrao=r"/inteligencia-artificial/[a-z0-9-]{20,}", nivel=3, teto=6),
    Fonte("Canaltech", "https://canaltech.com.br/inteligencia-artificial/", feed="https://feeds2.feedburner.com/canaltechbr",
          filtro=r"/inteligencia-artificial/", nivel=3, teto=6),
    # Mercado e dados.
    Fonte("Crunchbase News", "https://news.crunchbase.com/sections/ai/", feed="https://news.crunchbase.com/sections/ai/feed/", nivel=4),
    Fonte("Epoch AI", "https://epoch.ai/blog", feed="https://epoch.ai/atom.xml", nivel=4, teto=6),
    Fonte("SemiAnalysis", "https://newsletter.semianalysis.com/", feed="https://newsletter.semianalysis.com/feed", nivel=4),
    # Descoberta: a página do HF Papers é montada no navegador, a API não.
    Fonte("Hugging Face Papers", "https://huggingface.co/papers", api="hf-papers", nivel=5, teto=8),
]

# Agentes de LLM cujo acesso o robots.txt da fonte precisa permitir. Matéria que o agente não
# pode ler, o Attlas não pode resumir (decisão dos sócios, 16/12/2026).
AGENTES_LLM = ("Claude-User", "ChatGPT-User")
TEXTO_MAX = 4000


@dataclass
class Item:
    fonte: str
    nivel: int
    titulo: str
    link: str
    data: str | None = None
    resumo: str | None = None
    imagem: str | None = None
    imagemVerificada: bool = False
    orientacaoImagem: str | None = None
    # Entrada de changelog: não tem imagem própria, e a da página é a mesma para todas.
    semImagemPropria: bool = False
    # Texto da matéria, para a edição ser escrita sem voltar à rede (o sandbox não alcança a fonte).
    texto: str | None = None


@dataclass
class Relatorio:
    geradoEm: str
    janelaDias: int
    itens: list = field(default_factory=list)
    fontesComFalha: list = field(default_factory=list)
    resumoPorFonte: dict = field(default_factory=dict)
    descartadosPorRobots: list = field(default_factory=list)


def sessao() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    return s


def buscar(s: requests.Session, url: str) -> str:
    """
    Requisição simples primeiro. Se o site responder com desafio anti-bot (403/429),
    tenta de novo pelo Scrapling, que imita a impressão digital TLS de um navegador.
    """
    try:
        resposta = s.get(url, timeout=TIMEOUT)
        if resposta.status_code not in (403, 429):
            resposta.raise_for_status()
            return resposta.text
    except requests.RequestException:
        if _Scrapling is None:
            raise

    if _Scrapling is None:
        raise RuntimeError(f"desafio anti-bot em {url} e Scrapling indisponível")

    ultimo = None
    for identidade in IMPERSONACOES:
        try:
            pagina = _Scrapling.get(url, timeout=TIMEOUT, impersonate=identidade)
            if pagina.status < 400:
                return str(pagina.body)
            ultimo = f"HTTP {pagina.status} com {identidade}"
        except Exception as e:
            ultimo = f"{type(e).__name__} com {identidade}: {str(e)[:60]}"
    raise RuntimeError(f"bloqueado mesmo com impersonação ({ultimo})")


def parse_data(texto: str | None) -> str | None:
    """Normaliza datas de feed para AAAA-MM-DD. Formato desconhecido vira None, nunca um palpite."""
    if not texto:
        return None
    texto = texto.strip()
    for formato in ("%a, %d %b %Y %H:%M:%S %z", "%a, %d %b %Y %H:%M:%S %Z", "%Y-%m-%dT%H:%M:%S%z",
                    "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(texto.replace("GMT", "+0000"), formato).strftime("%Y-%m-%d")
        except ValueError:
            continue
    achado = re.search(r"(\d{4})-(\d{2})-(\d{2})", texto)
    return achado.group(0) if achado else None


def do_feed(s: requests.Session, fonte: Fonte) -> list[Item]:
    if not fonte.feed:
        return []
    raiz = ElementTree.fromstring(buscar(s, fonte.feed).encode("utf-8", "replace"))
    itens: list[Item] = []

    # RSS 2.0
    for no in raiz.iter("item"):
        titulo = (no.findtext("title") or "").strip()
        link = (no.findtext("link") or "").strip()
        if titulo and link:
            itens.append(Item(fonte.nome, fonte.nivel, titulo, link,
                              parse_data(no.findtext("pubDate")),
                              (no.findtext("description") or "").strip()[:400] or None))
    # Atom
    if not itens:
        ns = "{http://www.w3.org/2005/Atom}"
        for no in raiz.iter(f"{ns}entry"):
            titulo = (no.findtext(f"{ns}title") or "").strip()
            elo = no.find(f"{ns}link")
            link = elo.get("href", "") if elo is not None else ""
            if titulo and link:
                itens.append(Item(fonte.nome, fonte.nivel, titulo, link,
                                  parse_data(no.findtext(f"{ns}updated") or no.findtext(f"{ns}published")),
                                  (no.findtext(f"{ns}summary") or "").strip()[:400] or None))
    if fonte.filtro:
        itens = [i for i in itens if re.search(fonte.filtro, i.link)]
    return itens


def do_hf_papers(s: requests.Session, fonte: Fonte) -> list[Item]:
    """Daily Papers do Hugging Face pela API JSON, dos mais votados aos menos."""
    dados = json.loads(buscar(s, "https://huggingface.co/api/daily_papers"))
    dados.sort(key=lambda d: (d.get("paper") or {}).get("upvotes", 0), reverse=True)
    itens: list[Item] = []
    for d in dados:
        paper = d.get("paper") or {}
        if not paper.get("id") or not paper.get("title"):
            continue
        resumo = " ".join((paper.get("summary") or "").split())
        itens.append(Item(fonte.nome, fonte.nivel, " ".join(paper["title"].split()),
                          f"https://huggingface.co/papers/{paper['id']}",
                          parse_data(d.get("publishedAt") or paper.get("publishedAt")),
                          resumo[:400] or None, texto=resumo[:TEXTO_MAX] or None))
    return itens


def do_html(s: requests.Session, fonte: Fonte) -> list[Item]:
    sopa = BeautifulSoup(buscar(s, fonte.pagina), "html.parser")
    base = f"{urlparse(fonte.pagina).scheme}://{urlparse(fonte.pagina).netloc}"
    vistos: set[str] = set()
    itens: list[Item] = []
    for a in sopa.find_all("a", href=True):
        href = urljoin(base, a["href"].split("#")[0])
        titulo = " ".join(a.get_text(" ", strip=True).split())
        if len(titulo) < 25 or href in vistos:
            continue
        if fonte.padrao and not re.search(fonte.padrao, href):
            continue
        if urlparse(href).netloc != urlparse(fonte.pagina).netloc:
            continue
        vistos.add(href)
        itens.append(Item(fonte.nome, fonte.nivel, titulo, href))
    return itens


MESES_EN = {"January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6,
            "July": 7, "August": 8, "September": 9, "October": 10, "November": 11, "December": 12}
NOMES_MES = {n: m for m, n in MESES_EN.items()}
RE_DATA_EN = re.compile(r"(" + "|".join(MESES_EN) + r")\s+(\d{1,2}),\s+(20\d{2})")
RE_DATA_ISO = re.compile(r"\b(20\d{2})-(\d{2})-(\d{2})\b")


def data_de_titulo(texto: str) -> tuple[int, int, int] | None:
    """Data de um título de changelog: 'December 15, 2026' ou '2026-12-15' (DeepSeek usa a segunda)."""
    achado = RE_DATA_EN.search(texto)
    if achado:
        return int(achado.group(3)), MESES_EN[achado.group(1)], int(achado.group(2))
    achado = RE_DATA_ISO.search(texto)
    if achado and 1 <= int(achado.group(2)) <= 12:
        return int(achado.group(1)), int(achado.group(2)), int(achado.group(3))
    return None


def titulo_changelog(fonte: Fonte, ano: int, mes: int, dia: int) -> str:
    return f"{fonte.nome} — {NOMES_MES[mes]} {dia}, {ano}"


RE_MES_ANO = re.compile(r"^(" + "|".join(MESES_EN) + r"),?\s+(20\d{2})$")
RE_MES_CURTO = re.compile(r"^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+(\d{1,2})$")
MESES_CURTOS = {n[:3]: m for n, m in MESES_EN.items()}


def do_changelog_markdown(s: requests.Session, fonte: Fonte) -> list[Item]:
    """
    Lê a versão Markdown do changelog. Cada título (##, ### ou ####) com data abre uma entrada,
    que vai até o próximo título do mesmo nível ou acima. Dois formatos de data:
      - completo no título: '## December 15, 2026' (Claude, Gemini) ou '## 2026-12-14';
      - mês no título de cima e dia embaixo: '## December, 2026' › '### Dec 11' (OpenAI).
    Entradas do mesmo dia viram um item só, como na leitura do HTML.
    """
    linhas = buscar(s, fonte.markdown).splitlines()
    titulos = [(n, len(m.group(1)), m.group(2)) for n, l in enumerate(linhas)
               if (m := re.match(r"^(#{2,4})\s+(.+?)\s*$", l))]
    por_dia: dict[str, Item] = {}
    ano_corrente: int | None = None
    for i, (n, nivel, texto) in enumerate(titulos):
        ancora = re.search(r"\{#([^}]+)\}", texto)
        texto_limpo = re.sub(r"\s*\{#[^}]+\}", "", texto).strip()
        if (mes_ano := RE_MES_ANO.match(texto_limpo)):
            ano_corrente = int(mes_ano.group(2))
            continue
        data = data_de_titulo(texto_limpo)
        # Só se aponta para uma âncora que a página de fato tem: a explícita, ou o título completo.
        slug = ancora.group(1) if ancora else re.sub(r"[^a-z0-9]+", "-", texto_limpo.lower()).strip("-") if data else None
        if not data and ano_corrente and (curto := RE_MES_CURTO.match(texto_limpo)):
            data = (ano_corrente, MESES_CURTOS[curto.group(1)[:3]], int(curto.group(2)))
        if not data:
            continue
        fim = next((m for m, nv, _ in titulos[i + 1:] if nv <= nivel), len(linhas))
        corpo = " ".join(l.strip() for l in linhas[n + 1:fim] if l.strip() and not l.startswith("<"))
        # Link markdown vira só o texto; ênfase e código perdem a marcação.
        corpo = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", corpo)
        corpo = re.sub(r"[*_`]{1,3}", "", corpo).strip()
        if not corpo:
            continue
        ano, mes, dia = data
        chave = f"{ano}-{mes:02d}-{dia:02d}"
        if chave in por_dia:
            anterior = por_dia[chave]
            anterior.texto = f"{anterior.texto} · {corpo}"[:TEXTO_MAX]
            anterior.resumo = anterior.texto[:900]
            continue
        por_dia[chave] = Item(fonte.nome, fonte.nivel, titulo_changelog(fonte, ano, mes, dia),
                              f"{fonte.pagina}#{slug}" if slug else fonte.pagina, chave, corpo[:900],
                              semImagemPropria=True, texto=corpo[:TEXTO_MAX])
    return list(por_dia.values())


def do_changelog(s: requests.Session, fonte: Fonte) -> list[Item]:
    """
    Changelog não tem uma página por matéria: as entradas datadas moram na própria
    página, como títulos seguidos do texto. Cada entrada vira um item, com âncora
    própria quando existe, para o link levar direto ao trecho certo.
    """
    if fonte.markdown:
        try:
            itens = do_changelog_markdown(s, fonte)
            if itens:
                return itens
        except Exception as e:
            print(f"  aviso   {fonte.nome}: Markdown falhou ({type(e).__name__}), tentando o HTML", file=sys.stderr)

    sopa = BeautifulSoup(buscar(s, fonte.pagina), "html.parser")
    itens: list[Item] = []

    for titulo_no in sopa.find_all(["h2", "h3"]):
        texto = titulo_no.get_text(" ", strip=True)
        achado = data_de_titulo(texto)
        if not achado:
            continue
        ano, mes, dia = achado
        data = f"{ano}-{mes:02d}-{dia:02d}"

        # A entrada vai até o próximo título do mesmo nível ou acima. Subtítulos fazem parte dela:
        # a DeepSeek põe a data no h2 e cada novidade num h3 logo abaixo.
        nivel = int(titulo_no.name[1])
        corpo: list[str] = []
        for irmao in titulo_no.find_next_siblings():
            if irmao.name in [f"h{n}" for n in range(1, nivel + 1)]:
                break
            trecho = irmao.get_text(" ", strip=True)
            if trecho:
                corpo.append(trecho)
            if sum(len(c) for c in corpo) > TEXTO_MAX:
                break

        ancora = titulo_no.get("id") or (titulo_no.find("a", href=True) or {}).get("href", "")
        link = fonte.pagina + (ancora if str(ancora).startswith("#") else f"#{ancora}" if ancora else "")
        resumo = " ".join(corpo)[:900] or None
        if resumo:
            itens.append(Item(fonte.nome, fonte.nivel, titulo_changelog(fonte, ano, mes, dia),
                              link, data, resumo, semImagemPropria=True, texto=" ".join(corpo)[:TEXTO_MAX]))
    return itens


_ROBOTS: dict[str, RobotFileParser | None] = {}


def robots_permite(s: requests.Session, url: str) -> bool:
    """O robots.txt do site deixa os agentes de LLM lerem esta URL? Sem robots legível, deixa."""
    partes = urlparse(url)
    host = f"{partes.scheme}://{partes.netloc}"
    if host not in _ROBOTS:
        _ROBOTS[host] = None
        try:
            r = s.get(f"{host}/robots.txt", timeout=TIMEOUT)
            if r.ok:
                rp = RobotFileParser()
                rp.parse(r.text.splitlines())
                _ROBOTS[host] = rp
        except requests.RequestException:
            pass
    rp = _ROBOTS[host]
    return rp is None or all(rp.can_fetch(agente, url) for agente in AGENTES_LLM)


def texto_da_materia(sopa: BeautifulSoup) -> str | None:
    """Parágrafos do corpo da matéria, sem menu, rodapé nem script."""
    for tag in sopa(["script", "style", "noscript", "nav", "footer", "header", "aside", "form", "svg"]):
        tag.decompose()
    raiz = sopa.find("article") or sopa.find("main") or sopa.body
    if raiz is None:
        return None
    blocos = [" ".join(no.get_text(" ", strip=True).split()) for no in raiz.find_all(["p", "li", "h2", "h3", "pre"])]
    texto = "\n".join(b for b in blocos if len(b) > 1)
    return texto[:TEXTO_MAX] or None


def enriquecer(s: requests.Session, item: Item) -> None:
    """Abre a matéria para pegar og:image, resumo, data e texto. Falha aqui não descarta o item."""
    # Entrada de changelog já traz o texto e não tem foto própria: nada a buscar.
    if item.semImagemPropria and item.texto:
        return
    try:
        html = buscar(s, item.link)
    except Exception:
        return
    sopa = BeautifulSoup(html, "html.parser")

    def meta(*nomes: str) -> str | None:
        for nome in nomes:
            no = sopa.find("meta", property=nome) or sopa.find("meta", attrs={"name": nome})
            if no and no.get("content"):
                return no["content"].strip()
        return None

    item.resumo = item.resumo or (meta("og:description", "description") or None)
    item.data = item.data or parse_data(meta("article:published_time", "datePublished", "date"))
    imagem = meta("og:image", "twitter:image")
    largura, altura = meta("og:image:width"), meta("og:image:height")
    item.texto = item.texto or texto_da_materia(sopa)

    # A og:image de uma página de changelog ilustra a página inteira. Usá-la por entrada
    # encheria a edição com a mesma figura repetida — melhor nenhuma imagem que essa.
    if item.semImagemPropria:
        return

    if not imagem:
        return
    imagem = urljoin(item.link, imagem)
    # Só entra imagem que responde como imagem de verdade. Sem isso, o portal quebra em produção.
    try:
        cabeca = s.head(imagem, timeout=TIMEOUT, allow_redirects=True)
        if cabeca.status_code >= 400 or not cabeca.headers.get("content-type", "").startswith("image/"):
            cabeca = s.get(imagem, timeout=TIMEOUT, stream=True)
            if cabeca.status_code >= 400 or not cabeca.headers.get("content-type", "").startswith("image/"):
                return
        item.imagem = imagem
        item.imagemVerificada = True
        if largura and altura and largura.isdigit() and altura.isdigit():
            proporcao = int(largura) / int(altura)
            item.orientacaoImagem = "horizontal" if proporcao > 1.15 else "vertical" if proporcao < 0.85 else "quadrada"
        else:
            item.orientacaoImagem = "horizontal"
    except Exception:
        return


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dias", type=int, default=10, help="janela de recência em dias")
    ap.add_argument("--por-fonte", type=int, default=12, help="teto de matérias enriquecidas por fonte")
    args = ap.parse_args()

    s = sessao()
    corte = (datetime.now(timezone.utc) - timedelta(days=args.dias)).strftime("%Y-%m-%d")
    relatorio = Relatorio(geradoEm=datetime.now(timezone.utc).isoformat(timespec="seconds"), janelaDias=args.dias)

    for fonte in FONTES:
        itens: list[Item] = []
        erros: list[str] = []
        estrategias = [("changelog", do_changelog)] if fonte.changelog else []
        estrategias += [("api", do_hf_papers)] if fonte.api == "hf-papers" else [("feed", do_feed)]
        # Varredura genérica só com padrão de URL: sem ele, num changelog, ela recolhe o menu
        # da documentação ("Overview", "Models"...) como se fosse notícia. Melhor falhar à vista.
        if fonte.padrao or not fonte.changelog:
            estrategias += [("html", do_html)]
        for estrategia, funcao in estrategias:
            try:
                itens = funcao(s, fonte)
                if itens:
                    break
            except Exception as e:
                erros.append(f"{estrategia}: {type(e).__name__}: {str(e)[:120]}")

        if not itens:
            relatorio.fontesComFalha.append({"fonte": fonte.nome, "pagina": fonte.pagina, "erros": erros})
            relatorio.resumoPorFonte[fonte.nome] = 0
            print(f"  FALHA   {fonte.nome}: {'; '.join(erros) or 'nenhum item encontrado'}", file=sys.stderr)
            continue

        for item in itens:
            item.semImagemPropria = item.semImagemPropria or fonte.semImagem

        # Sem data, mantém: muita listagem não datada é justamente o changelog mais novo.
        recentes = [i for i in itens if i.data is None or i.data >= corte]
        # Matéria que agente de LLM não pode ler não entra: não haveria como resumi-la.
        barrados = [i for i in recentes if not robots_permite(s, i.link)]
        relatorio.descartadosPorRobots += [{"fonte": i.fonte, "link": i.link} for i in barrados]
        recentes = [i for i in recentes if i not in barrados][: min(args.por_fonte, fonte.teto or args.por_fonte)]
        for item in recentes:
            enriquecer(s, item)
        recentes = [i for i in recentes if i.data is None or i.data >= corte]

        relatorio.itens.extend(recentes)
        relatorio.resumoPorFonte[fonte.nome] = len(recentes)
        com_foto = sum(1 for i in recentes if i.imagemVerificada)
        com_texto = sum(1 for i in recentes if i.texto and len(i.texto) > 600)
        print(f"  ok      {fonte.nome}: {len(recentes)} itens, {com_foto} com imagem verificada, "
              f"{com_texto} com texto, {len(barrados)} barrados pelo robots.txt")

    relatorio.itens.sort(key=lambda i: (i.data or "0000-00-00"), reverse=True)
    dados = asdict(relatorio)
    dados["itens"] = [asdict(i) if not isinstance(i, dict) else i for i in relatorio.itens]

    SAIDA.mkdir(parents=True, exist_ok=True)
    hoje = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for destino in (SAIDA / f"coleta-{hoje}.json", SAIDA / "coleta-recente.json"):
        destino.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    total = len(relatorio.itens)
    com_foto = sum(1 for i in relatorio.itens if i.imagemVerificada)
    print(f"\nColetados {total} itens de {len(FONTES) - len(relatorio.fontesComFalha)} fontes "
          f"({com_foto} com imagem verificada). Falharam {len(relatorio.fontesComFalha)}. "
          f"Descartados pelo robots.txt: {len(relatorio.descartadosPorRobots)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
