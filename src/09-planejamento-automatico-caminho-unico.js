/* ---------- planejamento automático: caminho único do dia, refazer o dia, conferência ---------- */
/* km/tempo digitados que não podem estar certos */
function legBad(km,min,prev,p){if(km>0&&min>0&&km/(min/60)>130)return `${nf(km)} km em ${fmin(min)} dá ${Math.round(km/(min/60))} km/h. Confira o km ou o tempo.`;
  const a=prev?.geo,b=p?.geo;if(km>0&&a&&b){const lr=hav([+a.lat,+a.lon],[+b.lat,+b.lon]);if(lr>5&&km<lr*0.85)return `${nf(km)} km é menos que a distância em linha reta entre ${short(prev.local||'')} e ${short(p.local||'')} (${nf(Math.round(lr))} km). Confira o km.`;if(km>lr*5+100)return `${nf(km)} km é muito mais que a distância entre ${short(prev.local||'')} e ${short(p.local||'')} (${nf(Math.round(lr))} km em linha reta). Confira o km.`}return ''}
/* lugar trocado: os trechos ligados a ele ficam "a conferir" (estrada e terra o mapa refaz sozinho; off-road fica para o usuário) */
function markConf(t,p){const f=findStop(t,p.id);if(!f.d)return;const ps=f.d.paradas,i=ps.indexOf(p);const fl=q=>{if(!q||!q.trecho)return;const pv=ps[ps.indexOf(q)-1];if(+q.trecho.km>0||(pv&&!isOff(q.trecho)&&(pv.local||'').trim()&&(q.local||'').trim()&&short(pv.local)!==short(q.local)))q.trecho.conf=true};if(i>0)fl(p);fl(ps[i+1]);if(p===dayEnd(f.d)){const nd=t.dias[f.di+1];if(nd)fl(nd.paradas[1])}}
/* apagar uma parada: o trecho seguinte passa a sair da parada anterior (soma km e tempo; estrada/terra é refeito pelo mapa) */
function delStop(t,d,p){const i=d.paradas.indexOf(p),nx=d.paradas[i+1];if(nx&&i>0){const a=p.trecho||{},b=nx.trecho||{};nx.trecho=Object.assign({},b,{km:Math.round(((+a.km||0)+(+b.km||0))*10)/10,min:Math.round((+a.min||0)+(+b.min||0)),terreno:isOff(b)?b.terreno:isOff(a)?a.terreno:(b.terreno||'estrada')});delete nx.trecho.bad;if(!isOff(nx.trecho)){nx.trecho.conf=true;delete nx.trecho.ok}}d.paradas=d.paradas.filter(x=>x!==p)}
/* parada estimada ("Perto de…") que muda de lugar na ordem: não leva o ponto antigo junto; é recolocada no trajeto e o lugar é estimado de novo */
function estMove(t,d,p,opt){const di=t.dias.indexOf(d);delStop(t,d,p);let at=null,km=0,min=0,had=false,ter='estrada';
  if(opt.hora){const pl=placeByTime(t,di,opt.hora);if(pl){at=pl.p;km=pl.km;min=pl.min;had=pl.hadMin;ter=pl.terreno}}
  if(!at&&opt.before){at=opt.before;const tr=at.trecho||{};km=(+tr.km||0)/2;min=(+tr.min||0)/2;had=!!(+tr.min);ter=tr.terreno}
  if(!at){const e=dayEnd(d)||d.paradas[d.paradas.length-1];at=e;const tr=e.trecho||{};km=(+tr.km||0)/2;min=(+tr.min||0)/2;had=!!(+tr.min);ter=tr.terreno}
  const cf=!!at.trecho?.conf;splitInsert(d,at,km,min,had,ter,p);if(cf){p.trecho.conf=true;at.trecho.conf=true}
  delete p.geo;p.est=true;if(opt.hora){p.hora=opt.hora;p.horaAuto=false}else{p.hora='';p.horaAuto=true}
  estimateStops(t,[{di,p}],true).then(()=>{if(p.geo){const nx=d.paradas[d.paradas.indexOf(p)+1];[p,nx].forEach(q=>{if(q&&q.trecho&&!isOff(q.trecho)){q.trecho.conf=true;delete q.trecho.bad;delete autoFail[q.id]}})}save();render()})}
