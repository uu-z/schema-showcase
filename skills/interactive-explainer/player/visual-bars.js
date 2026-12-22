Explainer.define('visual:bars',function(c){
var esc=c.esc,md=c.md,PAL=c.PAL;
return function(v){var h='',mx;
{mx=Math.max.apply(null,v.items.map(function(b){return b.value;}))||1;
    h='<div class="bars">'+v.items.map(function(b){return '<span>'+esc(b.label)+'</span><div><i class="'+esc(b.tone||'')+'" style="width:'+Math.max(1,b.value/mx*100).toFixed(1)+'%"></i></div><b>'+esc(b.display||(b.value+(v.unit?' '+v.unit:'')))+'</b>';}).join('')+'</div>';}
return h;};
});
