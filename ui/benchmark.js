// Synthetic inputs only. Timings depend on the machine and runtime.
const {inspectText}=require('./checks');
const acorn=require('./vendor/acorn');
for(const size of [100,1000,3000]){
 const src='if (item == 1) handle(item);\n'.repeat(size);
 const ms=[];
 for(let i=0;i<11;i++){
  const start=performance.now();
  const report=inspectText(src,'js',acorn);
  if(report.findings.filter(x=>x.code==='loose').length!==size)throw Error('count');
  if(i)ms.push(performance.now()-start);
 }
 ms.sort((a,b)=>a-b);
 console.log(size,'lines, median ms',((ms[4]+ms[5])/2).toFixed(2));
}
