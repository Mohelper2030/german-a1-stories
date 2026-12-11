#!/usr/bin/env python3
"""Build the static site: index.html + one page per story from data/*.json."""
import json, os, glob, html, urllib.parse
from make_audio import clip_name, generate
from exam_build import home, build_exams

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

def story_page(s):
    paras = "\n".join("      <p>%s</p>" % e(p) for p in s["paragraphs"])
    vocab = "\n".join(
        '      <details class="word"><summary onclick="hearWord(this)" data-audio="../audio/%s">'
        '<bdi lang="de">%s</bdi> <span aria-hidden="true">🔊</span></summary>'
        '<div class="ar">%s <button type="button" class="replay" onclick="hearWord(this.closest(\'details\').querySelector(\'summary\'))">اسمع تاني</button></div></details>'
        % (clip_name(w), e(w), e(m))
        for w, m in s.get("vocab", [])
    )
    qs = []
    for i, q in enumerate(s.get("questions", []), 1):
        opts = []
        for o in q["options"]:
            opts.append('        <button type="button" class="opt" lang="de" onclick="pick(this)">%s</button>' % e(o))
        qs.append(
            '    <div class="q" id="q%d" data-c="%d" data-prompt="%s" data-meaning="%s">\n'
            '      <div class="qde" lang="de">%d. %s</div>\n%s\n'
            '      <div class="fb" role="status"></div>\n'
            '    </div>' % (i, q["correct"], e(q["ar"]), e(q["meaning_ar"]), i, e(q["q"]), "\n".join(opts))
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
<title>%(tde)s | قصصي الألمانية</title>
<link rel="stylesheet" href="../assets/style.css">
</head>
<body>
<div class="wrap">
  <a class="back" href="../archive.html">← كل القصص</a>
  <h1 class="title-de">%(tde)s</h1>
  <h2 class="title-ar">%(tar)s</h2>
  <div class="dateline">المستوى %(level)s · %(date)s · القصة %(num)s</div>

  <div class="story" lang="de" dir="ltr">
%(paras)s
  </div>

  <a class="back words-link" href="#words">اسمع كلمات القصة ومعانيها 🔊</a>
  <h3 class="section-title">أسئلة القصة</h3>
  <p>اختار الإجابة. لو غلطت، هتشوف معنى السؤال والإجابة الصح.</p>
%(qblock)s
  <h3 class="section-title" id="words">راجع الكلمات</h3>
  <p>اضغط على الكلمة عشان تسمع نطقها بالألماني وتشوف معناها بالعربي.</p>
  <audio id="word-audio" preload="none"></audio>
  <p id="audio-status" role="status" hidden></p>
  <div class="vocab">
%(vocab)s
  </div>

%(pdf)s

  <footer>قصص قصيرة بمستوى A1 | كل يوم قصة جديدة</footer>
</div>
<script>
function hearWord(control){
  const player = document.getElementById('word-audio');
  const status = document.getElementById('audio-status');
  status.hidden = true;
  player.pause();
  player.src = control.dataset.audio;
  player.play().catch(error => {
    if (error.name === 'AbortError') return;
    status.hidden = false;
    status.textContent = 'الصوت ما اشتغلش. جرّب تضغط على الكلمة تاني.';
  });
}
function pick(btn){
  var box = btn.closest('.q');
  if(box.dataset.done) return;
  box.dataset.done = '1';
  var correct = Number(box.dataset.c);
  var btns = Array.from(box.querySelectorAll('.opt'));
  var right = btn === btns[correct];
  btns[correct].classList.add('correct');
  if (!right) btn.classList.add('wrong');
  var fb = box.querySelector('.fb');
  fb.className = right ? 'fb ok' : 'fb no';
  if (right) {
    fb.textContent = 'إجابة صحيحة ✓';
  } else {
    var answer = document.createElement('bdi');
    answer.lang = 'de';
    answer.textContent = btns[correct].textContent;
    fb.append('الإجابة الصحيحة: ', answer, '. معنى الإجابة: ' + box.dataset.meaning + '. معنى السؤال: ' + box.dataset.prompt);
  }

}
</script>
</body>
</html>
""" % dict(tde=e(s["title_de"]), tar=e(s["title_ar"]), level=e(s.get("level","A1")),
           date=e(s["date"]), num=s["num"], paras=paras, vocab=vocab,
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
<title>قصصي الألمانية | A1</title>
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<div class="wrap">
  <a class="back" href="./">← الرئيسية</a>
  <header class="site">
    <h1>القصص</h1>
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
    terms = []
    for story in stories:
        for term, _ in story.get("vocab", []):
            if term[:1].isupper():
                raise ValueError(f"Vocabulary noun needs der, die, or das: {term!r}")
            terms.append(term)
    generate(terms)
    os.makedirs(OUT, exist_ok=True)
    total = len(stories)
    for i, s in enumerate(stories):
        s["num"] = total - i  # oldest = 1
    for s in stories:
        with open(os.path.join(OUT, s["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(story_page(s))
    with open(os.path.join(BASE, "archive.html"), "w", encoding="utf-8") as f:
        f.write(index_page(stories))
    with open(os.path.join(BASE, "index.html"), "w", encoding="utf-8") as f:
        f.write(home(total))
    build_exams()
    print("built %d stories" % total)

if __name__ == "__main__":
    main()
