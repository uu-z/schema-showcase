Explainer.define('visual:flow',function(c){
var esc=c.esc;
function wrap(s){var a=Array.from(s),w=0,i,cut=a.length,total=a.reduce(function(n,ch){return n+(ch.charCodeAt(0)>255?2:1);},0);
  if(total<=18)return [s];for(i=0;i<a.length;i++){w+=a[i].charCodeAt(0)>255?2:1;if(w>=total/2){cut=i+1;break;}}
  var sp=a.slice(0,cut+3).lastIndexOf(' ');if(sp>cut-5&&sp>0)cut=sp+1;return [a.slice(0,cut).join('').trim(),a.slice(cut).join('').trim()];}
return function(v){
  var layer={},by={},rows=[],W=168,H=50,GX=22,GY=44,s='',act=v.active;
  v.nodes.forEach(function(n){layer[n.id]=0;by[n.id]=n;});
  v.nodes.forEach(function(){v.links.forEach(function(l){if(layer[l.to]<layer[l.from]+1)layer[l.to]=layer[l.from]+1;});});
  v.nodes.forEach(function(n){(rows[layer[n.id]]=rows[layer[n.id]]||[]).push(n);});
  var cols=Math.max.apply(null,rows.map(function(r){return r.length;})),width=cols*(W+GX)-GX,pos={};
  rows.forEach(function(r,ri){var w=r.length*(W+GX)-GX;r.forEach(function(n,i){pos[n.id]=[(width-w)/2+i*(W+GX),ri*(H+GY)];});});
  v.links.forEach(function(l){var a=pos[l.from],b=pos[l.to],x1=a[0]+W/2,y1=a[1]+H,x2=b[0]+W/2,y2=b[1]-7,dim=act&&(act.indexOf(l.from)<0||act.indexOf(l.to)<0);
    s+='<g class="'+(dim?'dim':'')+'"><path class="fl" marker-end="url(#fa)" d="M'+x1+','+y1+'C'+x1+','+(y1+GY*.6)+' '+x2+','+(y2-GY*.6)+' '+x2+','+y2+'"/>'+(l.label?'<text class="fll" x="'+((x1+x2)/2)+'" y="'+((y1+y2)/2+4)+'">'+esc(l.label)+'</text>':'')+'</g>';});
  v.nodes.forEach(function(n){var p=pos[n.id],t=wrap(n.text);
    s+='<g class="fn '+esc(n.tone||'')+(act&&act.indexOf(n.id)<0?' dim':'')+'"><rect class="sh" x="'+(p[0]+3)+'" y="'+(p[1]+3)+'" width="'+W+'" height="'+H+'" rx="9"/><rect x="'+p[0]+'" y="'+p[1]+'" width="'+W+'" height="'+H+'" rx="9"/>'+t.map(function(line,i){return '<text x="'+(p[0]+W/2)+'" y="'+(p[1]+H/2+5+(i-(t.length-1)/2)*17)+'">'+esc(line)+'</text>';}).join('')+'</g>';});
  return '<div class="flow"><svg style="max-width:'+Math.round((width+14)*1.3)+'px" viewBox="-6 -6 '+(width+14)+' '+(rows.length*(H+GY)-GY+16)+'"><defs><marker id="fa" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="currentColor"/></marker></defs>'+s+'</svg></div>';};
});
