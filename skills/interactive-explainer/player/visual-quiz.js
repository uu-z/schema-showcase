Explainer.define('visual:quiz',function(c){
var esc=c.esc,md=c.md,PAL=c.PAL;
return function(v){var h='',mx;
h='<div class="quiz"><h4>'+md(v.question)+'</h4>'+v.options.map(function(o,i){return '<button data-i="'+i+'">'+md(o)+'</button>';}).join('')+'<p aria-live="polite"></p></div>';
return h;};
});
