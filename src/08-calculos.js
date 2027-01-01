/* ---------- cálculos ---------- */
/* 14/12 (simulação): km do dia pelo hodômetro. O que foi rodado entre o último registro de um dia e o primeiro de um dia seguinte
   (ex.: passeios na cidade nos dias livres, sem registro) é repartido entre os dias sem registro no meio; sem dia no meio, fica no dia seguinte */
/* 14/12 (simulação): tempo parado nas paradas fora do plano (extra com SAÍ) dentro de um trecho; não conta como "ao volante" */
const stopMinBetween=(regs,a,b)=>{const A=ms(a),B=ms(b);return regs.filter(r=>r.tipo==='extra'&&r.ate&&ms(r.ts)>=A&&ms(r.ate)<=B).reduce((x,r)=>x+Math.max(0,(ms(r.ate)-ms(r.ts))/60000),0)};
/* 15/12 (Rubens): chegada prevista a partir de onde e quando vocês estão (último registro + km que falta na velocidade do plano + paradas planejadas no meio) */
function etaNx(c,nx,last,uR){const t=c.t,rs=t.regs.filter(r=>r.ts&&(r.tipo==='saida'||r.tipo==='chegada'||r.tipo==='extra'));if(!rs.length)return '';const tl=rs.map(r=>r.tipo==='extra'&&r.ate?r.ate:r.ts).sort().pop();
  const lm=legMin(nx.p.trecho),v=lm>0&&nx.km>0?nx.km/lm:1.2,km=uR!=null?uR:(+nx.km||0);if(!(km>0))return uR!=null?'em breve':'';const m=ms(tl)+(km/v)*60000;if(m<ms(nowL()))return 'em breve';return clk(Math.round((m-ms(nx.d.data+'T00:00'))/60000)%1440)}
function dayKmHod(hods,di){const byD={};hods.forEach(x=>{const d=x._dia;if(d==null||d<0)return;(byD[d]=byD[d]||[]).push(+x.hod)});const ds=Object.keys(byD).map(Number).sort((a,b)=>a-b);if(!ds.length)return null;
  const own=d=>byD[d]?Math.max(...byD[d])-Math.min(...byD[d]):0;let km=byD[di]?own(di):null;
  for(let k=0;k<ds.length-1;k++){const a=ds[k],b=ds[k+1],gap=Math.max(0,Math.min(...byD[b])-Math.max(...byD[a]));if(!gap)continue;const mid=b-a-1;
    if(mid>0){if(di>a&&di<b)km=(km||0)+gap/mid}else if(di===b)km=(km||0)+gap}
  if(km==null)return di<ds[ds.length-1]?0:null;return km}