/* parada com lugar no mapa fora da ordem do caminho: vai sozinha para a posição certa (menor percurso em linha reta) */
function placeOrder(t,d,p){if(!p.geo||!d.paradas.includes(p))return false;const ps=d.paradas,end=dayEnd(d);if(!ps[0]?.geo)return false;
  const others=ps.filter(q=>q!==p),last=end?others.indexOf(end):others.length;
  const cost=seq=>{let c=0,prev=null;seq.forEach(q=>{if(q.geo){if(prev)c+=hav([+prev.lat,+prev.lon],[+q.geo.lat,+q.geo.lon]);prev=q.geo}});return c};
  const cur=cost(ps);let best=null,bc=Infinity;for(let j=1;j<=last;j++){const seq=others.slice(0,j).concat([p],others.slice(j));const c=cost(seq);if(c<bc-0.01){bc=c;best=j}}
  const ci=ps.indexOf(p);if(best==null||best===ci||!(bc<cur*0.85&&cur-bc>20))return false;
  const nx0=ps[ci+1];ps.splice(ci,1);ps.splice(best,0,p);markConf(t,p);if(nx0)markConf(t,nx0);const hadH=!!(p.hora&&!p.horaAuto);if(hadH)p.horaAuto=true;
  const nb=ps[best+1];setTimeout(()=>toast(short(p.local||stopTitle(p))+' foi para '+(nb&&nb!==end?'antes de '+short(nb.local||stopTitle(nb)):'o fim do dia')+', que é a ordem no caminho.'+(hadH?' A hora passou a ser calculada.':'')),120);return true}
/* posição no trajeto pelo km do dia */
function placeByKm(t,di,kmDay){const d=t.dias[di];let base=0;for(let i=1;i<d.paradas.length;i++){const p=d.paradas[i],tr=p.trecho||{},K=+tr.km||0,M=legMin(tr);if(K>0&&kmDay<=base+K){const f=Math.max(0,Math.min(1,(kmDay-base)/K));return {p,km:K*f,min:M*f,hadMin:!!(+tr.min),terreno:tr.terreno||'estrada'}}base+=K}return null}
/* trecho do trajeto onde uma parada estimada deve ficar: entre a parada de verdade anterior e a seguinte */
function estSpan(t,d,p,r){const ps=d.paradas,i=ps.indexOf(p),end=dayEnd(d),tot=r.cum[r.cum.length-1]||0;let ia=i-1;while(ia>0&&isEst(ps[ia]))ia--;let ib=i+1;while(ib<ps.length-1&&ps[ib]!==end&&isEst(ps[ib]))ib++;
  const kmTo=(x,y)=>ps.slice(x+1,y+1).reduce((a,q)=>a+(+q.trecho?.km||0),0);const A=ia===0?0:routePos(r,ps[ia].geo),Bq=ps[ib],B=(Bq===end||!Bq?.geo)?tot:routePos(r,Bq.geo);
  if(A==null||B==null||B<A)return null;const kA=kmTo(ia,i),kB=kmTo(ia,ib);return {A,B,f:kB>0?Math.max(0.02,Math.min(0.98,kA/kB)):0.5}}
async function estimateStops(t,list,silent){let ok=0,fail='';calcOn(1);try{for(const {di,p} of list){try{const d=t.dias[di];if(!d||!d.paradas.includes(p)||!p.est)continue;const snap=p.local;const r=await dayGeom(t,di);if(!d.paradas.includes(p)||!p.est||p.local!==snap)continue;const i=d.paradas.indexOf(p);const dk=d.paradas.reduce((a,q,k)=>a+(k?+q.trecho?.km||0:0),0);const km=d.paradas.slice(1,i+1).reduce((a,q)=>a+(+q.trecho?.km||0),0);const sp=estSpan(t,d,p,r);const pt=sp?pointAt(r,sp.A+(sp.B-sp.A)*sp.f,null):pointAt(r,km,dk);if(!pt)continue;let lab=null;try{lab=await revGeo(pt)}catch(e){fail=e.message}if(!d.paradas.includes(p)||!p.est||p.local!==snap)continue;p.local=lab?'Perto de '+lab:'Na estrada, km '+Math.round(sp?sp.A+(sp.B-sp.A)*sp.f:km)+' do dia';p.geo={lat:pt.lat,lon:pt.lon,label:p.local};p.kmDia=Math.round(km);p.sug=false;ok++}catch(e){fail=e.message}}}finally{calcOn(-1)}
  save();const r=route();if((r==='plano'||r==='roteiro')&&!$('#ov').classList.contains('show'))render();if(ok&&silent!==2)toast(ok>1?ok+' locais estimados pelo horário':'Local estimado pelo horário');else if(fail&&!silent)toast('Local não estimado: '+fail+'. Toque na parada para informar.')}
