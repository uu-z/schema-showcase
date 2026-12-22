Explainer.define('visual:quiz',function(c){
var md=c.md,T=c.T;
return function(v){return {
  html:'<div class="quiz"><h4>'+md(v.question)+'</h4>'+v.options.map(function(o,i){return '<button data-i="'+i+'">'+md(o)+'</button>';}).join('')+'<p aria-live="polite"></p></div>',
  mount:function(el){var bs=Array.prototype.slice.call(el.querySelectorAll('button'));bs.forEach(function(b){b.onclick=function(){var ok=+b.getAttribute('data-i')===v.answer;
    bs.forEach(function(x){x.classList.remove('bad');});b.classList.add(ok?'ok':'bad');
    el.querySelector('p').innerHTML='<strong>'+(ok?T.right:T.wrong)+'</strong> '+(ok&&v.explain?md(v.explain):'');};});}
};};
});
