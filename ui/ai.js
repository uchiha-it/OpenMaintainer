// Binary TF-IDF followed by multinomial logistic regression. No user data is stored.
function suggest(title){
 const m=D.model;
 const tokens=norm([...title].slice(0,512).join('')).match(/[\p{L}\p{N}]{2,}/gu)||[];
 const features=[...new Set(tokens)].sort().filter(w=>Object.hasOwn(m.weights,w)).map(w=>m.weights[w]);
 if(features.length<m.minWords)return null;
 const length=Math.sqrt(features.reduce((n,f)=>n+f[0]**2,0));
 const logits=m.bias.map((b,i)=>b+features.reduce((s,f)=>s+f[0]*f[i+1],0)/length);
 const scores=logits.map(x=>Math.exp(x-Math.max(...logits)));
 const total=scores.reduce((a,b)=>a+b,0);
 const [first,second]=scores.map((_,i)=>i).sort((a,b)=>scores[b]-scores[a]);
 if(scores[first]/total<m.minScore||(scores[first]-scores[second])/total<m.minMargin)return null;
 return m.labels[first];
}
let aiOn=true, decisions=new Map(), aiDemo=false;
function classifyRow(row,i){
 const base=analyze(row);
 if(base.kind!=='unclassified'||!aiOn)return base;
 const suggestion=suggest(row.title);
 const choice=decisions.get(i);
 if(!choice||choice==='dismiss')return {...base,suggestion};
 const missing=choice==='possible_bug'?base.gaps:[];
 return {kind:choice,missing,status:missing.length?1:3,suggestion}
}
function aiPanel(r){
 put('aiDemo',t("Essayer l’IA locale",'Try local AI'));
 put('aiToggle',aiOn?t("IA locale active",'Local AI on'):t("IA locale inactive",'Local AI off'));
 $('aiToggle').setAttribute('aria-pressed',String(aiOn));
 put('aiSummary',aiOn?t("Suggestions de catégories et comparaisons. Vous décidez.",'Category suggestions and title comparisons. You decide.'):t("Règles seules. Décisions suspendues.",'Rules only. Previous decisions are paused.'));
 if(!r||!aiOn||!Object.hasOwn(r,'suggestion'))return;
 const panel=document.createElement('div');panel.className='assistant';panel.id='advice';
 const choice=decisions.get(selected);
 const label=choice==='dismiss'?t("Suggestion ignorée",'Suggestion dismissed'):choice?t("Acceptée localement",'Accepted locally'):r.suggestion?t("Suggestion du modèle",'Model suggestion'):t("Indices insuffisants",'Not enough evidence');
 const hint=choice?t("Annulation possible. Le fichier reste intact.",'Undo at any time. The source file is unchanged.'):r.suggestion?t("Entraînement sur des exemples fictifs. Vérifiez avant acceptation.",'Trained on synthetic examples. Review the text before accepting.'):t("Titre insuffisant. Vérifiez manuellement.",'The title gives too little evidence. Review it manually.');
 const heading=document.createElement('h3');
 heading.textContent=label+(r.suggestion&&choice!=='dismiss'?' · '+categories()[r.suggestion]:'');
 panel.append(heading);
 if(aiDemo&&!edited){const text=document.createElement('p');text.dir='auto';text.textContent=data[selected].title;panel.append(text)}
 const note=document.createElement('p');note.textContent=hint;panel.append(note);
 const buttons=document.createElement('div');buttons.className='flex wrap';
 function action(id,label,value){
   const b=document.createElement('button');b.id=id;b.textContent=label;
   b.onclick=()=>{
    if(value)decisions.set(selected,value);else decisions.delete(selected);
    filter=0;step=-1;render();
    $('rows').querySelector('.selected')?.scrollIntoView({block:'nearest'});
    if(innerWidth<=900)$('detail').scrollIntoView({block:'start'})
   };
   buttons.append(b)
 }
 if(choice)action('undoAI',t("Annuler",'Undo'),null);
 else if(r.suggestion){
  action('acceptAI',t("Accepter localement",'Accept locally'),r.suggestion);
  action('dismissAI',t("Ignorer",'Dismiss'),'dismiss')
 }
 panel.append(buttons);$('detail').querySelector('.body').prepend(panel)
}
$('aiToggle').onclick=()=>{aiOn=!aiOn;step=-1;render()};
$('aiDemo').onclick=()=>{reset(false,true);if(aiDemo&&innerWidth<=900)$('detail').scrollIntoView({block:'start'})};