/* parada estimada com algo que o usuário pôs (custo, nota, hora, também) não é descartada */
const userTouched=p=>(!p.custoAuto&&+p.custo>0)||(p.nota&&!/^Entre /.test(p.nota))||typedH(p)||p.lanche===false||!!p.ordMan||!!p.usr;
/* Refazer o dia pelo mapa: tira as paradas "perto de…", recalcula os trechos de estrada, recoloca as estimadas que têm dado do usuário (pela hora digitada ou pela posição) e completa com as sugestões que não foram ignoradas */
async function redoDay(t,di,why){const d=t.dias[di];if(!d||ui.redoBusy!=null)return;if(typeof navigator!=='undefined'&&navigator.onLine===false){toast('Sem internet: não dá para refazer o dia agora.');return}
  ui.redoBusy=di;calcOn(1);try{
  const end=dayEnd(d);
  const tot0=d.paradas.reduce((a,q,k)=>a+(k?+q.trecho?.km||0:0),0);
  const ests=d.paradas.filter((p,i)=>i>0&&p!==end&&isEst(p));const keep=ests.filter(userTouched).map(p=>({p,f:tot0?d.paradas.slice(1,d.paradas.indexOf(p)+1).reduce((a,q)=>a+(+q.trecho?.km||0),0)/tot0:0.5}));
  ests.forEach(p=>delStop(t,d,p));d.paradas.forEach((p,i)=>{if(i>0&&p.trecho&&!isOff(p.trecho)){p.trecho.conf=true;delete p.trecho.bad;delete autoFail[p.id]}});
  save();render();toast('Refazendo o dia pelo mapa…');
  for(let k=0;k<6;k++){await waitAuto();await autoLegs(t);if(!d.paradas.some((p,i)=>i>0&&p.trecho?.conf&&!isOff(p.trecho)&&!p.trecho.bad&&!(autoFail[p.id]>Date.now()-60000)))break}
  const tot1=d.paradas.reduce((a,q,k)=>a+(k?+q.trecho?.km||0:0),0),nps=[];
  const cr0=crit(t),LT0=((hm(cr0.almIni)??690)+Math.max(hm(cr0.almFim)??750,hm(cr0.almIni)??690))/2;
  /* do usuário: pela hora digitada; almoço "perto de…" com valor ou nota (sem hora) vai para o meio da janela do almoço; o resto pela posição */
  for(const {p,f} of keep){const pl=(typedH(p)||p.alvo?placeByTime(t,di,p.alvo||p.hora):has(p,'refeicao')?placeByTime(t,di,clk(LT0)):null)||placeByKm(t,di,f*tot1);if(pl){splitInsert(d,pl.p,pl.km,pl.min,pl.hadMin,pl.terreno,p);delete p.geo;p.est=true;nps.push({di,p})}}
  for(let k=0;k<25;k++){const x=simulate(t).sug.find(y=>y.di===di);if(!x)break;const np=applySug(t,x);if(np)nps.push({di,p:np});syncOrigins(t)}
  fixDayHours(t,di);const tgt={};{const sm0=simulate(t);nps.forEach(({p})=>{if(sm0.arr[p.id]!=null)tgt[p.id]=sm0.arr[p.id]})}save();render();
  if(nps.length){await estimateStops(t,nps,true);nps.forEach(({p})=>{const i=d.paradas.indexOf(p);if(i<0)return;[p,d.paradas[i+1]].forEach(q=>{if(q&&q.trecho&&!isOff(q.trecho)&&p.geo){q.trecho.conf=true;delete autoFail[q.id]}})});for(let k=0;k<4;k++){await waitAuto();await autoLegs(t);if(!d.paradas.some(p=>p.trecho?.conf&&!isOff(p.trecho)&&!p.trecho.bad))break}/* 0.9.72: parada pedida pelo horário volta para perto do horário pedido se as sugeridas a empurraram */{const mv=[];for(const q of d.paradas.slice()){if(!q.alvo||!q.est)continue;const a=chainDay(t,di).arr[q.id],h=absH(hm(q.alvo),a);if(a!=null&&h!=null&&Math.abs(a-h)>15&&moveByTime(t,d,q,q.alvo))mv.push({di,p:q})}if(mv.length){await estimateStops(t,mv,true);await waitAuto();await autoLegs(t)}}fixDayHours(t,di)}
  /* segunda volta: a primeira põe as sugeridas pela velocidade média do dia; com os trechos já pelo mapa, um pedaço mais lento empurra o almoço para fora da janela. Almoço e descanso voltam para a hora em que foram pensados; como cada pedaço tem velocidade própria, a primeira volta põe na hora pensada e as seguintes corrigem pelo erro da anterior (até 4 voltas); abastecimento fica pelo km */
  {const legs=async()=>{for(let k=0;k<4;k++){await waitAuto();await autoLegs(t);if(!d.paradas.some(p=>p.trecho?.conf&&!isOff(p.trecho)&&!p.trecho.bad&&!(autoFail[p.id]>Date.now()-60000)))break}};
   const req={...tgt},pl1={};for(let pass=0;pass<4;pass++){const sm=simulate(t),mv=[];
     d.paradas.forEach((p,i)=>{if(!i||p===end||!isEst(p)||userTouched(p)||tgt[p.id]==null)return;const pur=[p.tipo,...(p.tambem||[])];if(!pur.some(x=>x==='refeicao'||x==='descanso'))return;const a=sm.arr[p.id];if(a!=null&&Math.abs(a-tgt[p.id])>15){req[p.id]=pl1[p.id]?Math.max(sm.dep[d.paradas[0].id]+30,req[p.id]-(a-tgt[p.id])):tgt[p.id];pl1[p.id]=1;mv.push(p)}});
     if(!mv.length)break;const re=[];
     for(const p of mv){delStop(t,d,p);const pl=placeByTime(t,di,clk(req[p.id]));if(pl){splitInsert(d,pl.p,pl.km,pl.min,pl.hadMin,pl.terreno,p);delete p.geo;p.est=true;re.push({di,p})}}
     if(!re.length)break;fixDayHours(t,di);save();render();await estimateStops(t,re,true);re.forEach(({p})=>{const i=d.paradas.indexOf(p);if(i<0)return;[p,d.paradas[i+1]].forEach(q=>{if(q&&q.trecho&&!isOff(q.trecho)&&p.geo){q.trecho.conf=true;delete autoFail[q.id]}})});await legs();fixDayHours(t,di)}
   /* duas sugeridas a menos de 45 min uma da outra (ex.: abastecer 11:15 e almoço 11:45): viram uma parada só, a do almoço */
   {let mg=false;for(let g=0;g<4;g++){const sm=simulate(t),ps=d.paradas;let hit=null;
      for(let i=1;i<ps.length-1;i++){const p=ps[i],q=ps[i+1];if(q===end||!isEst(p)||!isEst(q)||userTouched(p)||userTouched(q))continue;if(sm.arr[q.id]-sm.dep[p.id]>45)continue;const kp=has(q,'refeicao')?q:has(p,'refeicao')?p:has(q,'descanso')?q:p;hit=[kp,kp===p?q:p];break}
      if(!hit)break;const [kp,dr]=hit;kp.tambem=[...new Set([...(kp.tambem||[]),dr.tipo,...(dr.tambem||[])])].filter(x=>x!==kp.tipo);if(dr.galoes&&has(dr,'abastecimento'))kp.galoes=dr.galoes;delStop(t,d,dr);mg=true}
    if(mg){fixDayHours(t,di);save();render();await legs();fixDayHours(t,di)}}
   /* com almoço e descanso adiantados, o fim do dia pode ter ficado sem pausa: completa pelas sugestões */
   {const n2=[];for(let k=0;k<10;k++){const x=simulate(t).sug.find(y=>y.di===di);if(!x)break;const np=applySug(t,x);if(np)n2.push({di,p:np});syncOrigins(t)}
    if(n2.length){fixDayHours(t,di);save();render();await estimateStops(t,n2,true);n2.forEach(({p})=>{const i=d.paradas.indexOf(p);if(i<0)return;[p,d.paradas[i+1]].forEach(q=>{if(q&&q.trecho&&!isOff(q.trecho)&&p.geo){q.trecho.conf=true;delete autoFail[q.id]}})});await legs();fixDayHours(t,di)}}}
  /* decisão 09/12: abastecimento pequeno (menos de 35% do tanque) numa parada sugerida que tem outro motivo sai da parada */
  {const c=calc(t),cap=+carOf(t).tanque||50;let ch=false;c.items.filter(it=>it.di===di&&it.pi>0).forEach(it=>{const p=it.p;if(p===end||!isEst(p)||userTouched(p)||!has(p,'abastecimento'))return;const pur=[p.tipo,...(p.tambem||[])].filter((x,i,a)=>a.indexOf(x)===i);if(pur.length<2||it.fillL>=cap*0.35)return;
    if(p.tipo==='abastecimento'){p.tipo=pur.find(x=>x!=='abastecimento');p.tambem=pur.filter(x=>x!=='abastecimento'&&x!==p.tipo)}else p.tambem=(p.tambem||[]).filter(x=>x!=='abastecimento');ch=true});if(ch)fixDayHours(t,di)}
  _sig[d.id]=daySig(d);save();render();
  const bad=d.paradas.some(p=>p.trecho?.bad),sem=d.paradas.filter((p,i)=>i>0&&p.trecho?.conf&&!isOff(p.trecho)).length;const eL=short(dayEnd(d)?.geo?.label&&!isCoordName(dayEnd(d).geo.label)?dayEnd(d).geo.label:dayEnd(d)?.local||'');const why0=Object.values(autoWhy).find(x=>/^Não achei/.test(x||''));
  toast(why0&&sem?why0:sem?'Não consegui falar com o mapa: '+sem+(sem>1?' trechos ficaram':' trecho ficou')+' sem conta. Tente de novo com internet.':bad?'Dia refeito. Um trecho ficou em vermelho: confira o lugar.':why==='dest'?'Dia '+(di+1)+' refeito para '+eL+'.':why==='auto'?'Dia '+(di+1)+': paradas sugeridas reposicionadas.':'Dia refeito pelo mapa.')}
  finally{ui.redoBusy=null;calcOn(-1)}}
