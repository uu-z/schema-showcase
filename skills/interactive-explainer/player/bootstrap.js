/* No subject-specific bootstrap: all content arrives as JSON. */
(function(){
var loader=Explainer.create('loader'),library=Explainer.create('library',{file:loader.file,report:loader.report});
Explainer.openFile=loader.file;
Explainer.loadURL=loader.url;
Explainer.registerIndex=library.registerIndex;
Explainer.registerDomain=library.registerDomain;
Explainer.openDomain=library.open;
loader.start();
})();
