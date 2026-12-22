Explainer.define('visual:cards',function(c){
var esc=c.esc,md=c.md,PAL=c.PAL;
return function(v){var h='',mx;
h='<div class="cards">'+v.items.map(function(c){return '<div class="'+esc(c.tone||'')+'">'+(c.icon?'<span class="ic">'+esc(c.icon)+'</span>':'')+'<h4>'+md(c.title)+'</h4>'+(c.text?'<p>'+md(c.text)+'</p>':'')+'</div>';}).join('')+'</div>';
return h;};
});