/* CAMINHO ÚNICO DO DIA: depois de qualquer mudança, (1) trechos marcados pelo mapa, (2) paradas "perto de…" que saíram do trajeto real do dia são recolocadas,
   (3) trechos em volta delas refeitos; horários e custos saem do simulate/calc no render; (4) a conferência (dayIssues) mostra o que ainda não fecha. */
const _sig={},_heal={},_org={};
let replanBusy=false;
const daySig=d=>d.paradas.map(p=>[p.id,p.geo?(+p.geo.lat).toFixed(3)+','+(+p.geo.lon).toFixed(3):'-',+p.trecho?.km||0,p.trecho?.terreno||''].join('|')).join(';');
const distToRoute=(r,g)=>{let m=Infinity;(r.pts||[]).forEach(q=>{const x=hav(q,[+g.lat,+g.lon]);if(x<m)m=x});return m};
/* 01/01: em viagem, o planejamento automático roda só nos dias que ainda não começaram e que o usuário já mudou */
const replDay=(t,di)=>{try{const d=t.dias[di],L=t.lock;if(!L||t.status!=='andamento'||!L.dias0||!dayFree(t,di))return false;const d0=L.dias0.find(x=>x.id===d.id);return !d0||planSig(d)!==planSig(d0)}catch(e){return false}};
async function replan(t){if(replanBusy||!t)return;const livre=!!(t.lock&&t.status==='andamento'&&t.lock.dias0);if(!livre&&(t.lock||t.status!=='plano'))return;if(typeof navigator!=='undefined'&&navigator.onLine===false)return;
  
  const todo=t.dias.map((d,di)=>({d,di})).filter(({d,di})=>(!livre||replDay(t,di))).filter(({d})=>_sig[d.id]!==daySig(d)||d.paradas.some((p,i)=>i>0&&p.trecho?.conf&&!isOff(p.trecho)&&!p.trecho.bad&&!(autoFail[p.id]>Date.now()-60000)));
  if(!todo.length){await autoAdj(t,new Set());return}replanBusy=true;calcOn(1);let ch=false;
  /* trecho de estrada com km impossível para a distância entre os pontos (dado velho, lugar trocado): refaz pelo mapa, uma vez por situação */
  todo.forEach(({d})=>d.paradas.forEach((p,i)=>{if(!i)return;const pr=d.paradas[i-1],tr=p.trecho;if(!tr||isOff(tr)||tr.conf||tr.bad||!pr.geo||!p.geo)return;const lr=hav([+pr.geo.lat,+pr.geo.lon],[+p.geo.lat,+p.geo.lon]),km=+tr.km||0;if(!((lr>5&&km<lr*0.85)||km>lr*5+100))return;
    const k=[pr.geo.lat,pr.geo.lon,p.geo.lat,p.geo.lon,km].join();if(_heal[p.id]===k)return;_heal[p.id]=k;tr.conf=true;delete autoFail[p.id];ch=true}));
  /* a saída do dia mudou de lugar (destino da véspera trocado): os trechos de estrada do dia são refeitos e as estimadas recolocadas */
  const moved=new Set();todo.forEach(({d})=>{const g=d.paradas[0]?.geo,o=_org[d.id];if(g&&o&&hav([+g.lat,+g.lon],o)>5){moved.add(d);d.paradas.forEach((p,i)=>{if(i>0&&p.trecho&&!isOff(p.trecho)){p.trecho.conf=true;delete p.trecho.bad;delete autoFail[p.id]}});ch=true}});
  try{await autoLegs(t);
    for(const {d,di} of todo){const end=dayEnd(d);if(!end||isDest(d))continue;const ests=d.paradas.filter((p,i)=>i>0&&p!==end&&isEst(p));
      if(ests.length){try{const r=await dayGeom(t,di);if(moved.has(d))continue;const rk=d.paradas.filter(q=>!isEst(q)).map(q=>q.geo?(+q.geo.lat).toFixed(3)+','+(+q.geo.lon).toFixed(3):q.local).join('|');let out=ests.filter(p=>(!p.geo||distToRoute(r,p.geo)>25)&&!(p.geo&&p.estK===rk));/* decisão 09/12: parada sugerida já recolocada para este caminho não é recolocada de novo a cada vez que abre o app */
          /* estimada no trajeto mas fora de ordem (antes de uma parada de verdade que fica depois dela no caminho): muda de posição, o lugar fica */
          if(!moved.has(d))ests.filter(p=>!out.includes(p)).forEach(p=>{const sp=estSpan(t,d,p,r),x=routePos(r,p.geo);if(!sp||x==null||(x>=sp.A-5&&x<=sp.B+5))return;if(p.ordMan){out.push(p);return}const ps=d.paradas,end=dayEnd(d),nx0=ps[ps.indexOf(p)+1];ps.splice(ps.indexOf(p),1);
            let j=ps.findIndex((q,k)=>k>0&&(q===end||(!isEst(q)&&q.geo&&routePos(r,q.geo)>x)));if(j<1)j=ps.indexOf(end);ps.splice(j,0,p);[p,nx0,ps[j+1]].forEach(q=>{if(q&&q.trecho&&!isOff(q.trecho)){q.trecho.conf=true;delete q.trecho.bad;delete autoFail[q.id]}});ch=true});
        if(out.length){const old0=out.map(p=>p.local);await estimateStops(t,out.map(p=>({di,p})),2);/* 14/12: sugerida aceita que muda de lugar avisa */{const chg=out.filter((p,i)=>old0[i]&&p.local&&p.local!==old0[i]).map(p=>stopTitle(p)+' mudou para '+String(p.local).replace(/^Perto de /,'perto de '));if(chg.length&&ui.chg&&ui.chg.id===t.id)ui.chg.moved=(ui.chg.moved||[]).concat(chg)}out.forEach(p=>{p.estK=rk;const i=d.paradas.indexOf(p);[p,d.paradas[i+1]].forEach(q=>{if(q&&q.trecho&&!isOff(q.trecho)&&p.geo){q.trecho.conf=true;delete q.trecho.bad;delete autoFail[q.id]}})});ch=true}}catch(e){}}}
    if(ch){await waitAuto();await autoLegs(t)}
    t.dias.forEach(d=>{_sig[d.id]=daySig(d);const g=d.paradas[0]?.geo;if(g)_org[d.id]=[+g.lat,+g.lon]})}
  finally{replanBusy=false;calcOn(-1)}
  if(ch){save();render()}
  /* ajuste automático (Rubens, 08/12): dia cuja saída mudou de lugar, ou com almoço "perto de…" fora da janela, dois almoços ou paradas sugeridas coladas, é refeito sozinho (só as sugeridas; o que é do usuário fica) */
  await autoAdj(t,moved)}
