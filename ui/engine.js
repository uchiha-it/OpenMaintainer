// Small supervised text models. Fit only the bundled examples, never user content.
function trainText(examples){
 function make(s){
  const terms=norm(s.replace(/([a-z])([A-Z])/g,'$1 $2')).match(/[\p{L}\p{N}]+/gu)||[];
  const v=new Set();
  for(const term of terms){
   if(term.length<2)continue;
   v.add('='+term);
   const w='^'+term+'$';
   for(let i=0;i+2<w.length;i++)v.add(w.slice(i,i+3))
  }
  return v
 }
 const docs=Object.entries(examples).flatMap(([k,a])=>a.map(s=>[k,make(s)]));
 const counts=new Map();
 for(const [,v] of docs)for(const x of v)counts.set(x,1+(counts.get(x)||0));
 const weight=x=>Math.log((docs.length+1)/((counts.get(x)||0)+1))+1;
 const length=v=>Math.sqrt([...v].reduce((n,x)=>n+weight(x)**2,0))||1;
 const vectors=docs.map(([k,v])=>[k,v,length(v)]);
 return s=>{
  const query=make(s.slice(0,256)),den=length(query),scores=new Map();
  for(const [k,v,n] of vectors){
   let dot=0;for(const x of v)if(query.has(x))dot+=weight(x)**2;
   scores.set(k,Math.max(scores.get(k)||0,dot/n/den))
  }
  const top=Array.from(scores).sort((x,y)=>y[1]-x[1]);
  return top[0][1]>=.27&&top[0][1]-top[1][1]>=.035?top[0][0]:'unknown'
 }
}
const predict=Object.fromEntries(Object.entries(D.training).map(([k,v])=>[k,trainText(v)]));
const roleNames=()=>t({boundary:"Bornes numériques",format:"Format du texte",predicate:"Conditions",aggregate:"Collections",unknown:"Comportement général"},
 {boundary:'Numeric boundaries',format:'Text formatting',predicate:'Conditions',aggregate:'Collections',unknown:'General behavior'});
const strategies=()=>t({boundary:"Testez avant, sur et après chaque borne.",format:"Testez le texte vide, les espaces et les caractères non latins.",predicate:"Testez les deux résultats en changeant une condition à la fois.",aggregate:"Testez une collection vide, un élément puis des doublons.",unknown:"Convenez d’une entrée et d’une sortie représentatives."},
 {boundary:'Check values just below, at and above each limit.',format:'Test empty text, whitespace and non-Latin characters.',predicate:'Exercise true and false outcomes, changing one condition at a time.',aggregate:'Exercise empty, singleton and repeated items.',unknown:'Agree on one representative input and output with the maintainer.'});
