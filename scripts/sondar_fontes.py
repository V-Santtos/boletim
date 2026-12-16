#!/usr/bin/env python3
"""
Sonda fontes candidatas do Attlas: abre de verdade cada uma e mede se um coletor
automático (ou um LLM com ferramenta de leitura de página) consegue usá-la.

Para cada fonte:
  1. a página da listagem responde? (com o mesmo User-Agent do coletor)
  2. existe feed RSS/Atom? (o informado ou o anunciado no <link rel="alternate">)
  3. o feed tem itens recentes? (mais novo, quantos nos últimos 30 dias)
  4. a matéria mais recente abre e traz o texto no HTML (não montado no cliente)?
  5. tem og:image?
  6. o robots.txt deixa os agentes de LLM lerem a matéria (Claude-User, ChatGPT-User)?

Não muda nada no coletor. O resultado orienta a decisão dos sócios sobre quais
fontes entram em scripts/coletar_fontes.py.

Uso:
    python scripts/sondar_fontes.py [--saida docs/memoria-editorial/sondagem-fontes.json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, asdict, field
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree

import requests
from bs4 import BeautifulSoup

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"
TIMEOUT = 25
AGENTES_LLM = ("Claude-User", "ChatGPT-User")

# (nome, categoria, página, feed ou None para autodescoberta)
# Categorias: oficial = onde a notícia nasce; imprensa = jornalismo consolidado;
# analise = especialista independente; mercado = dados e capital; pesquisa; comunidade; brasil.
CANDIDATAS = [
    # ── Já no coletor: reconferir as que falharam na coleta de 15/12 ─────────────
    ("Claude (blog)", "atual", "https://claude.com/resources/articles", "https://claude.com/resources/articles/rss.xml"),
    ("Anthropic News", "atual", "https://www.anthropic.com/news", None),
    ("Anthropic Engineering", "oficial", "https://www.anthropic.com/engineering", None),
    ("Google DeepMind", "atual", "https://deepmind.google/blog/", "https://deepmind.google/blog/rss.xml"),
    ("Sequoia", "atual", "https://www.sequoiacap.com/stories/", "https://www.sequoiacap.com/feed/"),
    ("Status — Claude", "atual", "https://status.claude.com/", "https://status.claude.com/history.rss"),
    ("Status — OpenAI", "atual", "https://status.openai.com/", "https://status.openai.com/feed.rss"),
    ("Boris Cherny (blog)", "atual", "https://borischerny.com/", None),
    ("Qwen (blog)", "oficial", "https://qwenlm.github.io/blog/", "https://qwenlm.github.io/blog/index.xml"),
    ("Z.ai — release notes", "oficial", "https://docs.z.ai/release-notes/new-released", None),
    ("OpenAI Developers changelog", "atual", "https://developers.openai.com/changelog/", None),
    ("Gemini API changelog", "atual", "https://ai.google.dev/gemini-api/docs/changelog", None),
    ("OpenAI News", "atual", "https://openai.com/news/", "https://openai.com/news/rss.xml"),
    ("Sam Altman (blog)", "atual", "https://blog.samaltman.com/", "https://blog.samaltman.com/posts.atom"),
    ("Andrej Karpathy (blog)", "atual", "https://karpathy.bearblog.dev/", None),

    # ── Oficial: laboratórios e empresas ──────────────────────────────────────────
    ("Hugging Face Blog", "oficial", "https://huggingface.co/blog", "https://huggingface.co/blog/feed.xml"),
    ("Mistral AI News", "oficial", "https://mistral.ai/news", None),
    ("Meta AI Blog", "oficial", "https://ai.meta.com/blog/", None),
    ("Meta Newsroom", "oficial", "https://about.fb.com/news/", "https://about.fb.com/feed/"),
    ("Engineering at Meta", "oficial", "https://engineering.fb.com/", "https://engineering.fb.com/feed/"),
    ("Microsoft Source (IA)", "oficial", "https://news.microsoft.com/source/topics/ai/", "https://news.microsoft.com/source/topics/ai/feed/"),
    ("Microsoft Research Blog", "oficial", "https://www.microsoft.com/en-us/research/blog/", "https://www.microsoft.com/en-us/research/feed/"),
    ("NVIDIA Newsroom", "oficial", "https://nvidianews.nvidia.com/", "https://nvidianews.nvidia.com/releases.xml"),
    ("NVIDIA Blog", "oficial", "https://blogs.nvidia.com/", "https://blogs.nvidia.com/feed/"),
    ("NVIDIA Technical Blog", "oficial", "https://developer.nvidia.com/blog/", "https://developer.nvidia.com/blog/feed"),
    ("AWS Machine Learning Blog", "oficial", "https://aws.amazon.com/blogs/machine-learning/", "https://aws.amazon.com/blogs/machine-learning/feed/"),
    ("AWS What's New", "oficial", "https://aws.amazon.com/new/", "https://aws.amazon.com/about-aws/whats-new/recent/feed/"),
    ("Apple Machine Learning Research", "oficial", "https://machinelearning.apple.com/", "https://machinelearning.apple.com/rss.xml"),
    ("Apple Newsroom", "oficial", "https://www.apple.com/newsroom/", "https://www.apple.com/newsroom/rss-feed.rss"),
    ("Google Developers Blog", "oficial", "https://developers.googleblog.com/", "https://developers.googleblog.com/rss/"),
    ("Google Research Blog", "oficial", "https://research.google/blog/", "https://research.google/blog/rss/"),
    ("Chrome for Developers", "oficial", "https://developer.chrome.com/blog", "https://developer.chrome.com/static/blog/feed.xml"),
    ("GitHub Blog — IA & ML", "oficial", "https://github.blog/ai-and-ml/", "https://github.blog/ai-and-ml/feed/"),
    ("GitHub Changelog", "oficial", "https://github.blog/changelog/", "https://github.blog/changelog/feed/"),
    ("Vercel Blog", "oficial", "https://vercel.com/blog", "https://vercel.com/atom"),
    ("Vercel Changelog", "oficial", "https://vercel.com/changelog", None),
    ("Cloudflare Blog", "oficial", "https://blog.cloudflare.com/", "https://blog.cloudflare.com/rss/"),
    ("Figma Blog", "oficial", "https://www.figma.com/blog/", None),
    ("xAI News", "oficial", "https://x.ai/news", None),
    ("Cohere Blog", "oficial", "https://cohere.com/blog", None),
    ("DeepSeek API — novidades", "oficial", "https://api-docs.deepseek.com/updates", None),
    ("Perplexity Blog", "oficial", "https://www.perplexity.ai/hub", None),
    ("Cursor Changelog", "oficial", "https://cursor.com/changelog", None),
    ("Cursor Blog", "oficial", "https://cursor.com/blog", None),
    ("Ollama Blog", "oficial", "https://ollama.com/blog", None),
    ("Model Context Protocol Blog", "oficial", "https://blog.modelcontextprotocol.io/", None),
    ("LangChain Blog", "oficial", "https://blog.langchain.com/", "https://blog.langchain.com/rss/"),
    ("n8n Blog", "oficial", "https://blog.n8n.io/", "https://blog.n8n.io/rss/"),
    ("Zapier Blog", "oficial", "https://zapier.com/blog/", "https://zapier.com/blog/feeds/latest/"),

    # ── Oficial: releases no GitHub (sempre acessível, é onde a versão nasce) ──────
    ("Release — vLLM", "oficial", "https://github.com/vllm-project/vllm/releases", "https://github.com/vllm-project/vllm/releases.atom"),
    ("Release — Transformers", "oficial", "https://github.com/huggingface/transformers/releases", "https://github.com/huggingface/transformers/releases.atom"),
    ("Release — Ollama", "oficial", "https://github.com/ollama/ollama/releases", "https://github.com/ollama/ollama/releases.atom"),
    ("Release — MCP spec", "oficial", "https://github.com/modelcontextprotocol/modelcontextprotocol/releases", "https://github.com/modelcontextprotocol/modelcontextprotocol/releases.atom"),
    ("Release — Claude Code", "oficial", "https://github.com/anthropics/claude-code/releases", "https://github.com/anthropics/claude-code/releases.atom"),
    ("Release — OpenAI Codex CLI", "oficial", "https://github.com/openai/codex/releases", "https://github.com/openai/codex/releases.atom"),
    ("Release — Gemini CLI", "oficial", "https://github.com/google-gemini/gemini-cli/releases", "https://github.com/google-gemini/gemini-cli/releases.atom"),

    # ── Oficial: regulação ────────────────────────────────────────────────────────
    ("FTC — comunicados", "oficial", "https://www.ftc.gov/news-events/news/press-releases", "https://www.ftc.gov/feeds/press-release.xml"),
    ("Comissão Europeia — estratégia digital", "oficial", "https://digital-strategy.ec.europa.eu/en/news", None),
    ("NIST — IA", "oficial", "https://www.nist.gov/artificial-intelligence", "https://www.nist.gov/news-events/artificial-intelligence/rss.xml"),

    # ── Imprensa consolidada (EUA/Reino Unido) ────────────────────────────────────
    ("TechCrunch — IA", "imprensa", "https://techcrunch.com/category/artificial-intelligence/", "https://techcrunch.com/category/artificial-intelligence/feed/"),
    ("The Verge — IA", "imprensa", "https://www.theverge.com/ai-artificial-intelligence", "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml"),
    ("Ars Technica — IA", "imprensa", "https://arstechnica.com/ai/", "https://arstechnica.com/ai/feed/"),
    ("VentureBeat — IA", "imprensa", "https://venturebeat.com/category/ai/", "https://venturebeat.com/category/ai/feed/"),
    ("MIT Technology Review — IA", "imprensa", "https://www.technologyreview.com/topic/artificial-intelligence/", "https://www.technologyreview.com/topic/artificial-intelligence/feed"),
    ("Wired — IA", "imprensa", "https://www.wired.com/tag/artificial-intelligence/", "https://www.wired.com/feed/tag/ai/latest/rss"),
    ("IEEE Spectrum — IA", "imprensa", "https://spectrum.ieee.org/topic/artificial-intelligence/", "https://spectrum.ieee.org/feeds/topic/artificial-intelligence.rss"),
    ("The Register — IA/ML", "imprensa", "https://www.theregister.com/software/ai_ml/", "https://www.theregister.com/software/ai_ml/headlines.atom"),
    ("InfoQ — IA, ML e dados", "imprensa", "https://www.infoq.com/ai-ml-data-eng/", "https://feed.infoq.com/ai-ml-data-eng/"),
    ("SiliconANGLE — IA", "imprensa", "https://siliconangle.com/category/ai/", "https://siliconangle.com/category/ai/feed/"),
    ("Reuters — IA", "imprensa", "https://www.reuters.com/technology/artificial-intelligence/", None),
    ("CNBC — Tecnologia", "imprensa", "https://www.cnbc.com/technology/", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=19854910"),
    ("AP News — IA", "imprensa", "https://apnews.com/hub/artificial-intelligence", None),
    ("New York Times — Tecnologia", "imprensa", "https://www.nytimes.com/section/technology", "https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml"),
    ("Bloomberg — Tecnologia", "imprensa", "https://www.bloomberg.com/technology", "https://feeds.bloomberg.com/technology/news.rss"),
    ("Fortune — IA", "imprensa", "https://fortune.com/section/artificial-intelligence/", "https://fortune.com/section/artificial-intelligence/feed/"),
    ("The Information", "imprensa", "https://www.theinformation.com/", "https://www.theinformation.com/feed"),
    ("Axios — IA", "imprensa", "https://www.axios.com/technology/automation-and-ai", None),
    ("The New Stack — IA", "imprensa", "https://thenewstack.io/ai/", "https://thenewstack.io/feed/"),

    # ── Mercado e dados ───────────────────────────────────────────────────────────
    ("Crunchbase News — IA", "mercado", "https://news.crunchbase.com/sections/ai/", "https://news.crunchbase.com/sections/ai/feed/"),
    ("CB Insights — Research", "mercado", "https://www.cbinsights.com/research/", None),
    ("Epoch AI", "mercado", "https://epoch.ai/blog", None),
    ("Stanford HAI — notícias", "mercado", "https://hai.stanford.edu/news", None),
    ("SemiAnalysis", "mercado", "https://newsletter.semianalysis.com/", "https://newsletter.semianalysis.com/feed"),
    ("Menlo Ventures — IA", "mercado", "https://menlovc.com/perspective/", None),

    # ── Análise independente ──────────────────────────────────────────────────────
    ("Simon Willison", "analise", "https://simonwillison.net/", "https://simonwillison.net/atom/everything/"),
    ("Latent Space", "analise", "https://www.latent.space/", "https://www.latent.space/feed"),
    ("Interconnects (Nathan Lambert)", "analise", "https://www.interconnects.ai/", "https://www.interconnects.ai/feed"),
    ("Import AI (Jack Clark)", "analise", "https://jack-clark.net/", "https://jack-clark.net/feed/"),
    ("One Useful Thing (Ethan Mollick)", "analise", "https://www.oneusefulthing.org/", "https://www.oneusefulthing.org/feed"),
    ("The Batch (DeepLearning.AI)", "analise", "https://www.deeplearning.ai/the-batch/", None),
    ("Ahead of AI (Sebastian Raschka)", "analise", "https://magazine.sebastianraschka.com/", "https://magazine.sebastianraschka.com/feed"),
    ("Understanding AI (Timothy B. Lee)", "analise", "https://www.understandingai.org/", "https://www.understandingai.org/feed"),
    ("Ben Thompson — Stratechery", "analise", "https://stratechery.com/", "https://stratechery.com/feed/"),

    # ── Pesquisa e comunidade ─────────────────────────────────────────────────────
    ("arXiv — cs.AI", "pesquisa", "https://arxiv.org/list/cs.AI/recent", "https://rss.arxiv.org/rss/cs.AI"),
    ("Hugging Face Papers", "pesquisa", "https://huggingface.co/papers", None),
    ("LMArena — blog", "pesquisa", "https://news.lmarena.ai/", None),
    ("Artificial Analysis", "pesquisa", "https://artificialanalysis.ai/", None),
    ("Lobsters — tag ai", "comunidade", "https://lobste.rs/t/ai", "https://lobste.rs/t/ai.rss"),
    ("Reddit — r/LocalLLaMA", "comunidade", "https://www.reddit.com/r/LocalLLaMA/", "https://www.reddit.com/r/LocalLLaMA/.rss"),

    # ── Brasil ────────────────────────────────────────────────────────────────────
    ("Tecnoblog", "brasil", "https://tecnoblog.net/", "https://tecnoblog.net/feed/"),
    ("Canaltech — IA", "brasil", "https://canaltech.com.br/inteligencia-artificial/", "https://canaltech.com.br/rss/inteligencia-artificial/"),
    ("Exame — IA", "brasil", "https://exame.com/inteligencia-artificial/", "https://exame.com/inteligencia-artificial/feed/"),
    ("Olhar Digital", "brasil", "https://olhardigital.com.br/", "https://olhardigital.com.br/feed/"),
    ("Folha — Tec", "brasil", "https://www1.folha.uol.com.br/tec/", "https://feeds.folha.uol.com.br/tec/rss091.xml"),
    ("Núcleo Jornalismo", "brasil", "https://nucleo.jor.br/", "https://nucleo.jor.br/feed/"),
    ("Convergência Digital", "brasil", "https://convergenciadigital.com.br/", "https://convergenciadigital.com.br/feed/"),
]


@dataclass
class Resultado:
    nome: str
    categoria: str
    pagina: str
    paginaStatus: int | str | None = None
    paginaPalavras: int = 0
    feed: str | None = None
    feedStatus: int | str | None = None
    feedItens: int = 0
    itensUltimos30Dias: int = 0
    maisRecente: str | None = None
    materiaTeste: str | None = None
    materiaStatus: int | str | None = None
    materiaPalavras: int = 0
    ogImage: bool = False
    robotsBloqueia: list = field(default_factory=list)
    veredito: str = ""
    observacoes: list = field(default_factory=list)


def get(s: requests.Session, url: str) -> requests.Response | str:
    try:
        return s.get(url, timeout=TIMEOUT, allow_redirects=True)
    except requests.RequestException as e:
        return f"{type(e).__name__}"


def palavras_do_texto(html: str) -> int:
    """Palavras em parágrafos visíveis: mede se o texto vem no HTML ou é montado no cliente."""
    sopa = BeautifulSoup(html, "html.parser")
    for tag in sopa(["script", "style", "noscript", "nav", "footer", "header", "svg"]):
        tag.decompose()
    raiz = sopa.find("article") or sopa.find("main") or sopa.body or sopa
    texto = " ".join(p.get_text(" ", strip=True) for p in raiz.find_all(["p", "li", "h2", "h3"]))
    return len(texto.split())


def data_de(texto: str | None) -> datetime | None:
    if not texto:
        return None
    texto = texto.strip()
    try:
        d = parsedate_to_datetime(texto)
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        pass
    try:
        d = datetime.fromisoformat(texto.replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def ler_feed(xml: bytes) -> list[tuple[str | None, datetime | None]]:
    raiz = ElementTree.fromstring(xml)
    atom = "{http://www.w3.org/2005/Atom}"
    dc = "{http://purl.org/dc/elements/1.1/}"
    itens = []
    for item in raiz.iter("item"):
        link = (item.findtext("link") or "").strip() or None
        quando = item.findtext("pubDate") or item.findtext(f"{dc}date")
        itens.append((link, data_de(quando)))
    for entry in raiz.iter(f"{atom}entry"):
        link = None
        for l in entry.findall(f"{atom}link"):
            if l.get("rel", "alternate") == "alternate":
                link = l.get("href")
                break
        quando = entry.findtext(f"{atom}published") or entry.findtext(f"{atom}updated")
        itens.append((link, data_de(quando)))
    # RSS 1.0 (RDF), usado pelo arXiv
    rss1 = "{http://purl.org/rss/1.0/}"
    for item in raiz.iter(f"{rss1}item"):
        itens.append((item.findtext(f"{rss1}link"), data_de(item.findtext(f"{dc}date"))))
    return itens


def autodescobrir_feed(html: str, base: str) -> str | None:
    sopa = BeautifulSoup(html, "html.parser")
    for link in sopa.find_all("link", rel="alternate"):
        tipo = (link.get("type") or "").lower()
        if "rss" in tipo or "atom" in tipo:
            return urljoin(base, link.get("href"))
    return None


def robots_bloqueia(s: requests.Session, url: str) -> list[str]:
    partes = urlparse(url)
    r = get(s, f"{partes.scheme}://{partes.netloc}/robots.txt")
    if isinstance(r, str) or r.status_code >= 400:
        return []
    rp = RobotFileParser()
    rp.parse(r.text.splitlines())
    return [agente for agente in AGENTES_LLM if not rp.can_fetch(agente, url)]


def sondar(c: tuple) -> Resultado:
    nome, categoria, pagina, feed = c
    res = Resultado(nome=nome, categoria=categoria, pagina=pagina)
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})

    r = get(s, pagina)
    html_pagina = ""
    if isinstance(r, str):
        res.paginaStatus = r
    else:
        res.paginaStatus = r.status_code
        if r.ok:
            html_pagina = r.text
            res.paginaPalavras = palavras_do_texto(html_pagina)

    candidatos_feed = [f for f in (feed, autodescobrir_feed(html_pagina, pagina) if html_pagina else None) if f]
    itens: list = []
    for f in dict.fromkeys(candidatos_feed):
        rf = get(s, f)
        res.feed = f
        if isinstance(rf, str):
            res.feedStatus = rf
            continue
        res.feedStatus = rf.status_code
        if not rf.ok:
            continue
        try:
            itens = ler_feed(rf.content)
            break
        except ElementTree.ParseError:
            res.feedStatus = f"{rf.status_code} (não é XML)"

    agora = datetime.now(timezone.utc)
    if itens:
        res.feedItens = len(itens)
        datas = [d for _, d in itens if d]
        if datas:
            res.maisRecente = max(datas).date().isoformat()
            res.itensUltimos30Dias = sum(1 for d in datas if d >= agora - timedelta(days=30))
        ordenados = sorted(itens, key=lambda x: x[1] or datetime.min.replace(tzinfo=timezone.utc), reverse=True)
        res.materiaTeste = next((l for l, _ in ordenados if l), None)
    elif html_pagina:
        # Sem feed: pega o primeiro link interno da listagem que pareça matéria.
        sopa = BeautifulSoup(html_pagina, "html.parser")
        base = urlparse(pagina)
        for a in sopa.find_all("a", href=True):
            u = urljoin(pagina, a["href"])
            pu = urlparse(u)
            if pu.netloc == base.netloc and pu.path.startswith(base.path.rstrip("/") + "/") and len(pu.path) > len(base.path) + 8:
                res.materiaTeste = u
                break

    if res.materiaTeste:
        rm = get(s, res.materiaTeste)
        if isinstance(rm, str):
            res.materiaStatus = rm
        else:
            res.materiaStatus = rm.status_code
            if rm.ok:
                res.materiaPalavras = palavras_do_texto(rm.text)
                sopa = BeautifulSoup(rm.text, "html.parser")
                res.ogImage = bool(sopa.find("meta", attrs={"property": "og:image"}) or sopa.find("meta", attrs={"name": "og:image"}))
        res.robotsBloqueia = robots_bloqueia(s, res.materiaTeste)

    # Veredito
    pagina_ok = isinstance(res.paginaStatus, int) and res.paginaStatus < 400
    feed_ok = res.feedItens > 0
    materia_ok = isinstance(res.materiaStatus, int) and res.materiaStatus < 400 and res.materiaPalavras >= 250
    if not pagina_ok and not feed_ok:
        res.veredito = "bloqueada"
        res.observacoes.append(f"página respondeu {res.paginaStatus}")
    elif feed_ok and materia_ok:
        res.veredito = "pronta"
    elif feed_ok:
        res.veredito = "so-feed"
        res.observacoes.append("feed abre, mas a matéria não traz texto no HTML (paywall, bloqueio ou montada no cliente)")
    elif materia_ok:
        res.veredito = "sem-feed"
        res.observacoes.append("matéria abre com texto, mas não há feed: exige varredura do HTML")
    else:
        res.veredito = "fraca"
        res.observacoes.append("listagem abre, mas sem feed e sem matéria legível no HTML")
    if res.maisRecente and res.maisRecente < (agora - timedelta(days=60)).date().isoformat():
        res.observacoes.append("feed parado há mais de 60 dias")
    if res.robotsBloqueia:
        res.observacoes.append("robots.txt barra " + ", ".join(res.robotsBloqueia))
    return res


RE_DATA = re.compile(r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
                     r"\s+\d{1,2},\s+20\d{2}|20\d{2}-\d{2}-\d{2}")


def diagnosticar(url: str) -> None:
    """Mostra o que um cliente simples recebe de uma URL: serve para ajustar o parser do coletor."""
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    r = get(s, url)
    print(f"\n===== {url}")
    if isinstance(r, str):
        print(f"erro: {r}")
        return
    print(f"status {r.status_code} · final {r.url} · {r.headers.get('content-type')} · {len(r.content)} bytes")
    if not r.ok:
        return
    tipo = r.headers.get("content-type", "")
    if "markdown" in tipo or "text/plain" in tipo:
        linhas = r.text.splitlines()
        titulos = [l[:110] for l in linhas if l.startswith("#")]
        print(f"markdown: {len(linhas)} linhas, {len(titulos)} títulos")
        for l in titulos[:25]:
            print(f"  {l}")
        print("início:", " / ".join(l for l in linhas[:40] if l.strip())[:1500])
        return
    sopa = BeautifulSoup(r.text, "html.parser")
    for link in sopa.find_all("link", rel="alternate"):
        print(f"alternate: {link.get('type')} {link.get('href')}")
    print(f"palavras visíveis: {palavras_do_texto(r.text)}")
    for nivel in ("h1", "h2", "h3", "h4"):
        titulos = [t.get_text(" ", strip=True)[:90] for t in sopa.find_all(nivel)]
        if titulos:
            print(f"{nivel} ({len(titulos)}): {titulos[:8]}")
    datas = RE_DATA.findall(r.text)
    print(f"datas no HTML bruto ({len(datas)}): {list(dict.fromkeys(datas))[:10]}")
    for tag in sopa(["script", "style", "noscript"]):
        tag.decompose()
    print("texto:", " ".join(sopa.get_text(" ", strip=True).split())[:1200])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default="docs/memoria-editorial/sondagem-fontes.json")
    ap.add_argument("--diagnosticar", nargs="+", metavar="URL", help="só mostra o que cada URL entrega e sai")
    args = ap.parse_args()

    if args.diagnosticar:
        for url in args.diagnosticar:
            diagnosticar(url)
        return 0

    with ThreadPoolExecutor(max_workers=8) as ex:
        resultados = list(ex.map(sondar, CANDIDATAS))

    with open(args.saida, "w", encoding="utf-8") as f:
        json.dump({"geradoEm": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                   "resultados": [asdict(r) for r in resultados]}, f, ensure_ascii=False, indent=2)

    print("| Fonte | Cat. | Veredito | Página | Feed | 30d | Mais recente | Palavras | og:image | Obs. |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in resultados:
        print(f"| {r.nome} | {r.categoria} | **{r.veredito}** | {r.paginaStatus} | {r.feedStatus or '—'} ({r.feedItens}) "
              f"| {r.itensUltimos30Dias} | {r.maisRecente or '—'} | {r.materiaPalavras} | {'sim' if r.ogImage else 'não'} "
              f"| {'; '.join(r.observacoes)} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