/* d.adjK: estado do dia na última tentativa de ajuste (fica salvo: não repete a cada vez que abre o app) */
const adjKey=(t,d)=>daySig(d)+'|'+JSON.stringify(crit(t))+'|'+d.paradas.map(p=>p.hora||'').join();
async function autoAdj(t,moved){const livre=!!(t&&t.lock&&t.status==='andamento'&&t.lock.dias0);if(!t||(!livre&&(t.lock||t.status!=='plano'))||ui.redoBusy!=null||replanBusy)return;if(document.getElementById('ov')?.classList.contains('show'))return;/* janela aberta: espera fechar (o render seguinte tenta de novo) */if(typeof navigator!=='undefined'&&navigator.onLine===false)return;
  for(let di=0;di<t.dias.length;di++){const d=t.dias[di];if(livre&&!replDay(t,di))continue;if(ui.redoBusy!=null||document.getElementById('ov')?.classList.contains('show'))return;const why=moved.has(d)&&d.paradas.some((p,i)=>i>0&&p!==dayEnd(d)&&isEst(p))?'orig':needAdj(t,di);if(!why)continue;const k=adjKey(t,d);if(d.adjK===k)continue;d.adjK=k;await redoDay(t,di,'auto');d.adjK=adjKey(t,d);save()}}
