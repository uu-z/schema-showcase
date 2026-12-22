/* Safe arithmetic for calc visuals: a parser, never eval. */
Explainer.define('expr',function(){
'use strict';
var FN={min:Math.min,max:Math.max,pow:Math.pow,ln:Math.log,exp:Math.exp,sqrt:Math.sqrt,abs:Math.abs,round:Math.round};
return function(src,names){
  var re=/\s*(?:(\d+(?:\.\d+)?)|([A-Za-z_]\w*)|([-+*\/^(),]))/y,toks=[],m,i=0,p=0;
  src=String(src).replace(/\s+$/,'');
  while(i<src.length){re.lastIndex=i;m=re.exec(src);if(!m)throw new Error('bad expression near "'+src.slice(i,i+8)+'"');toks.push(m[1]!==undefined?{n:+m[1]}:m[2]?{id:m[2]}:{op:m[3]});i=re.lastIndex;}
  function peek(o){return p<toks.length&&toks[p].op===o;}
  function eat(o){if(!peek(o))throw new Error('expected '+o);p++;}
  function bin(next,ops){return function(){var a=next();while(p<toks.length&&ops[toks[p].op]){a=(function(a,f,b){return function(e){return f(a(e),b(e));};})(a,ops[toks[p++].op],next());}return a;};}
  function unary(){if(peek('-')){p++;var a=unary();return function(e){return -a(e);};}return power();}
  function power(){var a=atom();if(peek('^')){p++;var b=unary();return function(e){return Math.pow(a(e),b(e));};}return a;}
  function atom(){var t=toks[p++];if(!t)throw new Error('unexpected end of expression');
    if(t.n!==undefined)return function(){return t.n;};
    if(t.id){
      if(peek('(')){if(!Object.prototype.hasOwnProperty.call(FN,t.id))throw new Error('unknown function '+t.id);p++;var args=[expr()];while(peek(',')){p++;args.push(expr());}eat(')');return function(e){return FN[t.id].apply(null,args.map(function(f){return f(e);}));};}
      if(names.indexOf(t.id)<0)throw new Error('unknown variable '+t.id);
      return function(e){return e[t.id];};}
    if(t.op==='('){var a=expr();eat(')');return a;}
    throw new Error('unexpected '+t.op);}
  var term=bin(unary,{'*':function(a,b){return a*b;},'/':function(a,b){return a/b;}});
  var expr=bin(term,{'+':function(a,b){return a+b;},'-':function(a,b){return a-b;}});
  var f=expr();if(p<toks.length)throw new Error('unexpected token in expression');
  return f;
};
});
