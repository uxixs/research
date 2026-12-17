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
<meta name="color-scheme" content="light">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/source-serif-4@5/400.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/source-serif-4@5/400-italic.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/source-serif-4@5/600.css">
<link rel="stylesheet" href="{KATEX}katex.min.css">
<script defer src="{KATEX}katex.min.js"></script>
<script defer src="{KATEX}contrib/auto-render.min.js"
  onload="renderMathInElement(document.body,{{delimiters:[{{left:'$',right:'$',display:false}}],throwOnError:false}})"></script>"""

e = html.escape
MONTHS = ["", "January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def authors_of(p):
    return p.get("authors") or SITE.get("authors") or []


ICON = {
    "pdf": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 17h4"/>',
    "doi": '<path d="M10 14a4 4 0 0 0 5.66 0l3-3a4 4 0 0 0-5.66-5.66l-1 1"/><path d="M14 10a4 4 0 0 0-5.66 0l-3 3a4 4 0 0 0 5.66 5.66l1-1"/>',
    "code": '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5"/>',
    "cite": '<path d="M10 11H6.5a1.5 1.5 0 0 1-1.5-1.5v-2A1.5 1.5 0 0 1 6.5 6h2A1.5 1.5 0 0 1 10 7.5V12c0 3-1.5 5-4.5 6"/><path d="M19 11h-3.5a1.5 1.5 0 0 1-1.5-1.5v-2A1.5 1.5 0 0 1 15.5 6h2A1.5 1.5 0 0 1 19 7.5V12c0 3-1.5 5-4.5 6"/>',
}


def icon(name):
    return (f'<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[name]}</svg>')


def slug(t):
    return "".join(c.lower() if c.isalnum() else "-" for c in t).strip("-")


def pdf_of(p):
    if (ROOT / p["id"] / "paper.pdf").exists():
        return p["id"] + "/paper.pdf"
    return p["pdf"]


def meta(name, content):
    return f'<meta name="{name}" content="{e(str(content), quote=True)}">'


def paper_page(p, css):
    url = BASE + p["id"] + "/"
    local = (ROOT / p["id"] / "paper.pdf").exists()
    pdf = url + "paper.pdf" if local else p["pdf"]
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

    names = ", ".join(e(a["name"]) for a in auth)
    insts = sorted({a["institution"] for a in auth if a.get("institution")})
    author_line = ""
    if insts:
        author_line += f'<p class="inst">{e("; ".join(insts))}</p>'

    abstract = "".join(f"<p>{e(par)}</p>" for par in p["abstract"].split("\n\n"))
    btns = [f'<a class="btn" href="{e(pdf)}">{icon("pdf")}PDF</a>']
    if p.get("doi"):
        btns.append(f'<a class="btn" href="https://doi.org/{e(p["doi"])}">{icon("doi")}DOI</a>')
    if p.get("code"):
        btns.append(f'<a class="btn" href="{e(p["code"])}">{icon("code")}Lean 4 code</a>')
    btns.append(f'<a class="btn" href="#cite">{icon("cite")}Cite</a>')

    facts = [("Published", f'{MONTHS[p["month"]]} {p["year"]}'), ("Type", e(p.get("venue") or "Preprint"))]
    if p.get("doi"):
        facts.append(("DOI", f'<a href="https://doi.org/{e(p["doi"])}">{e(p["doi"])}</a>'))
    if p.get("code"):
        facts.append(("Code", f'<a href="{e(p["code"])}">{e(p["code"].replace("https://", ""))}</a>'))
    facts.append(("License", "CC BY 4.0"))
    facts_html = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in facts)
    kw = ""
    if p.get("keywords"):
        kw = '<div class="kw" >' + "".join(f"<span>{e(k)}</span>" for k in p["keywords"]) + "</div>"

    cite_auth = " and ".join(a["name"] for a in auth) if auth else ""
    bib = "@misc{" + (auth[0]["name"].split()[-1].lower() if auth else "") + str(p["year"]) + p["id"].split("-")[0] + ",\n"
    if cite_auth:
        bib += f"  author    = {{{cite_auth}}},\n"
    bib += f"  title     = {{{p['title']}}},\n  year      = {{{p['year']}}},\n  publisher = {{Zenodo}},\n"
    if p.get("doi"):
        bib += f"  doi       = {{{p['doi']}}},\n"
    bib += f"  url       = {{{url}}}\n}}"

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
{bar()}
<main class="wrap">
<header class="head">
<p class="eyebrow">{e(p.get("venue") or "Preprint")} &middot; {MONTHS[p["month"]]} {p["year"]}</p>
<h1>{e(p["title"])}</h1>
{author_line}
<div class="actions">{"".join(btns)}</div>
</header>
<section class="card abstract"><h2>Abstract</h2>{abstract}{kw}</section>
<section class="card"><h2>Details</h2><dl class="facts">{facts_html}</dl></section>
<section class="card" id="cite"><div class="cite-h"><h2>BibTeX</h2><button class="btn copy" onclick="navigator.clipboard.writeText(document.getElementById('bib').innerText).then(()=>{{this.textContent='Copied'}})">Copy</button></div><pre id="bib">{e(bib)}</pre></section>
</main>
<footer><a href="{BASE}">All papers</a></footer>
</body>
</html>
"""


