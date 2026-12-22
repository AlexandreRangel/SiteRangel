#!/usr/bin/env python3
"""Gera as versoes em ingles em /en/ a partir das paginas PT correspondentes.

Uso (na raiz do repositorio):  python3 scripts/build-en-pages.py

- Mantem o mesmo conteudo bilingue da pagina PT (o site alterna PT/EN por CSS/JS),
  mas a pagina /en/ inicia nativamente em ingles: <html lang="en"> + script que
  grava currentLanguage=en antes de main2.js.
- Adiciona <base href="../"> para que CSS, JS, imagens e links relativos continuem
  apontando para a raiz do site (zero 404 em /en/).
- Define canonical proprio (/en/...) e hreflang reciproco pt-BR / en / x-default,
  tambem nas paginas PT.
- Traduz <title>, meta description e metas Open Graph/Twitter de titulo e descricao.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://alexandrerangel.art.br/"

PAGES = [
    "index.html", "content.html", "tech.html", "bio.html", "imprensa.html",
    "pesadelo-colonial.html", "esculturas-quanticas.html", "earth-affection.html",
    "tecno-tarot.html", "entrecodigos.html", "sopa-primordial.html",
    "memorias-corrompidas.html", "corpo-orquestra.html",
]

# Textos em ingles tirados dos proprios textos EN do site (titulos das obras, bio, descricoes).
EN_META = {
    "index.html": (
        "Alexandre Rangel | computational art, video art and software art",
        "Portfolio of Alexandre Rangel, computational artist in Brasília: computational art, video art, software art, video mapping and experimental music."),
    "content.html": (
        "Works catalogue | Alexandre Rangel",
        "Catalogue of works by Alexandre Rangel: computational art, video art, software art, NFTs, video mapping, visual poetry and experimental music."),
    "tech.html": (
        "Methodology and Technologies | Alexandre Rangel",
        "Methodology and technologies of Alexandre Rangel: free software, Hydra, Sonic Pi, Strudel, ORCA, Blender, Processing and artificial intelligence."),
    "bio.html": (
        "About Alexandre Rangel | computational artist, PhD in Art and Technology",
        "Alexandre Rangel is a multimedia artist, researcher and software developer in Brasília, with a PhD in Art and Technology from UnB and creator of Quase-Cinema."),
    "imprensa.html": (
        "Press and Press Kit | Alexandre Rangel",
        "Press and Press Kit of Alexandre Rangel: short bio, CV (PDF), Lattes CV, contact, photos of works and press highlights."),
    "pesadelo-colonial.html": (
        "Colonial Nightmare (Pesadelo Colonial) | Alexandre Rangel",
        "Pesadelo Colonial (Colonial Nightmare), a work by Alexandre Rangel, computational artist based in Brasília."),
    "esculturas-quanticas.html": (
        "Quantum Sculptures (Esculturas Quânticas) | Alexandre Rangel",
        "Quantum Sculptures (Esculturas Quânticas): computational work by Alexandre Rangel that generates forms in real time, inspired by the link between particles."),
    "earth-affection.html": (
        "Earth Affection | Alexandre Rangel",
        "Earth Affection: bodies and organically mapped projections, by Alexandre Rangel, Joana Mostafa and Will Lopes."),
    "tecno-tarot.html": (
        "Tecno Tarot — an artist's tarot | Alexandre Rangel",
        "Tecno Tarot: an artist's tarot created by Alexandre Rangel. Free, offline app for iOS, Android, macOS and Windows, with 3D parallax cards, a daily card and endless ambient music."),
    "entrecodigos.html": (
        "Entrecódigos: imagination and reality in the age of AI | Alexandre Rangel",
        "Exhibition Entrecódigos: imaginação e realidade na era da IA, at Itaú Cultural, São Paulo. Alexandre Rangel takes part with the work Pesadelo Colonial."),
    "sopa-primordial.html": (
        "Primordial Soup (Sopa Primordial) | Alexandre Rangel",
        "Primordial Soup (Sopa Primordial) — work by Alexandre Rangel, computational artist based in Brasília. Computational art, video art and software art."),
    "memorias-corrompidas.html": (
        "Corrupted Memories (Memórias Corrompidas) | Alexandre Rangel",
        "Corrupted Memories (Memórias Corrompidas) — work by Alexandre Rangel, computational artist based in Brasília."),
    "corpo-orquestra.html": (
        "body-orchestra (corpo-orquestra) | Alexandre Rangel",
        "body-orchestra (corpo-orquestra) — work by Alexandre Rangel, computational artist based in Brasília. Computational art, video art and software art."),
}

MARK_START = "<!-- hreflang:start -->"
MARK_END = "<!-- hreflang:end -->"


def pt_url(page):
    return SITE if page == "index.html" else SITE + page


def en_url(page):
    return SITE + "en/" + ("" if page == "index.html" else page)


def hreflang_block(page, indent=""):
    return "\n".join([
        indent + MARK_START,
        indent + '<link rel="alternate" hreflang="pt-BR" href="%s" />' % pt_url(page),
        indent + '<link rel="alternate" hreflang="en" href="%s" />' % en_url(page),
        indent + '<link rel="alternate" hreflang="x-default" href="%s" />' % pt_url(page),
        indent + MARK_END,
    ])


def strip_block(s):
    return re.sub(r"[ \t]*" + re.escape(MARK_START) + r".*?" + re.escape(MARK_END) + r"\n?", "", s, flags=re.S)


def set_meta(s, attr, key, value):
    pat = re.compile(r'(<meta ' + attr + r'="' + re.escape(key) + r'" content=")[^"]*(")')
    return pat.sub(lambda m: m.group(1) + value.replace('"', "&quot;") + m.group(2), s)


def update_pt(page):
    p = os.path.join(ROOT, page)
    s = open(p, encoding="utf-8").read()
    s = strip_block(s)
    m = re.search(r'[ \t]*<link rel="canonical"[^>]*>\n', s)
    if not m:
        raise SystemExit("sem canonical: " + page)
    s = s[:m.end()] + hreflang_block(page) + "\n" + s[m.end():]
    open(p, "w", encoding="utf-8").write(s)


def build_en(page):
    s = open(os.path.join(ROOT, page), encoding="utf-8").read()
    s = strip_block(s)
    title, desc = EN_META[page]
    s = re.sub(r'<html lang="[^"]*"', '<html lang="en"', s, count=1)
    s = re.sub(r'<title>.*?</title>', lambda m: '<title>' + title + '</title>', s, count=1, flags=re.S)
    s = set_meta(s, "name", "description", desc)
    s = set_meta(s, "property", "og:title", title)
    s = set_meta(s, "property", "og:description", desc)
    s = set_meta(s, "name", "twitter:title", title)
    s = set_meta(s, "name", "twitter:description", desc)
    s = re.sub(r'<meta property="og:locale" content="pt_BR" />', '<meta property="og:locale" content="en_US" />', s)
    s = re.sub(r'<meta property="og:locale:alternate" content="en_US" />', '<meta property="og:locale:alternate" content="pt_BR" />', s)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + en_url(page) + m.group(2), s)
    # canonical + hreflang
    s = re.sub(r'<link rel="canonical" href="[^"]*"\s*/?>', '<link rel="canonical" href="%s" />' % en_url(page), s, count=1)
    m = re.search(r'<link rel="canonical"[^>]*>\n', s)
    s = s[:m.end()] + hreflang_block(page) + "\n" + s[m.end():]
    # base + idioma inicial ingles (antes de qualquer script)
    inject = ('<base href="../">\n'
              '<script>try{localStorage.setItem("currentLanguage","en");}catch(e){}</script>\n')
    s = re.sub(r'(<head[^>]*>\n?)', lambda m: m.group(1) + inject, s, count=1)
    # JSON-LD: url da pagina em /en/
    s = s.replace('"url":"%s"' % pt_url(page), '"url":"%s"' % en_url(page)) if page != "index.html" else s
    out_dir = os.path.join(ROOT, "en")
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, page), "w", encoding="utf-8").write(s)


def main():
    for page in PAGES:
        update_pt(page)
        build_en(page)
        print("ok", page)


if __name__ == "__main__":
    main()
