Explainer.define('scene', function(c){
'use strict';
var PAL=c.PAL,shade=c.shade,esc=c.esc,$=c.$,reduce=c.reduce;
function P(x,y,z){return [(x-y)*32,(x+y)*16-(z||0)];}
function pts(a){return a.map(function(p){return p[0].toFixed(1)+','+p[1].toFixed(1);}).join(' ');}
function lerp(a,b,t){return [a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];}
function box(cx,cy,w,d,h,col){
  var A=P(cx-w/2,cy-d/2),B=P(cx+w/2,cy-d/2),C=P(cx+w/2,cy+d/2),Dd=P(cx-w/2,cy+d/2);
  function up(p,k){return [p[0],p[1]-h*(k==null?1:k)];}
  return {s:'<polygon class="f" points="'+pts([Dd,C,up(C),up(Dd)])+'" fill="'+col+'"/><polygon class="f" points="'+pts([C,B,up(B),up(C)])+'" fill="'+shade(col,-.22)+'"/><polygon class="f" points="'+pts([up(A),up(B),up(C),up(Dd)])+'" fill="'+shade(col,.28)+'"/>',
    lf:function(u,v){return up(lerp(Dd,C,u),v);},rf:function(u,v){return up(lerp(C,B,u),v);}};
}
function seg(a,b,st){return '<line x1="'+a[0].toFixed(1)+'" y1="'+a[1].toFixed(1)+'" x2="'+b[0].toFixed(1)+'" y2="'+b[1].toFixed(1)+'" '+st+'/>';}
function shadow(p,rx){return '<ellipse cx="'+p[0]+'" cy="'+p[1]+'" rx="'+rx+'" ry="'+rx/2+'" fill="rgba(0,0,0,.14)"/>';}
var W='stroke="rgba(255,255,255,.3)" stroke-width="1.5"',K='stroke="rgba(0,0,0,.25)" stroke-width="1.2"';
var SPR={
 server:function(n,c){var b=box(n.x,n.y,.9,.9,72,c||PAL.ink),s=b.s,i;for(i=1;i<6;i++){s+=seg(b.lf(.12,i/6),b.lf(.88,i/6),W);var q=b.rf(.25,i/6);s+='<circle cx="'+q[0].toFixed(1)+'" cy="'+q[1].toFixed(1)+'" r="1.8" fill="#6fdc8c"/>';}return {s:s,top:86,foot:.9};},
 building:function(n,c){var b=box(n.x,n.y,1.1,1.1,104,c||PAL.gray),s=b.s,i;for(i=1;i<8;i++){s+=seg(b.lf(.15,i/8),b.lf(.85,i/8),'stroke="rgba(255,255,255,.55)" stroke-width="3" stroke-dasharray="5 4"')+seg(b.rf(.15,i/8),b.rf(.85,i/8),'stroke="rgba(255,255,255,.35)" stroke-width="3" stroke-dasharray="5 4"');}return {s:s,top:122,foot:1.1};},
 box:function(n,c){return {s:box(n.x,n.y,.9,.9,36,c||PAL.blue).s,top:50,foot:.9};},
 tile:function(n,c){return {s:box(n.x,n.y,1.3,1.3,8,c||PAL.paper).s,top:29,foot:1.3};},
 wall:function(n,c){var b=box(n.x,n.y,.24,1.4,56,c||PAL.red),s=b.s,i;for(i=1;i<5;i++)s+=seg(b.rf(0,i/5),b.rf(1,i/5),K);return {s:s,top:76,foot:.8};},
 device:function(n,c){var b=box(n.x,n.y,.9,.18,52,PAL.ink);return {s:b.s+'<polygon points="'+pts([b.lf(.08,.1),b.lf(.92,.1),b.lf(.92,.9),b.lf(.08,.9)])+'" fill="'+shade(c||PAL.blue,.35)+'"/>'+seg(b.lf(.2,.68),b.lf(.7,.68),W)+seg(b.lf(.2,.5),b.lf(.55,.5),W),top:72,foot:.55};},
 database:function(n,c){c=c||PAL.teal;var p=P(n.x,n.y),x=p[0],y=p[1]+4,h=46,s='<path class="f" d="M'+(x-26)+','+(y-h)+'v'+h+'a26,13 0 0 0 52,0v-'+h+'z" fill="'+c+'"/>';
   [14,28].forEach(function(k){s+='<path d="M'+(x-26)+','+(y-h+k)+'a26,13 0 0 0 52,0" fill="none" '+K+'/>';});
   return {s:s+'<ellipse class="f" cx="'+x+'" cy="'+(y-h)+'" rx="26" ry="13" fill="'+shade(c,.3)+'"/>',top:70,foot:.9};},
 person:function(n,c){var p=P(n.x,n.y),x=p[0],y=p[1];return {s:shadow(p,15)+'<path class="f" d="M'+(x-12)+','+(y+1)+'q0,-32 12,-32q12,0 12,32q-12,5 -24,0z" fill="'+(c||PAL.orange)+'"/><circle class="f" cx="'+x+'" cy="'+(y-40)+'" r="9.5" fill="#f3d0ae"/>',top:58,foot:.5};},
 cloud:function(n,c){var p=P(n.x,n.y),x=p[0],y=p[1]-34;return {s:shadow(p,24)+'<path class="f" d="M'+(x-30)+','+(y+10)+'a14,14 0 0 1 4,-27a18,18 0 0 1 34,-4a15,15 0 0 1 16,31z" fill="'+(c?shade(c,.6):'#fff')+'"/>',top:74,foot:.7};},
 doc:function(n,c){var p=P(n.x,n.y),x=p[0],y=p[1]-8,s=shadow(p,14)+'<rect class="f" x="'+(x-15)+'" y="'+(y-38)+'" width="30" height="40" rx="3" fill="'+(c?shade(c,.7):'#fff')+'"/>';
   [-28,-21,-14,-7].forEach(function(k,i){s+=seg([x-9,y+k],[x+(i==3?1:9),y+k],'stroke="rgba(0,0,0,.35)" stroke-width="1.6"');});return {s:s,top:58,foot:.5};}
};
function estW(t){var w=0,i;for(i=0;i<t.length;i++)w+=t.charCodeAt(i)>255?12.5:7.4;return w;}
function route(sc,e){var a=sc.by[e.from],b=sc.by[e.to];
  if(e.via==='straight'||a.x===b.x||a.y===b.y)return [[a.x,a.y],[b.x,b.y]];
  return e.via==='y'?[[a.x,a.y],[a.x,b.y],[b.x,b.y]]:[[a.x,a.y],[b.x,a.y],[b.x,b.y]];}
function pathD(g,z){return g.map(function(q,i){var p=P(q[0],q[1],z);return (i?'L':'M')+p[0].toFixed(1)+','+p[1].toFixed(1);}).join('');}
function plen(g){var s=0,i,a,b;for(i=1;i<g.length;i++){a=P(g[i-1][0],g[i-1][1]);b=P(g[i][0],g[i][1]);s+=Math.hypot(b[0]-a[0],b[1]-a[1]);}return s;}
var INK='stroke="currentColor"';
function glyph(k,col){
  var c=PAL[col]||null;
  switch(k){
   case 'lock':return '<rect x="-10" y="-7" width="20" height="14" rx="2" fill="'+(c||'#8fd19e')+'" '+INK+' stroke-width="1.6"/><rect x="-4" y="-1.5" width="8" height="6" rx="1" fill="#1d1b18"/><path d="M-2.5,-1.5v-2a2.5,2.5 0 0 1 5,0v2" fill="none" stroke="#1d1b18" stroke-width="1.5"/>';
   case 'key':return '<circle cx="-5" cy="0" r="4.5" fill="'+(c||PAL.yellow)+'" '+INK+' stroke-width="1.6"/><path d="M-.5,0h10M5,0v4M8.5,0v3" fill="none" '+INK+' stroke-width="2" stroke-linecap="round"/>';
   case 'coin':return '<circle r="7.5" fill="'+(c||PAL.yellow)+'" '+INK+' stroke-width="1.6"/><circle r="3.6" fill="none" stroke="rgba(0,0,0,.45)" stroke-width="1.3"/>';
   case 'doc':return '<rect x="-6.5" y="-8.5" width="13" height="17" rx="1.5" fill="'+(c?shade(c,.6):'#fff')+'" '+INK+' stroke-width="1.6"/><path d="M-3,-3h6M-3,1h6" stroke="#1d1b18" stroke-width="1.3"/>';
   case 'alert':return '<circle r="8" fill="'+(c||PAL.red)+'" '+INK+' stroke-width="1.6"/><path d="M0,-4.5v5M0,3.6v.6" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/>';
   case 'dot':return '<circle r="5.5" fill="'+(c||PAL.orange)+'" '+INK+' stroke-width="1.6"/>';
   default:return '<rect x="-10" y="-7" width="20" height="14" rx="2" fill="'+(c?shade(c,.6):'#fff')+'" '+INK+' stroke-width="1.6"/><path d="M-10,-6L0,2L10,-6" fill="none" stroke="#1d1b18" stroke-width="1.4"/>';
  }
}
function buildScene(sc){
  var by={},info={},x0=1e9,x1=-1e9,y0=1e9,y1=-1e9,gx0=1e9,gx1=-1e9,gy0=1e9,gy1=-1e9,s='',i;
  sc.nodes.forEach(function(n){by[n.id]=n;gx0=Math.min(gx0,n.x);gx1=Math.max(gx1,n.x);gy0=Math.min(gy0,n.y);gy1=Math.max(gy1,n.y);});
  var S={by:by,info:info,edges:sc.edges||[]};
  for(i=Math.floor(gx0)-16;i<=gx1+16;i++)s+=seg(P(i,gy0-16),P(i,gy1+16),'class="grid"');
  for(i=Math.floor(gy0)-16;i<=gy1+16;i++)s+=seg(P(gx0-16,i),P(gx1+16,i),'class="grid"');
  s+='<defs><marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="currentColor"/></marker></defs>';
  S.edges.forEach(function(e,k){var g=route(S,e),mid,a,b,best=0,j;
    for(j=1;j<g.length;j++){var l=plen([g[j-1],g[j]]);if(l>best){best=l;a=g[j-1];b=g[j];}}
    mid=P((a[0]+b[0])/2,(a[1]+b[1])/2);
    s+='<g class="edge'+(e.dashed?' dashed':'')+'" data-e="'+k+'"><path d="'+pathD(g,0)+'"'+(e.arrow?' marker-end="url(#arr)"':'')+'/>'+(e.label?'<text class="lbl elbl" x="'+mid[0].toFixed(1)+'" y="'+(mid[1]-7).toFixed(1)+'">'+esc(e.label)+'</text>':'')+'</g>';});
  sc.nodes.slice().sort(function(a,b){return (a.x+a.y)-(b.x+b.y);}).forEach(function(n){
    var sp=(SPR[n.kind]||SPR.box)(n,PAL[n.color]),p=P(n.x,n.y),ly=p[1]+sp.foot*16+17,hw=Math.max(40,estW(n.label||'')/2+8);
    info[n.id]={p:p,top:sp.top};
    x0=Math.min(x0,p[0]-hw);x1=Math.max(x1,p[0]+hw);y0=Math.min(y0,p[1]-sp.top-44);y1=Math.max(y1,ly+10);
    s+='<g class="node" data-n="'+esc(n.id)+'">'+sp.s+(n.icon?'<text x="'+p[0]+'" y="'+(p[1]-sp.top+(n.kind==='tile'?0:14)+4)+'" font-size="26" text-anchor="middle">'+esc(n.icon)+'</text>':'')+(n.label?'<text class="lbl" x="'+p[0]+'" y="'+ly.toFixed(1)+'">'+esc(n.label)+'</text>':'')+'</g>';});
  s+='<g class="dyn" id="dyn"></g>';
  var vw=x1-x0+80,vh=y1-y0+60,vx=x0-40,vy=y0-24;if(vw<540){vx-=(540-vw)/2;vw=540;}if(vh<400){vy-=(400-vh)/2;vh=400;}
  var svg=$('svg');svg.setAttribute('viewBox',[vx,vy,vw,vh].join(' '));svg.innerHTML=s;
  $('legend').innerHTML=(sc.legend||[]).map(function(l){return '<span><svg viewBox="-12 -9 24 18">'+glyph(l.token,l.color)+'</svg>'+esc(l.label)+'</span>';}).join('');
  return S;
}
function flowPath(S,ids){var out=[],i,j;
  for(i=1;i<ids.length;i++){var a=ids[i-1],b=ids[i],g=null,idx=-1;
    S.edges.forEach(function(e,k){if(g)return;if(e.from===a&&e.to===b){g=route(S,e);idx=k;}else if(e.from===b&&e.to===a){g=route(S,e).slice().reverse();idx=k;}});
    if(!g)g=[[S.by[a].x,S.by[a].y],[S.by[b].x,S.by[b].y]];
    if(idx>=0)S.hot[idx]=1;
    for(j=out.length?1:0;j<g.length;j++)out.push(g[j]);}
  return out;}
function applyScene(S,st){
  var all=!st.show,show={},foc=st.focus&&st.focus.length?{}:null,d='',svg=$('svg');
  (st.show||[]).forEach(function(i){show[i]=1;});if(foc)st.focus.forEach(function(i){foc[i]=1;});
  S.hot={};
  (st.flows||[]).forEach(function(f){
    var g=flowPath(S,f.path),len=plen(g),dur=Math.max(1.2,len/({slow:55,fast:170}[f.speed]||100)),n=f.count||1,k,path=pathD(g,12);
    for(k=0;k<n;k++){
      if(reduce){var m=g[Math.floor((g.length-1)/2)],m2=g[Math.floor((g.length-1)/2)+1]||m,q=P((m[0]+m2[0])/2,(m[1]+m2[1])/2,12);d+='<g transform="translate('+q[0]+','+q[1]+')">'+glyph(f.token,f.color)+'</g>';break;}
      d+='<g>'+glyph(f.token,f.color)+'<animateMotion dur="'+dur.toFixed(2)+'s" begin="-'+(k*dur/n).toFixed(2)+'s" repeatCount="indefinite" path="'+path+'"/></g>';}
  });
  Array.prototype.forEach.call(svg.querySelectorAll('.node'),function(el){var id=el.getAttribute('data-n');el.classList.toggle('off',!all&&!show[id]);el.classList.toggle('dim',!!foc&&!foc[id]);});
  Array.prototype.forEach.call(svg.querySelectorAll('.edge'),function(el){var k=+el.getAttribute('data-e'),e=S.edges[k],vis=all||(show[e.from]&&show[e.to]);
    el.classList.toggle('off',!vis);el.classList.toggle('hot',!!S.hot[k]);el.classList.toggle('dim',!!foc&&!S.hot[k]&&!(foc[e.from]&&foc[e.to]));});
  var mk={ok:['#5fa463','M-3.5,0l2.5,2.8l4.5,-5.5'],warn:['#e0a030','M0,-4v4.5M0,3.2v.5'],bad:['#d9534f','M-3,-3l6,6M3,-3l-6,6']};
  Object.keys(st.marks||{}).forEach(function(id){var I=S.info[id],m=mk[st.marks[id]];if(!I||!m)return;
    d+='<g transform="translate('+(I.p[0]+20)+','+(I.p[1]-I.top+6)+')"><circle r="9" fill="'+m[0]+'" '+INK+' stroke-width="1.6"/><path d="'+m[1]+'" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>';});
  Object.keys(st.badges||{}).forEach(function(id){var I=S.info[id],t=st.badges[id];if(!I)return;var w=estW(t)+22,x=I.p[0]-w/2,y=I.p[1]-I.top-34;
    d+='<g class="badge"><rect class="sh" x="'+(x+2)+'" y="'+(y+2.5)+'" width="'+w+'" height="24" rx="12"/><rect x="'+x+'" y="'+y+'" width="'+w+'" height="24" rx="12"/><text x="'+I.p[0]+'" y="'+(y+16.5)+'">'+esc(t)+'</text></g>';});
  $('dyn').innerHTML=d;
}


return {build:buildScene,apply:applyScene};
});
