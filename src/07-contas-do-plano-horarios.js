/* ---------- contas do plano: horários, refeições, custos e paradas sugeridas ---------- */
function prevTripEnd(t){const o=S.trips.filter(x=>x!==t&&x.fim&&x.fim<=t.inicio).sort((a,b)=>b.fim.localeCompare(a.fim))[0];if(!o)return null;const ps=o.dias.flatMap(d=>d.paradas);const last=ps[ps.length-1];return last?{local:last.local,addr:addrOf(last),geo:last.geo,nome:o.nome}:null}
function originDay1(t){const k=t.origem||(S.casa?'casa':'outro');if(k==='casa')return {local:'Casa',addr:S.casa||'',geo:S.casaGeo,why:'casa'};if(k==='anterior'){const e=prevTripEnd(t);if(e)return {local:e.local,addr:e.addr,geo:e.geo,why:'fim de '+e.nome}}return {local:t.origemTxt||'',addr:t.origemTxt||'',geo:t.origemGeo,why:'outro'}}
function syncOrigins(t){if(!t||!t.dias)return;if(t.lock&&!(t.status==='andamento'&&t.dias.some((d,i)=>dayFree(t,i))))return;t.dias.forEach((d,i)=>{if(t.lock&&!dayFree(t,i))return;let s0=d.paradas[0];if(!s0||s0.tipo!=='saida'){s0={id:uid(),tipo:'saida',hora:'',local:'',custo:0,nota:'',trecho:{km:0,min:0,terreno:'estrada'},auto:true};d.paradas.unshift(s0)}
  const ix=d.paradas.findIndex((p,k)=>k>0&&p.tipo==='saida');if(ix>0)d.paradas.splice(ix,1);
  s0.trecho={km:0,min:0,terreno:'estrada'};
  if(i===0){const o=originDay1(t);s0.local=o.local;s0.addr=o.addr;s0.why=o.why;if(o.geo)s0.geo=o.geo;else delete s0.geo}
  else if(s0.auto!==false){const pd=t.dias[i-1].paradas;const last=dayEnd(t.dias[i-1]);if(last&&last!==pd[0]){s0.local=last.local;s0.addr=addrOf(last);if(last.geo)s0.geo=last.geo;else delete s0.geo;s0.why='destino do dia '+i}else{s0.local='';delete s0.addr;delete s0.geo;s0.why='defina o fim do dia '+i}}
  else s0.why='outro local';
  /* dia livre: o pernoite é o mesmo lugar de onde o dia sai (acompanha mudanças no destino do dia anterior) */
  if(d.tipo==='destino'&&s0.local){const e=dayEnd(d);if(e&&e.tipo==='hospedagem'){const pe=i>0?dayEnd(t.dias[i-1]):null;if(e.local!==s0.local&&pe&&pe.tipo==='hospedagem'&&pe.hosp){e.hosp=Object.assign({},pe.hosp);e.custo=pe.custo}e.local=s0.local;if(!(e.hosp&&e.hosp.end))e.addr=addrOf(s0);/* 18/12: hotel escolhido dos Guardados neste dia livre (troca de hotel no meio da estada) mantém o próprio ponto */if(e.hgeo&&e.hosp&&e.hosp.lug&&e.hosp.end&&e.geo){}else if(s0.geo)e.geo=s0.geo;else delete e.geo}}})}
