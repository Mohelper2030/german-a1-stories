(() => {
  'use strict';
  const prefix='german-a1-exams-v1:';
  const keys=['review','everyday','reading'];
  const memory=new Map();
  let persistent=true;
  try {localStorage.setItem(prefix+'check','1'); localStorage.removeItem(prefix+'check');}
  catch (_) {persistent=false;}
  function get(id) {
    try {return memory.get(id) || JSON.parse(localStorage.getItem(prefix+id)) || {index:0,answers:{},complete:false};}
    catch (_) {return memory.get(id) || {index:0,answers:{},complete:false};}
  }
  function save(id,state) {
    memory.set(id,state);
    if(persistent) {
      try {localStorage.setItem(prefix+id,JSON.stringify(state));}
      catch (_) {persistent=false;}
    }
    if(!persistent) document.querySelector('#storage-warning')?.removeAttribute('hidden');
  }
  function el(tag,text='',cls='') {
    const x=document.createElement(tag); x.textContent=text; if(cls)x.className=cls; return x;
  }
  function link(text,href) {const x=el('a',text,'action'); x.href=href; return x;}
  function button(text,fn,cls='action') {const b=el('button',text,cls);b.type='button';b.addEventListener('click',fn);return b;}
  const data=document.querySelector('#exam-data');
  if(!data) {
    document.querySelectorAll('[data-exam]').forEach(tile=>{
      const id=tile.dataset.exam, i=keys.indexOf(id), state=get(id), locked=i>0&&!get(keys[i-1]).complete;
      tile.querySelector('[data-state]').textContent=locked?'مقفول':state.complete?'تمّ':Object.keys(state.answers).length?'قيد الحل':'متاح';
      tile.querySelector('a').textContent=locked?'شوف شرط الفتح':state.complete?'شوف النتيجة':Object.keys(state.answers).length?'كمّل الاختبار':'ابدأ الاختبار';
    });
    return;
  }
  const exam=JSON.parse(data.textContent), stage=document.querySelector('#exam'), total=exam.questions.length;
  let state=get(exam.id);
  state.index=Math.min(total-1,Math.max(0,Number(state.index)||0));
  if(!persistent) document.querySelector('#storage-warning').hidden=false;
  const answered=i=>Number.isInteger(state.answers[i])&&state.answers[i]>=0&&state.answers[i]<exam.questions[i].options.length;
  const answeredCount=()=>exam.questions.filter((_,i)=>answered(i)).length;
  const de=(tag,text,cls)=>{const x=el(tag,text,cls);x.lang='de';x.dir='ltr';return x;};
  if(exam.prev&&!get(exam.prev).complete) {
    const box=el('div','','exam-panel');box.append(el('h2','الاختبار ده لسه مقفول'),el('p','خلّص الاختبار اللي قبله على نفس المتصفح عشان تفتحه.'),link('روح للاختبار اللي قبله',exam.prev+'.html'));stage.append(box);return;
  }
  function results() {
    const points=exam.questions.filter((q,i)=>state.answers[i]===q.correct).length;
    const box=el('div','','exam-panel');
    box.append(el('h2','خلصت الاختبار'),el('strong',`${points} من ${total}`,'result-score'),el('h3','درجتك في كل جزء'));
    const sections=new Map();
    exam.questions.forEach((q,i)=>{const v=sections.get(q.section)||[0,0];v[0]+=Number(state.answers[i]===q.correct);v[1]++;sections.set(q.section,v);});
    const breakdown=el('ul','','breakdown');
    sections.forEach(([score,max],name)=>breakdown.append(de('li',`${name}: ${score}/${max}`)));
    box.append(breakdown);
    const nav=el('div','','exam-nav');
    if(exam.next) nav.append(link('افتح الاختبار اللي بعده',exam.next+'.html'));
    nav.append(link('كل الاختبارات','./'));
    const review=el('details','','review-list');review.append(el('summary','راجع الإجابات الغلط'));
    exam.questions.forEach((q,i)=>{if(state.answers[i]!==q.correct){const entry=el('div','','review-item'); entry.append(de('p',`${i+1}. ${q.prompt}`),de('p',`Deine Antwort: ${q.options[state.answers[i]]||'Keine Antwort'}`,'no'),de('p',`Richtig: ${q.options[q.correct]}`,'ok'));review.append(entry);}});
    if(review.children.length===1) review.append(el('p','كل الإجابات صحيحة.'));
    box.append(nav,review); stage.replaceChildren(box);
  }
  function move(i) {state.index=i;save(exam.id,state);render(true);}
  function render(focus=false) {
    if(state.complete&&answeredCount()===total){results(); if(focus){const h=stage.querySelector('h2');h.tabIndex=-1;h.focus();}return;}
    const i=state.index,q=exam.questions[i],done=answered(i),marked=state.answers[i];
    const box=el('div','','exam-panel');
    const meta=el('div','','exam-meta'); meta.append(el('span',`سؤال ${i+1} من ${total}`),el('span',`جاوبت ${answeredCount()} من ${total}`));
    const progress=el('progress');progress.max=total;progress.value=answeredCount();progress.setAttribute('aria-label','عدد الأسئلة اللي جاوبتها');
    box.append(meta,progress,de('p',q.section,'exam-part'));
    if(q.passage) {
      const passage=el('details','','exam-passage');passage.append(de('summary','Text lesen'),de('p',q.passage));box.append(passage);
    }
    const title=de('h2',q.prompt,'exam-question');title.tabIndex=-1;box.append(title);
    q.options.forEach((opt,j)=>{
      const answer=button(opt,()=>{if(done)return;state.answers[i]=j;save(exam.id,state);render();stage.querySelector('.exam-feedback').focus();},'opt');
      answer.lang='de'; if(done){answer.disabled=true;if(j===q.correct)answer.classList.add('correct');if(j===marked&&j!==q.correct)answer.classList.add('wrong');}box.append(answer);
    });
    if(done){const right=marked===q.correct;const fb=el('p',right?'إجابة صح ✓':'الإجابة الصح: ','exam-feedback '+(right?'ok':'no'));if(!right)fb.append(de('bdi',q.options[q.correct]));fb.tabIndex=-1;fb.setAttribute('role','status');box.append(fb);}
    const nav=el('nav','','exam-nav');nav.setAttribute('aria-label','التنقل بين الأسئلة');
    if(i>0)nav.append(button('السؤال اللي فات',()=>move(i-1),'action secondary'));
    if(i<total-1) nav.append(button(done?'السؤال اللي بعده':'عدّي السؤال دلوقتي',()=>move(i+1)));
    if(answeredCount()===total) nav.append(button('شوف النتيجة',()=>{state.complete=true;save(exam.id,state);render(true);}));
    else if(i===total-1)nav.append(button('ارجع لسؤال لسه ما جاوبتوش',()=>move(exam.questions.findIndex((_,j)=>!answered(j)))));
    box.append(nav);stage.replaceChildren(box);if(focus)title.focus({preventScroll:true});if(focus)window.scrollTo(0,0);
  }
  render();
})();
