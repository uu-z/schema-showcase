Explainer.define('ui',function(D){
'use strict';
var app=document.getElementById('app'),M=D.meta;

var L10N={
 en:{course:'Course',lessons:'lessons',lessonOf:'Lesson {a} of {b}',step:'Step',of:'of',min:'min',steps:'steps',back:'Back',next:'Next',nextLesson:'Next lesson',finish:'All done — start over',learn:'You’ll learn',inLesson:'In this lesson',progress:'Progress',right:'Correct.',wrong:'Not quite.',theme:'Switch theme',menu:'Lessons',home:'Back to overview',see:'See also',load:'Load JSON',search:'Search',none:'No match',source:'Source'},
 zh:{course:'课程',lessons:'节',lessonOf:'第 {a} / {b} 节',step:'步骤',of:'/',min:'分钟',steps:'步',back:'上一步',next:'下一步',nextLesson:'下一节',finish:'全部完成 — 从头再看',learn:'你将学到',inLesson:'本节内容',progress:'进度',right:'答对了。',wrong:'再想想。',theme:'切换主题',menu:'目录',home:'返回总览',see:'延伸阅读',load:'加载 JSON',search:'搜索',none:'没有匹配',source:'来源'}
};
var T=Object.assign({},L10N.en,L10N[String(M.lang||'en').slice(0,2)]||{});
var PAL={ink:'#2b2f3a',gray:'#a39c90',green:'#7fb069',blue:'#4f8fd6',purple:'#8a6fd1',orange:'#e8894a',red:'#d9534f',yellow:'#f0c14b',teal:'#3fa7a0',pink:'#e06c9f',paper:'#efe6d6'};
var CYCLE=['orange','purple','green','blue','teal','yellow','red','pink'];
var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches;
function shade(hex,t){var n=parseInt(hex.slice(1),16),c=[n>>16,n>>8&255,n&255].map(function(v){return Math.round(t>0?v+(255-v)*t:v*(1+t));});return 'rgb('+c.join(',')+')';}
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function md(s){return esc(s).replace(/`([^`]+)`/g,'<code>$1</code>').replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>').replace(/\*([^*]+)\*/g,'<em>$1</em>').replace(/\[([^\]]+)\]\((https?:[^)\s]+)\)/g,'<a href="$2" target="_blank" rel="noopener">$1</a>');}
function $(id){return document.getElementById(id);}
/* glossary: the first mention of a term in a paragraph becomes tappable */
var GL=(D.glossary||[]).map(function(g,i){return {i:i,t:g.term};}).sort(function(a,b){return b.t.length-a.t.length;});
function mdg(text){
  var html=md(text);if(!GL.length)return html;
  var used={};
  return html.split(/(<[^>]+>)/).map(function(part){
    if(part.charAt(0)==='<')return part;
    GL.forEach(function(g){if(used[g.i])return;var at=part.indexOf(esc(g.t));if(at<0)return;used[g.i]=1;part=part.slice(0,at)+'\u0001'+g.i+'\u0002'+part.slice(at+esc(g.t).length);});
    return part;
  }).join('').replace(/\u0001(\d+)\u0002/g,function(m,i){return '<button class="g" data-g="'+i+'">'+esc(D.glossary[i].term)+'</button>';});
}
var SRC={};(D.sources||[]).forEach(function(x){SRC[x.id]=x;});

/* ---------- state ---------- */
var LS=[];D.modules.forEach(function(m,mi){m.lessons.forEach(function(l,i){LS.push({m:m,mi:mi,l:l,i:i});});});
var KEY='explainer:'+M.id,store={done:{}};
try{store=Object.assign(store,JSON.parse(localStorage.getItem(KEY)||'{}'));}catch(e){}
function save(){try{localStorage.setItem(KEY,JSON.stringify(store));}catch(e){}}
var li=0,si=0,scene=null;
document.documentElement.lang=M.lang||'en';
document.title=M.title;
var theme=store.theme;try{theme=localStorage.getItem('explainer:theme')||theme;}catch(e){}
if(theme)document.documentElement.dataset.theme=theme;
document.documentElement.style.setProperty('--accent',shade(PAL[M.accent]||PAL.green,.55));

/* ---------- shell ---------- */
app.innerHTML='<header class="top"><button class="ib menu" id="menuBtn" aria-label="'+T.menu+'">☰</button><div class="brand"><span class="logo">'+esc(M.icon||'📘')+'</span><b>'+esc(M.title)+'</b></div><span class="sp"></span>'+
 (M.author?'<a class="by" '+(M.authorUrl?'href="'+esc(M.authorUrl)+'" target="_blank" rel="noopener"':'')+'>'+esc(M.author)+'</a>':'')+
 (Explainer.home?'<button class="ib" id="homeBtn" aria-label="'+T.home+'" title="'+T.home+'">▦</button>':'<button class="ib" id="loadBtn" aria-label="'+T.load+'" title="'+T.load+'">↥</button>')+'<button class="ib" id="themeBtn" aria-label="'+T.theme+'">◐</button></header>'+
 '<div class="shell"><aside class="side" id="side"></aside><section class="head" id="head"></section>'+
 '<section class="stage"><div class="stats" id="stats"></div><svg id="svg" preserveAspectRatio="xMidYMid meet" aria-hidden="true"></svg><div class="viz" id="viz"></div><div class="legend" id="legend"></div></section>'+
 '<section class="time" id="time"></section><aside class="right"><div class="card stepc" id="stepc"></div><div class="card learn" id="learn"></div></aside></div>';
if($('homeBtn'))$('homeBtn').onclick=function(){Explainer.home();};else $('loadBtn').onclick=function(){Explainer.openFile();};
$('themeBtn').onclick=function(){var d=document.documentElement;var t=d.dataset.theme==='dark'?'light':'dark';d.dataset.theme=t;try{localStorage.setItem('explainer:theme',t);}catch(e){}};
$('menuBtn').onclick=function(){$('side').classList.toggle('open');};
$('side').onclick=function(e){if(e.target===this)this.classList.remove('open');};


var context={PAL:PAL,shade:shade,esc:esc,md:md,$:$,reduce:reduce,T:T};
var sceneModule=Explainer.create('scene',context);
function renderViz(v){
  var el=$('viz'),out=Explainer.create('visual:'+v.type,context)(v);
  el.innerHTML=typeof out==='string'?out:out.html;
  if(out.mount)out.mount(el);
}
var query='',after=Explainer.after?Explainer.after(M.id):null;
/* a step may point at a related lesson, here or in another volume of the same compendium */
function seeOf(st){
  var s=st.see,i;if(!s)return null;
  if(!s.volume||s.volume===M.id){for(i=0;i<LS.length;i++)if(LS[i].l.id===s.lesson)return {label:s.label||LS[i].l.title,go:(function(k){return function(){go(k,0);};})(i)};return null;}
  return Explainer.resolve?Explainer.resolve(s):null;
}
function matches(){
  var q=query.toLowerCase();
  return LS.map(function(x,idx){var at=-1;x.l.steps.some(function(p,i){if((p.title+' '+p.short+' '+p.body.join(' ')).toLowerCase().indexOf(q)>=0){at=i;return true;}});
    return at>=0||(x.l.title+' '+(x.l.summary||'')).toLowerCase().indexOf(q)>=0?{idx:idx,at:Math.max(at,0),x:x}:null;}).filter(Boolean);
}
function renderTree(){
  var k=0,tree=$('tree');
  if(query){var hit=matches();tree.innerHTML=hit.length?'<ul class="hits">'+hit.map(function(h){return '<li><button data-l="'+h.idx+'" data-at="'+h.at+'"><em>'+(store.done[h.x.l.id]?'✓':'·')+'</em><span>'+esc(h.x.l.title)+'<small>'+esc(h.x.l.steps[h.at].title)+'</small></span></button></li>';}).join('')+'</ul>':'<p class="nohit">'+T.none+'</p>';}
  else tree.innerHTML=D.modules.map(function(m,mi){
    var dn=m.lessons.filter(function(l){return store.done[l.id];}).length;
    return '<details'+(mi===LS[li].mi?' open':'')+'><summary><i style="background:'+(PAL[m.color]||PAL[CYCLE[mi%CYCLE.length]])+'"></i><span>'+String(mi+1).padStart(2,'0')+'. '+esc(m.title)+'</span><small>'+dn+'/'+m.lessons.length+'</small></summary><ul>'+
      m.lessons.map(function(l){var idx=k++;return '<li><button data-l="'+idx+'" class="'+(idx===li?'on':'')+'"'+(idx===li?' aria-current="page"':'')+'><em>'+(store.done[l.id]?'✓':'·')+'</em>'+esc(l.title)+'</button></li>';}).join('')+'</ul></details>';}).join('');
  Array.prototype.forEach.call(tree.querySelectorAll('[data-l]'),function(b){b.onclick=function(){$('side').classList.remove('open');go(+b.getAttribute('data-l'),+(b.getAttribute('data-at')||0));};});
}
function renderSide(){
  var done=LS.filter(function(x){return store.done[x.l.id];}).length;
  $('side').innerHTML='<h2>'+T.course+'<small>'+LS.length+' '+T.lessons+'</small></h2>'+(LS.length>5?'<input id="q" type="search" placeholder="'+T.search+'" aria-label="'+T.search+'">':'')+'<nav class="tree" id="tree"></nav><div class="card prog"><span class="cap">'+T.progress+'</span><div class="bar"><b style="width:'+(done/LS.length*100)+'%"></b></div><span>'+done+' / '+LS.length+'</span></div>';
  if($('q')){$('q').value=query;$('q').oninput=function(){query=this.value.trim();renderTree();};}
  renderTree();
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
  var l=LS[li].l,st=l.steps[si],n=l.steps.length,last=si===n-1,nx=LS[li+1],see=seeOf(st);
  if(last&&!store.done[l.id]){store.done[l.id]=1;save();renderSide();}
  var useViz=!!st.visual||!scene;
  $('svg').style.display=useViz?'none':'';$('legend').style.display=useViz?'none':'';$('viz').classList.toggle('on',useViz);
  if(st.visual)renderViz(st.visual);else if(scene)sceneModule.apply(scene,st);else $('viz').innerHTML='';
  $('stats').innerHTML=(st.stats||[]).map(function(s){return '<div><span>'+esc(s.label)+'</span><b class="'+esc(s.tone||'')+'">'+esc(s.value)+'</b></div>';}).join('');
  $('stepc').innerHTML='<div class="row"><span class="cap">'+T.step+' '+(si+1)+' / '+n+'</span>'+(st.tag?'<span class="chip" style="background:#f6dfa4">'+esc(st.tag)+'</span>':'')+'</div><h3>'+esc(st.title)+'</h3><div class="body">'+st.body.map(function(p){return '<p>'+mdg(p)+'</p>';}).join('')+((st.cite||[]).length?'<p class="cite">'+T.source+': '+st.cite.map(function(id){var x=SRC[id];return x.url?'<a href="'+esc(x.url)+'" target="_blank" rel="noopener">'+esc(x.title)+'</a>':esc(x.title);}).join(' · ')+'</p>':'')+(see?'<button class="see" id="see">↗ '+T.see+'：'+esc(see.label)+'</button>':'')+'<div class="gdef" id="gdef" role="status"></div></div>'+
    '<div class="nav"><button class="btn" id="bk"'+(si===0&&li===0?' disabled':'')+'>← '+T.back+'</button><button class="btn pri" id="nx">'+esc(last?(nx?T.nextLesson+': '+nx.l.title:after?after.label:T.finish):T.next+': '+l.steps[si+1].short)+' →</button></div>';
  $('bk').onclick=prev;$('nx').onclick=next;if(see)$('see').onclick=see.go;
  Array.prototype.forEach.call($('stepc').querySelectorAll('.g'),function(b){b.onclick=function(){var g=D.glossary[+b.getAttribute('data-g')],box=$('gdef'),same=box.getAttribute('data-g')===b.getAttribute('data-g')&&box.innerHTML;box.setAttribute('data-g',b.getAttribute('data-g'));box.innerHTML=same?'':'<b>'+esc(g.term)+'</b> '+md(g.def);if(!same&&box.scrollIntoView)box.scrollIntoView({block:'nearest'});};});
  store.at=[l.id,si];save();
  var teach=l.steps.map(function(s,i){return s.teaches?'<li class="'+(i<=si?'got':'')+'">'+md(s.teaches)+'</li>':'';}).join('');
  $('learn').style.display=teach?'':'none';$('learn').innerHTML='<span class="cap">'+T.learn+'</span><ul>'+teach+'</ul>';
  $('tcount').textContent=T.step+' '+(si+1)+' '+T.of+' '+n;
  Array.prototype.forEach.call($('time').querySelectorAll('li'),function(el,i){el.className=i<si?'past':i===si?'on':'';if(i===si&&el.scrollIntoView&&el.parentNode.scrollWidth>el.parentNode.clientWidth)el.parentNode.scrollLeft=el.offsetLeft-el.parentNode.clientWidth/2;});
  try{history.replaceState(null,'','#/'+l.id+'/'+(si+1));}catch(e){}
}
function go(a,b){var ch=a!==li||!$('head').innerHTML;li=Math.max(0,Math.min(LS.length-1,a));si=Math.max(0,Math.min(LS[li].l.steps.length-1,b));if(ch)renderLesson();renderStep();}
function next(){if(si<LS[li].l.steps.length-1)go(li,si+1);else if(li<LS.length-1)go(li+1,0);else if(after)after.go();else go(0,0);}
function prev(){if(si>0)go(li,si-1);else if(li>0)go(li-1,LS[li-1].l.steps.length-1);}
function onKey(e){if(e.metaKey||e.ctrlKey||e.altKey||/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName))return;
  if(e.key==='ArrowRight'){e.preventDefault();next();}else if(e.key==='ArrowLeft'){e.preventDefault();prev();}}
document.addEventListener('keydown',onKey);
function fromHash(){var m=location.hash.match(/^#\/([^/]+)(?:\/(\d+))?/),i;if(!m)return false;for(i=0;i<LS.length;i++)if(LS[i].l.id===m[1]){go(i,(+m[2]||1)-1);return true;}return false;}
window.addEventListener('hashchange',fromHash);
if(!fromHash()){var at=store.at,start=0,k;if(at)for(k=0;k<LS.length;k++)if(LS[k].l.id===at[0])start=k;go(start,at&&LS[start].l.id===at[0]?at[1]:0);}

return function(){document.removeEventListener('keydown',onKey);window.removeEventListener('hashchange',fromHash);};
});
