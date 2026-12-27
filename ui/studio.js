// Keep all project data in this tab. No HTML interpolation of project strings.
function element(tag,text,cls){
 const el=document.createElement(tag);
 if(text!==undefined)el.textContent=text;
 if(cls)el.className=cls;
 return el
}
function control(label,fn,cls,id){
 const b=element('button',label,cls);if(id)b.id=id;b.onclick=fn;return b
}
function saveLocal(filename,content){
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([content],{type:'text/plain;charset=utf-8'}));
 a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
function emptyProject(){
 return {schema:'openmaintainer/2.1',origin:'browser',files:0,read:0,tests:0,errors:0,partial:false,
  markers:Object.fromEntries(marks.map(k=>[k,false])),symbols:[],changes:[],access:{source:false,symbols:false,examples:false,subjects:false}}
}
function sampleProject(){
 const s=JSON.parse(JSON.stringify(D.project));
 s.origin='sample';s.changes=D.changes;s.access.subjects=true;
 s.symbols.push(...jsFacts(D.javascript,'status.js',++s.read,s.access));return checkedReport(s)
}
let desk=sampleProject(),section=0,focusSymbol=1,historyLog=[],versionLabel='Unreleased',inference=true;
const tabs=()=>t(["Revue du code","Tests","Documentation API","Version","Assistant","Confidentialité"],['Code review','Tests','API docs','Release','Assistant','Privacy']);
const titleOf=(f,i)=>f.name||t("Fonction ",'Function ')+(i+1);
const fileHint=f=>f.lang.toUpperCase()+' · '+(f.module||t("Fichier ",'File ')+f.file)+' · '+t("Ligne ",'Line ')+f.line;
const ruleText=()=>t({branches:"Décomposez les décisions complexes et testez chaque chemin.",long:"Plus de 45 lignes. Vérifiez les responsabilités de cette fonction.",params:"Au moins cinq paramètres. Regroupez les entrées liées.",docs:"Documentez les entrées et la sortie avec un exemple."},
 {branches:'Break complex decisions into named steps and test the paths.',long:'This function exceeds 45 lines. Look for distinct responsibilities.',params:'Five or more parameters. Consider grouping related inputs.',docs:'Document inputs and the result with a worked example.'});
