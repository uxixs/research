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
TAXONOMY = json.loads((ROOT / "subjects.json").read_text(encoding="utf-8"))
SUBJ = {code: name for arch in TAXONOMY.values() for code, name in arch.items()}

KATEX = "https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/"
HEAD_COMMON = f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/source-serif-4@5/400.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/source-serif-4@5/400-italic.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/source-serif-4@5/600.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/jetbrains-mono@5/400.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/jetbrains-mono@5/600.css">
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
    view = pdf.replace("/files/", "/preview/") if "zenodo.org/records/" in pdf else pdf
    btns = [f'<a class="btn" href="{e(view)}" target="_blank" rel="noopener">{icon("pdf")}PDF</a>']
    if p.get("doi"):
        btns.append(f'<button type="button" class="btn doi-copy" data-doi="{e(p["doi"])}" title="Copy DOI: {e(p["doi"])}">{icon("doi")}<span>DOI</span></button>')
    if p.get("code"):
        btns.append(f'<a class="btn" href="{e(p["code"])}">{icon("code")}Lean 4 code</a>')
    btns.append(f'<a class="btn" href="#cite">{icon("cite")}Cite</a>')

    eb_subj = (' <span class="eb-sep">&middot;</span> ' + " ".join(
        f'<a class="eb-code" href="{BASE}?s={c}" title="{e(SUBJ.get(c, c))}">{c}</a>' for c in p.get("subjects", []))) if p.get("subjects") else ""
    subj_html = "; ".join(f'<a href="{BASE}?s={c}">{e(SUBJ.get(c, c))} ({c})</a>' for c in p.get("subjects", []))
    facts = [("Subjects", subj_html), ("Published", f'{MONTHS[p["month"]]} {p["year"]}'), ("Type", e(p.get("venue") or "Preprint"))]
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
<p class="eyebrow">{e(p.get("venue") or "Preprint")} &middot; {MONTHS[p["month"]]} {p["year"]}{eb_subj}</p>
<h1>{e(p["title"])}</h1>
{author_line}
<div class="actions">{"".join(btns)}</div>
</header>
<section class="card abstract"><h2>Abstract</h2>{abstract}{kw}</section>
<section class="card"><h2>Details</h2><dl class="facts">{facts_html}</dl></section>
<section class="card" id="cite"><div class="cite-h"><h2>BibTeX</h2><button class="btn copy" onclick="navigator.clipboard.writeText(document.getElementById('bib').innerText).then(()=>{{this.textContent='Copied'}})">Copy</button></div><pre id="bib">{e(bib)}</pre></section>
</main>
<footer><a href="{BASE}">All papers</a></footer>
<script>
document.querySelectorAll('.doi-copy').forEach(function(b){{
  b.addEventListener('click',function(){{
    var l=b.querySelector('span'),d=b.dataset.doi;
    function done(){{l.textContent='Copied';setTimeout(function(){{l.textContent='DOI'}},1500)}}
    if(navigator.clipboard)navigator.clipboard.writeText(d).then(done,function(){{prompt('DOI',d)}});else prompt('DOI',d);
  }});
}});
</script>
</body>
</html>
"""


def bar():
    return f'''<div class="bar"><div class="wrap"><a class="home" href="{BASE}">{e(SITE["title"])}</a><nav><a href="{BASE}">Papers</a><a href="{BASE}subjects/">Subjects</a><a href="https://uxixs.github.io/">Projects</a></nav></div></div>'''


def counts():
    c = {}
    for p in PAPERS:
        for code in p.get("subjects", []):
            c[code] = c.get(code, 0) + 1
    return c


def index_page(css):
    cnt = counts()
    opts = [f'<option value="">All subjects ({len(PAPERS)})</option>']
    for arch, codes in TAXONOMY.items():
        used = [(c, n) for c, n in codes.items() if cnt.get(c)]
        if used:
            opts.append(f'<optgroup label="{e(arch)}">' + "".join(
                f'<option value="{c}">{c} &mdash; {e(n)} ({cnt[c]})</option>' for c, n in used) + "</optgroup>")
    items = [
        '<div class="tools"><input id="q" type="search" placeholder="Search titles and abstracts" aria-label="Search papers" autocomplete="off">'
        f'<select id="s" aria-label="Subject">{"".join(opts)}</select></div>',
        f'<p class="count" id="count">{len(PAPERS)} papers</p>',
        '<p id="none" hidden>No matching papers.</p>',
        '<div class="list">',
    ]
    for p in sorted(PAPERS, key=lambda p: (p["year"], p["month"]), reverse=True):
        first = p["abstract"].split("\n\n")[0]
        hay = e((p["title"] + " " + p["abstract"] + " " + " ".join(p.get("keywords", []))).lower(), quote=True)
        codes = p.get("subjects", [])
        tags = "".join(f'<span class="tag" data-s="{c}" title="{e(SUBJ.get(c, c))}">{c}</span>' for c in codes)
        meta_bits = [f'{MONTHS[p["month"]][:3]} {p["year"]}', e(p.get("venue") or "Preprint")]
        items.append(
            f'<article class="paper-card" data-text="{hay}" data-s="{" ".join(codes)}">'
            f'<a class="t" href="{p["id"]}/">{e(p["title"])}</a>'
            f'<p class="x">{e(first)}</p>'
            f'<div class="meta"><span class="tags">{tags}</span>{"".join(f"<span>{m}</span>" for m in meta_bits)}</div></article>'
        )
    items.append("</div>")
    js = """<script>
