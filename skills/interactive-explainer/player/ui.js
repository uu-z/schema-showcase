Explainer.define('ui',function(D){
'use strict';
var app=document.getElementById('app'),M=D.meta;

var L10N={
 en:{course:'Course',lessons:'lessons',lessonOf:'Lesson {a} of {b}',step:'Step',of:'of',min:'min',steps:'steps',back:'Back',next:'Next',nextLesson:'Next lesson',finish:'All done — start over',learn:'You’ll learn',inLesson:'In this lesson',progress:'Progress',right:'Correct.',wrong:'Not quite.',theme:'Switch theme',menu:'Lessons'},
 zh:{course:'课程',lessons:'节',lessonOf:'第 {a} / {b} 节',step:'步骤',of:'/',min:'分钟',steps:'步',back:'上一步',next:'下一步',nextLesson:'下一节',finish:'全部完成 — 从头再看',learn:'你将学到',inLesson:'本节内容',progress:'进度',right:'答对了。',wrong:'再想想。',theme:'切换主题',menu:'目录'}
};
var T=Object.assign({},L10N.en,L10N[String(M.lang||'en').slice(0,2)]||{});
var PAL={ink:'#2b2f3a',gray:'#a39c90',green:'#7fb069',blue:'#4f8fd6',purple:'#8a6fd1',orange:'#e8894a',red:'#d9534f',yellow:'#f0c14b',teal:'#3fa7a0',pink:'#e06c9f',paper:'#efe6d6'};
var CYCLE=['orange','purple','green','blue','teal','yellow','red','pink'];
var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches;
function shade(hex,t){var n=parseInt(hex.slice(1),16),c=[n>>16,n>>8&255,n&255].map(function(v){return Math.round(t>0?v+(255-v)*t:v*(1+t));});return 'rgb('+c.join(',')+')';}
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function md(s){return esc(s).replace(/`([^`]+)`/g,'<code>$1</code>').replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>').replace(/\*([^*]+)\*/g,'<em>$1</em>').replace(/\[([^\]]+)\]\((https?:[^)\s]+)\)/g,'<a href="$2" target="_blank" rel="noopener">$1</a>');}
function $(id){return document.getElementById(id);}

/* ---------- state ---------- */
var LS=[];D.modules.forEach(function(m,mi){m.lessons.forEach(function(l,i){LS.push({m:m,mi:mi,l:l,i:i});});});
var KEY='explainer:'+M.id,store={done:{}};
try{store=Object.assign(store,JSON.parse(localStorage.getItem(KEY)||'{}'));}catch(e){}
function save(){try{localStorage.setItem(KEY,JSON.stringify(store));}catch(e){}}
var li=0,si=0,scene=null;
document.documentElement.lang=M.lang||'en';
document.title=M.title;
if(store.theme)document.documentElement.dataset.theme=store.theme;
document.documentElement.style.setProperty('--accent',shade(PAL[M.accent]||PAL.green,.55));

/* ---------- shell ---------- */
app.innerHTML='<header class="top"><button class="ib menu" id="menuBtn" aria-label="'+T.menu+'">☰</button><div class="brand"><span class="logo">'+esc(M.icon||'📘')+'</span><b>'+esc(M.title)+'</b></div><span class="sp"></span>'+
 (M.author?'<a class="by" '+(M.authorUrl?'href="'+esc(M.authorUrl)+'" target="_blank" rel="noopener"':'')+'>'+esc(M.author)+'</a>':'')+
 '<button class="ib" id="loadBtn" aria-label="'+(M.lang==='zh'?'加载 JSON':'Load JSON')+'">↥</button><button class="ib" id="themeBtn" aria-label="'+T.theme+'">◐</button></header>'+
 '<div class="shell"><aside class="side" id="side"></aside><section class="head" id="head"></section>'+
 '<section class="stage"><div class="stats" id="stats"></div><svg id="svg" preserveAspectRatio="xMidYMid meet" aria-hidden="true"></svg><div class="viz" id="viz"></div><div class="legend" id="legend"></div></section>'+
 '<section class="time" id="time"></section><aside class="right"><div class="card stepc" id="stepc"></div><div class="card learn" id="learn"></div></aside></div>';
$('loadBtn').onclick=function(){Explainer.openFile();};
$('themeBtn').onclick=function(){var d=document.documentElement;store.theme=d.dataset.theme==='dark'?'light':'dark';d.dataset.theme=store.theme;save();};
$('menuBtn').onclick=function(){$('side').classList.toggle('open');};
$('side').onclick=function(e){if(e.target===this)this.classList.remove('open');};


var context={PAL:PAL,shade:shade,esc:esc,md:md,$:$,reduce:reduce};
var sceneModule=Explainer.create('scene',context);
function renderViz(v){
  var el=$('viz');el.innerHTML=Explainer.create('visual:'+v.type,context)(v);
  if(v.type==='quiz')Array.prototype.forEach.call(el.querySelectorAll('button'),function(b){b.onclick=function(){var ok=+b.getAttribute('data-i')===v.answer;
    Array.prototype.forEach.call(el.querySelectorAll('button'),function(x){x.classList.remove('bad');});b.classList.add(ok?'ok':'bad');
    el.querySelector('p').innerHTML='<strong>'+(ok?T.right:T.wrong)+'</strong> '+(ok&&v.explain?md(v.explain):'');};});
}
function renderSide(){
  var done=LS.filter(function(x){return store.done[x.l.id];}).length,k=0;
  $('side').innerHTML='<h2>'+T.course+'<small>'+LS.length+' '+T.lessons+'</small></h2><nav class="tree">'+D.modules.map(function(m,mi){
    var dn=m.lessons.filter(function(l){return store.done[l.id];}).length;
    var h='<details'+(mi===LS[li].mi?' open':'')+'><summary><i style="background:'+(PAL[m.color]||PAL[CYCLE[mi%CYCLE.length]])+'"></i><span>'+String(mi+1).padStart(2,'0')+'. '+esc(m.title)+'</span><small>'+dn+'/'+m.lessons.length+'</small></summary><ul>'+
      m.lessons.map(function(l){var idx=k++;return '<li><button data-l="'+idx+'" class="'+(idx===li?'on':'')+'"'+(idx===li?' aria-current="page"':'')+'><em>'+(store.done[l.id]?'✓':'·')+'</em>'+esc(l.title)+'</button></li>';}).join('')+'</ul></details>';
    return h;}).join('')+'</nav><div class="card prog"><span class="cap">'+T.progress+'</span><div class="bar"><b style="width:'+(done/LS.length*100)+'%"></b></div><span>'+done+' / '+LS.length+'</span></div>';
  Array.prototype.forEach.call($('side').querySelectorAll('[data-l]'),function(b){b.onclick=function(){$('side').classList.remove('open');go(+b.getAttribute('data-l'),0);};});
}
function renderLesson(){
  var x=LS[li],l=x.l;
  $('head').innerHTML='<div class="crumb">'+String(x.mi+1).padStart(2,'0')+'. '+esc(x.m.title)+' &nbsp;/&nbsp; '+T.lessonOf.replace('{a}',x.i+1).replace('{b}',x.m.lessons.length)+'</div><div class="row"><h1>'+esc(l.title)+'</h1>'+
    (l.minutes?'<span class="chip" style="background:#f6dfa4">◷ '+l.minutes+' '+T.min+'</span>':'')+(l.level?'<span class="chip" style="background:#cfe3b0">'+esc(l.level)+'</span>':'')+'<span class="chip" style="background:#d9d2f3">'+l.steps.length+' '+T.steps+'</span></div>'+(l.summary?'<p>'+md(l.summary)+'</p>':'');
  scene=l.scene?sceneModule.build(l.scene):null;
  if(!scene){$('svg').innerHTML='';$('legend').innerHTML='';}
  $('time').innerHTML='<div class="row"><span class="cap" style="color:var(--ink)">'+T.inLesson+'</span><span id="tcount"></span></div><ol>'+l.steps.map(function(s,i){return '<li><button data-s="'+i+'"><b>'+(i+1)+'</b>'+esc(s.short)+'</button></li>';}).join('')+'</ol>';
  Array.prototype.forEach.call($('time').querySelectorAll('[data-s]'),function(b){b.onclick=function(){go(li,+b.getAttribute('data-s'));};});
  renderSide();
}
function renderStep(){
  var l=LS[li].l,st=l.steps[si],n=l.steps.length,last=si===n-1,nx=LS[li+1];
  if(last&&!store.done[l.id]){store.done[l.id]=1;save();renderSide();}
  var useViz=!!st.visual||!scene;
  $('svg').style.display=useViz?'none':'';$('legend').style.display=useViz?'none':'';$('viz').classList.toggle('on',useViz);
  if(st.visual)renderViz(st.visual);else if(scene)sceneModule.apply(scene,st);else $('viz').innerHTML='';
  $('stats').innerHTML=(st.stats||[]).map(function(s){return '<div><span>'+esc(s.label)+'</span><b class="'+esc(s.tone||'')+'">'+esc(s.value)+'</b></div>';}).join('');
  $('stepc').innerHTML='<div class="row"><span class="cap">'+T.step+' '+(si+1)+' / '+n+'</span>'+(st.tag?'<span class="chip" style="background:#f6dfa4">'+esc(st.tag)+'</span>':'')+'</div><h3>'+esc(st.title)+'</h3><div class="body">'+st.body.map(function(p){return '<p>'+md(p)+'</p>';}).join('')+'</div>'+
    '<div class="nav"><button class="btn" id="bk"'+(si===0&&li===0?' disabled':'')+'>← '+T.back+'</button><button class="btn pri" id="nx">'+esc(last?(nx?T.nextLesson+': '+nx.l.title:T.finish):T.next+': '+l.steps[si+1].short)+' →</button></div>';
  $('bk').onclick=prev;$('nx').onclick=next;
  var teach=l.steps.map(function(s,i){return s.teaches?'<li class="'+(i<=si?'got':'')+'">'+md(s.teaches)+'</li>':'';}).join('');
  $('learn').style.display=teach?'':'none';$('learn').innerHTML='<span class="cap">'+T.learn+'</span><ul>'+teach+'</ul>';
  $('tcount').textContent=T.step+' '+(si+1)+' '+T.of+' '+n;
  Array.prototype.forEach.call($('time').querySelectorAll('li'),function(el,i){el.className=i<si?'past':i===si?'on':'';if(i===si&&el.scrollIntoView&&el.parentNode.scrollWidth>el.parentNode.clientWidth)el.parentNode.scrollLeft=el.offsetLeft-el.parentNode.clientWidth/2;});
  try{history.replaceState(null,'','#/'+l.id+'/'+(si+1));}catch(e){}
}
function go(a,b){var ch=a!==li||!$('head').innerHTML;li=Math.max(0,Math.min(LS.length-1,a));si=Math.max(0,Math.min(LS[li].l.steps.length-1,b));if(ch)renderLesson();renderStep();}
function next(){if(si<LS[li].l.steps.length-1)go(li,si+1);else go(li<LS.length-1?li+1:0,0);}
function prev(){if(si>0)go(li,si-1);else if(li>0)go(li-1,LS[li-1].l.steps.length-1);}
function onKey(e){if(e.metaKey||e.ctrlKey||e.altKey||/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName))return;
  if(e.key==='ArrowRight'){e.preventDefault();next();}else if(e.key==='ArrowLeft'){e.preventDefault();prev();}}
document.addEventListener('keydown',onKey);
function fromHash(){var m=location.hash.match(/^#\/([^/]+)(?:\/(\d+))?/),i;if(!m)return false;for(i=0;i<LS.length;i++)if(LS[i].l.id===m[1]){go(i,(+m[2]||1)-1);return true;}return false;}
window.addEventListener('hashchange',fromHash);
if(!fromHash())go(0,0);

return function(){document.removeEventListener('keydown',onKey);window.removeEventListener('hashchange',fromHash);};
});