const SPD={estrada:80,terra:40,offroad:25,trilha:15};
const hm=x=>{if(!x)return null;const [a,b]=String(x).split(':');const v=(+a)*60+(+b||0);return isFinite(v)?v:null};
/* hora digitada pelo usuário: parada estimada antiga (sem horaAuto) guardava a hora calculada, não conta */
/* 01/01/2027 (Rubens): só conta como horário do usuário o que ele FIXOU (reserva, check-in); os demais são calculados */
const typedH=p=>!!p.hora&&p.fixa===true;
/* hora digitada em minutos absolutos: a mais perto da hora de referência, mas nunca mais de 8 h depois dela (06:30 numa chegada às 20:00 é atraso, não a manhã seguinte) */
const absH=(h,ref)=>{if(h==null||ref==null)return h;const c=[h-1440,h,h+1440,h+2880].filter(x=>x<=ref+480);return c.length?c.reduce((a,b)=>Math.abs(b-ref)<Math.abs(a-ref)?b:a):h};
const clk=m=>{m=Math.round(m);m=((m%1440)+1440)%1440;return pad(Math.floor(m/60))+':'+pad(m%60)};
const legMin=tr=>(+tr?.min)||((+tr?.km||0)/(SPD[tr?.terreno||'estrada']||60)*60);
const CRIT={almIni:'11:30',almFim:'12:30',descanso:120,tanque:50};
const MEAL={cafe:0,lanche:0,almoco:0,jantar:0,cafeAc:0,jantarAc:0};const meal=t=>{const m=Object.assign({},MEAL,t.lock?.prm?.meal||t.refeicao||{});if(!t.lock){m.cafeAc=0;m.jantarAc=0}return m};
const nP=t=>t.lock?.prm?.n||t.pessoas.length||1;
const carOf=t=>t&&t.lock?.car||S.car;
const precoOf=t=>t.lock?+t.lock.prm.preco||0:+t.preco||0;
const margOf=t=>t.lock?+t.lock.prm.margem||0:+t.margem||0;
const mealFor=(t,hora)=>{const m=meal(t),h=hm(hora)??720,k=h<630?'cafe':h<960?'almoco':'jantar';return (+m[k]||0)*nP(t)};
const isDest=d=>d&&d.tipo==='destino';
const mealAt=(t,m)=>{const x=meal(t),k=m==null?'almoco':m>=1440?'jantar':m<630?'cafe':m<960?'almoco':'jantar';return (+x[k]||0)*nP(t)};
const arrAbs=(t,p)=>{try{if(!_smc||_smc.t!==t)_smc={t,sm:simulate(t)};return _smc.sm.arr[p.id]??null}catch(e){return null}};
/* 14/12 (Formatura: jantar virou lanche): a parada de refeição pode dizer qual refeição é */
/* 14/12 (Rubens): só duas refeições — Lanche / Café e Almoço / Janta; o preço segue a hora (café ou lanche; almoço ou jantar) */
const REFK=[['lanche','Lanche / Café'],['almoco','Almoço / Janta']],REFN=Object.fromEntries(REFK);
const refMin=(t,p)=>(p.horaAuto||!p.hora||!typedH(p))?arrAbs(t,p):absH(hm(p.hora),arrAbs(t,p));
const refKind=(t,p)=>{if(p.ref==='lanche'||p.ref==='cafe')return 'lanche';if(p.ref==='almoco'||p.ref==='jantar')return 'almoco';const m=refMin(t,p);return m!=null&&m<630?'lanche':'almoco'};
const refPrice=(t,p,k)=>{const x=meal(t),m=refMin(t,p);return k==='lanche'?(+(m!=null&&m<630?x.cafe:x.lanche)||0):(+(m!=null&&(m>=960))?x.jantar:x.almoco)||0};
const stopCost=(t,p)=>p.tipo==='refeicao'&&p.custoAuto&&p.ref?refPrice(t,p,refKind(t,p))*nP(t):p.tipo==='refeicao'&&p.custoAuto?mealAt(t,(p.horaAuto||!p.hora||!typedH(p))?arrAbs(t,p):absH(hm(p.hora),arrAbs(t,p))):+p.custo||0;
/* pernoite: tipo → padrões (café incluso, onde come, se cobra) */
const HOSP=[['hotel','Hotel/Pousada'],['airbnb','Airbnb/Casa'],['camping','Camping'],['selvagem','Camping selvagem'],['posto','Posto'],['amigos','Amigos/família']];const HOSPN=Object.fromEntries(HOSP);const HOSPS=[['hotel','Hotel'],['airbnb','Airbnb/Casa'],['camping','Camping'],['selvagem','Selvagem'],['posto','Posto'],['amigos','Família']];
/* refeições da hospedagem: 'cozinha' quando o grupo vai cozinhar com compras de supermercado (Airbnb/Casa) */
const foodOf=h=>h&&h.cozinha&&h.tipo==='airbnb'?'cozinha':(HDEF[h?.tipo]||HDEF.hotel).food;
const HDEF={hotel:{cafe:true,food:'rest',pay:1},airbnb:{cafe:false,food:'rest',pay:1},camping:{food:'acamp',pay:1},selvagem:{food:'acamp',pay:0},posto:{food:'rest',pay:1},amigos:{food:'incl',pay:0}};
const dayEnd=d=>{const ps=d?.paradas||[],l=ps[ps.length-1];return ps.length>1&&l&&(l.tipo==='hospedagem'||l.tipo==='chegada')?l:null};
const hospCost=(t,p)=>{const h=p.hosp||{};const df=HDEF[h.tipo]||HDEF.hotel;if(!df.pay)return 0;const v=h.valor!=null?+h.valor||0:+p.custo||0;return h.tipo==='camping'&&h.por==='pessoa'?v*nP(t):v};
/* café da manhã do dia di (depende do pernoite da noite anterior) e jantar do dia di (no pernoite do dia) */
function dayMeals(t,di){const d=t.dias[di],m=meal(t),n=nP(t),s0=d?.paradas?.[0];let cafe={v:0,why:'sai de '+(s0?.why==='casa'?'casa':short(s0?.local)||'casa')},jan={v:0,why:'sem pernoite definido'};
  const mk=(v,why,z)=>({v:(+v||0)*n,why:z&&!(+v)?'no acampamento · das compras':why,nd:!z&&!(+v)});
  if(di>0){const pe=dayEnd(t.dias[di-1]);if(pe&&pe.tipo==='hospedagem'){const h=pe.hosp||{},df=HDEF[h.tipo]||HDEF.hotel;if(foodOf(h)==='cozinha')cafe={v:0,why:'cozinhando · das compras'};else if(df.food==='incl')cafe={v:0,why:'com os anfitriões'};else if(df.food==='acamp')cafe=mk(m.cafeAc,'feito no acampamento',1);else if(h.cafe)cafe={v:0,why:'incluso na hospedagem'};else cafe=mk(m.cafe,'café fora')}else cafe=mk(m.cafe,'café fora')}
  const pe=dayEnd(d);if(pe&&pe.tipo==='hospedagem'){const h=pe.hosp||{},df=HDEF[h.tipo]||HDEF.hotel;jan=foodOf(h)==='cozinha'?{v:0,why:'cozinhando · das compras'}:df.food==='incl'?{v:0,why:'com os anfitriões'}:df.food==='acamp'?mk(m.jantarAc,'feito no acampamento',1):mk(m.jantar,'no pernoite do dia')}else if(pe&&pe.tipo==='chegada')jan={v:0,why:'em casa'};
  let alm={v:0,why:''};if(isDest(d)&&pe&&!d.paradas.some(p=>has(p,'refeicao')))alm=pe.tipo==='hospedagem'&&(HDEF[(pe.hosp||{}).tipo]||{}).food==='incl'?{v:0,why:'com os anfitriões'}:pe.tipo==='hospedagem'&&foodOf(pe.hosp)==='cozinha'?{v:0,why:'cozinhando · das compras'}:mk(m.almoco,'dia livre');
  if(d.cafeV!=null&&d.cafeV!==''){cafe={v:+d.cafeV||0,why:+d.cafeV?'valor do dia':'sem custo (definido no dia)'}}if(d.jantarV!=null&&d.jantarV!==''){jan={v:+d.jantarV||0,why:'valor do dia'}}if(isDest(d)&&pe&&d.almocoV!=null&&d.almocoV!==''){alm={v:+d.almocoV||0,why:'valor do dia'}}return {cafe,jan,alm}}
