Explainer.define('visual:timeline',function(c){
var esc=c.esc,md=c.md;
return function(v){var cur=v.current==null?v.events.length-1:v.current;
return '<ol class="tl">'+v.events.map(function(e,i){return '<li class="'+(i>cur?'later ':i===cur?'now ':'')+esc(e.tone||'')+'"><time>'+esc(e.date)+'</time><i></i><div><b>'+md(e.title)+'</b>'+(e.text?'<p>'+md(e.text)+'</p>':'')+'</div></li>';}).join('')+'</ol>';};
});
