// Student-workflow test, run by tools/check.py when Node.js is installed.
// Loads each bank page's script with a tiny fake DOM, then plays one flawed item:
// open it, mark the error, flag it, write a reason, submit; checks that feedback,
// the revision step, the answer key, saved progress and the ?validate=1 panel appear.
const fs=require('fs'),vm=require('vm'),assert=require('assert');
for(const file of process.argv.slice(2)){
 const html=fs.readFileSync(file,'utf8'); const script=html.match(/<script>\s*\(function\(\)\{[\s\S]*?<\/script>/)[0].replace(/^<script>/,'').replace(/<\/script>$/,'');
 const nodes={}, handlers={},saved={};
 function el(){return {innerHTML:'',textContent:'',value:'',dataset:{},style:{},classList:{toggle(){},contains(){return false},add(){},remove(){}},setAttribute(){},querySelectorAll(){return []},getBoundingClientRect(){return {top:0}},scrollIntoView(){},getAttribute(){return null}}}
 const document={querySelector(s){return nodes[s]||(nodes[s]=el())},querySelectorAll(){return []},addEventListener(t,fn){handlers[t]=fn}};
 const localStorage={getItem(k){return saved[k]||null},setItem(k,v){saved[k]=v}};
 const location={hash:'',search:''};const window={addEventListener(){}};
 const ctx={document,localStorage,location,window,history:{replaceState(a,b,h){location.hash=h}},console,Math,Set,URLSearchParams,setTimeout(){}};vm.createContext(ctx);vm.runInContext(script,ctx);
 assert(nodes['#item'].innerHTML.includes('Submit and see feedback'),'initial item rendered');
 const all=window.CL_BANK.ITEMS;let it=all.find(x=>x.verdict==='flawed');
 const target=(selector,attrs={})=>({id:attrs.id||'',closest(s){return s===selector?this:null},getAttribute(k){return attrs[k]??null}});
 handlers.click({target:target('[data-go]',{'data-go':String(it.id)}),preventDefault(){}});
 handlers.click({target:target('#resp [data-c]',{'data-c':it.errors[0]})});
 handlers.click({target:target('.vbtn',{'data-v':'flawed'})});
 const reason=target('none',{'data-f':'reason'}); reason.value='The explanation conflicts with the underlying scientific principle.';handlers.input({target:reason});
 handlers.click({target:target('none',{id:'submitBtn'})});
 assert(nodes['#item'].innerHTML.includes('Caught it, and in the right place.'),'flawed answer feedback');
 assert(nodes['#item'].innerHTML.includes('Revise your reasoning'),'revision shown');
 handlers.click({target:target('none',{id:'keyBtn'})});
 assert(nodes['#item'].innerHTML.includes('Answer key'),'answer key shown');
 assert(Object.keys(saved).length,'progress saved');
 const validatorScript=html.match(/<script src="(?:\.\.\/)+tools\/validate-core\.js"><\/script>\s*<script>([\s\S]*?)<\/script>/);
 assert(validatorScript,'browser validator scripts installed');
 const children=[]; const vdoc={title:file,createElement(){return {style:{},children:[],setAttribute(){},appendChild(x){this.children.push(x)}}},body:{appendChild(x){children.push(x)}}};
 const vctx={window:{CL_BANK:window.CL_BANK},document:vdoc,location:{search:'?validate=1'},URLSearchParams,console};vm.createContext(vctx);
 vm.runInContext(fs.readFileSync('tools/validate-core.js','utf8'),vctx);vm.runInContext(validatorScript[1],vctx);
 assert(children.length===1 && children[0].children[1].textContent.includes('0 error(s)'), 'browser validator report');
 console.log('PASS workflow logic and validator panel',file);
}
