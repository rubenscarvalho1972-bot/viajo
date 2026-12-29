/* ---------- estado ---------- */
const DEF={v:1,theme:'escuro',cur:null,casa:'',car:{modelo:'',comb:'Flex',tanque:50,kml:{estrada:12,terra:9,offroad:7,trilha:5}},trips:[]};
let S,dataWarn='';{let raw=null;try{raw=localStorage.getItem(KEY)}catch(e){}try{S=raw?JSON.parse(raw):null}catch(e){S=null}
  if(raw&&(!S||!Array.isArray(S.trips))){try{localStorage.setItem(KEY+'.danificado',raw)}catch(e){}let P=null;try{P=JSON.parse(localStorage.getItem(KEY+'.copia'))}catch(e){}
    if(P&&Array.isArray(P.trips)){S=P;dataWarn='Os dados do app estavam danificados. Recuperei a cópia automática de '+fdtS(localStorage.getItem(KEY+'.copiats'))+'. Confira e, se faltar algo, restaure o último backup.'}
    else{S=null;dataWarn='Os dados do app estavam danificados e não havia cópia automática. Restaure o último backup (Backup, logo abaixo). Os dados danificados foram guardados à parte.'}}}
if(!S||!Array.isArray(S.trips))S=clone(DEF);
S=Object.assign(clone(DEF),S);if(!S.car||typeof S.car!=='object')S.car=clone(DEF.car);if(!S.car.kml||typeof S.car.kml!=='object')S.car.kml=Object.assign({},DEF.car.kml);
if(S.gpsV!==2){S.gpsAuto=true;S.gpsV=2}
if(S.ckV!==2){if(S.ckModel&&JSON.stringify(S.ckModel.map(g=>[g.nome,g.itens.map(i=>i.t)]))===JSON.stringify(CK0_0919))delete S.ckModel;S.ckV=2}
S.trips.forEach(t=>{if(t&&t.origem==='anterior'){try{const e=prevTripEnd(t);t.origem='outro';t.origemTxt=(e&&(e.addr||e.local))||t.origemTxt||''}catch(x){t.origem='outro'}}});
S.trips=S.trips.filter(t=>t&&typeof t==='object');S.trips.forEach(normTrip);
S.trips.forEach(t=>{if(t.origem)return;const f=t.dias?.[0]?.paradas?.[0];t.origem='outro';t.origemTxt=f&&f.tipo==='saida'?(f.local||''):'';(t.dias||[]).forEach((d,i)=>{const s0=d.paradas[0];if(i>0&&s0&&s0.tipo==='saida'&&s0.auto===undefined){const pd=t.dias[i-1].paradas;const l=pd[pd.length-1];s0.auto=!!(l&&l.local===s0.local)}})});
let saveOk=true;
const save=()=>{S.trips.forEach(syncOrigins);try{const nowT=Date.now(),lt=+localStorage.getItem(KEY+'.copiats')||0;if(nowT-lt>20*60000){const old=localStorage.getItem(KEY);if(old){try{const o=JSON.parse(old);if(o&&Array.isArray(o.trips)){localStorage.setItem(KEY+'.copia',old);localStorage.setItem(KEY+'.copiats',String(nowT))}}catch(e){}}}}catch(e){}try{localStorage.setItem(KEY,JSON.stringify(S));saveOk=true}catch(e){saveOk=false}};
const T=()=>S.trips.find(t=>t.id===S.cur)||null;
let ui={day:0,sheetSave:null};

function datesBetween(a,b){const out=[];if(!a)return out;let d=new Date(a+'T12:00');const e=new Date((b||a)+'T12:00');let n=0;while(d<=e&&n<60){out.push(d.toISOString().slice(0,10));d.setDate(d.getDate()+1);n++}return out}
function syncDays(t){const ds=datesBetween(t.inicio,t.fim);const old=t.dias||[];t.dias=ds.map((d,i)=>Object.assign({},old[i]||{},{id:old[i]?.id||uid(),data:d,paradas:old[i]?.paradas||[]}));t._sync=1}
