/* Load local JSON offline, or explicitly selected same-origin JSON over HTTP. */
Explainer.define('loader',function(){
'use strict';
var serial=0;
function error(e){
  var el=document.getElementById('load-error');
  if(!el){el=document.createElement('p');el.id='load-error';el.setAttribute('role','alert');el.style.cssText='position:fixed;bottom:16px;left:16px;right:16px;z-index:30;background:var(--panel);color:var(--ink);border:1px solid var(--bad);padding:12px;border-radius:8px';document.body.appendChild(el);}
  el.textContent='JSON 加载失败 / Could not load JSON: '+e.message;
}
function mount(data,ticket){
  if(ticket!==serial)return;
  Explainer.mount(data);
  var el=document.getElementById('load-error');if(el)el.remove();
}
function file(){
  var input=document.getElementById('course-file');
  if(!input){input=document.createElement('input');input.id='course-file';input.type='file';input.accept='.json,application/json';input.hidden=true;input.setAttribute('aria-label','Load course JSON');document.body.appendChild(input);}
  input.value='';
  input.onchange=function(){if(!input.files[0])return;var ticket=++serial;input.files[0].text().then(function(text){mount(JSON.parse(text),ticket);}).catch(error);};
  input.click();
}
function url(source){
  var u=new URL(source,location.href),ticket=++serial;
  if(!/^https?:$/.test(u.protocol)||u.origin!==location.origin)return Promise.reject(new Error('Only same-origin HTTP JSON is supported'));
  return fetch(u.href,{credentials:'omit'}).then(function(r){if(!r.ok)throw new Error('HTTP '+r.status);return r.json();}).then(function(data){mount(data,ticket);});
}
function start(){
  var raw=document.getElementById('course-data').textContent.trim(),source=new URLSearchParams(location.search).get('course');
  if(raw.indexOf('__COURSE')!==0){try{mount(JSON.parse(raw),++serial);}catch(e){error(e);}}
  else{
    document.getElementById('app').innerHTML='<div class="empty"><h1>Interactive Explainer</h1><p>加载知识 JSON / Load a knowledge JSON</p><button class="btn" id="open-course">加载 JSON / Load JSON</button></div>';document.getElementById('open-course').onclick=file;
    /* A page opened from disk cannot list a folder, so the local library publishes its list as a script. */
    var s=document.createElement('script');s.src='domains/index.js';s.onerror=function(){s.remove();};document.head.appendChild(s);
  }
  if(source)url(source).catch(error);
}
return {file:file,url:url,start:start,report:error};
});