(function(){
  var q=document.getElementById('q'),s=document.getElementById('s'),cards=[].slice.call(document.querySelectorAll('.paper-card')),
      none=document.getElementById('none'),count=document.getElementById('count');
  function apply(push){
    var terms=q.value.toLowerCase().trim().split(/\\s+/).filter(Boolean),sub=s.value,n=0;
    cards.forEach(function(c){
      var ok=(!sub||(' '+c.dataset.s+' ').indexOf(' '+sub+' ')>=0)&&terms.every(function(t){return c.dataset.text.indexOf(t)>=0});
      c.hidden=!ok;if(ok)n++;
    });
    none.hidden=n>0;count.textContent=n+(n===1?' paper':' papers');
    document.querySelectorAll('.tag').forEach(function(t){t.classList.toggle('on',t.dataset.s===sub)});
    var u=new URL(location);['q','s'].forEach(function(k){u.searchParams.delete(k)});
    if(q.value)u.searchParams.set('q',q.value);if(sub)u.searchParams.set('s',sub);history.replaceState(null,'',u);
  }
  q.addEventListener('input',apply);s.addEventListener('change',apply);
  document.querySelectorAll('.tag').forEach(function(t){t.addEventListener('click',function(){s.value=(s.value===t.dataset.s?'':t.dataset.s);apply()})});
  var p=new URLSearchParams(location.search);if(p.get('q'))q.value=p.get('q');
  if(p.get('s')&&[].some.call(s.options,function(o){return o.value===p.get('s')}))s.value=p.get('s');
  apply();
})();
</script>"""
    return page(SITE["title"], BASE, SITE.get("intro", ""), css,
                f'<header class="hero"><p>{e(SITE.get("intro", ""))}</p></header>\n' + "\n".join(items), js)


def subjects_page(css):
    cnt = counts()
    body = ['<header class="head"><h1>Subjects</h1></header>',
            '<p class="lead">Each paper has a primary subject and may be cross-listed.</p>']
    for arch, codes in TAXONOMY.items():
        n = sum(1 for p in PAPERS if any(c in codes for c in p.get("subjects", [])))
        body.append(f'<section class="archbox"><h2 class="arch">{e(arch)} <span class="n">({n})</span></h2><ul class="subj">')
        for c, name in codes.items():
            k = cnt.get(c, 0)
            label = f'<b>{c}</b> {e(name)} <span class="n">({k})</span>'
            tip = e(f"{c} {name} ({k})", quote=True)
            body.append(f'<li title="{tip}"><a href="{BASE}?s={c}">{label}</a></li>' if k else f'<li class="empty" title="{tip}">{label}</li>')
        body.append("</ul></section>")
    return page("Subjects", BASE + "subjects/", "Subjects of the papers.", css, "\n".join(body), "", "wide")


def page(title, url, desc, css, body, js, cls=""):
    return f"""<!doctype html>
<html lang="en">
<head>
{HEAD_COMMON}
<title>{e(title)}</title>
<meta name="description" content="{e(desc, quote=True)}">
<link rel="canonical" href="{url}">
<style>{css}</style>
</head>
<body class="{cls}">
{bar()}
<main class="wrap">
{body}
</main>
<footer><a href="https://uxixs.github.io/">uxixs.github.io</a></footer>
{js}
</body>
</html>
"""


def main():
    css = (ROOT / "style.css").read_text(encoding="utf-8")
    (ROOT / "index.html").write_text(index_page(css), encoding="utf-8")
    (ROOT / "subjects").mkdir(exist_ok=True)
    (ROOT / "subjects" / "index.html").write_text(subjects_page(css), encoding="utf-8")
    urls = [BASE, BASE + "subjects/"]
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
