Explainer.define('visual:calc',function(c){
var esc=c.esc,md=c.md,plot=Explainer.create('plot',c),parse=Explainer.create('expr');
function fix(v,d){return isFinite(v)?v.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d}):'—';}
function dec(s){var m=String(s==null?1:s).split('.')[1];return m?m.length:0;}
return function(v){
  var names=v.inputs.map(function(i){return i.id;}),outs=v.outputs.map(function(o){var f=parse(o.expr,names.slice());if(o.id)names.push(o.id);return f;}),curve=v.curve&&parse(v.curve.expr,names);
  return {
  html:'<div class="calc">'+(v.title?'<h4>'+md(v.title)+'</h4>':'')+'<div class="cgrid"><div class="cin">'+v.inputs.map(function(i,k){return '<label><span>'+esc(i.label)+'<b id="cv'+k+'"></b></span><input type="range" id="ci'+k+'" min="'+i.min+'" max="'+i.max+'" step="'+(i.step||1)+'" value="'+i.value+'" aria-label="'+esc(i.label)+'"></label>';}).join('')+
    '<div class="cout">'+v.outputs.map(function(o,k){return '<div><span>'+esc(o.label)+'</span><b id="co'+k+'" class="'+esc(o.tone||'')+'"></b></div>';}).join('')+'</div></div>'+(curve?'<div class="chart" id="cc"></div>':'')+'</div></div>',
  mount:function(el){
    function q(id){return el.querySelector('#'+id);}
    function run(env){v.outputs.forEach(function(o,k){var r=outs[k](env);if(o.id)env[o.id]=r;env['#'+k]=r;});return env;}
    function draw(){
      var env={};v.inputs.forEach(function(i,k){env[i.id]=+q('ci'+k).value;q('cv'+k).textContent=fix(env[i.id],dec(i.step))+(i.unit||'');});
      run(env);v.outputs.forEach(function(o,k){q('co'+k).textContent=fix(env['#'+k],o.digits==null?2:o.digits)+(o.unit||'');});
      if(!curve)return;
      var xi=v.inputs.filter(function(i){return i.id===v.curve.x;})[0],pts=[],lo=Infinity,hi=-Infinity,n,e,y;
      for(n=0;n<=40;n++){e=Object.assign({},env);e[xi.id]=xi.min+(xi.max-xi.min)*n/40;y=curve(run(e));if(isFinite(y)){pts.push([e[xi.id],y]);lo=Math.min(lo,y);hi=Math.max(hi,y);}}
      y=curve(env);if(pts.length<2)return;
      if(lo>0&&lo<hi*.6)lo=0;if(hi===lo)hi=lo+1;var pad=(hi-lo)*.08;
      q('cc').innerHTML=plot({xAxis:{min:xi.min,max:xi.max,unit:xi.unit},yAxis:{min:lo<0?lo-pad:lo,max:hi+pad},xLabel:v.curve.xLabel||xi.label,yLabel:v.curve.yLabel,lines:[{label:'',color:'blue',style:'area',points:pts}],points:isFinite(y)?[{x:env[xi.id],y:y,label:plot.num(y)}]:[]});
    }
    v.inputs.forEach(function(i,k){q('ci'+k).oninput=draw;});draw();
  }};
};
});
