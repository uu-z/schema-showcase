/* Local domain library: every domain in the folder next to the player, browsed by category, searched, opened on demand. */
Explainer.define('library',function(c){
'use strict';
var index=[],data=Object.create(null),pending=null,app=document.getElementById('app'),path=[],query='',LIMIT=120;
var T=/^zh/i.test(navigator.language||'')?{title:'知识库',count:'个领域',lessons:'节',steps:'步',last:'上次学到这里',open:'打开 JSON 文件',all:'全部',other:'未分类',search:'搜索领域',more:'还有 {n} 个，请搜索或进入分类',none:'没有匹配的领域',empty:'还没有领域。让 Agent 编译一份内容，它会出现在这里。'}
 :{title:'Knowledge library',count:'domains',lessons:'lessons',steps:'steps',last:'last opened',open:'Open a JSON file',all:'All',other:'Uncategorised',search:'Search domains',more:'{n} more — search or open a category',none:'No matching domain',empty:'No domains yet. Ask your agent to compile something and it will appear here.'};
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(ch){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[ch];});}
function get(k){try{return localStorage.getItem(k);}catch(e){return null;}}
function done(d){try{return Math.min(d.lessons,Object.keys(JSON.parse(get('explainer:'+d.id)||'{}').done||{}).length);}catch(e){return 0;}}
function under(d){return path.every(function(p,i){return d.category[i]===p;});}
function draw(){
  var last=get('explainer:last'),q=query.toLowerCase(),list,subs={},order=[];
  if(q)list=index.filter(function(d){return (d.title+' '+(d.description||'')+' '+d.category.join(' ')).toLowerCase().indexOf(q)>=0;});
  else{list=index.filter(under);list.forEach(function(d){var k=d.category[path.length];if(k===undefined)return;if(!subs[k]){subs[k]=0;order.push(k);}subs[k]++;});}
  var crumbs=[T.all].concat(path).map(function(p,i,a){return i===a.length-1?'<b>'+esc(p)+'</b>':'<button data-up="'+i+'">'+esc(p)+'</button>';}).join(' / ');
  document.getElementById('libbody').innerHTML=(q?'':'<nav class="crumbs" aria-label="'+T.all+'">'+crumbs+'</nav>'+(order.length?'<div class="cats">'+order.map(function(k){return '<button class="chip" data-cat="'+esc(k)+'">'+esc(k)+' <small>'+subs[k]+'</small></button>';}).join('')+'</div>':''))+
    (list.length?'<div class="libgrid">'+list.slice(0,LIMIT).map(function(d){var n=done(d);
      return '<button class="libcard'+(d.id===last?' last':'')+'" data-d="'+esc(d.id)+'"><span class="logo">'+esc(d.icon||'📘')+'</span><b>'+esc(d.title)+'</b><p>'+esc(d.description||'')+'</p><small>'+esc(d.category.join(' › '))+'</small><small>'+d.lessons+' '+T.lessons+' · '+d.steps+' '+T.steps+(d.id===last?' · '+T.last:'')+'</small><span class="bar"><i style="width:'+(n/d.lessons*100)+'%"></i></span></button>';}).join('')+'</div>'+
      (list.length>LIMIT?'<p class="nohit">'+T.more.replace('{n}',list.length-LIMIT)+'</p>':''):'<p class="nohit">'+(index.length?T.none:T.empty)+'</p>');
  Array.prototype.forEach.call(app.querySelectorAll('[data-d]'),function(b){b.onclick=function(){open(b.getAttribute('data-d'));};});
  Array.prototype.forEach.call(app.querySelectorAll('[data-cat]'),function(b){b.onclick=function(){path=path.concat(b.getAttribute('data-cat'));draw();};});
  Array.prototype.forEach.call(app.querySelectorAll('[data-up]'),function(b){b.onclick=function(){path=path.slice(0,+b.getAttribute('data-up'));draw();};});
}
function home(){
  Explainer.destroy();pending=null;
  try{history.replaceState(null,'',location.pathname+location.search);}catch(e){}
  var theme=get('explainer:theme');if(theme)document.documentElement.dataset.theme=theme;
  document.title=T.title;
  app.innerHTML='<div class="lib"><header><h1>'+T.title+'</h1><small>'+index.length+' '+T.count+'</small><span class="sp"></span><input id="libq" type="search" placeholder="'+T.search+'" aria-label="'+T.search+'"><button class="btn" id="open-course">'+T.open+'</button></header><div id="libbody"></div></div>';
  document.getElementById('open-course').onclick=c.file;
  var q=document.getElementById('libq');q.value=query;q.oninput=function(){query=q.value.trim();draw();};
  draw();
  document.dispatchEvent(new CustomEvent('explainer:library',{detail:{count:index.length}}));
}
function show(id){
  try{Explainer.mount(data[id]);try{localStorage.setItem('explainer:last',id);}catch(e){}}catch(e){c.report(e);}
}
function open(id){
  var entry=index.filter(function(d){return d.id===id;})[0];
  if(!entry)return c.report(new Error('Unknown domain: '+id));
  if(data[id])return show(id);
  pending=id;
  var s=document.createElement('script');s.src=entry.file;s.onerror=function(){s.remove();if(pending===id)pending=null;c.report(new Error('Could not read '+entry.file));};document.head.appendChild(s);
}
return {
  registerIndex:function(list){
    index=(Array.isArray(list)?list:[]).filter(function(d){return d&&/^[a-z][a-z0-9-]*$/.test(d.id)&&typeof d.file==='string'&&/^domains\/[^:?#\\]+\.js$/.test(d.file)&&d.file.indexOf('..')<0&&d.lessons>0;})
      .map(function(d){return Object.assign({},d,{category:Array.isArray(d.category)&&d.category.length?d.category.map(String):[T.other]});});
    Explainer.home=home;
    if(Explainer.mounted())return;
    var last=get('explainer:last');
    if(/^#\/./.test(location.hash)&&index.some(function(d){return d.id===last;}))open(last);else home();
  },
  registerDomain:function(id,course){data[id]=course;if(pending===id){pending=null;show(id);}},
  open:open,home:home
};
});
