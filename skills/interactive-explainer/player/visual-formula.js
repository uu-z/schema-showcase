Explainer.define('visual:formula',function(c){
var esc=c.esc,md=c.md;
function math(s){return esc(s).replace(/\^\(([^)]*)\)|\^([\w.+\-]+)/g,function(m,a,b){return '<sup>'+(a||b)+'</sup>';}).replace(/_\(([^)]*)\)|_([^\s()+\-−×÷=,\/\]]+)/g,function(m,a,b){return '<sub>'+(a||b)+'</sub>';});}
return function(v){
return '<div class="fml"><div class="eq">'+math(v.formula)+'</div>'+((v.vars||[]).length?'<dl>'+v.vars.map(function(x){return '<dt>'+math(x.sym)+'</dt><dd>'+md(x.text)+'</dd>';}).join('')+'</dl>':'')+
  (v.example?'<div class="ex">'+math(v.example)+(v.result?' <b>'+math(v.result)+'</b>':'')+'</div>':(v.result?'<div class="ex"><b>'+math(v.result)+'</b></div>':''))+'</div>';};
});
