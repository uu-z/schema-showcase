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
function meaning(data){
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
      if(!l.scene&&!v)fail(p,'step needs a visual');
      if(v&&v.type==='quiz'&&v.answer>=v.options.length)fail(p,'quiz answer outside options');
      if(v&&v.type==='chart'&&v.band&&v.band.from>=v.band.to)fail(p,'invalid chart band');
      if(v||!l.scene)return;
      var shown=new Set(st.show||Array.from(nodes.keys()));
      ['show','focus','badges','marks'].forEach(function(k){
        var refs=st[k]||[];if(!Array.isArray(refs))refs=Object.keys(refs);
        refs.forEach(function(id){if(!nodes.has(id)||!shown.has(id))fail(p+'.'+k,'unknown or hidden node');});
      });
      (st.flows||[]).forEach(function(f){f.path.forEach(function(id){if(!nodes.has(id)||!shown.has(id))fail(p+'.flows','unknown or hidden node');});});
    });
  });});
}
return function(data){check(data,schema,'course');meaning(data);return data;};
});