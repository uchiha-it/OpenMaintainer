// Only synthetic tasks enter this optional experiment. No participant identifiers.
function trial(){
 const modal=$('trial'), panel=$('trialBody');
 const sets=[
  [['Le logiciel se fige à l’ouverture','The app freezes when opening a report',0],['Ajouter une option de recherche','Please add an option for search',1],['Nouveau sujet','New topic',3],['Corriger le guide','Correct the example in the guide',2]],
  [['Actualiser les instructions','Update the installation instructions',2],['Autre question','Another question',3],['Le logiciel ne répond plus','The application stops responding',0],['Changer de langue','I would like an option to change language',1]]
 ];
 const assistedFirst=Math.random()<.5, firstSet=Math.random()<.5?0:1;
 let round=0,position=0,score=0,start=0,summary=[];
 const mode=()=>round===0?assistedFirst:!assistedFirst;
 const modeName=x=>x?t("Assisté",'Assisted'):t("Manuel",'Manual');
 function button(label,fn,id){
  const b=document.createElement('button');b.textContent=label;b.onclick=fn;b.id=id;panel.append(b);return b
 }
 function line(tag,content){const el=document.createElement(tag);el.textContent=content;panel.append(el)}
 function intro(){
  panel.replaceChildren();line('h2',t("Comparer les temps de classement",'Compare classification time'));
  line('p',t("Deux séries facultatives de quatre titres fictifs, avec et sans aide. Choisissez la catégorie. Temps et précision restent ici. Fermez pour effacer les résultats.",'Optional exercise with two sets of four synthetic titles, one manual and one assisted. Choose the best category. Time and accuracy stay in this dialog. No names, saving or sharing. Close to withdraw and discard results.'));
  const label=document.createElement('label');const c=document.createElement('input');c.type='checkbox';c.id='consent';label.append(c,t(" J’accepte cet essai local",' I agree to the local trial'));panel.append(label);
  const next=button(t("Continuer",'Continue'),ready,'continueTrial');next.disabled=true;c.onchange=()=>next.disabled=!c.checked
 }
 function ready(){
  start=0;panel.replaceChildren();line('h2',modeName(mode())+' · '+(round+1)+'/2');
  line('p',t("Le chronomètre démarre au lancement. Restez dans cet onglet.",'Timing starts on Start. Stay in this tab until the round ends.'));
  button(t("Démarrer",'Start'),()=>{score=0;position=0;start=performance.now();task()},'startRound')
 }
 function task(){
  panel.replaceChildren();line('p',modeName(mode())+' · '+(position+1)+'/4');
  const item=sets[round?1-firstSet:firstSet][position],title=item[fr?0:1];
  line('h2',title);
  if(mode())line('p',t("Suggestion du modèle · ",'Model suggestion · ')+(categories()[suggest(title)]||t("Aucune suggestion",'No suggestion')));
  Object.values(categories()).forEach((name,i)=>button(name,()=>{
   if(i===item[2])score++;
   if(++position<4)return task();
   summary.push({ai:mode(),ms:performance.now()-start,score});
   start=0;round++;if(round===1)ready();else finish()
  },'choice'+i))
 }
 function finish(){
  panel.replaceChildren();line('h2',t("Session actuelle",'Your session only'));
  const manual=summary.find(x=>!x.ai), assisted=summary.find(x=>x.ai);
  for(const r of [manual,assisted])line('p',modeName(r.ai)+' · '+(r.ms/1000).toFixed(2)+t(" s · Correct ",' s · Correct ')+r.score+'/4');
  const diff=manual.ms-assisted.ms;
  line('h3',t("Manuel moins assisté · ",'Manual minus assisted · ')+(diff/1000).toFixed(2)+t(" secondes",' seconds'));
  line('p',t("Une valeur négative indique une aide plus lente. Comparez aussi la précision. L’ordre et la difficulté influencent le résultat.",'Negative means assistance took longer. Compare accuracy too. Task difficulty and order can affect this result.'));
  button(t("Terminer et effacer",'Finish & discard'),()=>modal.close(),'doneTrial')
 }
 function hidden(){if(document.hidden&&start){start=0;panel.replaceChildren();line('p',t("Onglet masqué. Recommencez cette série.",'Tab was hidden. Restart this round.'));button(t("Recommencer",'Restart'),ready,'retry')}}
 document.addEventListener('visibilitychange',hidden);
 modal.onclose=()=>{document.removeEventListener('visibilitychange',hidden);panel.replaceChildren();summary=[];start=0};
 put('stopTrial',t("Fermer et effacer",'Close & discard'));$('stopTrial').onclick=()=>modal.close();
 intro();modal.showModal()
}
$('timing').onclick=trial;