/* o dia precisa de ajuste? só olha as paradas sugeridas que ninguém mexeu */
function needAdj(t,di){const d=t.dias[di],end=dayEnd(d);if(!end||isDest(d)||((t.lock||t.status!=='plano')&&!replDay(t,di)))return '';const ps=d.paradas,est=p=>p!==end&&isEst(p)&&!userTouched(p);if(!ps.some((p,i)=>i>0&&est(p)))return '';
  const sm=simulate(t),cr=crit(t),LA=hm(cr.almIni)??690,LB=Math.max(hm(cr.almFim)??750,LA);
  if(ps.some((p,i)=>i>0&&est(p)&&has(p,'refeicao')&&sm.arr[p.id]!=null&&(sm.arr[p.id]<LA-30||sm.arr[p.id]>LB+30)))return 'almoço';
  if(ps.filter((p,i)=>i>0&&has(p,'refeicao')&&sm.arr[p.id]!=null&&sm.arr[p.id]>=LA-90&&sm.arr[p.id]<=960).length>1&&ps.some((p,i)=>i>0&&est(p)&&has(p,'refeicao')))return 'almoço';
  for(let i=1;i<ps.length-1;i++){const p=ps[i],q=ps[i+1];if(q===end||!(est(p)||est(q))||(!isEst(p)&&!isEst(q)))continue;if(sm.arr[q.id]-sm.dep[p.id]<30)return 'coladas'}
  return ''}