function calc(t){
  const car=carOf(t),preco=precoOf(t),items=[];let cumKm=0,litros=0,mins=0;const Z=()=>Object.fromEntries(CATS.map(c=>[c[0],0]));const pc=Z();
  t.dias.forEach((d,di)=>{const ml=dayMeals(t,di),dk=d.paradas.reduce((a,p,i)=>a+(i?+p.trecho?.km||0:0),0),ped=+d.ped||0,end=dayEnd(d);
    d.paradas.forEach((p,pi)=>{const tr=p.trecho||{};const km=pi?+tr.km||0:0;const kml=+car.kml[tr.terreno||'estrada']||10;const L=km/kml;cumKm+=km;litros+=L;mins+=pi?legMin(tr)*ritOf(t):0;
      const cc=Z();const custo=p.tipo==='hospedagem'?hospCost(t,p):TIPOCAT[p.tipo]?stopCost(t,p):0;if(TIPOCAT[p.tipo])cc[TIPOCAT[p.tipo]]+=custo;
      const lan=lancheOf(t,p);cc.refeicao+=lan;
      cc.pedagio+=ped?(dk?ped*km/dk:(pi===0?ped:0)):0;
      let cafe=null,jan=null,alm=null;if(pi===0){cafe=ml.cafe;cc.refeicao+=cafe.v;if(ml.alm.why){alm=ml.alm;cc.refeicao+=alm.v}}if(p===end){jan=ml.jan;cc.refeicao+=jan.v}
      items.push({p,d,di,pi,km,L,custo,lan,cafe,jan,alm,cc,cumKm,fillL:0,plannedTs:p.hora?ms(d.data+'T'+p.hora):NaN})})});
  /* combustível: o tanque sai cheio; cada abastecimento paga o que foi gasto desde o anterior; no fim completa o tanque (viagens antigas, fuelAll=0: no fim não completa) */
  /* o "completar o tanque" só vai para o último dia quando ele tem rota; antes disso fica só no total da viagem */
  const LD=t.dias[t.dias.length-1],lastOk=!!(dayEnd(LD)&&LD.paradas.some((p,i)=>i>0&&+p.trecho?.km>0));let repoFuel=0,repoL=0;
  const CAP=+car.tanque||50,GAL=t.lock?+t.lock.prm.galoes||0:+t.galoes||0;let since=0,kmS=0,res=0,avail=CAP,warned=-1;const FA=t.fuelAll!==0&&!(t.fuelAll==null&&t.status==='concluida');
  items.forEach((it,i)=>{since+=it.L;kmS+=it.km;const last=i===items.length-1;
    if(since>avail+0.5&&warned!==it.di&&it.pi>0&&it.km>0){it.over={km:Math.round(kmS),L:Math.round(since),cap:Math.round(avail)};warned=it.di}
    if(has(it.p,'abastecimento')&&(it.pi>0||it.p.tipo==='saida')){/* 15/12: abastecer na saída do dia */if(it.p.galoes&&GAL>0){it.galL=GAL-res;it.fillL=since+it.galL;res=GAL}else{const use=Math.min(res,since);it.fillL=since-use;res-=use}since=0;kmS=0;avail=CAP+res;warned=-1}
    else if(last){/* decisão 2-A (08/12): o previsto conta todo o km; o que foi gasto desde o último abastecimento é pago ao completar o tanque no fim (no último dia, se ele tem rota; senão só no total) */
      if(FA&&since>0.05){const use=Math.min(res,since),L=since-use;repoL=L;it.fillL+=L;it.repo=L}since=0}
    it.fuel=it.fillL*preco;/* decisão A (14/12): o previsto de combustível fica no dia em que se roda (litros do trecho); o abastecimento só diz onde encher */it.fd=FA;it.fuelDay=FA?it.L*preco:it.fuel;it.cc.combustivel+=it.fuelDay});
  items.forEach(it=>{it.tot=CATS.reduce((a,[k])=>a+it.cc[k],0);CATS.forEach(([k])=>pc[k]+=it.cc[k])});
  const outros=+t.outros||0;pc.outros+=outros;pc.combustivel+=repoFuel;
  let run=0;items.forEach((it,i)=>{run+=it.tot;it.cum=run+outros*(cumKm?it.cumKm/cumKm:(items.length?(i+1)/items.length:0))});
  const totPlan=Object.values(pc).reduce((a,b)=>a+b,0),limite=totPlan*(1+margOf(t)/100);
  /* real */
  const regs=[...t.regs].sort((a,b)=>ms(a.ts)-ms(b.ts));
  const rc=Z();let totReal=0;
  const gastos=regs.filter(r=>r.tipo==='gasto');gastos.forEach(g=>{g._v=(+g.valor||0)*rate(t,g.moeda);rc[g.cat||'outros']+=g._v;totReal+=g._v});
  const hods=regs.filter(r=>+r.hod>0);/* hodômetro só cresce: km rodado = maior − menor (registro com data fora de ordem não dá km negativo) */
  const kmReal=hods.length>1?Math.max(...hods.map(r=>+r.hod))-Math.min(...hods.map(r=>+r.hod)):0;
  const fills=gastos.filter(g=>g.cat==='combustivel'&&+g.litros>0);const litReal=fills.reduce((a,g)=>a+(g.galao?0:+g.litros),0);const tkL=g=>(+g.litros)-(g.galao?0:(+g.galL||0));
  /* consumo real: só entre abastecimentos de tanque cheio (com hodômetro); os parciais no meio entram nos litros */
  /* 15/12: abastecimento lançado na PARADA usa o hodômetro da parada (em) */fills.forEach(g=>{g._hod=+g.hod>0?+g.hod:0;if(!g._hod&&g.em){const em=String(g.em);const x=em.startsWith('r:')?regs.find(r=>r.id===em.slice(2)):regs.find(r=>r.tipo==='chegada'&&r.pid===em);if(x&&+x.hod>0)g._hod=+x.hod}});
  const fh=fills.filter(g=>g._hod>0),full=fh.filter(g=>g.cheio!==false);let consReal=0;
  if(full.length>1){const a=full[0],b=full[full.length-1],ia=fills.indexOf(a),ib=fills.indexOf(b);const lit=fills.slice(ia+1,ib+1).reduce((x,g)=>x+tkL(g),0);consReal=lit?(b._hod-a._hod)/lit:0}
  /* 14/12 (simulação): com um só tanque cheio não dá para saber o consumo (o tanque pode não ter saído cheio de casa): fica sem consumo real */
  const ch={},sa={};regs.forEach(r=>{if(r.pid&&r.tipo==='chegada'&&!ch[r.pid])ch[r.pid]=r;if(r.pid&&r.tipo==='saida')sa[r.pid]=r});
  let prog=-1;items.forEach((it,i)=>{if(ch[it.p.id]||sa[it.p.id])prog=i});
  /* trechos reais */
  const cumMin=[];let mAcc=0;items.forEach((it,i)=>{mAcc+=it.pi?+it.p.trecho?.min||0:0;cumMin[i]=mAcc});
  let SMA=null;items.forEach((it,i)=>{const c=ch[it.p.id];let j=i-1;if(c)while(j>=0&&!(sa[items[j].p.id]||ch[items[j].p.id]))j--;else j=i-1;const s=j>=0?(sa[items[j].p.id]||ch[items[j].p.id]):null;it.from=j;it.kmP=j>=0?it.cumKm-items[j].cumKm:it.km;it.minP=j>=0?cumMin[i]-cumMin[j]:(+it.p.trecho?.min||0);it.ch=c;it.sa=sa[it.p.id];it.kmR=(c&&s&&+c.hod&&+s.hod)?(+c.hod)-(+s.hod):null;it.minR=(c&&s)?Math.max(0,(ms(c.ts)-ms(s.ts))/60000-stopMinBetween(regs,s.ts,c.ts)):null;if(isNaN(it.plannedTs)&&(c||it.sa)){/* 10/12: parada sem hora digitada usa a hora calculada do plano */SMA=SMA||simulate(t).arr;const m=SMA[it.p.id];if(m!=null){it.plannedTs=ms(it.d.data+'T00:00')+m*60000;it.prevH=clk(m%1440)}}it.delay=(c&&!isNaN(it.plannedTs))?(ms(c.ts)-it.plannedTs)/60000:(it.sa&&!isNaN(it.plannedTs)&&it.pi===0?(ms(it.sa.ts)-it.plannedTs)/60000:null);if(it.delay!=null&&it.delay>720&&it.delay<2160)it.delay-=1440;/* 10/12: hora prevista depois da meia-noite (viagem noturna) é do dia seguinte */if(it.delay!=null&&Math.abs(it.delay)>720)it.delay=null;if(it.minR!=null&&(it.minR<0||it.minR>1440))it.minR=null;if(it.kmR!=null&&it.kmR<0)it.kmR=null});
  const legs=items.filter((it,i)=>i>0&&(it.ch?it.from>=0&&it.kmP>0:(i>prog&&it.km>0)));
  const minPlanDone=legs.filter(it=>it.minR!=null).reduce((a,it)=>a+it.minP,0),minRealDone=legs.filter(it=>it.minR!=null).reduce((a,it)=>a+it.minR,0);
  const extras=regs.filter(r=>r.tipo==='extra');
  /* previsto "até aqui": se já houve gasto depois do último ponto registrado, conta também o previsto da próxima parada (ex.: abasteceu sem marcar a chegada no posto) */
  let progP=prog;if(prog>=0&&prog<items.length-1){const a1=ch[items[prog].p.id],a2=sa[items[prog].p.id],lt=Math.max(a1?ms(a1.ts):0,a2?ms(a2.ts):0);if(gastos.some(g=>ms(g.ts)>lt))progP=prog+1}
  const c={t,repoFuel,repoL,lastOk,items,pc,totPlan,limite,cumKm,litros,mins,consPlan:litros?cumKm/litros:0,regs,gastos,rc,totReal,kmReal,litReal,consReal,ch,sa,prog,progP,legs,minPlanDone,minRealDone,extras,hods};
  /* dia a dia: gastos contam no dia da viagem (sequência), não na data do calendário */
  regs.forEach(r=>r._dia=regDay(t,c,r));
  c.days=allDays(t).map((d,di)=>{const its=items.filter(it=>it.di===di);const cc=Z();its.forEach(it=>CATS.forEach(([k])=>cc[k]+=it.cc[k]));const r=Z();let real=0;gastos.forEach(g=>{if(g._dia===di){r[g.cat||'outros']+=g._v;real+=g._v}});
    /* decisão A (14/12): o combustível real do dia é o do km rodado no dia (hodômetro) × consumo × preço médio pago; o valor da bomba fica no total e no Acerto */
    let fkm=null;if(FA){fkm=dayKmHod(hods,di);if(fkm!=null){const kml=consReal>0&&full.length>1?consReal:/* 17/12 (simulação Férias): antes de medir, o consumo previsto DO DIA (estrada), não a média da viagem com off-road */(()=>{const L=its.reduce((a,it)=>a+(+(it.cc&&it.cc.combustivel)||0),0)/(+preco||1),K=its.reduce((a,it)=>a+(+it.km||0),0);return L>0&&K>0?K/L:(litros?cumKm/litros:+car.kml?.estrada||10)})()/* 14/12 (simulação): o 1º abastecimento não diz o consumo (o tanque pode não ter saído cheio) */,pr=litReal>0?fills.reduce((a,g)=>a+(g.galao?0:g._v),0)/litReal:preco;const fz=t.fuelFix&&(t.fech||{})[d.id]?t.fuelFix[d.id]:null,fv=fz!=null?+fz:fkm/kml*pr;/* 29/12 (Rubens): o gasto do dia é o pago na bomba em todas as telas; o rodado fica só como informação */r.combKm=fv}}
    return {d,di,its,cc,plan:its.reduce((a,it)=>a+it.tot,0),rc:r,real,fkm,km:its.reduce((a,it)=>a+it.km,0),min:its.reduce((a,it)=>a+(it.pi?legMin(it.p.trecho)*ritOf(t):0),0),regs:regs.filter(x=>x._dia===di)}});
  /* 01/01 (Rubens, A): dia futuro replanejado durante a viagem — o previsto (e o Resultado) continua sendo o do plano original */
  if(t.lock&&t.lock.dias0&&!t._orig){const o=origCalc(t);if(o)c.days.forEach(day=>{const od=o.days.find(x=>x.d.id===day.d.id),d0=t.lock.dias0.find(x=>x.id===day.d.id);if(!od||!d0||planSig(day.d)===planSig(d0))return;day.replan=1;day.planNovo=day.plan;day.ccNovo=day.cc;c.totPlan+=od.plan-day.plan;CATS.forEach(([k])=>{c.pc[k]=(c.pc[k]||0)+(od.cc[k]||0)-(day.cc[k]||0)});day.plan=od.plan;day.cc=od.cc});c.limite=c.totPlan*(1+margOf(t)/100)}
  return c;
}
function regDay(t,c,r){const AD=allDays(t),n=AD.length;if(r.pid&&(r.tipo==='chegada'||r.tipo==='saida')){const it=c.items.find(i=>i.p.id===r.pid);if(it)return it.di}if(r.tipo==='gasto'&&r.em){/* 16/12 (usuário novo): gasto lançado numa parada conta no dia da parada */const em=String(r.em);if(!em.startsWith('r:')){const it=c.items.find(i=>i.p.id===em);if(it)return it.di}}
  if(r.dia!=null&&r.dia>=0&&r.dia<n){const di=+r.dia;/* 16/12 (usuário novo): hotel pago na mesma data da chegada, depois de encerrar o dia, é a noite desse dia */if(r.tipo==='gasto'&&r.cat==='hospedagem'&&di>0&&AD[di-1].data===String(r.ts||'').slice(0,10)&&!isDest(AD[di-1])){const e=dayEnd(AD[di-1]);if(e&&e.tipo==='hospedagem')return di-1}return di}const k=AD.findIndex(d=>d.data===String(r.ts||'').slice(0,10));if(k>=0)return k;return String(r.ts||'')<(AD[0]?.data||'')?0:Math.max(0,n-1)}
