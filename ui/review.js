// Two bounded, dated snapshots. No external data source is contacted.
function instant(s){
 if(typeof s!=='string'||!/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$/.test(s))throw Error();
 const d=Date.parse(s);
 if(!(d>=0)||new Date(d).toISOString().replace('.000','')!==s)throw Error();
 return d
}
function checkSnapshot(obj){
 if(typeof obj?.project!=='string'||!obj.project.trim()||[...obj.project].length>120)throw Error();
 const when=instant(obj.capturedAt),seen=new Set();
 const plain=validate(obj.issues);
 const issues=obj.issues.map(({number,state,createdAt,updatedAt},i)=>{
  if(!Number.isSafeInteger(number)||number<1||seen.has(number)||!['OPEN','CLOSED'].includes(state)
    ||instant(createdAt)>instant(updatedAt)||instant(updatedAt)>when
    ||size(plain[i].title+'\n'+plain[i].body)>D.limits[2])throw Error();
  seen.add(number);
  return {number,state,createdAt,updatedAt,...plain[i]}
 });
 return {project:obj.project.trim(),capturedAt:obj.capturedAt,issues}
}
function compareSnapshots(a,b,days){
 const start=instant(a.capturedAt),end=instant(b.capturedAt);
 if(start>=end||a.project!==b.project||!Number.isInteger(days)||days<1||days>365)throw Error();
 const old=new Map(a.issues.map(x=>[x.number,x]));
 let absent=old.size;
 const rows=b.issues.map((x,i)=>{
  const prev=old.get(x.number),open=x.state==='OPEN';
  let change;
  if(!prev)change=instant(x.createdAt)>start?'new':'first_seen';
  else{
   absent--;
   if(prev.createdAt!==x.createdAt||prev.updatedAt>x.updatedAt)throw Error();
   if(prev.state!==x.state)change=open?'reopened':'closed';
   else change=['updatedAt','title','body'].some(k=>prev[k]!==x[k])?'updated':'unchanged'
  }
  const idle_days=Math.floor((end-instant(x.updatedAt))/86400000);
  return {row:i+1,change,open,idle_days,stale:open&&idle_days>=days}
 });
 const count=s=>s.issues.filter(x=>x.state==='OPEN').length;
 return {previous_open:count(a),current_open:count(b),absent,threshold_days:days,rows}
}
const reviewState={a:checkSnapshot(D.before),b:checkSnapshot(D.after),sample:true,days:14,focus:0,tab:0,plan:new Map()};
const changeNames=()=>t({new:"Nouveau",first_seen:"Première apparition",closed:"Fermé",reopened:"Rouvert",updated:"Modifié",unchanged:"Inchangé"},
 {new:'New',first_seen:'First seen',closed:'Closed',reopened:'Reopened',updated:'Updated',unchanged:'Unchanged'});
