# قصصي الألمانية — German A1 stories

A growing collection of short A1 German stories. Each story has a page with the text,
a vocabulary list and self-check questions, plus a PDF of the story.

- `index.html` — list of all stories
- `stories/<slug>.html` — one page per story
- `pdfs/` — the PDF of each story, named after the story in Arabic
- `data/<date>-<slug>.json` — the source of each story
- `build.py` — regenerates `index.html` and every story page
- `make_pdf.py` — builds a story's PDF
- `push_site.py` — uploads the site to GitHub

Add a story: drop a JSON in `data/`, run `python3 build.py` and
`python3 make_pdf.py data/<file>.json`, then `python3 push_site.py "msg"`.