/* dia da viagem em andamento: o dia da última chegada/saída; depois de "Encerrar o dia", o seguinte */
/* previsto do dia até o ponto em que você está (dia em andamento) */
function dayNow(c,di){const its=c.days[di].its;if(c.progP<0||!its.length)return 0;const k=c.items.indexOf(its[its.length-1]);const upto=i=>its.filter(it=>c.items.indexOf(it)<=i).reduce((a,it)=>a+it.tot,0);
  /* 16/12 (usuário novo): gasto depois da última parada registrada, a caminho do FIM do dia — não conta o dia inteiro (hotel, jantar); conta o combustível do trecho pelo km já rodado */
  if(c.progP>c.prog&&c.prog>=0&&c.items.indexOf(its[0])<=c.prog+1){/* 17/12 (simulação Férias): também numa parada fora do plano no meio do dia — a próxima parada planejada ainda não aconteceu */const pv=c.items[c.prog],nx=c.items[c.prog+1],h0=+((c.sa[pv.p.id]||c.ch[pv.p.id]||{}).hod)||0,lh=c.hods.length?+c.hods[c.hods.length-1].hod:0,f=nx&&+nx.km>0&&h0&&lh>h0?Math.min(1,(lh-h0)/nx.km):0;return upto(c.prog)+(nx&&nx.cc?(+nx.cc.combustivel||0)*f:0)}
  if(k<=c.progP)return c.days[di].plan;return upto(c.progP)}
