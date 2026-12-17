#!/usr/bin/env python3
"""Generate the static paper pages for uxixs.github.io/research/.

Edit papers.json, then run:  python3 build.py
Every paper gets its own folder <id>/ with index.html and paper.pdf.
Google Scholar reads the citation_* meta tags in each page's <head>.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = "https://uxixs.github.io/research/"
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
PAPERS = json.loads((ROOT / "papers.json").read_text(encoding="utf-8"))

KATEX = "https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/"
HEAD_COMMON = f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<link rel="stylesheet" href="{KATEX}katex.min.css">
<script defer src="{KATEX}katex.min.js"></script>
<script defer src="{KATEX}contrib/auto-render.min.js"
  onload="renderMathInElement(document.body,{{delimiters:[{{left:'$',right:'$',display:false}}],throwOnError:false}})"></script>"""

e = html.escape


def authors_of(p):
    return p.get("authors") or SITE.get("authors") or []


def meta(name, content):
    return f'<meta name="{name}" content="{e(str(content), quote=True)}">'


def paper_page(p, css):
    url = BASE + p["id"] + "/"
    pdf = url + "paper.pdf"
    auth = authors_of(p)
    tags = [meta("citation_title", p["title"])]
    for a in auth:
        tags.append(meta("citation_author", a["name"]))
        if a.get("institution"):
            tags.append(meta("citation_author_institution", a["institution"]))
        if a.get("email"):
            tags.append(meta("citation_author_email", a["email"]))
    tags.append(meta("citation_publication_date", f'{p["year"]}/{p["month"]:02d}'))
    tags.append(meta("citation_online_date", f'{p["year"]}/{p["month"]:02d}'))
    if p.get("institution_report"):
        tags.append(meta("citation_technical_report_institution", p["institution_report"]))
    if p.get("doi"):
        tags.append(meta("citation_doi", p["doi"]))
    for k in p.get("keywords", []):
        tags.append(meta("citation_keywords", k))
    tags.append(meta("citation_language", "en"))
    tags.append(meta("citation_pdf_url", pdf))
    tags.append(meta("citation_abstract_html_url", url))
    tags.append(meta("description", p["abstract"].split("\n\n")[0][:300]))

    author_line = ""
    if auth:
        names = ", ".join(e(a["name"]) for a in auth)
        insts = sorted({a["institution"] for a in auth if a.get("institution")})
        author_line = f'<p class="authors">{names}</p>'
        if insts:
            author_line += f'<p class="inst">{e("; ".join(insts))}</p>'

    abstract = "".join(f"<p>{e(par)}</p>" for par in p["abstract"].split("\n\n"))
    links = [f'<a href="paper.pdf">PDF</a>']
    if p.get("doi"):
        links.append(f'<a href="https://doi.org/{e(p["doi"])}">DOI: {e(p["doi"])}</a>')
    if p.get("code"):
        links.append(f'<a href="{e(p["code"])}">Lean 4 code</a>')
    kw = ""
    if p.get("keywords"):
        kw = '<p class="kw"><b>Keywords:</b> ' + e(", ".join(p["keywords"])) + "</p>"

    cite_auth = " and ".join(a["name"] for a in auth) if auth else ""
    bib = "@misc{" + p["id"].replace("-", "") + p["year"].__str__() + ",\n"
    if cite_auth:
        bib += f"  author = {{{cite_auth}}},\n"
    bib += f"  title  = {{{p['title']}}},\n  year   = {{{p['year']}}},\n"
    if p.get("doi"):
        bib += f"  doi    = {{{p['doi']}}},\n"
    bib += f"  url    = {{{url}}}\n}}"

    return f"""<!doctype html>
<html lang="en">
<head>
{HEAD_COMMON}
<title>{e(p["title"])}</title>
{chr(10).join(tags)}
<link rel="canonical" href="{url}">
<style>{css}</style>
</head>
<body>
<main>
<nav><a href="../">&larr; Papers</a></nav>
<h1>{e(p["title"])}</h1>
{author_line}
<p class="date">{p["year"]}-{p["month"]:02d} &middot; {e(p.get("venue") or "Preprint")}</p>
<p class="links">{" &middot; ".join(links)}</p>
<h2>Abstract</h2>
{abstract}
{kw}
<h2>Cite</h2>
<pre>{e(bib)}</pre>
</main>
</body>
</html>
"""


def index_page(css):
    items = []
    for p in sorted(PAPERS, key=lambda p: (p["year"], p["month"]), reverse=True):
        auth = authors_of(p)
        by = f'<span class="by">{e(", ".join(a["name"] for a in auth))}</span> ' if auth else ""
        items.append(
            f'<li><a class="t" href="{p["id"]}/">{e(p["title"])}</a>'
            f'<div class="m">{by}{p["year"]}-{p["month"]:02d} &middot; '
            f'<a href="{p["id"]}/paper.pdf">PDF</a></div></li>'
        )
    head = f"<p>{e(SITE['intro'])}</p>" if SITE.get("intro") else ""
    return f"""<!doctype html>
<html lang="en">
<head>
{HEAD_COMMON}
<title>{e(SITE["title"])}</title>
<meta name="description" content="{e(SITE.get("intro", ""), quote=True)}">
<link rel="canonical" href="{BASE}">
<style>{css}</style>
</head>
<body>
<main>
<h1>{e(SITE["title"])}</h1>
{head}
<ul class="list">
{chr(10).join(items)}
</ul>
<footer><a href="https://uxixs.github.io/">uxixs.github.io</a></footer>
</main>
</body>
</html>
"""


def main():
    css = (ROOT / "style.css").read_text(encoding="utf-8")
    (ROOT / "index.html").write_text(index_page(css), encoding="utf-8")
    urls = [BASE]
    for p in PAPERS:
        d = ROOT / p["id"]
        d.mkdir(exist_ok=True)
        if not (d / "paper.pdf").exists():
            raise SystemExit(f"missing {d / 'paper.pdf'}")
        (d / "index.html").write_text(paper_page(p, css), encoding="utf-8")
        urls.append(BASE + p["id"] + "/")
        urls.append(BASE + p["id"] + "/paper.pdf")
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")
    print("built", len(PAPERS), "papers")


if __name__ == "__main__":
    main()
