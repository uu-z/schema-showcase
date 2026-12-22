Explainer.define('visual:chart',function(c){
var esc=c.esc,md=c.md,PAL=c.PAL;
return function(v){var h='',mx;
{var X=function(x){return 56+x*4.4;},Y=function(y){return 310-y*2.8;},c='';
    if(v.band)c+='<rect class="band '+esc(v.band.tone||'warn')+'" x="'+X(v.band.from)+'" y="30" width="'+(X(v.band.to)-X(v.band.from))+'" height="280"/>'+(v.band.label?'<text class="ct" x="'+X((v.band.from+v.band.to)/2)+'" y="48" text-anchor="middle">'+esc(v.band.label)+'</text>':'');
    c+='<path class="ax" d="M56,22V310H504"/>'+(v.yLabel?'<text class="cl" x="48" y="14">'+esc(v.yLabel)+'</text>':'')+(v.xLabel?'<text class="cl" x="504" y="332" text-anchor="end">'+esc(v.xLabel)+'</text>':'');
    v.lines.forEach(function(l){var col=PAL[l.color]||PAL.blue,e=l.points[l.points.length-1];
      c+='<polyline fill="none" stroke="'+col+'" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"'+(l.dashed?' stroke-dasharray="7 8"':'')+' points="'+l.points.map(function(q){return X(q[0])+','+Y(q[1]);}).join(' ')+'"/>'+
        '<text class="ct" fill="'+col+'" style="fill:'+col+'" text-anchor="end" x="'+Math.min(X(e[0])+34,548)+'" y="'+(Y(e[1])-10)+'">'+esc(l.label)+'</text>';});
    (v.points||[]).forEach(function(q){c+='<path class="gd" d="M56,'+Y(q.y)+'H'+X(q.x)+'V310"/><circle class="pt" cx="'+X(q.x)+'" cy="'+Y(q.y)+'" r="6.5"/><text class="ct" x="'+(X(q.x)+12)+'" y="'+(Y(q.y)+5)+'">'+esc(q.label)+'</text>';});
    h='<div class="chart"><svg viewBox="0 0 560 340">'+c+'</svg></div>';}
return h;};
});