/* decisão 11/12: em dias livres (destino) o dia de hoje segue o calendário */
const advFree=(t,d,dt)=>{const AD=allDays(t),k=AD.findIndex(x=>x.data===dt);if(d==null||k<=d)return d;for(let j=d;j<k;j++)if(!isDest(AD[j]))return d;return k};
function curDay(t,c){const AD=allDays(t),n=AD.length;let d=c.prog>=0?c.items[c.prog].di:0;const f=t.fech||{};while(d<n-1&&f[AD[d].id])d++;return t.status==='andamento'?advFree(t,d,String(nowL()).slice(0,10)):d}
/* decisão 09/12 (viagem noturna): gasto conta no dia da última chegada/saída antes dele, não na data do calendário; dia encerrado passa para o seguinte */
function seqDay(t,ts,skip){const c=calc(t),AD=allDays(t),n=AD.length,f=t.fech||{};let best=null;(t.regs||[]).forEach(x=>{if(x.id===skip||(x.tipo!=='chegada'&&x.tipo!=='saida')||!x.pid||String(x.ts)>String(ts||''))return;if(!best||String(x.ts)>=String(best.ts))best=x});if(!best)return null;const it=c.items.find(i=>i.p.id===best.pid);if(!it)return null;let d=it.di;if(best.tipo==='chegada'&&f[AD[d].id]){const fx=f[AD[d].id];const ft=typeof fx==='string'?fx:'';if(!ft||ft<=String(ts))while(d<n-1&&f[AD[d].id])d++}return advFree(t,d,String(ts||'').slice(0,10))}
/* decisão 09/12: mais litros do que cabem no tanque não é "completar o tanque": são trechos sem parada de abastecer no plano */
/* decisão A (14/12): diferença entre o combustível pago na bomba e o rodado nos dias (o que ficou no tanque ou falta repor) */
const fuelAdj=c=>c.items.some(it=>it.fd)&&c.days.some(d=>d.fkm!=null)?c.rc.combustivel-c.days.reduce((a,d)=>a+(d.rc.combustivel||0),0):0;
/* 16/12 (usuário novo): na tabela, a linha de ajuste fecha a soma dos dias arredondados com o total arredondado */
const fuelAdjR=c=>Math.abs(fuelAdj(c))>=0.5?Math.round(c.totReal)-c.days.reduce((a,d)=>a+Math.round(d.real),0):0;
const repoTxt=it=>{const t=T(),cap=+carOf(t||{}).tanque||50;return it&&it.repo>cap*1.05?'combustível sem parada de abastecer ('+nf(it.repo)+' L)':'completar o tanque'};
/* dias do plano + dias extras (viagem durou mais que o planejado; previsto R$ 0) */
const allDays=t=>[...t.dias,...(t.extras||[])];
const addD=(d,n)=>{const x=new Date(d+'T12:00');x.setDate(x.getDate()+n);return x.toISOString().slice(0,10)};
/* dia a mais no meio da viagem: entra antes do próximo dia do plano, que (com os seguintes) passa um dia para frente */
function insPos(t,c){const AD=allDays(t),cd=curDay(t,c),F=t.fech||{},day=c.days[cd];if(cd>=t.dias.length)return t.dias.length;return day&&!day.regs.length&&cd>0&&F[AD[cd-1].id]?cd:cd+1}
/* decisão 3-B (08/12): no planejamento, pôr um dia livre depois de um dia ou tirar um dia; as datas seguintes andam junto e o Fim muda */
function planDayIns(t,di){const d=t.dias[di],e=dayEnd(d);if(!e||e.tipo!=='hospedagem'||t.dias.length>=60)return false;const z=()=>({km:0,min:0,terreno:'estrada'});
  const nd={id:uid(),data:addD(d.data,1),tipo:'destino',paradas:[{id:uid(),tipo:'saida',hora:'',local:e.local,custo:0,nota:'',trecho:z(),auto:true},{id:uid(),tipo:'hospedagem',local:e.local,addr:e.addr||'',...(e.geo?{geo:e.geo}:{}),hosp:Object.assign({},e.hosp||{}),custo:0,nota:'',trecho:z(),hora:'',horaAuto:true}]};
  nd.paradas[1].custo=hospCost(t,nd.paradas[1]);
  for(let k=di+1;k<t.dias.length;k++)t.dias[k].data=addD(t.dias[k].data,1);t.dias.splice(di+1,0,nd);t.fim=addD(t.fim,1);(t.regs||[]).forEach(r=>{if(r.dia!=null&&+r.dia>di)r.dia=+r.dia+1});syncOrigins(t);return true}
