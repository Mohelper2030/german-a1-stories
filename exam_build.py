from pathlib import Path
import html
import json
import random

ROOT=Path(__file__).resolve().parent
EXAMS=[('review','الاختبار الأول','مراجعة A1 الشاملة',100),('everyday','الاختبار التاني','الألماني في المواقف اليومية',20),('reading','الاختبار التالت','فهم الرسائل والإعلانات القصيرة',20)]

def page(title, body, prefix='', script=''):
    return f'''<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} | قصصي الألمانية</title><link rel="stylesheet" href="{prefix}assets/style.css"></head><body><main class="wrap">{body}</main>{script}</body></html>'''

def home(count):
    return page('قصصي الألمانية',f'''<header class="portal-head"><bdi>A1 · Deutsch</bdi><h1>قصصي الألمانية</h1><p>اقرأ قصة جديدة أو اختبر نفسك في الألماني.</p></header>
<nav aria-label="أقسام الموقع" class="portal-grid">
<a class="portal-card" href="archive.html"><span aria-hidden="true" class="portal-icon">▤</span><h2>القصص</h2><p>القصة اليومية وأسئلتها، ومعاني الكلمات ونطقها.</p><span class="portal-link">افتح القصص ←</span></a>
<a class="portal-card" href="tests/"><span aria-hidden="true" class="portal-icon">✓</span><h2>الاختبارات</h2><p>راجع مستوى <bdi>A1</bdi> في ١٠٠ سؤال، وبعده اختبارات متدرجة.</p><span class="portal-link">افتح الاختبارات ←</span></a>
</nav>''')

def questions(exam_id, index):
    source=ROOT/'tests'/f'{exam_id}.txt'
    rng=random.Random(81+index)
    section=None; passage=None; seen=set(); output=[]
    stories={}
    for f in (ROOT/'data').glob('*.json'):
        s=json.loads(f.read_text()); stories[s['slug']]='\n\n'.join(s['paragraphs'])
    for line in source.read_text().splitlines():
        if not line: continue
        if line.startswith('# '):
            section=line[2:]; passage=None
            if section=='Lesen: Reise': passage=stories['die-reise-ans-meer']
            if section=='Lesen: Regenschirm': passage=stories['der-rote-regenschirm']
        elif line.startswith('@ '): passage=line[2:]
        else:
            prompt,*opts=[value.strip() for value in line.split('|')]
            if len(opts)<2 or not all(opts) or len(set(opts))!=len(opts) or (prompt,tuple(opts)) in seen or not section:
                raise ValueError(f'Invalid question in {source.name}: {prompt}')
            seen.add((prompt,tuple(opts)))
            correct=opts[0]; rng.shuffle(opts)
            output.append(dict(prompt=prompt,options=opts,correct=opts.index(correct),section=section,passage=passage))
    return output

def build_exams():
    tests=ROOT/'tests'
    catalog=[]
    for i,(key,label,topic,count) in enumerate(EXAMS):
        qs=questions(key,i)
        if len(qs)!=count: raise ValueError(f'Expected {count} questions for {key}, got {len(qs)}')
        catalog.append(f'''<article class="test-tile" data-exam="{key}"><div class="tile-top"><h2>{label}</h2><span class="badge" data-state></span></div><p>{topic}</p><small>{count} سؤال · <bdi>A1</bdi></small><a class="action" href="{key}.html">افتح الاختبار</a></article>''')
        payload=json.dumps(dict(id=key,prev=EXAMS[i-1][0] if i else None,next=EXAMS[i+1][0] if i+1<len(EXAMS) else None,questions=qs),ensure_ascii=False).replace('<','\\u003c')
        body=f'''<a class="back" href="./">← كل الاختبارات</a><header class="exam-head"><h1>{label}</h1><p>{topic} · {count} سؤال</p><p id="storage-warning" class="notice" hidden>المتصفح مش سامح بالحفظ. لو قفلت الصفحة أو عملت تحديث، الحل ممكن يضيع.</p></header>
<section id="exam" aria-label="أسئلة الاختبار"><noscript>فعّل جافاسكريبت عشان تبدأ الاختبار.</noscript></section>'''
        script=f'<script type="application/json" id="exam-data">{payload}</script><script src="../assets/exams-v1.js" defer></script>'
        (tests/f'{key}.html').write_text(page(topic,body,'../',script))
    listing='''<a class="back" href="../">← الرئيسية</a><header class="exam-head"><h1>الاختبارات</h1><p>ابدأ بمراجعة <bdi>A1</bdi>، وكل ما تخلص اختبار يفتح اللي بعده.</p><p class="notice">إجاباتك بتتحفظ في نفس المتصفح، من غير حساب. لو فتحت من متصفح أو جهاز تاني، هتبدأ من جديد.</p></header>'''
    (tests/'index.html').write_text(page('الاختبارات',listing+'<div class="test-grid">'+''.join(catalog)+'</div>','../','<script src="../assets/exams-v1.js" defer></script>'))