def bar():
    return f'''<div class="bar"><div class="wrap"><a class="home" href="{BASE}">{e(SITE["title"])}</a><nav><a href="{BASE}">Papers</a><a href="https://uxixs.github.io/">Projects</a></nav></div></div>'''


def index_page(css):
    groups = {}
    for p in sorted(PAPERS, key=lambda p: (p["year"], p["month"]), reverse=True):
        groups.setdefault(p.get("category") or "Other", []).append(p)
    items = []
    cats = "".join(f'<button type="button" data-cat="{slug(c)}">{e(c)} <span class="n">{len(ps)}</span></button>' for c, ps in groups.items())
    items.append(
        '<div class="tools"><input id="q" type="search" placeholder="Search titles and abstracts" aria-label="Search papers" autocomplete="off">'
        f'<div class="cats" role="group" aria-label="Category"><button type="button" data-cat="" aria-pressed="true">All <span class="n">{len(PAPERS)}</span></button>{cats}</div></div>'
        '<p id="none" hidden>No matching papers.</p>'
    )
    for cat, ps in groups.items():
        items.append(f'<section class="group" data-cat="{slug(cat)}"><p class="sec" id="{slug(cat)}">{e(cat)}</p>')
        for p in ps:
            first = p["abstract"].split("\n\n")[0]
            meta_bits = [f'{MONTHS[p["month"]]} {p["year"]}', e(p.get("venue") or "Preprint")]
            if p.get("doi"):
                meta_bits.append("DOI " + e(p["doi"]))
            hay = e((p["title"] + " " + p["abstract"] + " " + " ".join(p.get("keywords", []))).lower(), quote=True)
            items.append(
                f'<a class="paper-card" data-text="{hay}" href="{p["id"]}/"><p class="t">{e(p["title"])}</p>'
                f'<p class="x">{e(first)}</p>'
                f'<div class="meta">{"".join(f"<span>{m}</span>" for m in meta_bits)}</div></a>'
            )
        items.append("</section>")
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
{bar()}
<main class="wrap">
<header class="hero">
<p class="eyebrow">Research</p>
<p>{e(SITE.get("intro", ""))}</p>
</header>
{chr(10).join(items)}
</main>
<footer><a href="https://uxixs.github.io/">uxixs.github.io</a></footer>
<script>
(function(){{
  var q=document.getElementById('q'),btns=[].slice.call(document.querySelectorAll('.cats button')),
      groups=[].slice.call(document.querySelectorAll('.group')),none=document.getElementById('none'),cat='';
  function apply(){{
    var terms=q.value.toLowerCase().trim().split(/\\s+/).filter(Boolean),shown=0;
    groups.forEach(function(g){{
      var vis=0,okCat=!cat||g.dataset.cat===cat;
      [].forEach.call(g.querySelectorAll('.paper-card'),function(c){{
        var ok=okCat&&terms.every(function(t){{return c.dataset.text.indexOf(t)>=0}});
        c.hidden=!ok; if(ok)vis++;
      }});
      g.hidden=!vis; shown+=vis;
    }});
    none.hidden=shown>0;
    btns.forEach(function(b){{b.setAttribute('aria-pressed',b.dataset.cat===cat?'true':'false')}});
    var u=new URL(location);u.searchParams.delete('q');if(q.value)u.searchParams.set('q',q.value);u.hash=cat?'#'+cat:'';
    history.replaceState(null,'',u);
  }}
  btns.forEach(function(b){{b.addEventListener('click',function(){{cat=b.dataset.cat;apply()}})}});
  q.addEventListener('input',apply);
  var p=new URLSearchParams(location.search);if(p.get('q'))q.value=p.get('q');
  if(location.hash){{var h=location.hash.slice(1);if(btns.some(function(b){{return b.dataset.cat===h}}))cat=h;}}
  apply();
}})();
</script>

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
        if not (d / "paper.pdf").exists() and not p.get("pdf"):
            raise SystemExit(f"missing {d / 'paper.pdf'} and no pdf URL")
        (d / "index.html").write_text(paper_page(p, css), encoding="utf-8")
        urls.append(BASE + p["id"] + "/")
        if (d / "paper.pdf").exists():
            urls.append(BASE + p["id"] + "/paper.pdf")
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")
    print("built", len(PAPERS), "papers")


if __name__ == "__main__":
    main()