function planDayDel(t,di){if(t.dias.length<2)return false;t.dias.splice(di,1);for(let k=di;k<t.dias.length;k++)t.dias[k].data=addD(t.dias[k].data,-1);t.fim=addD(t.fim,-1);(t.regs||[]).forEach(r=>{if(r.dia!=null&&+r.dia>di)r.dia=+r.dia-1});
  const nx=t.dias[di];if(nx){if(!isDest(nx))nx.paradas.forEach((p,i)=>{if(i>0&&p.trecho&&!isOff(p.trecho)){p.trecho.conf=true;delete p.trecho.bad;delete autoFail[p.id]}})}syncOrigins(t);return true}
function insertDay(t,pos){if(pos>=t.dias.length)return addExtraDay(t);const nd={id:uid(),data:t.dias[pos].data,extra:true,paradas:[]};for(let k=pos;k<t.dias.length;k++)t.dias[k].data=addD(t.dias[k].data,1);(t.extras||[]).forEach(x=>x.data=addD(x.data,1));t.fim=addD(t.fim,1);t.dias.splice(pos,0,nd);t.regs.forEach(r=>{if(r.dia!=null&&+r.dia>=pos)r.dia=+r.dia+1});return nd}
function addExtraDay(t){const AD=allDays(t),last=AD[AD.length-1];const dt=new Date((last?.data||t.fim)+'T12:00');dt.setDate(dt.getDate()+1);t.extras=t.extras||[];const d={id:uid(),data:dt.toISOString().slice(0,10),extra:true,paradas:[]};t.extras.push(d);return d}
function payers(t,c){const n=t.pessoas.length||1;const paid=t.pessoas.map(()=>0);c.gastos.forEach(g=>{const i=+g.por;if(i>=0&&i<n)paid[i]+=g._v});const pg=t.pessoas.map((_,i)=>!(t.np||[])[i]);const np_=pg.filter(Boolean).length||1;const share=c.totReal/np_;const bal=paid.map((p,i)=>p-(pg[i]?share:0));const cr=bal.map((b,i)=>({i,b})).filter(x=>x.b>0.005).sort((a,b)=>b.b-a.b),db=bal.map((b,i)=>({i,b:-b})).filter(x=>x.b>0.005).sort((a,b)=>b.b-a.b);const tr=[];let a=0,b=0;while(a<db.length&&b<cr.length){const v=Math.min(db[a].b,cr[b].b);tr.push({de:db[a].i,para:cr[b].i,v});db[a].b-=v;cr[b].b-=v;if(db[a].b<0.005)a++;if(cr[b].b<0.005)b++}return {paid,share,bal,tr}}
/* trava o plano: guarda carro, preço, refeições, participantes e margem como estavam ao iniciar */
const planSig=d=>JSON.stringify((d&&d.paradas||[]).map(p=>[p.tipo,p.local,p.hora,+p.custo||0,+(p.trecho&&p.trecho.km)||0,p.hosp&&[p.hosp.tipo,+p.hosp.valor||0]]));
const _origC=new WeakMap();function origCalc(t){const D=t.lock&&t.lock.dias0;if(!D)return null;const k=_origC.get(D);if(k&&k.car===t.lock.car)return k.c;try{const v=Object.assign({},t,{dias:D,regs:[],lock:Object.assign({},t.lock,{dias0:null}),_orig:1});const oc=calc(v);_origC.set(D,{car:t.lock.car,c:oc});return oc}catch(e){logErr(e,'origCalc');return null}}
/* dia que ainda não começou, numa viagem em andamento: pode ser replanejado (01/01) */
/* Plano de um dia replanejado mostra os valores novos; Resultado e Diário usam os do plano original */
function calcNovo(c){if(!c.days.some(d=>d.replan))return c;const dif=c.days.reduce((a,d)=>a+(d.replan?d.planNovo-d.plan:0),0),f=c.totPlan?c.limite/c.totPlan:1;return {...c,totPlan:c.totPlan+dif,limite:(c.totPlan+dif)*f,days:c.days.map(d=>d.replan?{...d,plan:d.planNovo,cc:d.ccNovo}:d)}}
function dayFree(t,di){try{if(!t||!t.lock||t.status!=='andamento'||t._orig)return false;const c=calc(t);if(di<=curDay(t,c))return false;return !(t.regs||[]).some(r=>r._dia===di)}catch(e){return false}}
function ensureOrig(t){if(t&&t.lock&&!t.lock.dias0){const D=clone(t.dias);D.forEach(d=>delete d.rota);t.lock.dias0=D}}
function lockPlan(t,ts){if(t.lock)return;t.lock={ts:ts||nowL(),car:clone(S.car),prm:{preco:+t.preco||0,galoes:+t.galoes||0,meal:Object.assign({},MEAL,t.refeicao||{},{cafeAc:0,jantarAc:0}),n:t.pessoas.length||1,margem:+t.margem||0,ritmo:ritOf(null)}}}