const lancheOf=(t,p)=>has(p,'descanso')&&!has(p,'refeicao')&&p.lanche!==false?(+meal(t).lanche||0)*nP(t):0;
const r15=m=>Math.round(m/15)*15;
const crit=t=>Object.assign({},CRIT,S.crit||(S.trips||[]).find(x=>x.crit&&!x.exemplo)?.crit||{});
const LONG=()=>({km:+S.longKm||450,min:+S.longMin||480});
const isLong=day=>{const L=LONG();return day.km>L.km||day.min>L.min};
const DWELL={refeicao:60,passeio:90,compras:45,descanso:15,abastecimento:15,passar:10,hospedagem:0,chegada:0};
/* decisão 09/12 (Rubens): tempo de permanência de cada parada; padrão do tipo, ou o que o usuário digitou em "Fica" (p.fica, minutos) */
const dwDef=p=>{let dw=DWELL[p.tipo]??15;if(p.tipo!=='passar'&&(p.tambem||[]).includes('refeicao'))dw=Math.max(dw,60);return dw};
const dwOf=p=>p.fica!=null&&p.fica!==''&&!isNaN(+p.fica)?Math.max(0,+p.fica):dwDef(p);
const hmTxt=m=>Math.floor((+m||0)/60)+':'+pad(Math.round(+m||0)%60);
/* "Fica": "1:30", "1h30" ou só minutos ("40") */
const ficaParse=v=>{v=String(v||'').trim();if(!v)return null;if(/[:h]/i.test(v))return pmin(v.toLowerCase());const n=pn(v);return isNaN(n)?null:Math.round(n)};
const ficaTxt=m=>{m=Math.round(+m||0);if(m<60)return m+' min';const h=Math.floor(m/60),r=m%60;return r?h+'h'+pad(r):h+' h'};
/* 14/12 (decisão do Rubens): ritmo de viagem calculado sozinho com as viagens concluídas.
   Trechos com Saí (parada anterior) e Cheguei (parada seguinte) registrados: tempo real ÷ tempo do mapa. */
