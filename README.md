# research

Source for https://uxixs.github.io/research/ (published from the `research/` folder of uxixs/uxixs.github.io). Static paper pages — one folder per paper (`<id>/index.html` + `<id>/paper.pdf`) with Google Scholar `citation_*` meta tags.

## Add or update a paper

1. Put the PDF at `<id>/paper.pdf` (first page: title, then author names).
2. Add or edit its entry in `papers.json` (authors, DOI, abstract…). Default authors live in `site.json`.
3. Run `python3 build.py` — regenerates every `index.html` and `sitemap.xml`.
4. Commit and push.

Submit `https://uxixs.github.io/research/sitemap.xml` in Google Search Console once.
