const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const acorn=require('./vendor/acorn');
const {inspectText,changes}=require('./checks');
const review=s=>inspectText(s,'js',acorn);

test('syntax and conditions respect JS tokens',()=>{
 assert.deepEqual(review('if (a = b) f();\n// ==\nif (x == null) g("==");').findings,[{line:1,code:'assign'}]);
 assert.equal(review('export const x =').findings[0].code,'syntax');
 assert.deepEqual(changes(review('a != b'),review('a !== b')),[['loose',-1]]);
});
test('repetitions retain line numbers but no text',()=>{
 const r=inspectText('privateExample()\n'.repeat(8),'Rust');
 assert.deepEqual(r.findings,[{line:5,code:'repeat'}]);
 assert.doesNotMatch(JSON.stringify(r),/private/);
 assert.deepEqual(changes(r,review('a == b')),[]);
});
test('bounded scans',()=>{
 for(const s of [' ', 'a'.repeat(120001),'x\n'.repeat(5000)])assert.throws(()=>review(s),RangeError);
});
test('built lab switches locales, compares, exports, then clears sensitive data',()=>{
 const html=fs.readFileSync(__dirname+'/../OpenMaintainer.html','utf8');
 const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
 scripts.forEach(s=>new vm.Script(s));
 const nodes={},getElementById=id=>nodes[id]??={value:'0',selectedIndex:0,querySelectorAll:()=>[],click(){this.onclick()}};
 const el=k=>getElementById('lab'+k);
 let report;
 const document={getElementById,createElement:()=>({click(){},get outerHTML(){return this.textContent}})};
 const ctx=vm.createContext({acorn,document,TextEncoder,Blob:class{constructor(parts){report=parts[0]}},URL:{createObjectURL:()=>''},setTimeout:()=>{}});
 const engine=fs.readFileSync(__dirname+'/engine.js','utf8');
 const src=scripts.at(-1);
 vm.runInContext(src.slice(0,src.indexOf('const norm=')) + src.match(/const norm=.*?;\n/)[0] + engine + src.slice(src.indexOf('// Count repeated non-overlapping')),ctx);
 assert.match(el('Test').textContent,/contract 2/);
 el('Base').click();
 el('Code').value=el('Code').value.replace('==','===').replaceAll('isVisible','privateIdentifier');
 el('Run').click();
 assert.match(el('Report').textContent,/-1/);
 el('Locale').value='1';el('Locale').selectedIndex=1;el('Locale').onchange();
 assert.match(el('Report').textContent,/Variation/);
 el('Html').click();
 assert.doesNotMatch(report,/privateIdentifier|subject.mjs|export function/);
 el('Clear').click();
 assert.equal(el('Test').textContent,'');
 assert.equal(el('Code').value,'');
});
