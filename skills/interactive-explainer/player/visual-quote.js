Explainer.define('visual:quote',function(c){
var esc=c.esc,md=c.md,PAL=c.PAL;
return function(v){var h='',mx;
h='<div class="quote"><q>'+md(v.text)+'</q>'+(v.by?'<cite>— '+esc(v.by)+'</cite>':'')+'</div>';
return h;};
});