/* conferência do dia: o que não pode acontecer num plano */
function dayIssues(t,di){const d=t.dias[di],ps=d.paradas,out=[],H=(a,b)=>hav([+a.lat,+a.lon],[+b.lat,+b.lon]);
  ps.forEach((p,i)=>{if(!i)return;const pr=ps[i-1],tr=p.trecho||{},km=+tr.km||0,mn=+tr.min||0,nm=short(p.local||stopTitle(p));
    if(tr.bad)out.push('o mapa não achou caminho até '+nm);
    if(tr.conf&&autoFail[p.id]&&!isOff(tr))out.push(autoWhy[p.id]?autoWhy[p.id].replace(/\.$/,''):(navigator.onLine===false?'sem internet: o trecho até '+nm+' será calculado quando voltar':'o mapa não calculou o trecho até '+nm+'; confira o local de '+short(pr.local||stopTitle(pr))+' e de '+nm));
    if(km>0&&mn>0&&km/(mn/60)>130)out.push('velocidade impossível até '+nm);
    if(p.geo&&(+p.geo.lat>6||+p.geo.lat<-34.5||+p.geo.lon>-28||+p.geo.lon<-74.5))out.push(nm+' está fora do Brasil');
    if(pr.geo&&p.geo&&km>0&&!tr.conf){const lr=H(pr.geo,p.geo);if(lr>5&&km<lr*0.85)out.push('o trecho até '+nm+' é menor que a distância real')}
    const nx=ps[i+1];if(nx&&pr.geo&&p.geo&&nx.geo&&(isEst(p)||['refeicao','abastecimento','descanso'].includes(p.tipo))&&H(pr.geo,nx.geo)>10){const dt=H(pr.geo,p.geo)+H(p.geo,nx.geo)-H(pr.geo,nx.geo);if(dt>Math.max(60,H(pr.geo,nx.geo)*0.5))out.push(nm+' fica fora do caminho')}});
  out.sort((a,b)=>(/^Não achei/.test(b)?1:0)-(/^Não achei/.test(a)?1:0));return out}
