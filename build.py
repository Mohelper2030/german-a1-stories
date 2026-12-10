#!/usr/bin/env python3
"""Build the static site: index.html + one page per story from data/*.json."""
import json, os, glob, html, urllib.parse

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "stories")

def e(s):
    return html.escape(s, quote=True)

def load():
    stories = []
    for p in sorted(glob.glob(os.path.join(DATA, "*.json"))):
        with open(p, encoding="utf-8") as f:
            s = json.load(f)
        s.setdefault("pdf", "")
        stories.append(s)
    stories.sort(key=lambda s: s["date"], reverse=True)
    return stories

def story_page(s, total):
    paras = "\n".join("      <p>%s</p>" % e(p) for p in s["paragraphs"])
    vocab = "\n".join(
        '      <div class="word" onclick="this.classList.toggle(\'open\')">'
        '<span class="de">%s</span><span class="ar">%s</span></div>' % (e(w), e(m))
        for w, m in s.get("vocab", [])
    )
    qs = []
    for i, q in enumerate(s.get("questions", []), 1):
        opts = []
        for j, o in enumerate(q["options"]):
            cls = "opt" + (" correct" if j == q["correct"] else "")
            opts.append('        <button class="%s" data-i="%d" data-c="%d" onclick="pick(this)">%s</button>'
                        % (cls, i, q["correct"], e(o)))
        qs.append(
            '    <div class="q" id="q%d">\n'
            '      <div class="qde">%d. %s</div>\n'
            '      <div class="qar">%s</div>\n%s\n'
            '      <div class="fb" id="fb%d"></div>\n'
            '    </div>' % (i, i, e(q["q"]), e(q.get("ar", "")), "\n".join(opts), i)
        )
    qblock = "\n".join(qs)
    pdf = ""
    if s.get("pdf"):
        pdf = '<a class="pdf-link" href="../%s" download>تحميل القصة PDF</a>' % urllib.parse.quote(s["pdf"])
    return """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(tde)s — قصصي الألمانية</title>
<link rel="stylesheet" href="../assets/style.css">
</head>
<body>
<div class="wrap">
  <a class="back" href="../index.html">← كل القصص</a>
  <h1 class="title-de">%(tde)s</h1>
  <h2 class="title-ar">%(tar)s</h2>
  <div class="dateline">المستوى %(level)s · %(date)s · القصة %(num)s من %(total)s</div>

  <div class="story">
%(paras)s
  </div>

  <h3 class="section-title">الكلمات الجديدة <span style="font-size:.8rem;color:#9aa3b2">(اضغط على الكلمة لترى معناها)</span></h3>
  <div class="vocab">
%(vocab)s
  </div>

  <h3 class="section-title">أسئلة</h3>
%(qblock)s

%(pdf)s

  <footer>قصص قصيرة بمستوى A1 — كل يوم قصة جديدة</footer>
</div>
<script>
function pick(btn){
  var box = btn.closest('.q');
  if(box.dataset.done) return;
  box.dataset.done = '1';
  var correct = parseInt(btn.dataset.c,10);
  var btns = box.querySelectorAll('.opt');
  btns.forEach(function(b,i){
    if(i===correct){ b.classList.add('correct'); }
    if(b===btn && i!==correct){ b.classList.add('wrong'); }
  });
  var fb = box.querySelector('.fb');
  if(parseInt(btn.dataset.i,10) && btn.classList.contains('correct')){
    fb.textContent = 'إجابة صحيحة ✓';
    fb.className = 'fb ok';
  } else {
    fb.textContent = 'الإجابة الصحيحة: ' + btns[correct].textContent;
    fb.className = 'fb no';
  }
}
</script>
</body>
</html>
""" % dict(tde=e(s["title_de"]), tar=e(s["title_ar"]), level=e(s.get("level","A1")),
           date=e(s["date"]), num=s["num"], total=total, paras=paras, vocab=vocab,
           qblock=qblock, pdf=pdf)

def index_page(stories):
    items = []
    for s in stories:
        items.append(
            '  <a class="card" href="stories/%s.html">\n'
            '    <div class="num">القصة %d · %s</div>\n'
            '    <div class="de">%s</div>\n'
            '    <div class="meta"><span>%s</span><span>اضغط للقراءة ←</span></div>\n'
            '  </a>' % (s["slug"], s["num"], e(s["date"]), e(s["title_de"]), e(s["title_ar"]))
        )
    return """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>قصصي الألمانية — A1</title>
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<div class="wrap">
  <header class="site">
    <h1>قصصي الألمانية</h1>
    <p>قصة قصيرة كل يوم بمستوى A1، وبعدها كلمات وأسئلة تراجع بها نفسك.</p>
  </header>
  <div class="list">
%s
  </div>
  <footer>%d قصة · تُضاف قصة جديدة كل يوم</footer>
</div>
</body>
</html>
""" % ("\n".join(items), len(stories))

def main():
    stories = load()
    os.makedirs(OUT, exist_ok=True)
    total = len(stories)
    for i, s in enumerate(stories):
        s["num"] = total - i  # oldest = 1
    for s in stories:
        with open(os.path.join(OUT, s["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(story_page(s, total))
    with open(os.path.join(BASE, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_page(stories))
    print("built %d stories" % total)

if __name__ == "__main__":
    main()
