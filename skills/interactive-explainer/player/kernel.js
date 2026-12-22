/* Microkernel: module registration, validated mounting and session disposal only. */
(function(root){
'use strict';
var modules=Object.create(null),dispose=null;
var kernel={
  define:function(name,factory){
    if(modules[name])throw new Error('Duplicate player module: '+name);
    modules[name]=factory;
  },
  create:function(name,context){
    if(!modules[name])throw new Error('Unsupported player module: '+name);
    return modules[name](context);
  },
  mount:function(data){
    kernel.create('validation')(data);
    if(dispose)dispose();
    dispose=kernel.create('ui',data);
    if(typeof document!=='undefined'&&typeof CustomEvent==='function')document.dispatchEvent(new CustomEvent('explainer:loaded',{detail:{id:data.meta.id}}));
  },
  mounted:function(){return !!dispose;},
  destroy:function(){if(dispose)dispose();dispose=null;}
};
root.Explainer=kernel;
})(typeof window==='undefined'?globalThis:window);