let _ritC=null;
function ritmoAuto(){const sig=S.trips.filter(t=>t.status==='concluida').map(t=>t.id+':'+(t.regs||[]).length).join('|');if(_ritC&&_ritC.sig===sig)return _ritC;let re=0,pl=0,n=0;
  S.trips.filter(t=>t.status==='concluida').forEach(t=>{const R0=t.regs||[];(t.dias||[]).forEach(d=>{const ps=d.paradas||[];for(let i=1;i<ps.length;i++){const sa=R0.find(r=>r.tipo==='saida'&&r.pid===ps[i-1].id),ch=R0.find(r=>r.tipo==='chegada'&&r.pid===ps[i].id&&!r.semReg),m=+(ps[i].trecho||{}).min||0;if(!sa||!ch||m<15)continue;const x=(new Date(ch.ts)-new Date(sa.ts))/60000;if(x<=0||x/m<0.4||x/m>2)continue;re+=x;pl+=m;n++}})});
  const f=pl>=120&&n>=3?Math.min(1.25,Math.max(0.75,re/pl)):null;_ritC={sig,f,n,pl,re};return _ritC}
const ritOf=t=>t&&t.lock?(+t.lock.prm.ritmo||1):(S.ritmoOff?1:(ritmoAuto().f||1));
function simulate(t){const RIT=ritOf(t);const CAR=carOf(t),cr=crit(t),cap=+CAR.tanque||50,GAL=t.lock?+t.lock.prm.galoes||0:+t.galoes||0,half=cap*cr.tanque/100,LA=hm(cr.almIni)??690,LB=Math.max(hm(cr.almFim)??750,LA),LT=(LA+LB)/2,REST=+cr.descanso||120;
  let fuel=cap;const sug=[],arr={},fuelAt={},dep={},late={},IGN=new Set(t.sugIgn||[]);
  t.dias.forEach((d,di)=>{const s0=d.paradas[0];let clock=hm(s0?.hora)??480,drive=0,lunch=false;/* 0.9.72: refeição que o usuário pôs perto da hora do almoço já é o almoço do dia (o app não sugere outro) */if(d.paradas.some(q=>(q.usr||typedH(q))&&has(q,'refeicao')&&(()=>{const h=hm(q.alvo||q.hora);return h!=null&&h>=LA-90&&h<=LB+90})()))lunch=true;arr[s0?.id]=clock;dep[s0?.id]=clock;
    d.paradas.forEach((p,pi)=>{if(pi===0)return;const prev=d.paradas[pi-1],tr=p.trecho||{},K=+tr.km||0,M=legMin(tr)/* 0.9.72: mesmo tempo de trecho que o cartão e a cadeia de horários (sem ritmo) */,kml=+CAR.kml[tr.terreno||'estrada']||10;
      if(K>0&&M>0){const Lpm=K/kml/M,kpm=K/M,road=(tr.terreno||'estrada')==='estrada';let pos=0,g=0,skipF=false;
        while(g++<30){const rem0=M-pos,lunchAhead=has(p,'refeicao')&&clock+rem0+(drive+rem0>REST+20?15:0)<=LB,fuelAhead=has(p,'abastecimento')&&fuel-Lpm*rem0>=cap*0.2;const tR=REST-drive,tF=fuelAhead||!road||skipF?Infinity:(fuel>half?(fuel-half)/Lpm:0),tL=(!lunch&&!lunchAhead&&clock<LB)?Math.max(0,LT-clock):Infinity,tE0=Math.max(0,Math.min(tR,tF,tL));let tE=tE0;if(tL!==Infinity){const at=clock+tE0;if(at>=LA-30&&at<LA&&tF>=LA-clock)tE=LA-clock}
          /* descanso que cairia até 1 h antes do almoço vira o almoço (regra do Rubens, 05/12): segue até a hora do almoço ou até a parada de almoço logo adiante */
          if(!lunch&&tE===tR&&tR<tF){const at=clock+tR;if(tL!==Infinity&&at>=LA-60&&at<LA&&tF>=LA-clock)tE=LA-clock;else if(lunchAhead&&rem0-tR<=60)tE=rem0}
          if(pos+tE>=M-20)break;
          if(tE===0&&pos===0&&pi>1&&prev.tipo!=='saida'&&prev.tipo!=='passar'){const pur0=[];if(tL<=30||(!lunch&&clock>=LA&&clock<=LB))pur0.push('refeicao');if(road&&tF<=30)pur0.push('abastecimento');if(!pur0.length)pur0.push('descanso');const k0='add:'+prev.id+':'+pur0.join('+');sug.push({kind:'add',di,pid:prev.id,local:prev.local,hora:clk(r15(clock)),pur:pur0});if(!IGN.has(k0)){clock+=pur0.includes('refeicao')?60:15;if(pur0.includes('abastecimento'))fuel=Math.max(fuel,cap)}drive=0;if(pur0.includes('refeicao'))lunch=true;if(IGN.has(k0)&&pur0.includes('abastecimento'))skipF=true;continue}
          pos+=tE;clock+=tE;drive+=tE;fuel-=Lpm*tE;
          const inL=!lunch&&clock>=LA&&clock<=LB;const pur=[];
          if(tL-tE<=30||inL)pur.push('refeicao');if(road&&(tF-tE<=30||fuel<cap*0.5))pur.push('abastecimento');/* decisão 09/12: tanque com mais da metade não junta abastecimento */if(tR-tE<=30||!pur.length)pur.push('descanso');
          const base=d.paradas.slice(1,pi).reduce((a,q)=>a+(+q.trecho?.km||0),0);sug.push({kind:'new',di,pid:p.id,prev:prev.local,next:p.local,orig:s0?.local||'',kmDay:base+pos*kpm,km:pos*kpm,min:pos,hora:clk(r15(clock)),pur,terreno:tr.terreno||'estrada',hadMin:!!(+tr.min)});
          {const kmD=base+pos*kpm,ig=IGN.has('new:'+p.id+':'+pur.join('+')+':'+Math.round(kmD/25))||IGN.has('new:'+p.id+':'+pur.join('+'));if(!ig){clock+=pur.includes('refeicao')?60:(pur.length>1?20:15);if(pur.includes('abastecimento'))fuel=Math.max(fuel,cap)}else if(pur.includes('abastecimento'))skipF=true;drive=0;if(pur.includes('refeicao'))lunch=true}}
        const r=M-pos;clock+=r;drive+=r;fuel-=Lpm*r}
      else{clock+=M;drive+=M}
      arr[p.id]=clock;fuelAt[p.id]=fuel;
      /* horário digitado: se chega antes, espera; se não dá para chegar a tempo, marca */
      {const hh=absH(hm(p.hora),clock);if(hh!=null&&typedH(p)){if(r15(clock)>hh)late[p.id]={plan:p.hora,calc:clk(r15(clock))};else if(hh>clock){clock=hh;arr[p.id]=clock}}}
      const pur=[];
      const roadIn=(tr.terreno||'estrada')==='estrada',fb=fuel,PS=p.tipo==='passar';if(PS){}else if(has(p,'abastecimento'))fuel=p.galoes&&GAL>0?cap+GAL:Math.max(fuel,cap);else if(p.tipo!=='chegada'&&roadIn&&fuel<=half*1.15){pur.push('abastecimento');fuel=Math.max(fuel,cap)}
      if(PS){}else if(has(p,'refeicao')&&clock>=LA-60&&clock<=LB+60)lunch=true;else if(!lunch&&clock>=LA&&clock<=LB&&p.tipo!=='hospedagem'&&p.tipo!=='chegada'){pur.push('refeicao');lunch=true}
      if(pur.length){sug.push({kind:'add',di,pid:p.id,local:p.local,hora:clk(r15(clock)),pur});if(IGN.has('add:'+p.id+':'+pur.join('+'))&&pur.includes('abastecimento')&&!has(p,'abastecimento'))fuel=fb}
      let dw=dwOf(p);if(p.fica==null&&pur.includes('refeicao')&&!IGN.has('add:'+p.id+':'+pur.join('+')))dw=Math.max(dw,60);clock+=dw;dep[p.id]=clock;if(!PS)drive=0})});/* "Passar por" não é pausa: o tempo ao volante continua contando */
  sug.forEach(x=>{if(!x.pur.includes('refeicao'))return;const d=t.dias[x.di];const i0=d.paradas.findIndex(q=>q.id===x.pid);const later=d.paradas.slice(x.kind==='add'?i0+1:i0).find(q=>has(q,'refeicao')&&arr[q.id]!=null&&((arr[q.id]>=LA-60&&arr[q.id]<=LB+60)||(isEst(q)&&!userTouched(q)&&arr[q.id]<=960)));if(later){x.moveFrom=later.id;x.moveLocal=later.local}});
  const ign=new Set(t.sugIgn||[]);for(let k=sug.length-1;k>=0;k--)if(isDest(t.dias[sug[k].di]))sug.splice(k,1);sug.forEach(x=>{x.old=x.kind+':'+x.pid+':'+x.pur.join('+');x.key=x.kind==='new'?x.old+':'+Math.round(x.kmDay/25):x.old});
  return {sug:sug.filter(x=>!ign.has(x.key)&&!(ign.has(x.old)&&sug.filter(y=>y.old===x.old).length===1)),arr,dep,cr,late}}