function classifyChange(s){
 const tag=/^(feat|fix|docs|refactor|test|perf|chore|build|ci|style)(?:\([^)]*\))?(!)?:/i.exec(s.trim());
 if(tag?.[2]||/^BREAKING CHANGE:/i.test(s))return 'breaking';
 if(tag)return ({feat:'feature',fix:'fix',docs:'docs'})[tag[1].toLowerCase()]||'quality';
 return predict.release(s)
}
function jsFacts(source,path,index,permissions){
 const notes=[];
 const tree=acorn.parse(source,{ecmaVersion:2024,sourceType:'module',locations:true,onComment:notes});
 const out=[];
 for(const statement of tree.body){
  const exposed=statement.type==='ExportNamedDeclaration';
  const declaration=exposed?statement.declaration:statement;
  if(!declaration)continue;
  const defs=declaration.type==='VariableDeclaration'?declaration.declarations.map(x=>[x.id?.name,x.init]):[[declaration.id?.name,declaration]];
  for(const [id,fn] of defs){
   if(!id||id.startsWith('_')||!['FunctionDeclaration','ArrowFunctionExpression','FunctionExpression'].includes(fn?.type))continue;
   const note=notes.filter(n=>n.end<=statement.start).at(-1);
   const doc=note&&!source.slice(note.end,statement.start).trim()&&note.type==='Block'&&note.value.startsWith('*')?note.value:'';
   const name=permissions.symbols&&/^[A-Za-z][A-Za-z0-9_]{0,79}$/.test(id)?id:'';
   const module=permissions.symbols&&/^(?:[A-Za-z0-9_-]+\/)*[A-Za-z0-9_-]+\.(mjs|js)$/.test(path)?path:'';
   const callable=!!(exposed&&module&&name&&!fn.async&&!fn.generator);
   const cases=[];
   if(callable&&permissions.examples){
    for(const line of doc.split('\n')){
     const m=/^\s*\*?\s*@example\s+(\w+)\((.*)\)\s*=>\s*(.*?)\s*$/.exec(line);
     if(m&&m[1]===name&&line.length<500&&cases.length<5){
      try{const pair=[JSON.parse('['+m[2]+']'),JSON.parse(m[3])];if(validCase(pair))cases.push(pair)}catch{}
     }
    }
   }
   let branches=0;
   const work=[fn.body];
   while(work.length){
    const node=work.pop();
    if(!node||typeof node!=='object')continue;
    if(['IfStatement','ConditionalExpression','ForStatement','ForOfStatement','ForInStatement','WhileStatement','DoWhileStatement','CatchClause','SwitchCase','LogicalExpression'].includes(node.type))branches++;
    for(const value of Object.values(node))if(value&&typeof value==='object')work.push(value)
   }
   out.push({lang:'js',file:index,name,module,callable,branches,params:fn.params.length,
    line:fn.loc.start.line,lines:fn.loc.end.line-fn.loc.start.line+1,documented:!!doc,cases})
   if(out.length>=400)return out
  }
 }
 return out
}
function literalValue(v,depth=0){
 if(depth>8)return false;
 if(v===null||typeof v==='boolean'||typeof v==='string')return true;
 if(typeof v==='number')return Number.isFinite(v)&&Math.abs(v)<=Number.MAX_SAFE_INTEGER;
 return (Array.isArray(v)||typeof v==='object')&&Object.entries(v).every(([k,a])=>k!=='__proto__'&&literalValue(a,depth+1))
}
function validCase(pair){
 return Array.isArray(pair)&&pair.length===2&&Array.isArray(pair[0])&&pair[0].length<=8&&literalValue(pair)&&JSON.stringify(pair).length<=4000
}
const identifiers=s=>typeof s==='string'&&/^[A-Za-z][A-Za-z0-9_]{0,79}$/.test(s);
const marks=['readme','license','contributing','changelog','security'];
function checkedReport(obj){
 const count=n=>Number.isSafeInteger(n)&&n>=0&&n<=1000000;
 if(obj?.schema!=='openmaintainer/2.1'||!['local','github','browser','sample'].includes(obj.origin)
    ||![obj.read,obj.files,obj.tests,obj.errors].every(count)||typeof obj.partial!=='boolean'
    ||!marks.every(k=>typeof obj.markers?.[k]==='boolean')||!Array.isArray(obj.symbols)||obj.symbols.length>400
    ||!Array.isArray(obj.changes)||obj.changes.length>200||!obj.changes.every(x=>typeof x==='string'&&x.length<=500)
    ||!['source','symbols','examples','subjects'].every(k=>typeof obj.access?.[k]==='boolean'))throw Error();
 for(const f of obj.symbols){
  if(!['py','js'].includes(f.lang)||![f.file,f.line,f.lines,f.params,f.branches].every(count)
     ||typeof f.documented!=='boolean'||typeof f.callable!=='boolean'
     ||typeof f.name!=='string'||(f.name&&!identifiers(f.name))
     ||typeof f.module!=='string'||f.module.length>1024
     ||(f.module&&!(f.lang==='py'?/^[A-Za-z]\w*(?:\.[A-Za-z]\w*)*$/:/^(?:[A-Za-z0-9_-]+\/)*[A-Za-z0-9_-]+\.(mjs|js)$/).test(f.module))
     ||!Array.isArray(f.cases)||f.cases.length>5||!f.cases.every(validCase))throw Error()
 }
 return obj
}
function signals(f){
 const flags=[];
 if(f.branches>=4)flags.push('branches');
 if(f.lines>45)flags.push('long');
 if(f.params>=5)flags.push('params');
 if(!f.documented)flags.push('docs');
 return flags
}
function health(x){
 const items=x.symbols,n=items.length;
 const coverage=items.filter(f=>f.documented).length;
 const clean=items.filter(f=>!signals(f).some(k=>k!=='docs')).length;
 const blocks=[
  ['docs',marks.filter(k=>x.markers[k]).length*8,40],
  ['tests',x.tests?20:0,20],
  ['api',n?Math.round(20*coverage/n):null,20],
  ['shape',n?Math.round(20*clean/n):null,20]
 ];
 const score=blocks.reduce((s,b)=>s+(b[1]||0),0),max=blocks.reduce((s,b)=>s+(b[1]===null?0:b[2]),0);
 return {score,max,blocks,n,coverage,clean}
}
function stringifyLiteral(x,py){
 if(!py)return JSON.stringify(x);
 if(x===null)return 'None';
 if(typeof x==='boolean')return x?'True':'False';
 if(Array.isArray(x))return '['+x.map(v=>stringifyLiteral(v,true)).join(', ')+']';
 if(typeof x==='object')return '{'+Object.entries(x).map(([k,v])=>JSON.stringify(k)+': '+stringifyLiteral(v,true)).join(', ')+'}';
 return JSON.stringify(x)
}
function testFile(symbols,lang){
 const py=lang==='py',header=py?['# Review these contracts before running in a trusted project.','import unittest','from importlib import import_module','','class ProposedTests(unittest.TestCase):']:['// Review these contracts before running in a trusted ESM project.',"import test from 'node:test';","import assert from 'node:assert/strict';"];
 let j=0;
 for(const f of symbols){
  if(f.lang!==lang||!f.callable||!f.name||!f.module)continue;
  for(const [args,want] of f.cases){
   const argv=args.map(v=>stringifyLiteral(v,py)).join(', '),expected=stringifyLiteral(want,py);
   j++;
   if(py)header.push('    def test_case_'+j+'(self):','        fn = getattr(import_module('+JSON.stringify(f.module)+'), '+JSON.stringify(f.name)+')','        self.assertEqual(fn('+argv+'), '+expected+')','');
   else header.push("test('contract "+j+"', async () => {","  const fn = (await import('./"+f.module+"'))['"+f.name+"'];","  assert.deepStrictEqual(fn("+argv+"), "+expected+");","});")
  }
 }
 return j?header.join('\n')+'\n':''
}
