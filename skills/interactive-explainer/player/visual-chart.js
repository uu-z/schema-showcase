Explainer.define('visual:chart',function(c){
var plot=Explainer.create('plot',c);
return function(v){return '<div class="chart">'+plot(v)+'</div>';};
});