/* parada sem hora informada: mostra a hora calculada pelo app */
/* horário digitado que não dá para cumprir: troca pelo horário calculado pelos trechos */
/* 01/01/2027 (Rubens): horários do dia calculados em cadeia, com os minutos exatos.
   chegada = saída da parada anterior + tempo do trecho; saída = chegada + permanência.
   Horário fixado: chegou antes → espera e segue do fixado; chegou depois → atraso e segue da chegada real. */
function chainDay(t,di){const d=t.dias[di],o={arr:{},dep:{},wait:{},late:{}};if(!d||!d.paradas.length)return o;const ps=d.paradas,s0=ps[0];let c=hm(s0.hora)??480;o.arr[s0.id]=c;o.dep[s0.id]=c;
  for(let i=1;i<ps.length;i++){const p=ps[i];c+=legMin(p.trecho||{});const real=c;if(typedH(p)){/* fixado: o horário mais perto da chegada, até 12 h antes ou depois (07:00 depois de chegar às 22:00 é a manhã seguinte) */let h=hm(p.hora);if(h!=null){while(h<real-720)h+=1440;while(h>=real+720)h-=1440}if(h!=null){if(h>real+0.5){o.wait[p.id]=h-real;c=h}else if(real-h>=0.5)o.late[p.id]=real-h}}o.arr[p.id]=c;c+=i===ps.length-1?0:dwOf(p);o.dep[p.id]=c}return o}
