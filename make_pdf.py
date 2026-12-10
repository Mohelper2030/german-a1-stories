#!/usr/bin/env python3
"""Render a story JSON into a clean A4 PDF named after the story in Arabic."""
import json, os, sys, html, subprocess, tempfile

BASE = os.path.dirname(os.path.abspath(__file__))

def e(s):
    return html.escape(s, quote=True)

def build(story_json):
    with open(story_json, encoding="utf-8") as f:
        s = json.load(f)
    paras = "\n".join("<p>%s</p>" % e(p) for p in s["paragraphs"])
    doc = """<!doctype html><html lang="de" dir="ltr"><head><meta charset="utf-8">
<style>
@page { size: A4; margin: 22mm 20mm 18mm 20mm; }
body { font-family: "DejaVu Serif", "Noto Naskh Arabic", serif; color:#111; font-size: 13.2pt; line-height: 1.75; }
h1 { font-size: 21pt; margin: 0 0 2mm 0; font-family: "DejaVu Sans", sans-serif; letter-spacing:.2px;}
.ar { direction: rtl; text-align: right; font-family: "Noto Naskh Arabic", serif; font-size: 15pt; color:#8a6d1f; margin: 0 0 2mm 0; }
.meta { font-family:"DejaVu Sans", sans-serif; font-size: 9.5pt; color:#666; border-bottom: 0.6pt solid #ccc; padding-bottom: 3mm; margin-bottom: 6mm; }
p { margin: 0 0 4.2mm 0; text-align: left; }
.end { text-align:center; color:#999; font-size:9pt; margin-top:8mm; font-family:"DejaVu Sans",sans-serif;}
</style></head><body>
<h1>%(tde)s</h1>
<div class="ar">%(tar)s</div>
<div class="meta">Niveau %(level)s &nbsp;·&nbsp; %(date)s</div>
%(paras)s
<div class="end">— Ende —</div>
</body></html>""" % dict(tde=e(s["title_de"]), tar=e(s["title_ar"]), level=e(s.get("level","A1")),
                        date=e(s["date"]), paras=paras)
    out = os.path.join(BASE, "pdfs", s["title_ar"] + ".pdf")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tf:
        tf.write(doc)
        tmp = tf.name
    cmd = ["wkhtmltopdf", "--quiet", "--enable-local-file-access",
           "--page-size", "A4", "--margin-top", "20mm", "--margin-bottom", "18mm",
           "--margin-left", "20mm", "--margin-right", "20mm",
           "--footer-font-size", "8", "--footer-right", "[page] / [topage]",
           "--footer-spacing", "6", tmp, out]
    subprocess.run(cmd, check=True)
    os.unlink(tmp)
    print(out)

if __name__ == "__main__":
    build(sys.argv[1])
