/* Schema injected by the compiler: one protocol contract for static and dynamic input. */
Explainer.define('validation',function(){
'use strict';
var schema=__COURSE_SCHEMA__;
function fail(path,message){throw new Error(path+': '+message);}
function check(value,s,path){
  if(s.$ref){var ref=schema;s.$ref.slice(2).split('/').forEach(function(k){ref=ref[k];});return check(value,ref,path);}
  if(s.oneOf){var branch=s.oneOf.find(function(b){return value&&b.properties.type.const===value.type;});if(!branch)fail(path,'unsupported visual type');return check(value,branch,path);}
  if('const' in s&&value!==s.const)fail(path,'invalid constant');
  if(s.enum&&s.enum.indexOf(value)<0)fail(path,'unsupported value');
  var types={object:value!==null&&typeof value==='object'&&!Array.isArray(value),array:Array.isArray(value),string:typeof value==='string',boolean:typeof value==='boolean',integer:Number.isInteger(value),number:typeof value==='number'&&Number.isFinite(value)};
  if(s.type&&!types[s.type])fail(path,'expected '+s.type);
  if(typeof value==='string'){
    var length=Array.from(value).length;
    if(length<(s.minLength||0)||length>(s.maxLength||Infinity))fail(path,'invalid text length');
    if(s.pattern&&!(new RegExp(s.pattern)).test(value))fail(path,'invalid text pattern');
  }
  if(typeof value==='number'&&((s.minimum!==undefined&&value<s.minimum)||(s.maximum!==undefined&&value>s.maximum)))fail(path,'number outside bounds');
  if(Array.isArray(value)){
    if(value.length<(s.minItems||0)||value.length>(s.maxItems||Infinity))fail(path,'invalid item count');
    if(s.items)value.forEach(function(v,i){check(v,s.items,path+'['+i+']');});
  }else if(value!==null&&typeof value==='object'){
    (s.required||[]).forEach(function(k){if(!Object.prototype.hasOwnProperty.call(value,k))fail(path,'missing '+k);});
    Object.keys(value).forEach(function(k){
      if(Object.prototype.hasOwnProperty.call(s.properties||{},k))check(value[k],s.properties[k],path+'.'+k);
      else if(s.additionalProperties===false)fail(path+'.'+k,'unknown property');
      else if(typeof s.additionalProperties==='object')check(value[k],s.additionalProperties,path+'.'+k);
    });
  }
}
function inside(n,a){return n>=a.min&&n<=a.max;}
function visual(v,p){
  var ids=new Set(),i;
  if(v.type==='chart'){
    var xa=v.xAxis||{min:0,max:100},ya=v.yAxis||{min:0,max:100};
    if(xa.min>=xa.max||ya.min>=ya.max)fail(p,'axis min must be below max');
    v.lines.forEach(function(l){l.points.forEach(function(q){if(!inside(q[0],xa)||!inside(q[1],ya))fail(p,'chart point outside axis');});});
    (v.points||[]).forEach(function(q){if(!inside(q.x,xa)||!inside(q.y,ya))fail(p,'chart marker outside axis');});
    if(v.band&&(v.band.from>=v.band.to||!inside(v.band.from,xa)||!inside(v.band.to,xa)))fail(p,'invalid chart band');
  }
  if(v.type==='table'){
    v.rows.forEach(function(r){if(r.length!==v.headers.length)fail(p,'table row width differs from headers');});
    (v.highlight||[]).concat(v.total||[]).forEach(function(n){if(n>=v.rows.length)fail(p,'table row out of range');});
  }
  if(v.type==='timeline'){
    if(v.current!==undefined&&v.current>=v.events.length)fail(p,'timeline current out of range');
    if(v.events.every(function(e){return e.t!==undefined;}))for(i=1;i<v.events.length;i++)if(v.events[i].t<v.events[i-1].t)fail(p,'timeline events out of order');
  }
  if(v.type==='flow'){
    var layer={},linked=new Set();
    v.nodes.forEach(function(n){if(ids.has(n.id))fail(p,'duplicate flow node');ids.add(n.id);layer[n.id]=0;});
    v.links.forEach(function(l){if(!ids.has(l.from)||!ids.has(l.to)||l.from===l.to)fail(p,'invalid flow link');linked.add(l.from);linked.add(l.to);});
    if(linked.size!==ids.size)fail(p,'flow node without a link');
    for(i=0;i<=v.nodes.length;i++)v.links.forEach(function(l){if(layer[l.to]<layer[l.from]+1){layer[l.to]=layer[l.from]+1;if(i===v.nodes.length)fail(p,'flow has a cycle');}});
    (v.active||[]).forEach(function(id){if(!ids.has(id))fail(p,'unknown flow node');});
  }
  if(v.type==='calc'){
    var names=[],env={},parse=Explainer.create('expr');
    v.inputs.forEach(function(n){
      if(names.indexOf(n.id)>=0)fail(p,'duplicate calc variable');names.push(n.id);
      if(n.min>=n.max||n.value<n.min||n.value>n.max||(n.step!==undefined&&n.step<=0))fail(p,'invalid calc input range');env[n.id]=n.value;});
    v.outputs.forEach(function(o){var r;try{r=parse(o.expr,names)(env);}catch(e){fail(p,e.message);}
      if(!Number.isFinite(r))fail(p,'calc output is not a number at the default values');
      if(o.id){if(names.indexOf(o.id)>=0)fail(p,'duplicate calc variable');names.push(o.id);env[o.id]=r;}});
    if(v.curve){if(!v.inputs.some(function(n){return n.id===v.curve.x;}))fail(p,'curve x is not an input');
      try{i=parse(v.curve.expr,names)(env);}catch(e){fail(p,e.message);}if(!Number.isFinite(i))fail(p,'calc curve is not a number at the default values');}
  }
}
function meaning(data){
  var sources=new Set(),terms=new Set(),sees=[];
  (data.sources||[]).forEach(function(x){if(sources.has(x.id))fail('sources','duplicate source id');sources.add(x.id);});
  (data.glossary||[]).forEach(function(g){if(terms.has(g.term))fail('glossary','duplicate term');terms.add(g.term);});
  var lessons=new Set(),heights={server:72,building:104,box:36,tile:8,wall:56,device:52,database:46,person:50,cloud:68,doc:46};
  data.modules.forEach(function(m,mi){m.lessons.forEach(function(l,li){
    var path='modules['+mi+'].lessons['+li+']',nodes=new Map();
    if(lessons.has(l.id))fail(path,'duplicate lesson id');lessons.add(l.id);
    if(l.scene){
      l.scene.nodes.forEach(function(n){if(nodes.has(n.id))fail(path,'duplicate node id');nodes.set(n.id,n);});
      l.scene.nodes.forEach(function(a,i){l.scene.nodes.slice(i+1).forEach(function(b){
        var dx=Math.abs(a.x-b.x),dy=Math.abs(a.y-b.y);
        if(dx+dy<2||(dx===1&&dy===1))fail(path,'overlapping nodes');
        var ax=(a.x-a.y)*32,bx=(b.x-b.y)*32,ay=(a.x+a.y)*16,by=(b.x+b.y)*16,front=ay>by?a:b;
        if(Math.abs(ax-bx)<56&&Math.abs(ay-by)>0&&Math.abs(ay-by)<heights[front.kind]+30)fail(path,'node hides another label');
      });});
      (l.scene.edges||[]).forEach(function(e){
        if(!nodes.has(e.from)||!nodes.has(e.to)||e.from===e.to)fail(path,'invalid edge');
        if(e.via==='straight')return;
        var a=nodes.get(e.from),b=nodes.get(e.to),route=[[a.x,a.y],[b.x,b.y]];
        if(a.x!==b.x&&a.y!==b.y)route.splice(1,0,e.via==='y'?[a.x,b.y]:[b.x,a.y]);
        route.slice(1).forEach(function(end,i){var start=route[i];nodes.forEach(function(n){
          if(n.id!==e.from&&n.id!==e.to&&n.x>=Math.min(start[0],end[0])&&n.x<=Math.max(start[0],end[0])&&n.y>=Math.min(start[1],end[1])&&n.y<=Math.max(start[1],end[1]))fail(path,'edge crosses another node');
        });});
      });
    }
    l.steps.forEach(function(st,si){
      var p=path+'.steps['+si+']',v=st.visual;
      (st.cite||[]).forEach(function(id){if(!sources.has(id))fail(p+'.cite','unknown source');});
      if(st.see&&(!st.see.volume||st.see.volume===data.meta.id))sees.push([p,st.see.lesson]);
      if(v)visual(v,p+'.visual');
      if(!l.scene&&!v)fail(p,'step needs a visual');
      if(v&&v.type==='quiz'&&v.answer>=v.options.length)fail(p,'quiz answer outside options');
      if(v||!l.scene)return;
      var shown=new Set(st.show||Array.from(nodes.keys()));
      ['show','focus','badges','marks'].forEach(function(k){
        var refs=st[k]||[];if(!Array.isArray(refs))refs=Object.keys(refs);
        refs.forEach(function(id){if(!nodes.has(id)||!shown.has(id))fail(p+'.'+k,'unknown or hidden node');});
      });
      (st.flows||[]).forEach(function(f){f.path.forEach(function(id){if(!nodes.has(id)||!shown.has(id))fail(p+'.flows','unknown or hidden node');});});
    });
  });});
  sees.forEach(function(x){if(!lessons.has(x[1]))fail(x[0]+'.see','unknown lesson');});
}
return function(data){check(data,schema,'course');meaning(data);return data;};
});