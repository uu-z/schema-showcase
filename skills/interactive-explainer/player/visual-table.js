Explainer.define('visual:table',function(c){
var md=c.md;
var NUM=/^[-+−(]?[¥$€£]?\s?[\d.,]+\s?[%‰万亿元年月天倍bpxKMB]*\)?$/;
return function(v){var hl=v.highlight||[],tot=v.total||[],num=v.headers.map(function(h,j){return j>0&&v.rows.every(function(r){return r[j]===''||NUM.test(r[j]);});});
return '<div class="tbl">'+(v.caption?'<h4>'+md(v.caption)+'</h4>':'')+'<table><thead><tr>'+v.headers.map(function(h,j){return '<th'+(num[j]?' class="n"':'')+'>'+md(h)+'</th>';}).join('')+'</tr></thead><tbody>'+
  v.rows.map(function(r,i){return '<tr class="'+(hl.indexOf(i)>=0?'hl ':'')+(tot.indexOf(i)>=0?'tot':'')+'">'+r.map(function(x,j){return '<td'+(num[j]?' class="n"':'')+'>'+md(x)+'</td>';}).join('')+'</tr>';}).join('')+'</tbody></table></div>';};
});
