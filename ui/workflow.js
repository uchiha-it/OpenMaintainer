// A tiny supervised k-nearest-neighbors model. Inputs are pairs of titles.
function vector(s){
 const words=norm([...s].slice(0,320).join('')).match(/[\p{L}\p{N}]+/gu)||[];
 const text=words.join(' '), grams=new Set();
 for(const token of words){const w='^'+token+'$';for(let i=0;i<w.length-2;i++)grams.add(w.slice(i,i+3))}
 return {text,words:new Set(words),grams}
}
function dice(a,b){
 let n=0;
 for(const x of a)if(b.has(x))n++;
 return 2*n/(a.size+b.size||1)
}
function features(a,b){
 return [dice(a.words,b.words),dice(a.grams,b.grams),
  Math.min(a.words.size,b.words.size)/Math.max(1,a.words.size,b.words.size)]
}
const fit=D.pairs.map(([label,a,b])=>[label,features(vector(a),vector(b))]);
function related(a,b){
 if(!a.text||!b.text)return false;
 if(a.text===b.text)return a.text.length>=8;
 if(Math.min(a.words.size,b.words.size)<3)return false;
 const x=features(a,b);
 if(x[0]<.6||x[1]<.6)return false;
 const neighbors=fit.map(([label,f])=>[label,f.reduce((v,k,i)=>v+(k-x[i])**2,0)])
  .sort((p,q)=>p[1]-q[1]).slice(0,5);
 return neighbors.reduce((n,p)=>n+p[0],0)>=4
}
let cachedRows=null, matches=[], sorted=false;
function refreshPairs(){
 if(!aiOn){matches=data.map(()=>[]);cachedRows=null;return}
 if(cachedRows===data)return;
 cachedRows=data;
 const vectors=data.map(row=>vector(row.title));
 matches=data.map(()=>[]);
 vectors.forEach((v,i)=>{for(let j=0;j<i;j++)if(related(v,vectors[j])){
  matches[i].push(j);matches[j].push(i)
 }})
}
function urgency(row,r){
 const text=norm(row.title);
 if(/data loss|lost data|service down|outage|perte de donnees|panne generale/.test(text))return 0;
 if(r.kind==='possible_bug')return 1;
 if(r.kind==='unclassified')return 2;
 return 3
}
const ranks=()=>t(["Vérifier l’impact","Examiner le bug","Préciser","Planifier"],['Check impact','Bug review','Clarify','Plan']);
function metrics(){
 const priority=[0,0,0,0];
 results.forEach((r,i)=>priority[urgency(data[i],r)]++);
 return {priority,possible_pairs:aiOn?matches.reduce((s,m)=>s+m.length,0)/2-excluded.size:null,
  pending_ai:results.filter((r,i)=>r.suggestion&&!decisions.has(i)).length}
}
function jump(i){
 filter=0;step=-1;selected=i;render();
 $('rows').querySelector('.selected')?.scrollIntoView({block:'nearest'});
 if(innerWidth<=900)$('detail').scrollIntoView({block:'start'})
}
function bars(title,labels,values,total){
 return '<div><h3>'+title+'</h3>'+labels.map((name,i)=>'<div class="metric"><span>'+name+'</span><i><em style="width:'+100*values[i]/(total||1)+'%"></em></i><b>'+values[i]+'</b></div>').join('')+'</div>'
}
function workflow(r){
 const m=metrics(),q=report();
 put('workflowDemo',t("Démo du processus",'Workflow demo'));
 $('timing').disabled=!aiOn;
 $('timing').title=aiOn?'':t("Activer l’IA locale pour cet essai",'Enable local AI for this trial');
 put('timing',t("Essai chronométré",'Time trial'));
 put('order', sorted?t("Ordre initial",'Original order'):t("Trier par priorité",'Sort by priority'));
 put('insights',t("Statistiques",'Analytics')+' · '+(aiOn?m.possible_pairs+t(" paires possibles",' candidate pairs'):t("IA inactive",'AI off')));
 $('insights').setAttribute('aria-expanded',String(!$('charts').hidden));
 const cats=Object.keys(categories());
 $('charts').innerHTML=bars(t("Catégories",'Categories'),cats.map(k=>categories()[k]),cats.map(k=>q.categories[k]||0),data.length)+
 bars(t("Priorité",'Review priority'),ranks(),m.priority,data.length)+
 bars(t("Éléments manquants",'Missing in bug reports'),labels(),fields.map(f=>q.missing_counts[f]||0),q.categories.possible_bug)+
 '<div class="notes">'+t("Suggestions en attente",'Pending AI suggestions')+' · '+m.pending_ai+' &nbsp; '+t("Décisions actives",'Active decisions')+' · '+q.reviewed.length+'</div>';
 if(!r)return;
 const priority=urgency(data[selected],r);
 const note=t(["Le titre suggère une perte de données ou une panne. Vérifiez l’impact.","Reproduisez avant d’évaluer la gravité.","Demandez le contexte avant de décider de l’urgence.","Confirmez le périmètre avant de planifier."],['A title phrase suggests possible data loss or outage. Verify impact first.','Reproduce before estimating severity.','Request context before assigning urgency.','Confirm scope before scheduling.'])[priority];
 const box=document.createElement('div');box.className='priority';
 box.innerHTML='<strong>'+ranks()[priority]+'</strong> · '+note;
 const links=matches[selected];
 if(links.length){
  const group=document.createElement('div');group.className='links flex wrap';
  group.append(t("Comparer avec",'Compare titles with'));
  for(const i of links){
   const button=document.createElement('button');button.textContent=num(i);button.dir='ltr';button.title=t("Afficher les deux titres",'Show both titles');
   if(excluded.has(keyFor(selected,i)))button.style.textDecoration='line-through';
   button.onclick=()=>compareTitles(selected,i);group.append(button)
  }
  box.append(group)
 }
 $('detail').querySelector('.body').prepend(box);
 const btn=document.createElement('button');btn.id='draft';btn.className='primary';btn.textContent=t("Préparer une réponse",'Draft reply');
 btn.onclick=()=>openReply(r);$('detail').querySelector('.actions').append(btn)
}
function openReply(r){
 const copy={

 en:['Thanks for reporting this. Could you share ', '?',', ',['your environment and version','the steps to reproduce','the expected result','what actually happened'],'Thank you for the details. Does this happen on every attempt?','Thanks for the idea. What task would this improve, and how would we verify success?','Thank you. Which page needs a change, and what correction would you suggest?','Thank you. Could you describe your goal and what happened?','Please remove personal details and secrets from examples.'],
 fr:['Merci pour ce signalement. Pourriez-vous préciser ', ' ?',', ',['votre environnement et la version','les étapes de reproduction','le résultat attendu','le résultat obtenu'],'Merci pour ces précisions. Le problème se reproduit-il à chaque tentative ?','Merci pour cette idée. Quel besoin couvrirait-elle et comment valider le résultat ?','Merci. Quelle page faudrait-il modifier et quelle correction proposez-vous ?','Merci. Pouvez-vous expliquer votre objectif et ce qui s’est passé ?','Veuillez retirer les données personnelles et les secrets de vos exemples.']
 };
 const lang=$('replyLang'),area=$('response');
 lang.value=fr?'fr':'en';
 function fill(){
  const c=copy[lang.value];
  area.dir='ltr';
  area.value=(r.missing.length?c[0]+r.missing.map(k=>c[3][fields.indexOf(k)]).join(c[2])+c[1]:c[4+Object.keys(categories()).indexOf(r.kind)])+'\n\n'+c[8]
 }
 lang.onchange=fill;fill();
 put('replyHeading',t("Brouillon temporaire sans envoi",'Temporary draft · No sending'));
 put('selectReply',t("Sélectionner le texte",'Select text'));put('closeReply',t("Fermer et effacer",'Close & discard'));
 $('selectReply').onclick=()=>{area.focus();area.select()};
 $('closeReply').onclick=()=>{area.value='';$('reply').close()};
 $('reply').onclose=()=>{area.value='';lang.onchange=null};
 $('reply').showModal()
}
$('insights').onclick=()=>{$('charts').hidden=!$('charts').hidden;render()};
$('order').onclick=()=>{sorted=!sorted;filter=0;step=-1;selected=-1;render();$('rows').scrollTop=0};
$('workflowDemo').onclick=()=>{
 if((!sample||edited||decisions.size||excluded.size)&&!confirm(t("Remplacer la file par les exemples ?",'Replace the queue with sample data?')))return;
 decisions.clear();excluded.clear();aiDemo=false;aiOn=true;data=validate(D.workflow);sample=true;edited=false;step=-1;filter=0;selected=0;sorted=true;
 $('charts').hidden=false;put('notice','');render();$('rows').scrollTop=0
};

const excluded=new Set();
const keyFor=(i,j)=>Math.min(i,j)+':'+Math.max(i,j);
function compareTitles(a,b){
 const key=keyFor(a,b);
 const panel=$('pair');
 put('pairTitle',t("Comparer les titres localement",'Compare titles locally'));
 put('titleA',num(a)+' · '+data[a].title);
 put('titleB',num(b)+' · '+data[b].title);
 put('pairNote',t("Des mots proches peuvent désigner des problèmes différents. Aucune fusion.",'Similar wording can describe different problems. No merge is performed.'));
 put('pairOpen',t("Ouvrir l’autre ticket",'Open other issue'));
 put('pairExclude',excluded.has(key)?t("Rétablir la suggestion",'Restore suggestion'):t("Ignorer la correspondance",'Dismiss match'));
 put('pairClose',t("Fermer",'Close'));
 $('pairOpen').onclick=()=>{panel.close();jump(b)};
 $('pairExclude').onclick=()=>{
  if(excluded.has(key))excluded.delete(key);else excluded.add(key);
  panel.close();render()
 };
 $('pairClose').onclick=()=>panel.close();
 panel.onclose=()=>{put('titleA','');put('titleB','')};
 panel.showModal()
}