/* recálculo automático: trecho cujas pontas mudaram (conf) é refeito pelo mapa, sem botão. Off-road/trilha ficam para o usuário. */
const autoWhy={};
let autoBusy=false;
const waitAuto=()=>new Promise(r=>{const f=()=>autoBusy?setTimeout(f,150):r();f()});
const autoFail={};
async function autoLegs(t){if(autoBusy||!t)return;const livre=t.lock&&t.status==='andamento';if(!livre&&(t.lock||t.status!=='plano'))return;/* 01/01: em viagem, só os dias que ainda não começaram */if(typeof navigator!=='undefined'&&navigator.onLine===false)return;
  const todo=[];t.dias.forEach((d,di)=>{if(livre&&!dayFree(t,di))return;d.paradas.forEach((p,i)=>{const tr=p.trecho;if(i>0&&tr&&tr.conf&&!isOff(tr)&&!(autoFail[p.id]>Date.now()-60000))todo.push({d,di,p,prev:d.paradas[i-1]})})});
  if(!todo.length)return;autoBusy=true;calcOn(1);let n=0,bad=0;
  try{for(const x of todo){if(!x.d.paradas.includes(x.p)||x.d.paradas[x.d.paradas.indexOf(x.p)-1]!==x.prev||!x.p.trecho?.conf)continue;const tr0=x.p.trecho,still=()=>x.d.paradas.includes(x.p)&&x.d.paradas[x.d.paradas.indexOf(x.p)-1]===x.prev&&x.p.trecho===tr0&&tr0.conf;
      try{const b=await ensureGeo(t,x.p),a=await ensureGeo(t,x.prev);const r=await roadRoute(a,b,x.di,t);const lr=hav([+a.lat,+a.lon],[+b.lat,+b.lon]);
        if(!still())continue;if(lr<2&&r.km>=0&&r.km<5){r.km=Math.round(r.km*10)/10;r.min=Math.max(0,Math.round(+r.min||0))}else if(!(r.km>0)||r.km<lr*0.85||r.km>lr*3+80||(r.min>0&&r.km/(r.min/60)<8)){x.p.trecho.bad=true;bad++;autoFail[x.p.id]=Date.now();continue}
        x.p.trecho=Object.assign({},x.p.trecho,{km:r.km,min:r.min,ok:true});delete x.p.trecho.conf;delete x.p.trecho.bad;n++}
      catch(e){autoFail[x.p.id]=Date.now();autoWhy[x.p.id]=e.lugar||/ainda não tem lugar/.test(e.message)?e.message:'';if(e.amb)bad++}}}
  finally{autoBusy=false;calcOn(-1)}
  if(n||bad){save();render();if(n&&ui.redoBusy==null&&!(Date.now()-(toast.at||0)<4000))toast(n===1?'Trecho recalculado pelo mapa':n+' trechos recalculados pelo mapa')}}/* aviso de rotina não cobre um aviso importante recente (ex.: "Dia 1 refeito para…") */
/* calcula sozinho a rota até o destino quando os km estão em branco */
async function autoRoute(t,di){const d=t.dias[di],end=dayEnd(d);if(!end)return;const i=d.paradas.indexOf(end),prev=d.paradas[i-1];if(!prev)return;
  try{const a=await ensureGeo(t,prev),b=await ensureGeo(t,end);const r=await roadRoute(a,b,di);end.trecho={km:r.km,min:r.min,terreno:end.trecho?.terreno||'estrada',ok:true};const sm=simulate(t);if(sm.arr[end.id]!=null&&end.horaAuto!==false)end.hora=clk(r15(sm.arr[end.id]));save();render();toast(r.mirror!=null?'Volta pelo mesmo caminho da ida: '+nf(r.km)+' km · '+fmin(r.min):'Rota do dia: '+nf(r.km)+' km · '+fmin(r.min))}
  catch(e){toast('Rota não calculada: '+e.message)}}
if(typeof window!=='undefined')window.addEventListener('online',()=>{const t=T();if(t)autoLegs(t)});