const role=f=>inference?predict.role(f.name):'unknown';
const caseCount=()=>desk.symbols.reduce((n,f)=>n+f.cases.length,0);
const flagsCount=()=>desk.symbols.filter(f=>signals(f).length).length;
const metricNames=()=>t({docs:"Fichiers du projet",tests:"Présence de tests",api:"Fonctions documentées",shape:"Simplicité des fonctions"},{docs:'Project files',tests:'Test files present',api:'Documented functions',shape:'Function simplicity'});
function privateSummary(){
 const h=health(desk);
 return {version:'2.1.0',scope:desk.origin,partial:desk.partial,files:desk.files,source_files:desk.read,
  parse_errors:desk.errors,functions:h.n,documented:h.coverage,score:h.score,applicable_points:h.max,
  checks:h.blocks,review_candidates:flagsCount(),test_cases:caseCount(),release_groups:Object.fromEntries(Object.entries(groupChanges()).map(([k,v])=>[k,v.length]))}
}
function startProject(x){
 $('changeInput').onchange=null;
 desk=x;focusSymbol=0;
 desk.symbols.forEach((f,i)=>{if(signals(f).length>signals(desk.symbols[focusSymbol]).length)focusSymbol=i});
 historyLog=[];section=0;versionLabel='Unreleased';drawDesk()
}
function visit(i){
 section=i;drawDesk();
 if(innerWidth<800)$('studioTabs').scrollIntoView({block:'start'})
}
function drawDesk(){
 put('studioLink',t("Projet",'Project'));
 put('studioName',t("Revue du projet",'Project review'));
 put('studioSource','OpenMaintainer 2.1  ·  '+({sample:t("Projet fictif",'Synthetic project'),browser:t("Sélection locale",'Local selection'),github:t("Rapport GitHub",'GitHub report'),local:t("Rapport Python",'Python report')})[desk.origin]);
 put('resetDesk',t("Démo",'Demo'));put('openStudio',t("Ouvrir le projet",'Open project'));put('deskExport',t("Exporter la synthèse",'Export summary'));
 put('studioAlert',desk.partial?t("Revue partielle. Vérifiez les limites et les fichiers illisibles.",'Partial review. Check size caps and unreadable files.'):!desk.access.source?t("Inventaire seul. Activez l’analyse du code pour examiner les fonctions.",'Inventory only. Enable source analysis when opening files to inspect functions.'):'');
 const h=health(desk),c=caseCount();
 const metrics=[
 [t("Santé du projet",'Project health'),h.score+' / '+h.max,t("Voir le barème",'Inspect rubric'),5],
 [t("Fonctions",'Functions'),h.n,desk.read+t(" fichiers analysés",' files analyzed'),2],
 [t("À examiner",'Review queue'),flagsCount(),t("Fonctions à revoir",'Functions with findings'),0],
 [t("Cas de test",'Test cases'),c,t("Vérifiez avant exécution",'Review before running'),1]
 ];
 $('pulse').replaceChildren();
 metrics.forEach(([name,value,info,dest],i)=>{
  const tile=control('',()=>visit(dest)),desc=element('div',name);
  desc.append(element('strong',value),element('small',info));tile.append(desc);
  if(i===0){
   const ring=element('div',undefined,'ring'),pc=Math.round(h.score*100/h.max);
   ring.style.setProperty('--pc',pc+'%');ring.append(element('span',pc+'%'));tile.append(ring)
  }else{
   const wrap=element('div',undefined,'icon');wrap.style.setProperty('--bg',colors[i===1?0:i===2?1:3][0]);wrap.style.setProperty('--ink',colors[i===1?0:i===2?1:3][1]);wrap.innerHTML=icon(i===1?0:i===2?2:3);tile.append(wrap)
  }
  $('pulse').append(tile)
 });
 $('studioTabs').replaceChildren();
 tabs().forEach((label,i)=>{const b=control(label,()=>visit(i),'','studioTab'+i);b.setAttribute('aria-pressed',String(section===i));$('studioTabs').append(b)});
 put('studioFoot',t("Mémoire temporaire. La synthèse exclut noms et textes. Vérifiez les autres fichiers avant partage.",'Tab memory only. Summary omits names and text. Review other downloads before sharing.'));
 const main=$('workbench');main.replaceChildren();
 const split=element('div',undefined,'studioSplit'),left=element('div'),right=element('div');
 split.append(left,right);main.append(split);
 [drawCode,drawTests,drawDocs,drawRelease,drawAssistant,drawPrivacy][section](left,right)
}
function picker(left,right,display){
 const s=desk.symbols;
 left.append(element('h2',t("Index des fonctions",'Function index')+' · '+s.length));
 if(!s.length){
  left.append(element('p',t("Ouvrez des fichiers JavaScript ou un rapport Python avec analyse du code.",'Open JavaScript files or a source-enabled Python report.'),'muted'),control(t("Ouvrir le projet",'Open project'),openDesk,'primary'));
  right.append(element('p',t("Aucune fonction compatible.",'No supported functions in this selection.')));return
 }
 const filter=element('input');filter.type='search';filter.placeholder=t("Nom ou ligne",'Find by name or line');filter.setAttribute('aria-label',filter.placeholder);
 const list=element('div',undefined,'studioRows');
 left.append(filter,list);
 function show(){
  list.replaceChildren();
  const q=filter.value.trim().toLowerCase();
  s.map((f,i)=>({f,i})).filter(({f,i})=>(titleOf(f,i)+' '+fileHint(f)).toLowerCase().includes(q))
   .sort((a,b)=>signals(b.f).length-signals(a.f).length).forEach(({f,i})=>{
    const row=control('',()=>{focusSymbol=i;show();if(innerWidth<800)right.scrollIntoView({block:'start'})});
    row.dataset.index=i;row.setAttribute('aria-current',String(i===focusSymbol));
    const d=element('div');d.append(element('code',titleOf(f,i)),element('small',fileHint(f)));
    const n=section===1?f.cases.length:signals(f).length;
    const badge=element('span',String(n)+' '+(section===1?t("cas",'cases'):t("notes",'notes')),'pill');
    const k=section===1?(n?3:0):(n?1:3);badge.style.setProperty('--bg',colors[k][0]);badge.style.setProperty('--ink',colors[k][1]);
    row.append(d,badge);list.append(row)
   });
  right.replaceChildren();
  if(!list.children.length){right.append(element('p',t("Aucun résultat",'No results')));return}
  if(!list.querySelector('[aria-current=true]')){focusSymbol=Number(list.firstChild.dataset.index);show();return}
  const f=s[focusSymbol];right.append(element('h2',titleOf(f,focusSymbol)),element('small',fileHint(f)));
  display(f)
 }
 filter.oninput=show;show()
}
function drawCode(left,right){
 picker(left,right,f=>{
  right.append(element('p',f.lines+t(" lignes · ",' lines · ')+f.params+t(" paramètres · ",' parameters · ')+f.branches+t(" décisions",' decision nodes'),'muted'));
  const flags=signals(f);
  if(!flags.length)right.append(element('p',t("Aucune alerte selon ces quatre règles.",'No findings from these four maintenance checks.'),'answer'));
  for(const flag of flags)right.append(element('p',ruleText()[flag],'statsNote'));
  const inferred=role(f);
  const refactor=t({boundary:"Séparez les bornes du calcul et précisez les cas hors limites.",format:"Séparez la normalisation du formatage et gardez des exemples multilingues.",predicate:"Nommez les conditions et isolez les exceptions.",aggregate:"Documentez le cas vide et l’importance de l’ordre."},{boundary:'Isolate the range policy from arithmetic and define out-of-range behavior.',format:'Separate normalization from display formatting and keep multilingual examples.',predicate:'Name complex conditions and isolate exceptional cases from the default path.',aggregate:'Document empty-input behavior and whether order is significant.'});
  if(inferred!=='unknown')right.append(element('h3',t("Suggestion locale selon le nom",'Local suggestion from the function name')),element('p',refactor[inferred],'muted'));
  right.append(element('h3',t("Test proposé · ",'Test suggestion · ')+roleNames()[role(f)]),element('p',strategies()[role(f)],'muted'),
   control(t("Préparer les tests",'Prepare tests'),()=>visit(1),'primary'))
 })
}
function drawTests(left,right){
 picker(left,right,f=>{
  right.append(element('p',strategies()[role(f)],'answer'));
  if(!f.callable){right.append(element('p',t("Activez les noms de fonctions importables dans le rapport.",'Generation requires a supported named, importable function. Enable names when preparing the report.')));return}
  if(f.cases.length)right.append(element('pre',testFile([f],f.lang)));
  else right.append(element('p',t("Ajoutez un exemple avec résultat explicite.",'No documented result. Add an explicit example.'),'muted'));
  const a=element('input'),b=element('input'),note=element('p');
  a.placeholder=t("Arguments JSON, par exemple [5]",'JSON arguments, e.g. [5]');b.placeholder=t("Résultat JSON, par exemple 10",'Expected JSON, e.g. 10');
  for(const el of [a,b]){el.dir='ltr';el.autocomplete='off';el.spellcheck=false;el.setAttribute('aria-label',el.placeholder);el.maxLength=1800}
  a.id='testArgs';b.id='testWant';
  right.append(element('h3',t("Ajouter un exemple local",'Add local example')),a,b,note);
  if(f.params===1&&inference){
   const candidates=proposedInputs(f);
   if(candidates.length){
    const choices=element('div',undefined,'flex wrap');
    for(const args of candidates)choices.append(control(JSON.stringify(args),()=>{a.value=JSON.stringify(args);b.value='';b.focus()},'plain'));
    right.append(element('p',t("Entrées proposées. Vérifiez la sortie attendue.",'Suggested inputs. Supply a reviewed expected result.'),'muted'),choices)
   }
  }
  const acts=element('div',undefined,'flex wrap');
  const add=control(t("Ajouter un cas",'Add case'),()=>{
   try{
    const example=[JSON.parse(a.value),JSON.parse(b.value)];
    if(!validCase(example)||f.cases.length>=8)throw Error();
    if(f.cases.some(x=>JSON.stringify(x[0])===JSON.stringify(example[0]))) {
     note.textContent=t("Ces entrées existent déjà.",'An example with these inputs already exists.');return
    }
    f.cases.push(example);drawDesk()
   }catch{note.textContent=t("Vérifiez le JSON. Huit cas et huit arguments maximum.",'Check JSON, maximum eight cases and eight arguments.')}
  },'','addCase');acts.append(add);
  if(f.cases.length)acts.append(control(t("Retirer le dernier",'Remove last'),()=>{f.cases.pop();drawDesk()}));
  right.append(acts)
 });
 const buttons=element('div',undefined,'flex wrap');
 for(const lang of ['py','js']){
  const src=testFile(desk.symbols,lang);
  if(src)buttons.append(control(lang==='py'?'Python · unittest':'JavaScript · node:test',()=>saveLocal(lang==='py'?'test_contracts.py':'contracts.test.mjs',src),'primary','export'+lang))
 }
 left.append(buttons,element('p',t("Ces fichiers contiennent noms, entrées et sorties. Vérifiez avant exécution dans un projet fiable.",'Files contain names, inputs and expected results. Review before running in a trusted project.'),'muted'))
}
function docsText(){
 const out=['# API · OpenMaintainer', '',t("Brouillon généré. Vérifiez les suggestions de tests.",'Generated structural draft. Review inferred test advice before adoption.')];
 desk.symbols.forEach((f,i)=>{
  out.push('','## '+titleOf(f,i),'',fileHint(f),'',t("Nombre de paramètres",'Parameter count')+' · '+f.params,
   f.documented?t("Documentation présente.",'Source documentation present.'):t("Décrivez les entrées et la sortie.",'Describe the inputs and return value.'),
   '',t("Test proposé",'Suggested test')+' · '+strategies()[role(f)]);
  if(role(f)!=='unknown')out.push('',t("Rôle estimé selon le nom",'Inferred role from name')+' · '+roleNames()[role(f)]);
  if(f.cases.length)out.push('',t("Exemples d’entrées et de sorties",'Input and result examples'),'','```json',JSON.stringify(f.cases,null,2),'```')
 });return out.join('\n')
}
function proposedInputs(f){
 const suggestions=({boundary:[[-1],[0],[1]],predicate:[[false],[true]],format:[[''],['  a  '],['éà']],aggregate:[[[]],[[1]],[[1,1]]],unknown:[]})[role(f)];
 return suggestions.filter(a=>!f.cases.some(c=>JSON.stringify(c[0])===JSON.stringify(a)))
}
function drawDocs(left,right){
 left.append(element('h2',t("Référence API",'API reference')),element('p',t("Générez une référence avec emplacements, paramètres et exemples.",'Generate a reference with locations, parameter counts and example contracts.'),'muted'));
 const area=element('textarea');area.rows=15;area.dir='auto';area.spellcheck=false;area.value=docsText();area.setAttribute('aria-label','Markdown');
 left.append(area,control(t("Télécharger le guide",'Download guide'),()=>saveLocal('API.md',area.value),'primary','saveDocs'));
 right.append(element('h2',t("Mettre à jour un guide",'Update an existing guide')),element('p',t("Collez le Markdown pour actualiser une copie. L’original reste intact.",'Paste Markdown to append or replace the generated section in a new copy. The original stays untouched.')));
 const old=element('textarea');old.id='oldGuide';old.rows=9;old.spellcheck=false;old.placeholder='README.md';old.setAttribute('aria-label','README.md');
 const message=element('p');
 right.append(old,control(t("Télécharger la copie",'Download updated copy'),()=>{
  const a='<!-- om:api:start -->',b='<!-- om:api:end -->',doc=old.value;
  const block=a+'\n'+area.value+'\n'+b;
  if(area.value.includes(a)||area.value.includes(b)||doc.split(a).length!==doc.split(b).length||doc.split(a).length>2||doc.indexOf(a)>doc.indexOf(b)){
   message.textContent=t("Vérifiez les marqueurs de section.",'Check generated section markers.');return
  }
  const next=doc.includes(a)?doc.slice(0,doc.indexOf(a))+block+doc.slice(doc.indexOf(b)+b.length):doc+'\n\n'+block+'\n';
  saveLocal('README-updated.md',next)
 },'','updateGuide'),message,element('p',t("Modifications temporaires. Téléchargez avant de partir.",'Edits are temporary. Download before leaving this tab.'),'muted'))
}
const headings=()=>t({breaking:"Incompatibilités",feature:"Fonctionnalités",fix:"Corrections",docs:"Documentation",quality:"Maintenance",unknown:"À vérifier"},{breaking:'Breaking changes',feature:'Features',fix:'Fixes',docs:'Documentation',quality:'Maintenance',unknown:'Needs review'});
function groupChanges(){
 const g=Object.fromEntries(Object.keys(headings()).map(k=>[k,[]]));
 for(const s of desk.changes)g[inference?classifyChange(s):'unknown'].push(s);
 return g
}
function releaseText(){
 const output=['# '+versionLabel,'',t("Brouillon",'Draft for review')];
 for(const [k,v] of Object.entries(groupChanges())){
  if(v.length)output.push('','## '+headings()[k],'',...v.map(s=>'- '+s.replace(/[\\`*_{}\[\]<>#|]/g,c=>'\\'+c)))
 }
 return output.join('\n')
}
function drawRelease(left,right){
 left.append(element('h2',t("Préparer les notes de version",'Prepare release notes')),element('p',t("Un changement par ligne. Vérifiez chaque titre avant partage.",'One change per line. Review each subject before sharing.'),'muted'));
 const version=element('input');version.value=versionLabel;version.maxLength=40;version.setAttribute('aria-label','Version');version.dir='ltr';
 const raw=element('textarea');raw.rows=8;raw.dir='auto';raw.spellcheck=false;raw.value=desk.changes.join('\n');raw.id='subjects';raw.setAttribute('aria-label','Change titles');
 const note=element('p');
 function process(){
  const rows=raw.value.split(/\r?\n/).map(s=>s.trim()).filter(Boolean);
  if(rows.length>200||rows.some(s=>s.length>500)||!/^[\w. +\-]{1,40}$/.test(version.value)){note.textContent=t("Vérifiez la version, 200 lignes maximum de 500 caractères chacune.",'Check version, 200 lines maximum, 500 characters each.');return}
  desk.changes=rows;desk.access.subjects=!!rows.length;versionLabel=version.value;drawDesk()
 }
 const buttons=element('div',undefined,'flex wrap');
 buttons.append(control(t("Regrouper",'Group changes'),process,'primary','groupChanges'),control(t("Charger le texte",'Load text'),()=>$('changeInput').click()));
 $('changeInput').onchange=async e=>{
  const f=e.target.files[0];e.target.value='';
  if(!f)return;if(f.size>128*1024){note.textContent='128 KiB max';return}raw.value=await f.text()
 };
 left.append(version,raw,buttons,note,element('p',t("Le regroupement remplace le brouillon. Téléchargez avant de changer de vue.",'Grouping replaces the draft. Download edits before switching views.'),'muted'));
 const out=element('textarea');out.dir='auto';out.id='notesDraft';out.rows=14;out.value=releaseText();out.setAttribute('aria-label','Release Markdown');
 right.append(element('h2',t("Brouillon modifiable",'Editable draft')),out,control(t("Télécharger les notes",'Download release notes'),()=>saveLocal('RELEASE.md',out.value),'primary','releaseSave'))
}
function answerFor(topic){
 const h=health(desk),g=worklist().groups;
 const next=desk.symbols.map((f,i)=>[f,i]).sort((a,b)=>signals(b[0]).length-signals(a[0]).length)[0];
 const answers={
  health:t("Note ",'Score ')+h.score+'/'+h.max+'\n'+h.blocks.map(([k,n,m])=>metricNames()[k]+' · '+(n===null?'—':n+'/'+m)).join('\n'),
  tests:t("Exemples à vérifier · ",'Reviewable examples: ')+caseCount()+'. '+t("Choisissez une fonction dans Tests pour ajouter un exemple.",'Choose a function in Tests to add inputs and an expected result.'),
  docs:t("Fonctions sans description · ",'Functions without a source description: ')+(h.n-h.coverage)+'. '+t("Générez une référence Markdown dans Documentation API.",'Generate a Markdown reference under API docs.'),
  review:next&&signals(next[0]).length?t("Commencez par ",'Start with ')+titleOf(...next)+' · '+fileHint(next[0])+'\n'+signals(next[0]).map(x=>ruleText()[x]).join('\n'):t("Aucune alerte. Vérifiez le périmètre.",'No findings within these rules. Check the scope of the scan.'),
  privacy:t("Traitement local sans envoi à GitHub. Vérifiez les symboles et exemples avant export.",'This page works locally. It does not send data to GitHub. Review symbols and examples before exporting.'),
  release:t("Changements disponibles · ",'Available changes · ')+desk.changes.length+'\n'+Object.entries(groupChanges()).filter(([,a])=>a.length).map(([k,v])=>headings()[k]+' · '+v.length).join('\n'),
  issues:t("Revue de période · ",'Separate period workspace · ')+(reviewState.sample?t("exemple",'sample'):t("fichiers locaux",'local files'))+'\n'+t("Inactifs · ",'Idle · ')+g[3].length+' · '+t("Fermés · ",'Closed · ')+g[4].length,
  unknown:t("Question inconnue. Essayez un thème proposé.",'I could not match that question. Try a suggested topic.')
 };
 return answers[topic]||answers.unknown
}
function drawAssistant(left,right){
 left.append(element('h2',t("Questions sur le projet",'Ask about the project')),element('p',t("Réponses locales selon les indicateurs. Aucune commande ni service distant.",'Local answers from project metrics. No commands or remote services.'),'muted'));
 const history=element('div',undefined,'history');
 history.id='deskChat';
 for(const [q,topic] of historyLog)history.append(element('p',q,'query'),element('p',answerFor(topic),'answer'));
 const input=element('input');input.maxLength=300;input.id='ask';input.placeholder=t("Par où commencer ?",'Where do I start?');input.autocomplete='off';input.spellcheck=false;input.dir='auto';
 function ask(q,k){
  if(!q.trim())return;
  historyLog.push([q,k||predict.intent(q)]);historyLog=historyLog.slice(-8);drawDesk();$('ask').focus()
 }
 input.onkeydown=e=>{if(e.key==='Enter')ask(input.value)};
 input.disabled=!inference;
 left.append(history,input,control(t("Demander",'Ask'),()=>{if(inference)ask(input.value)},'primary','sendQuestion'));
 history.scrollTop=history.scrollHeight;
 right.append(element('h2',t("Questions proposées",'Suggested questions')));
 const opts=t(["Quelle est ma note ?","Par où commencer ?","Combien de tests puis-je générer ?","Quelles fonctions documenter ?","Quels changements ?","Quelles données quittent cet appareil ?","Combien de tickets fermés ?"],['What is my score?','Where do I start?','How many tests can I generate?','Which functions need docs?','What changed?','What data leaves this device?','How many reports were closed?']);
 ['health','review','tests','docs','release','privacy','issues'].forEach((k,i)=>right.append(control(opts[i],()=>ask(opts[i],k),'plain')));
 right.append(control(t("Effacer les questions",'Clear questions'),()=>{historyLog=[];drawDesk()}))
}
function drawPrivacy(left,right){
 const h=health(desk);
 left.append(element('h2',t("Calcul de la note",'How scoring works')));
 for(const [k,v,max] of h.blocks){
  const row=element('div',undefined,'measure'),top=element('div',undefined,'flex spread'),bar=element('progress');
  top.append(element('b',metricNames()[k]),element('span',v===null?t("Non mesuré",'Not measured'):v+' / '+max));bar.max=max;bar.value=v||0;row.append(top,bar);left.append(row)
 }
 left.append(element('p',t("Huit points par document racine. La présence de tests ne garantit pas leur réussite. Les deux derniers ratios mesurent documentation et simplicité. Comparez des périmètres identiques.",'Eight points per root document. Test file presence does not prove success. The last two measures are proportions of documented and structurally simple functions. Compare only equal scopes.'),'muted'),
 element('p',t("Fichiers racine manquants · ",'Missing root files · ')+marks.filter(k=>!desk.markers[k]).join(', ')),element('p',t("Erreurs d’analyse · ",'Parse errors · ')+desk.errors));
 right.append(element('h2',t("Données de session",'Session data')));
 const stats=[[t("Analyse du code",'Source enabled'),desk.access.source],[t("Noms des symboles",'Symbol names'),desk.symbols.some(f=>f.name)],[t("Exemples",'Examples'),caseCount()>0],[t("Titres des changements",'Change subjects'),desk.changes.length>0]];
 for(const [label,on] of stats){const line=element('div',undefined,'item flex spread');line.append(element('span',label),element('b',on?t("Oui",'Yes'):t("Non",'No')));right.append(line)}
 const turn=control(inference?t("Désactiver le modèle",'Disable project model'):t("Activer le modèle",'Enable project model'),()=>{inference=!inference;historyLog=[];drawDesk()});
 right.append(element('p',t("Réglages propres au projet. Le tri a son propre réglage. Les téléchargements restent sur cet appareil.",'Controls apply to Project only. Issue triage has a separate switch. Downloaded files remain on your device.'),'muted'),turn,
 control(t("Effacer le projet",'Clear project'),()=>{startProject(emptyProject());$('changeInput').onchange=null},'plain','forgetProject'),
 control(t("Réinitialiser tous les espaces",'Reset all workspaces'),()=>{if(confirm(t("Abandonner les modifications temporaires ?",'Discard all temporary changes?')))location.reload()},'plain'))
}
function openDesk(){
 put('readTitle',t("Ouvrir un projet local",'Open a local project'));
 put('readHint',t("Choisissez les accès. Le code ne sera pas exécuté. Seul le projet sera remplacé.",'Choose access before loading. Source is never executed. Loading replaces only the Project workspace.'));
 const fields=$('permissionFields');fields.replaceChildren();
 const toggles=[];
 for(const [i,name] of t(["Analyser JavaScript (.js et .mjs) ou inclure un rapport Python","Inclure les noms et chemins relatifs","Inclure les exemples documentés","Inclure les titres du rapport JSON"],['Analyze JavaScript (.js and .mjs) or include Python findings from a report','Include function names and relative module paths','Include documented test examples with literal data','Include change subjects from a JSON report']).entries()){
  const l=element('label'),input=element('input');input.type='checkbox';input.id='allow'+i;
  toggles.push(input);l.append(input,element('span',name));fields.append(l)
 }
 function sync(){
  for(let i=1;i<3;i++){toggles[i].disabled=!toggles[i-1].checked;if(toggles[i].disabled)toggles[i].checked=false}
 }
 toggles.forEach(x=>x.onchange=sync);sync();
 put('pickFolder',t("Dossier",'Folder'));put('pickFiles',t("Fichiers",'Files'));put('pickReport',t("Rapport Python ou GitHub",'Python or GitHub report'));
 put('remoteLabel',t("Préparer le JSON Python ou GitHub",'Prepare Python or GitHub JSON'));
 put('remoteNotes',t("Exécutez une commande du paquet complet. Le mode GitHub envoie des requêtes GET anonymes aux dépôts publics. Utilisez --source pour Python ou --subjects pour les titres. Les rapports peuvent être privés.",'Run either command from the full package. GitHub mode makes anonymous GET requests to public repository endpoints. Add --source for Python analysis or --subjects for commit titles. Reports can contain private data.'));
 put('exitLoad',t("Annuler",'Cancel'));put('studioError','');$('studioLoad').showModal()
}
function chosenAccess(){
 return Object.fromEntries(['source','symbols','examples','subjects'].map((k,i)=>[k,$('allow'+i).checked]))
}
function fromReport(obj,allowed){
 const x=checkedReport(obj),out=emptyProject();
 out.origin=x.origin==='github'?'github':'local';
 for(const k of ['files','tests','partial'])out[k]=x[k];
 out.markers=Object.fromEntries(marks.map(k=>[k,x.markers[k]]));
 for(const k in out.access)out.access[k]=x.access[k]&&allowed[k];
 if(out.access.source){
  out.errors=x.errors;out.read=x.read;
  out.symbols=x.symbols.map(f=>({file:f.file,lang:f.lang,branches:f.branches,lines:f.lines,line:f.line,
   params:f.params,documented:f.documented,callable:f.callable&&out.access.symbols,
   module:out.access.symbols?f.module:'',name:out.access.symbols?f.name:'',cases:out.access.examples?f.cases:[]}))
 }
 if(out.access.subjects)out.changes=x.changes;
 return out
}
async function readJS(files,permissions){
 const x=emptyProject();x.access={...permissions,subjects:false};let budget=2097152;
 const seen=new Set();
 if(files.length>10000)throw Error();
 for(const file of files){
  const parts=file.webkitRelativePath?file.webkitRelativePath.split('/').slice(1):[file.name];
  const name=parts.at(-1).toLowerCase(),path=parts.join('/');
  if(parts.some(k=>k.startsWith('.')||/^(?:node_modules|vendor|secrets?|private|dist|build|env|coverage|credentials|__pycache__)$/i.test(k))||/(^|[_-])(keys?|secrets?|settings|config|passwords?|tokens?|credentials?|private)([_-]|\.|$)/i.test(name))continue;
  if(seen.has(path))throw Error();seen.add(path);x.files++;
  if(parts.length===1&&marks.includes(name.split('.')[0]))x.markers[name.split('.')[0]]=true;
  if(/\.(?:py|js|mjs|ts)$/.test(name)&&(/(^test_|_test\.|\.test\.|\.spec\.)/.test(name)||parts.some(k=>/^(__tests__|tests?)$/i.test(k)))){x.tests++;continue}
  if(!permissions.source||!/(?:\.m?js)$/.test(name))continue;
  if(file.size>Math.min(131072,budget)||x.read>=100||x.symbols.length>=400){x.partial=true;continue}
  budget-=file.size;x.read++;
  try{
   const source=new TextDecoder('utf8',{fatal:true}).decode(await file.arrayBuffer());
   const functions=jsFacts(source,path,x.read,permissions);
   if(x.symbols.length+functions.length>=400)x.partial=true;
   x.symbols.push(...functions.slice(0,400-x.symbols.length))
  }catch{x.partial=true;x.errors++}
 }
 return checkedReport(x)
}
let pickerId=0;
for(const [id,button] of [['dirInput','pickFolder'],['srcInput','pickFiles'],['reportInput','pickReport']]){
 $(button).onclick=()=>$(id).click();
 $(id).onchange=async e=>{
  const files=Array.from(e.target.files);e.target.value='';if(!files.length)return;
  const serial=++pickerId,permissions=chosenAccess();
  put('studioError',t("Analyse…",'Analyzing…'));
  try{
   let result;
   if(id==='reportInput'){
    if(files[0].size>8388608)throw Error();
    result=fromReport(JSON.parse(await files[0].text()),permissions)
   }else result=await readJS(files,permissions);
   if(serial!==pickerId||!$('studioLoad').open)return;
   if(result.origin==='browser'&&!result.files)throw Error();
   $('studioLoad').close();startProject(result)
  }catch{put('studioError',t("Ouverture impossible. Choisissez un rapport 2.1 ou des fichiers compatibles aux noms distincts.",'Cannot open data. Select a 2.1 report or supported files with distinct names.'))}
 }
}
$('studioLoad').onclose=()=>{pickerId++;$('permissionFields').replaceChildren()};
$('exitLoad').onclick=()=>$('studioLoad').close();
$('openStudio').onclick=openDesk;
$('resetDesk').onclick=()=>startProject(sampleProject());
$('deskExport').onclick=()=>saveLocal('OpenMaintainer-summary.json',JSON.stringify(privateSummary(),null,2));
function showDesk(){
 $('studio').hidden=false;$('review').hidden=true;$('triagePage').hidden=true;
 for(const id of ['studioLink','queueLink','reviewLink'])$(id).setAttribute('aria-pressed',String(id==='studioLink'));
 drawDesk()
}
$('studioLink').onclick=showDesk;