const hrEdit=(t,di)=>t.status!=='concluida'&&(!t.lock||dayFree(t,di));
/* grava na parada o horário calculado (minutos exatos) nos dias que ainda se pode mudar */
function syncHours(t){let n=0;if(!t||t.status==='concluida')return 0;t.dias.forEach((d,di)=>{if(!hrEdit(t,di))return;const ch=chainDay(t,di);d.paradas.forEach((p,i)=>{if(i===0||typedH(p)||ch.arr[p.id]==null)return;const v=clk(ch.arr[p.id]);if(p.hora!==v||p.horaAuto!==true){p.hora=v;p.horaAuto=true;n++}})});return n}
function fixLate(t){return syncHours(t)}
let _smc=null;const chOf=(t,p)=>{const f=findStop(t,p.id);return f.d?{ch:chainDay(t,f.di),di:f.di,d:f.d}:null};const lateOf=(t,p)=>{try{const x=chOf(t,p);const m=x&&x.ch.late[p.id];return m?{plan:p.hora,calc:clk(x.ch.arr[p.id]),min:m}:null}catch(e){return null}};const nextDay=(t,p)=>{try{if(!_smc||_smc.t!==t)_smc={t,sm:simulate(t)};return (_smc.sm.arr[p.id]||0)>=1440}catch(e){return false}};
const autoH=(t,p)=>{try{const x=chOf(t,p);const a=x&&x.ch.arr[p.id];return a!=null?clk(a):'--:--'}catch(e){return '--:--'}};
/* cartão da parada: chegada – saída; espera ou atraso quando o horário é fixado */
function hrsHtml(t,d,p,isEnd){const di=t.dias.indexOf(d),ch=chainDay(t,di),a=ch.arr[p.id];if(a==null||p===d.paradas[0])return esc(p.hora||(a!=null?clk(a):''));const last=isEnd||p===d.paradas[d.paradas.length-1],dw=dwOf(p);
  let h=esc(clk(a));if(!last&&p.tipo!=='passar'&&dw>0)h+=`<span class="xs" style="display:block;font-weight:600">– ${clk(ch.dep[p.id])}</span>`;
  if(typedH(p))h+=`<span class="xs mu" style="display:block">fixo</span>`;
  if(ch.wait[p.id])h+=`<span class="xs" style="display:block;color:var(--mu)">espera ${ficaTxt(Math.round(ch.wait[p.id]))}</span>`;
  if(ch.late[p.id])h+=`<span class="xs" style="display:block;color:var(--or);font-weight:700">atraso de ${ficaTxt(Math.round(ch.late[p.id]))}</span>`;return h}
