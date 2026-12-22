/* No subject-specific bootstrap: all content arrives as JSON. */
(function(){
var loader=Explainer.create('loader');
Explainer.openFile=loader.file;
Explainer.loadURL=loader.url;
loader.start();
})();