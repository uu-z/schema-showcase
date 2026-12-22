Explainer.define('visual:code',function(c){
var esc=c.esc,md=c.md,PAL=c.PAL;
return function(v){var h='',mx;
h='<pre class="code">'+v.code.split('\n').map(function(l,i){return '<span data-n="'+(i+1)+'"'+((v.highlight||[]).indexOf(i+1)>=0?' class="hl"':'')+'>'+(esc(l)||' ')+'</span>';}).join('')+'</pre>';
return h;};
});