const decisionsText=()=>t(["Vérifier les conséquences","Demander des détails","Tester la correction","Reporter"],['Verify impact','Ask for details','Test fix','Defer']);
function worklist(){
 const v=reviewState,c=compareSnapshots(v.a,v.b,v.days);
 const groups=[c.rows,c.rows.filter(r=>r.change==='new'),c.rows.filter(r=>r.change==='reopened'),c.rows.filter(r=>r.stale),c.rows.filter(r=>r.change==='closed'),c.rows.filter(r=>r.open&&!v.plan.has(r.row))];
 return {c,groups}
}
function showReview(on){
 $('studio').hidden=true;$('studioLink').setAttribute('aria-pressed','false');
 $('review').hidden=!on;$('triagePage').hidden=on;
 for(const [id,active] of [['reviewLink',on],['queueLink',!on]])$(id).setAttribute('aria-pressed',String(active));
 if(on)drawReview()
}
function drawReview(){
 const v=reviewState,{c,groups}=worklist(),list=groups[v.tab];
 const delta=c.current_open-c.previous_open;
 const max=Math.max(c.current_open,c.previous_open,1);
 const daysText=n=>n+t(" jours",' days');
 const count=(i)=>groups[i].length;
 put('reviewLink',t("Revue de période",'Period review'));put('queueLink',t("Tri des tickets",'Issue triage'));
 put('period',(v.sample?t("Projet exemple",'Sample project'):t("Comparaison locale",'Local comparison'))+'   /   '+'\u2066'+v.a.capturedAt.slice(0,10)+'   →   '+v.b.capturedAt.slice(0,10)+'\u2069');
 put('reviewTitle',t("Quels changements dans la file ?",'What changed in the queue?'));
 put('example',t("Réinitialiser la démo",'Reset demo'));put('importPair',t("Comparer les fichiers",'Compare files'));
 $('exportPlan').innerHTML=icon(4)+t("Exporter le plan",'Export work plan');
 const bar=(label,n)=>'<div class="compare">'+label+'<div class="spark"><span style="width:'+100*n/max+'%"></span></div><b>'+n+'</b></div>';
 $('overview').innerHTML='<div><div class="lead">'+t("Tickets ouverts",'Open issues')+'</div><div class="large">'+c.current_open+' <small>'+(delta>0?'+':'')+delta+'</small></div><p>'+t("Évolution",'Change across files')+'</p></div><div><div class="lead">'+t("Comparer les tickets ouverts",'Open issue comparison')+'</div>'+bar(t("Avant",'Earlier'),c.previous_open)+bar(t("Après",'Later'),c.current_open)+'</div><div><div class="lead">'+t("Décisions",'Review decisions')+'</div><div class="flex"><b class="mild" dir="ltr">'+v.plan.size+' / '+c.current_open+'</b><button id="pending">'+t("Voir le reste",'View remaining')+'</button></div><p>'+t("Décisions locales",'Local decisions only')+'</p></div>';
 $('pending').onclick=()=>changeGroup(5);
 put('coverage',c.absent?t("Absents du second fichier · "+c.absent+". Ces tickets ne comptent pas comme fermés.",'Missing from later file: '+c.absent+'. These issues are not counted as closed.'):'');
 put('inboxTitle',t("À examiner",'Review queue'));
 $('days').setAttribute('aria-label',t("Seuil d’inactivité",'Inactivity threshold'));
 $('days').innerHTML=[7,14,30,60,90].map(n=>'<option value="'+n+'">'+t("Inactif ≥ ",'Idle ≥ ')+daysText(n)+'</option>').join('');
 $('days').value=v.days;
 $('groups').innerHTML=t(["Tous","Nouveau","Rouvert","Inactif","Fermé","Restants"],['All','New','Reopened','Idle','Closed','Remaining']).map((x,i)=>'<button data-group="'+i+'" aria-pressed="'+(v.tab===i)+'">'+x+' · '+count(i)+'</button>').join('');
 if(!list.some(r=>r.row===v.focus))v.focus=list[0]?.row??0;
 const publicLabel=r=>v.sample?v.b.issues[r.row-1].title:t("Ligne ",'Row ')+r.row;
 const status=r=>v.plan.has(r.row)?decisionsText()[v.plan.get(r.row)]:r.stale?t("Inactif",'Idle'):changeNames()[r.change];
 $('records').replaceChildren();
 for(const r of list){
  const el=document.createElement('button'),active=r.row===v.focus;
  el.className='record'+(active?' current':'');el.setAttribute('aria-pressed',String(active));
  const done=v.plan.has(r.row),type=done||!r.open?3:r.stale?1:r.change==='reopened'?0:2;
  el.innerHTML='<span class="flag" '+color(type)+'>'+(done?'✓':!r.open?'−':r.stale?'◷':r.change==='new'?'+':r.change==='reopened'?'↻':'•')+'</span><span style="min-width:0"><strong dir="auto"></strong><small>'+num(r.row-1)+' · '+(r.open?t("Ouvert",'Open'):t("Fermé",'Closed'))+' · '+daysText(r.idle_days)+t(" depuis la mise à jour",' since update')+'</small></span><span class="pill" '+color(type)+'>'+status(r)+'</span>';
  el.querySelector('strong').textContent=publicLabel(r);
  el.onclick=()=>{v.focus=r.row;drawReview();if(innerWidth<=900)$('brief').scrollIntoView({block:'start'})};
  $('records').append(el)
 }
 put('legend',t("Les lignes correspondent au second fichier. Les filtres peuvent se chevaucher.",'Row positions refer to the later file. Filters may overlap.'));
 put('planPrivacy',t("Le plan exclut titres, textes et noms. Les tickets GitHub restent intacts.",'The plan omits titles, bodies and names. Decisions do not change GitHub issues.'));
 const r=list.find(x=>x.row===v.focus);
 if(!r){$('brief').innerHTML='<p class="body">'+t("Aucun ticket ici.",'No issues in this view.')+'</p>';return}
 const issue=v.b.issues[r.row-1],details=analyze(issue);
 const advice=!r.open?t("Vérifiez le résultat de la fermeture si nécessaire.",'Check the outcome of the closure if needed.'):r.change==='reopened'?t("Vérifiez la réouverture et retestez la correction.",'Check why the issue was reopened and retest the previous fix.'):urgency(issue,details)===0?t("Vérifiez l’impact avant de fixer la gravité.",'Verify the impact mentioned in the title before assigning severity.'):r.stale?t("Vérifiez si le problème persiste. Une absence d’activité ne prouve pas l’absence de réponse.",'Check whether the issue persists. Inactivity does not imply no reply.'):r.change==='first_seen'?t("Vérifiez la couverture de l’export antérieur à la période.",'This predates the review period. Check export coverage.'):t("Examinez le ticket et choisissez la suite.",'Review the issue and select a next step.');
 $('brief').innerHTML='<div class="head flex spread"><h2>'+t("Décision",'Review decision')+'</h2><span class="id">'+num(r.row-1)+'</span></div><div class="body"><h2 dir="auto"></h2><p class="muted">'+changeNames()[r.change]+' · '+categories()[details.kind]+'</p><div class="call"><strong>'+t("Points à examiner",'What needs attention?')+'</strong><p>'+advice+'</p></div><div class="flex wrap"><button id="seeIssue">'+t("Voir le ticket",'View issue')+'</button><button class="plain" id="reviewDraft">'+t("Préparer une réponse",'Draft reply')+'</button></div>'+(r.open?'<div class="choices">'+decisionsText().map((s,i)=>'<button data-act="'+i+'" aria-pressed="'+(v.plan.get(r.row)===i)+'">'+s+'</button>').join('')+'</div><div class="flex spread wrap"><button class="plain" id="clearAct">'+t("Annuler la décision",'Undo decision')+'</button><button class="primary" id="nextOpen">'+t("Suivant",'Next pending')+'</button></div>':'')+'<div class="complete">'+t("Progression",'Review progress')+'<b dir="ltr">'+v.plan.size+' / '+c.current_open+'</b></div><progress aria-label="Review" max="'+(c.current_open||1)+'" value="'+v.plan.size+'"></progress></div>';
 $('brief').querySelector('.body h2').textContent=publicLabel(r);
 $('seeIssue').onclick=()=>{put('excerptTitle',num(r.row-1));put('excerpt',issue.title+'\n\n'+issue.body);$('inspectIssue').showModal()};
 $('reviewDraft').onclick=()=>openReply(details);
 if(r.open){
  $('clearAct').disabled=!v.plan.has(r.row);$('nextOpen').disabled=!groups[5].some(x=>x.row!==r.row);
  $('clearAct').onclick=()=>{v.plan.delete(r.row);drawReview()};
  $('nextOpen').onclick=()=>{v.tab=0;v.focus=(groups[5].find(x=>x.row>r.row)||groups[5][0]).row;drawReview();revealCurrent()};
  for(const b of $('brief').querySelectorAll('[data-act]'))b.onclick=()=>{v.plan.set(r.row,+b.dataset.act);if(v.tab===5)v.tab=0;drawReview();revealCurrent()}
 }
}
function revealCurrent(){const el=$('records').querySelector('.current');if(el)$('records').scrollTop=el.offsetTop-el.parentElement.offsetTop}
function changeGroup(i){reviewState.tab=i;reviewState.focus=0;drawReview();$('records').scrollTop=0}
$('groups').onclick=e=>{const b=e.target.closest('button');if(b)changeGroup(+b.dataset.group)};
$('days').onchange=e=>{reviewState.days=+e.target.value;drawReview()};
$('reviewLink').onclick=()=>showReview(true);
$('queueLink').onclick=()=>showReview(false);
$('closeExcerpt').onclick=()=>$('inspectIssue').close();
$('inspectIssue').onclose=()=>put('excerpt','');
function replacePair(a,b,sample){
 if(reviewState.plan.size&&!confirm(t("Remplacer les deux instantanés et abandonner les décisions ?",'Discard local decisions and replace both snapshots?')))return false;
 Object.assign(reviewState,{a,b,sample,tab:0,focus:0,days:14,plan:new Map()});drawReview();$('records').scrollTop=0;return true
}
$('example').onclick=()=>replacePair(checkSnapshot(D.before),checkSnapshot(D.after),true);
$('importPair').onclick=()=>{
 put('loadHeading',t("Comparer deux instantanés",'Compare two snapshots'));
 put('loadHelp',t("Même projet, 1 Mio et 250 tickets maximum par fichier. Essayez before.json et after.json.",'Choose snapshots of the same project or prepare them below. Maximum 1 MiB and 250 issues each. Try before.json and after.json from examples.'));
 put('earlier',t("Instantané initial",'Earlier snapshot'));put('later',t("Instantané final",'Later snapshot'));
 put('runCompare',t("Comparer hors ligne",'Compare offline'));put('dismissCompare',t("Annuler",'Cancel'));
 put('prepareLabel',t("Créer un instantané depuis une liste JSON",'Create a snapshot from a JSON issue list'));
 put('captureHelp',t("Tableau avec number, title, body, state, createdAt et updatedAt. Utilisez un alias unique et constant.",'Choose an array with number, title, body, state, createdAt and updatedAt. Use a consistent alias unique to this project.'));
 put('aliasLabel',t("Alias du projet",'Project alias'));
 put('rawLabel',t("Export brut",'Raw issue export'));
 put('timeLabel',t("Heure réelle d’export UTC",'Actual export time in UTC'));
 put('captureNotice',t("Fichier privé contenant textes, numéros et horaires.",'Keep this file private. It contains issue text, issue numbers and timestamps.'));
 put('getSnapshot',t("Télécharger l’instantané privé",'Download private snapshot'));
 put('captureMessage','');put('compareError','');$('snapshotDialog').showModal()
};
$('dismissCompare').onclick=()=>$('snapshotDialog').close();
$('snapshotDialog').onclose=()=>{$('fileA').value=$('fileB').value='';$('prepare').open=false;$('rawIssues').value=$('alias').value=$('captureTime').value=''};
$('runCompare').onclick=async()=>{
 const first=$('fileA').files[0],last=$('fileB').files[0];
 async function read(f){
  if(!f||f.size>D.limits[0])throw Error();
  return checkSnapshot(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(await f.arrayBuffer())))
 }
 try{
  const [a,b]=await Promise.all([read(first),read(last)]);
  compareSnapshots(a,b,14);
  if($('snapshotDialog').open&&first===$('fileA').files[0]&&last===$('fileB').files[0]&&replacePair(a,b,false))$('snapshotDialog').close()
 }catch{put('compareError',t("Vérifiez les fichiers, l’ordre, les alias et les numéros uniques.",'Check both files, chronological order, matching project aliases and unique issue numbers.'))}
};
function planText(){
 const v=reviewState,{groups,c}=worklist();
 const lines=['# '+t("Plan de revue",'Issue review plan'),'',v.sample?t("Exemple fictif",'Synthetic example'):t("Comparaison locale",'Local comparison'),
 t("Totaux ouverts avant et après",'Earlier and later open totals')+' · '+c.previous_open+' → '+c.current_open,
 t("Absent du fichier final",'Absent from later file')+' · '+c.absent,
 t("Seuil en jours",'Idle threshold in days')+' · '+c.threshold_days,'',
 t("Lignes du fichier final. Aucun état modifié.",'Rows refer to the later file. No issue state has changed.')];
 for(const key of [undefined,0,1,2,3]){
  const rows=groups[0].filter(r=>r.open&&v.plan.get(r.row)===key);
  if(!rows.length)continue;
  lines.push('','## '+(key===undefined?t("En attente",'Pending'):decisionsText()[key]),'');
  for(const r of rows)lines.push('- [ ] '+t("Ligne ",'Row ')+r.row+' · '+changeNames()[r.change]+(r.stale?t(" · Inactif",' · Idle'):''))
 }
 return lines.join('\n')+'\n'
}
$('exportPlan').onclick=()=>{
 const a=document.createElement('a');a.download='OpenMaintainer-plan.md';a.href=URL.createObjectURL(new Blob([planText()],{type:'text/markdown;charset=utf-8'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
};
$('getSnapshot').onclick=async()=>{
 const f=$('rawIssues').files[0],v=$('captureTime').value,project=$('alias').value;
 try{
  if(!f||f.size>D.limits[0])throw Error();
  const issues=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(await f.arrayBuffer()));
  const capturedAt=v+(v.length===16?':00Z':'Z');
  const out=JSON.stringify(checkSnapshot({project,issues,capturedAt}));
  if(size(out)>=D.limits[0])throw Error();
  if(!$('snapshotDialog').open||$('rawIssues').files[0]!==f)return;
  const a=document.createElement('a');a.download='private-snapshot-'+capturedAt.replaceAll(':','-')+'.json';
  a.href=URL.createObjectURL(new Blob([out],{type:'application/json'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
  put('captureMessage',t("Instantané privé prêt.",'Private snapshot prepared.'))
 }catch{put('captureMessage',t("Vérifiez les champs, l’heure UTC, l’alias et les limites.",'Check fields, UTC export time, alias and size limits.'))}
};
