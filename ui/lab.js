;(() => {
 const words={
 title:['Local code review','Revue de code locale'],
 hint:['Paste or open one file. JavaScript gets syntax analysis. Other languages get text checks. No uploads or execution.','Collez du code ou ouvrez un fichier. Analyse syntaxique pour JavaScript, contrôles textuels pour les autres langages. Aucun envoi ni exécution.'],
 run:['Review','Analyser'],base:['Set baseline','Définir la référence'],
 demo:['Example','Exemple'],clear:['Clear all','Tout effacer'],
 lines:['Nonempty lines','Lignes non vides'],issues:['Findings','Observations'],
 wide:['Over 120 characters. Consider wrapping.','Plus de 120 caractères. Envisagez un retour à la ligne.'],
 merge:['Check the merge conflict marker.','Vérifiez le marqueur de conflit de fusion.'],
 repeat:['Four repeated lines. Consider extracting a function.','Quatre lignes répétées. Envisagez une fonction commune.'],
 loose:['Check types before switching to === or !==.','Vérifiez les types avant de passer à === ou !==.'],
 assign:['Assignment in a condition. Did you mean a comparison?','Affectation dans une condition. Vouliez-vous comparer ?'],
 syntax:['Module parsing failed. Check syntax.','Analyse du module impossible. Vérifiez la syntaxe.'],
 invalid:['Enter up to 120,000 characters and 5,000 lines or select a supported file.','Saisissez au maximum 120 000 caractères et 5 000 lignes ou choisissez un fichier compatible.'],
 change:['Count changes by rule','Variation par règle'],
 same:['Counts unchanged','Nombre inchangé'],
 print:['Print / PDF','Imprimer / PDF'],
 tests:['JavaScript test draft','Proposition de tests JavaScript'],
 warning:['Drafts contain identifiers and example values. Review them and adjust the module path before running. Excluded from reports.','Les tests contiennent des noms et valeurs des exemples. Vérifiez le chemin du module avant exécution. Exclus des rapports.'],
 more:['Advanced project and issue tools below are in English and French.','Les outils avancés ci-dessous sont disponibles en anglais et en français.'],
 ai:['Local model test suggestion','Suggestion de test du modèle local'],
 boundary:['Test at and around each limit.','Testez les valeurs proches des limites.'],
 aggregate:['Try empty and repeated items.','Testez une collection vide puis des doublons.'],
 predicate:['Cover true and false.','Testez les deux résultats booléens.'],
 format:['Try empty and non-Latin text.','Testez un texte vide et des caractères non latins.'],
 clean:['No rule fired. Correctness is still unverified.','Aucune alerte. Le bon fonctionnement reste à vérifier.'],
 pending:['Review to refresh the report.','Analysez pour actualiser le rapport.']
 };
 const el=k=>document.getElementById('lab'+k);
 const tr=k=>words[k][Number(el('Locale').value)];
 const sample='/**\n * @example isVisible(1) => true\n * @example isVisible("1") => false\n */\nexport function isVisible(value) {\n  return value == 1;\n}';
 let baseline=null, current=null;
 function reset(message='pending'){
  current=null;
  el('Stats').textContent=tr(message);
  el('Test').textContent=el('Report').textContent='';
  el('Contracts').hidden=el('Html').disabled=el('Pdf').disabled=true;
 }
 function run(save=false){
  reset();
  try {
   const src=el('Code').value, kind=el('Kind').value;
   const r=inspectText(src,kind,acorn);
   const facts=kind==='js'&&!r.findings.some(f=>f.code==='syntax')?
    jsFacts(src,'subject.mjs',1,{symbols:true,examples:true}):[];
   const tests=testFile(facts,'js');
   const lines=r.findings.slice(0,100).map(f=>'L'+f.line+' · '+tr(f.code));
   if(!lines.length)lines.push(tr('clean'));
   if(r.findings.length>100)lines.push('… +'+(r.findings.length-100));
   for(const f of facts.slice(0,20)){
    const role=predict.role(f.name);
    if(f.name&&role!=='unknown')lines.push('L'+f.line+' · '+tr('ai')+' · '+tr(role));
   }
   if(save)baseline=r;
   if(baseline?.kind===kind){
    const delta=changes(baseline,r);
    lines.push('\n'+tr('change'),...(delta.length?delta.map(([k,n])=>(n>0?'+':'')+n+' · '+tr(k)):[tr('same')]));
   }
   el('Stats').textContent=kind+'  /  '+tr('lines')+' '+r.lines+'  /  '+tr('issues')+' '+r.findings.length;
   el('Report').textContent=lines.join('\n\n');
   el('Test').textContent=tests;
   el('Contracts').hidden=!tests;
   el('Html').disabled=el('Pdf').disabled=false;
   current=r;
  }catch{reset('invalid')}
 }
 function locale(){
  const lab=document.getElementById('lab');
  lab.lang=['en','fr'][el('Locale').selectedIndex];
  lab.dir='ltr';
  lab.querySelectorAll('[data-lab]').forEach(n=>n.textContent=tr(n.dataset.lab));
  if(current)run();else reset();
 }
 let revision=0;
 el('Code').oninput=el('Kind').onchange=()=>{revision++;reset()};
 el('File').onchange=async e=>{
  const file=e.target.files[0];
  if(!file)return;
  const rev=++revision;
  e.target.value='';
  el('Code').value='';
  reset();
  try{
   const kind=new Map(Object.entries({js:'js',mjs:'js',ts:'TypeScript',py:'Python',go:'Go',rs:'Rust',rb:'Ruby',java:'Java',php:'PHP'})).get(file.name.split('.').pop().toLowerCase());
   if(!kind||file.size>480000)throw Error();
   const text=await file.text();
   if(rev!==revision)return;
   el('Kind').value=kind;el('Code').value=text;run();
  }catch{if(revision===rev)reset('invalid')}
 };
 el('Run').onclick=()=>run();
 el('Base').onclick=()=>run(true);
 el('Locale').onchange=locale;
 el('Clear').onclick=()=>{revision++;baseline=null;el('Code').value='';reset()};
 el('Demo').onclick=()=>{el('Clear').click();el('Kind').value='js';el('Code').value=sample;run()};
 el('Pdf').onclick=()=>window.print();
 el('Html').onclick=()=>{
  const pre=document.createElement('pre');
  pre.textContent=el('Stats').textContent+'\n\n'+el('Report').textContent;
  const html='<!doctype html><meta charset="utf-8"><title>OpenMaintainer</title><style>body{max-width:800px;margin:5% auto;color:#173354}pre{white-space:pre-wrap;font:16px/1.7 sans-serif}</style><body dir="'+document.getElementById('lab').dir+'"><h1>OpenMaintainer 3.0</h1>'+pre.outerHTML;
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([html],{type:'text/html'}));
  a.download='review.html';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
 };
 locale();el('Demo').click();
})();
