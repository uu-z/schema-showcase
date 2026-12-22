/* Shared plane for chart and calc: axes, ticks, lines, areas, bars, markers. */
Explainer.define('plot',function(c){
'use strict';
var esc=c.esc,PAL=c.PAL;
function ticks(a){if(a.ticks)return a.ticks;var span=a.max-a.min,step=Math.pow(10,Math.floor(Math.log10(span/4))),r=span/4/step,t=[],v;step*=r>=5?5:r>=2?2:1;for(v=Math.ceil(a.min/step-1e-9)*step;v<=a.max+step*1e-9;v+=step)t.push(+v.toFixed(10));return t;}
function num(v){var a=Math.abs(v);return v.toLocaleString('en-US',{maximumFractionDigits:a<10?2:a<1000?1:0});}
function plot(v){
  var xa=v.xAxis||{min:0,max:100},ya=v.yAxis||{min:0,max:100},L=64,R=504,T=30,B=310,s='';
  function X(x){return L+(x-xa.min)/(xa.max-xa.min)*(R-L);}
  function Y(y){return B-(y-ya.min)/(ya.max-ya.min)*(B-T);}
  var base=Y(ya.min<0&&ya.max>0?0:ya.min);
  if(v.band)s+='<rect class="band '+esc(v.band.tone||'warn')+'" x="'+X(v.band.from)+'" y="'+T+'" width="'+(X(v.band.to)-X(v.band.from))+'" height="'+(B-T)+'"/>'+(v.band.label?'<text class="ct" x="'+X((v.band.from+v.band.to)/2)+'" y="48" text-anchor="middle">'+esc(v.band.label)+'</text>':'');
  if(v.yAxis)ticks(ya).forEach(function(t){s+='<path class="tk" d="M'+L+','+Y(t)+'H'+R+'"/><text class="cl" text-anchor="end" x="'+(L-7)+'" y="'+(Y(t)+4)+'">'+esc(num(t)+(ya.unit||''))+'</text>';});
  if(v.xAxis)ticks(xa).forEach(function(t){s+='<path class="ax" d="M'+X(t)+','+B+'v5"/><text class="cl" text-anchor="middle" x="'+X(t)+'" y="'+(B+19)+'">'+esc(num(t)+(xa.unit||''))+'</text>';});
  s+='<path class="ax" d="M'+L+',22V'+B+'H'+R+'"/>'+(base<B-.5?'<path class="ax" d="M'+L+','+base+'H'+R+'"/>':'')+(v.yLabel?'<text class="cl" x="'+(L-8)+'" y="14">'+esc(v.yLabel)+'</text>':'')+(v.xLabel?'<text class="cl" x="'+R+'" y="'+(v.xAxis?346:332)+'" text-anchor="end">'+esc(v.xLabel)+'</text>':'');
  (v.lines||[]).forEach(function(l){var col=PAL[l.color]||PAL.blue,e=l.points[l.points.length-1],P=l.points.map(function(q){return X(q[0])+','+Y(q[1]);}).join(' ');
    if(l.style==='bars'){var w=Math.max(4,Math.min(30,(R-L)/l.points.length*.6));l.points.forEach(function(q){var y=Y(q[1]);s+='<rect x="'+(X(q[0])-w/2)+'" y="'+Math.min(y,base)+'" width="'+w+'" height="'+Math.max(1,Math.abs(base-y))+'" fill="'+col+'" stroke="var(--ink)" stroke-width="1.2" rx="2"/>';});}
    else{if(l.style==='area')s+='<polygon fill="'+col+'" opacity=".22" points="'+X(l.points[0][0])+','+base+' '+P+' '+X(e[0])+','+base+'"/>';
      s+='<polyline fill="none" stroke="'+col+'" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"'+(l.dashed?' stroke-dasharray="7 8"':'')+' points="'+P+'"/>';}
    if(l.label)s+='<text class="ct" style="fill:'+col+'" text-anchor="end" x="'+Math.min(X(e[0])+34,548)+'" y="'+(Y(e[1])-10)+'">'+esc(l.label)+'</text>';});
  (v.points||[]).forEach(function(q){var x=X(q.x),y=Y(q.y),left=x>R-110;s+='<path class="gd" d="M'+L+','+y+'H'+x+'V'+B+'"/><circle class="pt" cx="'+x+'" cy="'+y+'" r="6.5"/><text class="ct" x="'+(x+(left?-12:12))+'" y="'+(y-10)+'"'+(left?' text-anchor="end"':'')+'>'+esc(q.label)+'</text>';});
  return '<svg viewBox="0 0 560 '+(v.xAxis?354:340)+'">'+s+'</svg>';
}
plot.ticks=ticks;plot.num=num;
return plot;
});