function fixDayHours(t,di){const ch=chainDay(t,di);t.dias[di].paradas.forEach((p,i)=>{if(i>0&&ch.arr[p.id]!=null&&!typedH(p)){p.hora=clk(ch.arr[p.id]);p.horaAuto=true}})}
function applySug(t,x){const {d,p}=findStop(t,x.pid);if(!p)return null;
  let lunchCost=0,lunchAuto=true;if(x.moveFrom){const m=findStop(t,x.moveFrom).p;if(m){if(m.tipo==='refeicao'){lunchAuto=!!m.custoAuto;lunchCost=lunchAuto?0:(+m.custo||0);m.custo=0;delete m.custoAuto;const alt=(m.tambem||[]).find(k=>k!=='refeicao');m.tipo=alt||'descanso';m.tambem=(m.tambem||[]).filter(k=>k!=='refeicao'&&k!==m.tipo)}else m.tambem=(m.tambem||[]).filter(k=>k!=='refeicao')}}
  if(x.kind==='add'){if(x.pur.includes('refeicao')&&!TIPOCAT[p.tipo]&&p.tipo!=='saida'||p.tipo==='descanso'&&x.pur.includes('refeicao')){const old=p.tipo;p.tipo='refeicao';if(lunchCost)p.custo=(+p.custo||0)+lunchCost;else{p.custo=0;p.custoAuto=true}x.pur=[...x.pur,old]}p.tambem=[...new Set([...(p.tambem||[]),...x.pur])].filter(k=>k!==p.tipo&&k!=='saida'&&k!=='hospedagem'&&k!=='chegada');return null}
  const prim=x.pur.includes('refeicao')?'refeicao':x.pur.includes('abastecimento')?'abastecimento':'descanso';
  const np={id:uid(),tipo:prim,tambem:x.pur.filter(k=>k!==prim),hora:x.hora,local:'Local a definir',addr:'',custo:prim==='refeicao'?lunchCost:0,...(prim==='refeicao'&&!lunchCost?{custoAuto:true}:{}),sug:true,est:true,kmDia:Math.round(x.kmDay||0),nota:`Entre ${x.prev} e ${x.next}`};
  splitInsert(d,p,x.km,x.min,x.hadMin,x.terreno,np);return np}
