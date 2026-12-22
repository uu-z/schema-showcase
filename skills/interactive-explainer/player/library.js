/* Local library: compendiums (one per domain) browsed by category; each opens to a map of its volumes; volumes load on demand. */
Explainer.define('library',function(c){
'use strict';
var index=[],vols=Object.create(null),data=Object.create(null),pending=null,app=document.getElementById('app'),path=[],query='',mapq='',current=null,LIMIT=120;
var T=/^zh/i.test(navigator.language||'')?{title:'知识库',count:'个领域',vols:'卷',lessons:'节',steps:'步',last:'上次学到这里',open:'打开 JSON 文件',all:'全部',other:'未分类',search:'搜索领域或课程',more:'还有 {n} 个，请搜索或进入分类',none:'没有匹配的内容',empty:'还没有领域。让 Agent 编译一份内容，它会出现在这里。',back:'全部领域',resume:'继续',start:'开始',first:'建议先读',find:'在本领域内搜索',nextVol:'下一卷',done:'已学完'}
 :{title:'Knowledge library',count:'domains',vols:'volumes',lessons:'lessons',steps:'steps',last:'last opened',open:'Open a JSON file',all:'All',other:'Uncategorised',search:'Search domains or lessons',more:'{n} more — search or open a category',none:'Nothing matches',empty:'No domains yet. Ask your agent to compile something and it will appear here.',back:'All domains',resume:'Continue',start:'Start',first:'Read first',find:'Search this domain',nextVol:'Next volume',done:'finished'};
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(ch){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[ch];});}
function get(k){try{return localStorage.getItem(k);}catch(e){return null;}}
function store(id){try{return JSON.parse(get('explainer:'+id)||'{}')||{};}catch(e){return {};}}
function each(sel,fn){Array.prototype.forEach.call(app.querySelectorAll(sel),fn);}
function ids(v){var out=[];v.chapters.forEach(function(ch){ch.lessons.forEach(function(l){out.push(l);});});return out;}
function doneIn(v){var d=store(v.id).done||{};return ids(v).filter(function(l){return d[l[0]];}).length;}
function sum(comp,k){return comp.volumes.reduce(function(n,v){return n+v[k];},0);}
function under(d){return path.every(function(p,i){return d.category[i]===p;});}
function hay(comp){return (comp.title+' '+comp.description+' '+comp.category.join(' ')+' '+comp.volumes.map(function(v){return v.title+' '+ids(v).map(function(l){return l[1];}).join(' ');}).join(' ')).toLowerCase();}
function theme(){var t=get('explainer:theme');if(t)document.documentElement.dataset.theme=t;}
function clearHash(){try{history.replaceState(null,'',location.pathname+location.search);}catch(e){}}
function draw(){
  var last=vols[get('explainer:last')],q=query.toLowerCase(),list,subs={},order=[];
  if(q)list=index.filter(function(d){return hay(d).indexOf(q)>=0;});
  else{list=index.filter(under);list.forEach(function(d){var k=d.category[path.length];if(k===undefined)return;if(!subs[k]){subs[k]=0;order.push(k);}subs[k]++;});}
  var crumbs=[T.all].concat(path).map(function(p,i,a){return i===a.length-1?'<b>'+esc(p)+'</b>':'<button data-up="'+i+'">'+esc(p)+'</button>';}).join(' / ');
  document.getElementById('libbody').innerHTML=(q||index.length<=8?'':'<nav class="crumbs" aria-label="'+T.all+'">'+crumbs+'</nav>'+(order.length>1?'<div class="cats">'+order.map(function(k){return '<button class="chip" data-cat="'+esc(k)+'">'+esc(k)+' <small>'+subs[k]+'</small></button>';}).join('')+'</div>':''))+
    (list.length?'<div class="libgrid">'+list.slice(0,LIMIT).map(function(d){var n=d.volumes.reduce(function(a,v){return a+doneIn(v);},0),ls=sum(d,'lessons'),on=last&&last.comp===d;
      return '<button class="libcard'+(on?' last':'')+'" data-d="'+esc(d.id)+'"><span class="logo">'+esc(d.icon||'📘')+'</span><b>'+esc(d.title)+'</b><p>'+esc(d.description||'')+'</p><small>'+esc(d.category.join(' › '))+'</small><small>'+(d.volumes.length>1?d.volumes.length+' '+T.vols+' · ':'')+ls+' '+T.lessons+' · '+sum(d,'steps')+' '+T.steps+(on?' · '+T.last:'')+'</small><span class="bar"><i style="width:'+(n/ls*100)+'%"></i></span></button>';}).join('')+'</div>'+
      (list.length>LIMIT?'<p class="nohit">'+T.more.replace('{n}',list.length-LIMIT)+'</p>':''):'<p class="nohit">'+(index.length?T.none:T.empty)+'</p>');
  each('[data-d]',function(b){b.onclick=function(){var d=index.filter(function(x){return x.id===b.getAttribute('data-d');})[0];if(d.volumes.length>1)map(d);else open(d.volumes[0].id);};});
  each('[data-cat]',function(b){b.onclick=function(){path=path.concat(b.getAttribute('data-cat'));draw();};});
  each('[data-up]',function(b){b.onclick=function(){path=path.slice(0,+b.getAttribute('data-up'));draw();};});
}
function home(){
  Explainer.destroy();pending=null;current=null;clearHash();theme();
  document.title=T.title;
  app.innerHTML='<div class="lib"><header><h1>'+T.title+'</h1><small>'+index.length+' '+T.count+'</small><span class="sp"></span><input id="libq" type="search" placeholder="'+T.search+'" aria-label="'+T.search+'"><button class="btn" id="open-course">'+T.open+'</button></header><div id="libbody"></div></div>';
  document.getElementById('open-course').onclick=c.file;
  var q=document.getElementById('libq');q.value=query;q.oninput=function(){query=q.value.trim();draw();};
  draw();
  document.dispatchEvent(new CustomEvent('explainer:library',{detail:{view:'home',count:index.length}}));
}
/* Where a reader should go next in a compendium: where they stopped, else the first unfinished lesson in reading order. */
function nextIn(comp){
  var last=vols[get('explainer:last')],i,j,v,d,ls;
  if(last&&last.comp===comp){var at=store(last.id).at;ls=ids(last);for(j=0;at&&j<ls.length;j++)if(ls[j][0]===at[0])return {v:last,l:ls[j],resume:true};}
  for(i=0;i<comp.volumes.length;i++){v=comp.volumes[i];d=store(v.id).done||{};ls=ids(v);for(j=0;j<ls.length;j++)if(!d[ls[j][0]])return {v:v,l:ls[j],resume:i>0||j>0};}
  return null;
}
function drawMap(comp){
  var q=mapq.toLowerCase(),nx=nextIn(comp),any=false;
  var html=comp.volumes.map(function(v,vi){
    var d=store(v.id).done||{},n=doneIn(v),vhit=!q||v.title.toLowerCase().indexOf(q)>=0;
    var chapters=v.chapters.map(function(ch){
      var chit=vhit||ch.title.toLowerCase().indexOf(q)>=0,ls=ch.lessons.filter(function(l){return chit||l[1].toLowerCase().indexOf(q)>=0;});
      if(!ls.length)return '';
      return '<div class="chap"><h3>'+esc(ch.title)+'</h3><div class="ls">'+ls.map(function(l){var cls=d[l[0]]?'done':(nx&&nx.v===v&&nx.l===l?'next':'');
        return '<button class="l '+cls+'" data-v="'+esc(v.id)+'" data-l="'+esc(l[0])+'"><em>'+(d[l[0]]?'✓':'·')+'</em>'+esc(l[1])+'</button>';}).join('')+'</div></div>';}).join('');
    if(!chapters)return '';
    any=true;
    var req=v.requires.map(function(r){return vols[r]?esc(vols[r].title):'';}).filter(Boolean);
    return '<section class="vol" data-vol="'+esc(v.id)+'"><h2><em>'+String(vi+1).padStart(2,'0')+'</em><span>'+esc(v.icon?v.icon+' ':'')+esc(v.title)+'</span><small>'+n+' / '+v.lessons+'</small></h2>'+
      '<span class="bar"><i style="width:'+(n/v.lessons*100)+'%"></i></span>'+(v.description&&!q?'<p>'+esc(v.description)+'</p>':'')+(req.length&&!q?'<p class="req">'+T.first+'：'+req.join('、')+'</p>':'')+chapters+'</section>';}).join('');
  document.getElementById('libbody').innerHTML=any?html:'<p class="nohit">'+T.none+'</p>';
  each('[data-l]',function(b){b.onclick=function(){open(b.getAttribute('data-v'),b.getAttribute('data-l'));};});
}
function map(comp){
  Explainer.destroy();pending=null;current=comp;clearHash();theme();
  document.documentElement.lang=comp.lang||'en';document.title=comp.title;
  var ls=sum(comp,'lessons'),n=comp.volumes.reduce(function(a,v){return a+doneIn(v);},0),nx=nextIn(comp);
  app.innerHTML='<div class="lib map"><header><button class="btn" id="up">← '+T.back+'</button><h1>'+esc(comp.icon?comp.icon+' ':'')+esc(comp.title)+'</h1><small>'+comp.volumes.length+' '+T.vols+' · '+ls+' '+T.lessons+' · '+sum(comp,'steps')+' '+T.steps+' · '+T.done+' '+n+'</small><span class="sp"></span><input id="libq" type="search" placeholder="'+T.find+'" aria-label="'+T.find+'"></header>'+
    (comp.description?'<p class="lead">'+esc(comp.description)+'</p>':'')+
    (nx?'<button class="btn pri" id="resume">'+(nx.resume?T.resume:T.start)+'：'+esc(nx.v.title)+' › '+esc(nx.l[1])+' →</button>':'')+'<div id="libbody"></div></div>';
  document.getElementById('up').onclick=home;
  if(nx)document.getElementById('resume').onclick=function(){open(nx.v.id,nx.l[0]);};
  var q=document.getElementById('libq');q.value=mapq;q.oninput=function(){mapq=q.value.trim();drawMap(comp);};
  drawMap(comp);
  document.dispatchEvent(new CustomEvent('explainer:library',{detail:{view:'map',id:comp.id,count:comp.volumes.length}}));
}
function show(id){
  try{Explainer.mount(data[id]);current=vols[id]?vols[id].comp:null;try{localStorage.setItem('explainer:last',id);}catch(e){}}catch(e){c.report(e);}
}
function open(id,lesson){
  var v=vols[id];
  if(!v)return c.report(new Error('Unknown volume: '+id));
  if(lesson){try{history.replaceState(null,'','#/'+lesson+'/1');}catch(e){}}else if(Explainer.mounted())clearHash();
  if(data[id])return show(id);
  pending=id;
  var s=document.createElement('script');s.src=v.file;s.onerror=function(){s.remove();if(pending===id)pending=null;c.report(new Error('Could not read '+v.file));};document.head.appendChild(s);
}
/* Lessons that moved in from an earlier, separate domain keep their ticks. */
function migrate(v){
  if(!v.replaces||!v.replaces.length||get('explainer:'+v.id))return;
  var mine={},done={},any=false;ids(v).forEach(function(l){mine[l[0]]=1;});
  v.replaces.forEach(function(old){var d=store(old).done||{};Object.keys(d).forEach(function(k){if(mine[k]){done[k]=1;any=true;}});});
  if(any)try{localStorage.setItem('explainer:'+v.id,JSON.stringify({done:done}));}catch(e){}
}
function okVolume(v){return v&&/^[a-z][a-z0-9-]*$/.test(v.id)&&typeof v.file==='string'&&/^domains\/[^:?#\\]+\.js$/.test(v.file)&&v.file.indexOf('..')<0&&v.lessons>0&&Array.isArray(v.chapters);}
return {
  registerIndex:function(list){
    vols=Object.create(null);
    index=(Array.isArray(list)?list:[]).map(function(d){
      if(!d||!/^[a-z][a-z0-9-]*$/.test(d.id)||!Array.isArray(d.volumes))return null;
      var comp=Object.assign({},d,{title:String(d.title||d.id),description:String(d.description||''),category:Array.isArray(d.category)&&d.category.length?d.category.map(String):[T.other]});
      comp.volumes=d.volumes.filter(okVolume).filter(function(v){return !vols[v.id];}).map(function(v){
        var x=Object.assign({},v,{comp:comp,title:String(v.title||v.id),requires:Array.isArray(v.requires)?v.requires:[]});vols[x.id]=x;return x;});
      return comp.volumes.length?comp:null;
    }).filter(Boolean);
    Object.keys(vols).forEach(function(k){migrate(vols[k]);});
    Explainer.home=function(){if(current&&current.volumes.length>1)map(current);else home();};
    Explainer.after=function(id){
      var v=vols[id];if(!v)return null;var nx=v.comp.volumes[v.comp.volumes.indexOf(v)+1];
      return nx?{label:T.nextVol+'：'+nx.title,go:function(){open(nx.id,ids(nx)[0][0]);}}:null;
    };
    Explainer.resolve=function(see){
      var v=vols[see.volume],l=v&&ids(v).filter(function(x){return x[0]===see.lesson;})[0];
      return l?{label:see.label||v.title+' › '+l[1],go:function(){open(v.id,l[0]);}}:null;
    };
    if(Explainer.mounted())return;
    var last=get('explainer:last');
    if(/^#\/./.test(location.hash)&&vols[last]){current=vols[last].comp;open(last,location.hash.slice(2).split('/')[0]);}else home();
  },
  registerDomain:function(id,course){data[id]=course;if(pending===id){pending=null;show(id);}},
  open:open,home:home
};
});