/* insere np antes de p, dividindo o trecho de p */
function splitInsert(d,p,km,min,hadMin,ter,np){const i=d.paradas.indexOf(p);km=Math.round(km);np.trecho={km,min:hadMin?Math.round(min):0,terreno:ter||p.trecho?.terreno||'estrada',ok:true};
  p.trecho=p.trecho||{km:0,min:0,terreno:'estrada'};p.trecho.km=Math.max(0,Math.round(((+p.trecho.km||0)-km)*10)/10);if(hadMin)p.trecho.min=Math.max(0,Math.round((+p.trecho.min||0)-min));d.paradas.splice(i,0,np)}
/* parada estimada com horário novo: tira do lugar (junta os trechos) e põe onde estarei nesse horário */
function moveByTime(t,d,p,hora){const di=t.dias.indexOf(d),i=d.paradas.indexOf(p),nx=d.paradas[i+1];if(i<1||!nx)return false;const bk=clone(d.paradas);
  const a=p.trecho||{},b=nx.trecho||(nx.trecho={km:0,min:0,terreno:'estrada'});b.km=Math.round(((+b.km||0)+(+a.km||0))*10)/10;if(+a.min&&+b.min)b.min=(+b.min)+(+a.min);else if(+b.min&&!+a.min)b.min=0;d.paradas.splice(i,1);
  const pl=placeByTime(t,di,hora);if(!pl){d.paradas=bk;toast('Esse horário fica fora do trajeto do dia.');return false}
  p.hora=hora;p.alvo=hora;p.usr=true;p.horaAuto=true;p.fixa=false;p.local='Local a definir';p.est=true;delete p.geo;p.kmDia=Math.round(pl.kmDay);p.nota='Entre '+pl.prev+' e '+pl.next;splitInsert(d,pl.p,pl.km,pl.min,pl.hadMin,pl.terreno,p);ui.after=()=>estimateStops(t,[{di,p}]);return true}
/* onde estarei neste horário? devolve o trecho e a posição dentro dele */
function placeByTime(t,di,hora){const sm=chainDay(t,di),d=t.dias[di];const h=absH(hm(hora),sm.dep[d.paradas[0]?.id]!=null?sm.dep[d.paradas[0].id]+360:null);if(h==null)return null;let base=0;
  for(let i=1;i<d.paradas.length;i++){const p=d.paradas[i],pr=d.paradas[i-1],a=sm.dep[pr.id],tr=p.trecho||{},K=+tr.km||0;
    const M=legMin(tr);if(i>1&&sm.arr[pr.id]!=null&&h>=sm.arr[pr.id]&&h<a&&K>0)return {p,km:0,min:0,hadMin:!!(+tr.min),terreno:tr.terreno||'estrada',kmDay:base,prev:pr.local,next:p.local};if(a!=null&&K>0&&M>0&&h>=a&&h<=a+M){const f=(h-a)/M;return {p,km:K*f,min:M*f,hadMin:!!(+tr.min),terreno:tr.terreno||'estrada',kmDay:base+K*f,prev:pr.local,next:p.local}}base+=K}
  return null}
/* refeições copiadas de outra viagem e ainda iguais às de lá (sem conferir) */
const refCopied=t=>{if(!t.refeicaoDe||t.refeicaoOk)return false;const src=S.trips.find(x=>x!==t&&x.nome===t.refeicaoDe&&x.refeicao);if(!src)return true;const k=['cafe','lanche','almoco','jantar'];return k.every(x=>(+(t.refeicao||{})[x]||0)===(+src.refeicao[x]||0))};
function newTrip(o){const t={id:uid(),origem:S.casa?'casa':'outro',origemTxt:'',nome:o.nome||'Nova viagem',inicio:o.inicio,fim:o.fim||o.inicio,pessoas:o.pessoas||['Pessoa 1'],margem:10,preco:6,fuelAll:1,moedas:[],pedagios:0,outros:0,status:'plano',dias:[],regs:[],v2:1};const pv=S.trips.find(x=>x.refeicao&&!x.exemplo);if(pv){t.refeicao=Object.assign({},MEAL,pv.refeicao);t.refeicaoDe=pv.nome}syncDays(t);return t}
const rate=(t,c)=>!c||c==='BRL'?1:(t.moedas.find(m=>m.cod===c)?.taxa||1);

