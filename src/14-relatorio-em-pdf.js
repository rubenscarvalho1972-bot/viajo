/* ---------- relatório em PDF (decisão 10/12, Rubens: modelo aprovado; logo do Viajô no topo, "Powered by Carvalhos na Estrada" no rodapé) ---------- */
const CNE_URL='https://www.youtube.com/@carvalhosnaestrada';
let _pdfLib=null;
function loadPdfLib(){if(window.PDFLib)return Promise.resolve(window.PDFLib);if(_pdfLib)return _pdfLib;_pdfLib=new Promise((ok,no)=>{const s=document.createElement('script');s.src='lib/pdf-lib.min.js';s.onload=()=>window.PDFLib?ok(window.PDFLib):no(new Error('biblioteca de PDF não carregou'));s.onerror=()=>{_pdfLib=null;no(new Error('biblioteca de PDF não encontrada'))};document.head.appendChild(s)});return _pdfLib}
const b64of=u8=>{let s='';for(let i=0;i<u8.length;i+=0x8000)s+=String.fromCharCode.apply(null,u8.subarray(i,i+0x8000));return btoa(s)};
async function shareBin(name,u8,mime){const cap=window.Capacitor;
  if(isNative()&&cap.nativePromise){const w=await cap.nativePromise('Filesystem','writeFile',{path:name,data:b64of(u8),directory:'CACHE',recursive:true});
    try{await cap.nativePromise('Share','share',{title:name,files:[w.uri],dialogTitle:'Salvar ou enviar o relatório'})}catch(e){if(!/cancel/i.test(e&&e.message||''))throw e;return 'cancel'}return}
  const b=new Blob([u8],{type:mime});const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},800)}
/* as fontes padrão do PDF só têm o alfabeto latino: setas e sinais especiais viram equivalentes simples */
const pdfTxt=v=>String(v??'').replace(/→/g,'>').replace(/[−–]/g,'-').replace(/≈/g,'~').replace(/[^\x20-\x7E\xA0-\xFF—“”‘’•…€]/g,'');
/* 14/12 (Rubens): Ritmo de viagem — cada trecho entre paradas: km do hodômetro ÷ tempo entre sair de uma e chegar na outra */
function ritmoLegs(t,c){const out=[],AD=allDays(t);AD.forEach((d,di)=>{const R0=(t.regs||[]).filter(r=>(+(r.dia??r._dia))===di&&(((r.tipo==='chegada'||r.tipo==='saida')&&r.pid)||r.tipo==='extra')).sort((a,b)=>String(a.ts).localeCompare(String(b.ts)));const P=[],by={};
  R0.forEach(r=>{if(r.tipo==='extra'){P.push({nm:r.local||'Parada',arr:r.ts,dep:r.ate||null,hod:+r.hod||0});return}let x=by[r.pid];if(!x||(r.tipo==='chegada'&&(x.arr||x.dep))){const it=c.items.find(i=>i.p.id===r.pid);x={pid:r.pid,it,nm:it?short(it.p.local||'—'):'—',arr:null,dep:null,hod:0};by[r.pid]=x;P.push(x)}if(r.tipo==='chegada'){x.arr=r.ts;if(+r.hod>0)x.hod=+r.hod}else{x.dep=r.ts;if(+r.hod>0&&!x.hod)x.hod=+r.hod}});
  for(let i=1;i<P.length;i++){const A=P[i-1],B=P[i];if(!B.arr)continue;const t0=A.dep||A.arr;if(!t0)continue;const mi=(ms(B.arr)-ms(t0))/60000,km=A.hod>0&&B.hod>0?B.hod-A.hod:0;if(!(mi>0)||!(km>0))continue;
    let pk=null,pm=null;if(A.it&&B.it&&c.items.indexOf(B.it)===c.items.indexOf(A.it)+1){pk=+B.it.p.trecho?.km||0;pm=legMin(B.it.p.trecho);if(!(pk>0&&pm>0)){pk=pm=null}}
    out.push({di,d,de:A.nm,para:B.nm,km,mi,v:km/(mi/60),pv:pk?pk/(pm/60):null,est:!A.dep})}});return out}
async function pdfReport(t){
  const L=await loadPdfLib(),{PDFDocument,StandardFonts,rgb}=L;
  const c=calc(t),sm=simulate(t),pp=payers(t,c),doc=await PDFDocument.create();
  doc.setTitle('Viajô · '+t.nome);doc.setAuthor('Viajô');doc.setCreator('Viajô '+APPV+' · Powered by Carvalhos na Estrada');
  const F=await doc.embedFont(StandardFonts.Helvetica),FB=await doc.embedFont(StandardFonts.HelveticaBold);
  let logo=null;try{const r=await fetch('marca/cne_pdf.jpg');if(r.ok)logo=await doc.embedJpg(new Uint8Array(await r.arrayBuffer()))}catch(e){}
  const W=595.28,H=841.89,M=40,BOT=88,INK=rgb(.09,.09,.09),MU=rgb(.45,.45,.45),LN=rgb(.87,.87,.85),AM=rgb(.961,.698,.082),UP=rgb(.75,.22,.17),DN=rgb(.12,.48,.27),BG=rgb(.955,.955,.945),BK=rgb(.055,.055,.055);
  let pg=null,y=0;const newPage=()=>{pg=doc.addPage([W,H]);y=H-M};newPage();
  const ensure=h=>{if(y-h<BOT)newPage()};
  const tw=(s,sz,b)=>(b?FB:F).widthOfTextAtSize(pdfTxt(s),sz);
  const fit=(s,sz,b,w)=>{s=pdfTxt(s);if(tw(s,sz,b)<=w)return s;while(s.length>1&&tw(s+'…',sz,b)>w)s=s.slice(0,-1);return s+'…'};
  const T=(s,x,yy,o={})=>{const sz=o.sz||9.5,b=o.b,w=o.w;let str=w?fit(s,sz,b,w):pdfTxt(s);let xx=x;if(o.al==='r')xx=x-tw(str,sz,b);else if(o.al==='c')xx=x-tw(str,sz,b)/2;pg.drawText(str,{x:xx,y:yy,size:sz,font:b?FB:F,color:o.c||INK})};
  const hline=(yy,c_=LN,th=.6)=>pg.drawLine({start:{x:M,y:yy},end:{x:W-M,y:yy},thickness:th,color:c_});
  const H2=(s,brk)=>{if(brk)newPage();else ensure(60);y-=8;T(s,M,y-14,{sz:14,b:true});y-=20;pg.drawLine({start:{x:M,y},end:{x:W-M,y},thickness:1.6,color:AM});y-=12};
  const difC=(r,p)=>Math.abs(r-p)<0.5?null:(r>p?UP:DN);
  const difT=(r,p)=>Math.abs(r-p)<0.5?'—':(r>p?'+':'-')+brl0(Math.abs(r-p)).replace('R$ ','');
  /* tabela: cols=[{t,w,al}]; linhas: arrays de células (texto ou {t,s,c,b}) */
  const table=(cols,rows,o={})=>{const sz=o.sz||9,rh=o.rh||16;let x0=M;const xs=cols.map(cl=>{const x=x0;x0+=cl.w;return x});
    const head=()=>{ensure(rh+4);cols.forEach((cl,i)=>T(cl.t,cl.al==='r'?xs[i]+cl.w-4:xs[i]+2,y-10,{sz:7.8,b:true,c:MU,al:cl.al}));y-=14;hline(y,rgb(.75,.75,.75))};head();
    rows.forEach(r=>{const two=r.some(v=>v&&typeof v==='object'&&v.s);const h=two?rh+9:rh;if(y-h<BOT){newPage();head()}
      r.forEach((v,i)=>{const cl=cols[i],o2=(v&&typeof v==='object')?v:{t:v};const x=cl.al==='r'?xs[i]+cl.w-4:xs[i]+2;T(o2.t??'',x,y-11,{sz,b:o2.b||r.bold,c:o2.c,al:cl.al,w:cl.w-6});if(o2.s)T(o2.s,x,y-20.5,{sz:7.2,c:MU,al:cl.al,w:cl.w-6})});
      y-=h;if(!r.last)hline(y);else{pg.drawLine({start:{x:M,y:y+h},end:{x:W-M,y:y+h},thickness:1,color:rgb(.6,.6,.6)})}});y-=6};
  const CW=W-2*M,pct=(a,b)=>b?Math.round((a/b-1)*100):0,sg=v=>(v>0?'+':v<0?'-':'')+Math.abs(v);
  const dayKmR=di=>{const k=dayKmHod(c.hods,di);return k!=null&&(k>0||c.hods.some(r=>r._dia===di))?k:null};
  const trj=d=>{const e=dayEnd(d),o=d.paradas[0];return !e?'sem destino':(isDest(d)?'dia livre em '+short(e.local):short(o?.local)+' > '+short(e.local))};
  /* capa */
  pg.drawRectangle({x:M,y:y-104,width:CW,height:104,color:BK});
  {const s=.32,ox=M+16,oy=y-14;pg.drawSvgPath('M28 30 L50 13 L72 30',{x:ox,y:oy,scale:s,borderColor:rgb(.945,.945,.945),borderWidth:10,borderLineCap:1});pg.drawCircle({x:ox+50*s,y:oy-75*s,size:33*s,borderColor:AM,borderWidth:12*s});pg.drawSvgPath('M67 56 L55 80 L45 70 Z',{x:ox,y:oy,scale:s,color:rgb(.945,.945,.945)});pg.drawSvgPath('M33 94 L45 70 L55 80 Z',{x:ox,y:oy,scale:s,color:rgb(.54,.54,.54)})}
  T('VIAJÔ',M+52,y-30,{sz:17,b:true,c:AM});T('Relatório da viagem',M+52,y-42,{sz:8.5,c:rgb(.7,.7,.7)});
  T(t.nome,M+16,y-72,{sz:20,b:true,c:rgb(.95,.95,.95),w:CW-32});
  T(`${wd(t.inicio)} ${ddmm(t.inicio)} a ${wd(t.fim)} ${ddmm(t.fim)}/${t.fim.slice(0,4)} · ${c.days.length} dias · ${t.pessoas.length} participante${t.pessoas.length>1?'s':''}: ${t.pessoas.join(', ')}`,M+16,y-90,{sz:8.5,c:rgb(.75,.75,.75),w:CW-32});
  y-=116;
  /* resumo */
  const real=c.regs.length>0,P0=c.totPlan;
  H2('Resumo');
  pg.drawRectangle({x:M,y:y-62,width:CW,height:62,color:BG});
  T(real?'Gasto real':'Previsto da viagem',M+10,y-14,{sz:8,c:MU});T(brl0(real?c.totReal:P0),M+10,y-40,{sz:24,b:true});
  if(real){T(`previsto ${brl0(P0)} · ${sg(pct(c.totReal,P0))}%`,M+10,y-54,{sz:8.5,c:c.totReal>c.limite?UP:c.totReal>P0?rgb(.72,.47,.12):DN,b:true});T(`margem de ${nf(margOf(t))}% · limite ${brl0(c.limite)} · ${c.totReal>c.limite?'acima da margem':c.totReal<P0*(1-margOf(t)/100)?'abaixo do previsto':'dentro da margem'}`,M+200,y-54,{sz:8.5,c:MU})}
  else T(`margem de ${nf(margOf(t))}% · limite ${brl0(c.limite)}`,M+10,y-54,{sz:8.5,c:MU});
  y-=70;
  {const k=[['Km',real&&c.kmReal?nf(c.kmReal):nf(c.cumKm),real&&c.kmReal?`previsto ${nf(c.cumKm)} · ${sg(pct(c.kmReal,c.cumKm))}%`:'previsto'],['Ao volante',real&&c.minRealDone?fmin(c.minRealDone):fmin(c.mins),real&&c.minRealDone?`previsto ${fmin(c.minPlanDone)}`:'previsto'],['Consumo',real?(c.consReal?nf(c.consReal,1)+' km/l':'—'):nf(c.consPlan,1)+' km/l',real?(c.consReal?`previsto ${nf(c.consPlan,1)} · ${nf(c.litReal,1)} L`:`previsto ${nf(c.consPlan,1)} km/l · precisa de 2 tanques cheios`):`${nf(c.litros,1)} L previstos`],(()=>{const nd=t.pessoas.filter((_,i)=>!(t.np||[])[i]).length||t.pessoas.length||1;return ['Custo por pessoa',brl0((real?c.totReal:P0)/nd),`÷ ${nd} que divide${nd>1?'m':''}${nd<t.pessoas.length?' (de '+t.pessoas.length+')':''}`]})()];
   const bw=(CW-18)/4;k.forEach((v,i)=>{const x=M+i*(bw+6);pg.drawRectangle({x,y:y-50,width:bw,height:50,color:BG});T(v[0],x+8,y-12,{sz:7.8,c:MU});T(v[1],x+8,y-30,{sz:14,b:true,w:bw-12});T(v[2],x+8,y-42,{sz:7.2,c:MU,w:bw-12})});y-=60}
  /* por categoria */
  H2('Por categoria');
  {const rows=CATS.filter(([k])=>c.pc[k]||c.rc[k]).map(([k,l])=>[l,brl0(c.pc[k]),real?brl0(c.rc[k]):'—',real?{t:difT(c.rc[k],c.pc[k]),c:difC(c.rc[k],c.pc[k])}:'']);
   const r0=y;rows.push(Object.assign(['Total',brl0(P0),real?brl0(c.totReal):'—',real?{t:difT(c.totReal,P0),c:difC(c.totReal,P0)}:''],{bold:true,last:true}));
   table([{t:'Categoria',w:150},{t:'Previsto',w:80,al:'r'},{t:'Gasto',w:80,al:'r'},{t:'Dif.',w:60,al:'r'},{t:'',w:CW-370}],rows);
   const mx=Math.max(1,...CATS.map(([k])=>Math.max(c.pc[k]||0,c.rc[k]||0)));let yy=r0-14;CATS.filter(([k])=>c.pc[k]||c.rc[k]).forEach(([k])=>{const bx=M+376,bwid=CW-382;pg.drawRectangle({x:bx,y:yy-6,width:Math.max(1,bwid*(c.pc[k]||0)/mx),height:3,color:rgb(.74,.74,.74)});if(real)pg.drawRectangle({x:bx,y:yy-11,width:Math.max(1,bwid*(c.rc[k]||0)/mx),height:3.4,color:AM});yy-=16})}
  /* gasto acumulado */
  if(real){ensure(170);H2('Gasto acumulado');const ch=120,x0=M+30,x1=W-M-10,yb=y-ch;let cp=0,cr=0;const P=[[0,0,0]];c.days.forEach((d,i)=>{cp+=d.plan;cr+=d.real;P.push([i+1,cp,cr])});const mxv=Math.max(cp,cr,c.limite)*1.08,X=i=>x0+i*(x1-x0)/c.days.length,Y=v=>yb+v/mxv*ch;
    pg.drawLine({start:{x:x0,y:yb},end:{x:x1,y:yb},thickness:.6,color:rgb(.8,.8,.8)});pg.drawLine({start:{x:x0,y:Y(c.limite)},end:{x:x1,y:Y(c.limite)},thickness:.8,color:UP,dashArray:[2,3]});T('limite '+brl0(c.limite),x1,Y(c.limite)+3,{sz:7,c:UP,al:'r'});
    for(let i=1;i<P.length;i++){pg.drawLine({start:{x:X(P[i-1][0]),y:Y(P[i-1][1])},end:{x:X(P[i][0]),y:Y(P[i][1])},thickness:1.5,color:rgb(.6,.6,.6),dashArray:[5,3]});pg.drawLine({start:{x:X(P[i-1][0]),y:Y(P[i-1][2])},end:{x:X(P[i][0]),y:Y(P[i][2])},thickness:2.4,color:AM})}
    c.days.forEach((d,i)=>T('Dia '+(i+1),X(i+1),yb-10,{sz:7,c:MU,al:'c'}));pg.drawLine({start:{x:x0,y:y+2},end:{x:x0+14,y:y+2},thickness:1.5,color:rgb(.6,.6,.6),dashArray:[4,2]});T('previsto',x0+18,y,{sz:7,c:MU});pg.drawLine({start:{x:x0+60,y:y+2},end:{x:x0+74,y:y+2},thickness:2.4,color:AM});T('real',x0+78,y,{sz:7,c:MU});y=yb-20}
  /* dia a dia */
  H2('Dia a dia',true);
  {const rows=c.days.map((d,i)=>{const k=dayKmR(i);return [{t:'Dia '+(i+1),s:wd(d.d.data)+' '+ddmm(d.d.data),b:true},trj(d.d),d.km?nf(d.km):'—',k!=null?nf(k):'—',brl0(d.plan),real?brl0(d.real):'—',real?{t:difT(d.real,d.plan),c:difC(d.real,d.plan)}:'']});
   {const fa=fuelAdjR(c);if(real&&Math.abs(fa)>=0.5)rows.push([{t:'Combustível',s:'bomba − dias',b:true},'','','','',(fa<0?'−':'+')+brl0(Math.abs(fa)),''])}
   rows.push(Object.assign(['Total','',nf(c.cumKm),c.kmReal?nf(c.kmReal):'—',brl0(P0),real?brl0(c.totReal):'—',real?{t:difT(c.totReal,P0),c:difC(c.totReal,P0)}:''],{bold:true,last:true}));
   table([{t:'Dia',w:62},{t:'Trajeto',w:CW-62-50-50-62-62-55},{t:'Km prev.',w:50,al:'r'},{t:'Km real',w:50,al:'r'},{t:'Previsto',w:62,al:'r'},{t:'Gasto',w:62,al:'r'},{t:'Dif.',w:55,al:'r'}],rows);}
  /* detalhe de cada dia */
  H2('Detalhe de cada dia');
  c.days.forEach((day,i)=>{const d=day.d,e=dayEnd(d),cats=CATS.filter(([k])=>day.cc[k]||day.rc[k]),rel=(t.relatos||{})[d.id],h=40+cats.length*15+(rel?16:0);ensure(h+10);
    const top=y;T(`Dia ${i+1} · ${wd(d.data)} ${ddmm(d.data)}`,M+8,y-13,{sz:10,b:true});T(trj(d),W-M-8,y-13,{sz:8.5,c:MU,al:'r',w:260});
    const ar=e&&c.ch[e.id],pe=e&&(e.hora||(sm.arr[e.id]!=null?clk(sm.arr[e.id]%1440):''))/* 14/12: a mesma hora prevista da tela */,k=dayKmR(i);
    T(`Km: ${k!=null?nf(k):'—'} (prev. ${nf(day.km)})    Chegada: ${ar?hhmm(ar.ts):'—'}${pe&&!isDest(d)?' (prev. '+pe+')':''}    Total: ${real?brl0(day.real):'—'} (prev. ${brl0(day.plan)})`,M+8,y-26,{sz:8,c:rgb(.3,.3,.3),w:CW-16});y-=32;
    cats.forEach(([k,l])=>{T(l,M+12,y-10,{sz:8.5});T(brl0(day.cc[k]),M+300,y-10,{sz:8.5,al:'r'});T(day.rc[k]?brl0(day.rc[k]):'—',M+400,y-10,{sz:8.5,al:'r'});if(real&&(day.rc[k]||day.cc[k]))T(difT(day.rc[k],day.cc[k]),W-M-12,y-10,{sz:8.5,al:'r',b:true,c:difC(day.rc[k],day.cc[k])});y-=15});
    if(!cats.length){T('Sem gastos previstos nem lançados.',M+12,y-10,{sz:8,c:MU});y-=15}
    if(rel){pg.drawRectangle({x:M+10,y:y-13,width:2,height:11,color:AM});T('“'+rel+'”',M+16,y-10,{sz:8,c:rgb(.3,.3,.3),w:CW-30});y-=16}
    pg.drawRectangle({x:M,y,width:CW,height:top-y,borderColor:LN,borderWidth:.8});y-=8});
  /* trechos e horários */
  if(real){H2('Por trecho',true);
    const rows=c.items.filter(it=>it.pi>0&&it.kmP>0&&(it.kmR!=null||it.minR!=null)).map(it=>{const a=c.items[it.from]||c.items.find(x=>x.d===it.d&&x.pi===it.pi-1),dm=it.minR!=null?it.minR-it.minP:null;return ['Dia '+(it.di+1),short(a?a.p.local:'')+' > '+short(it.p.local),nf(it.kmP),it.kmR!=null?nf(it.kmR):'—',fmin(it.minP),it.minR!=null?fmin(it.minR):'—',dm==null||Math.abs(dm)<1?'—':{t:(dm>0?'+':'-')+fmin(Math.abs(dm)),c:dm>0?UP:DN}]});
    if(rows.length)table([{t:'Dia',w:40},{t:'Trecho',w:CW-40-48-48-56-56-50},{t:'Km prev.',w:48,al:'r'},{t:'Km real',w:48,al:'r'},{t:'Tempo prev.',w:56,al:'r'},{t:'Tempo real',w:56,al:'r'},{t:'Dif.',w:50,al:'r'}],rows);else{T('Nenhum trecho completo registrado.',M,y-10,{sz:8.5,c:MU});y-=18}
    H2('Horários nas paradas');
    const hr=c.items.filter(it=>it.delay!=null).map(it=>{const ev=it.ch||it.sa,dl=it.delay;return ['Dia '+(it.di+1),{t:stopTitle(it.p),s:isEst(it.p)?estLabel(it.d,it.p):short(it.p.local)},it.p.hora||it.prevH||'',hhmm(ev.ts),Math.abs(dl)<5?{t:'no horário',c:MU}:{t:(dl>0?'+':'-')+(Math.abs(dl)<60?Math.round(Math.abs(dl))+' min':fmin(Math.abs(dl))),c:dl>0?UP:DN,b:true}]});
    if(hr.length)table([{t:'Dia',w:40},{t:'Parada',w:CW-40-60-60-70},{t:'Previsto',w:60,al:'r'},{t:'Real',w:60,al:'r'},{t:'',w:70,al:'r'}],hr);else{T('Sem chegadas registradas.',M,y-10,{sz:8.5,c:MU});y-=18}
    if(c.extras.length){H2('Paradas não planejadas');table([{t:'Quando',w:110},{t:'Local',w:CW-110-150},{t:'Motivo',w:150}],c.extras.map(x=>[wd(x.ts.slice(0,10))+' '+ddmm(x.ts.slice(0,10))+' '+hhmm(x.ts),x.local||'—',x.motivo||'']))}}
  /* ritmo de viagem */
  {const LG=ritmoLegs(t,c);if(LG.length){H2('Ritmo de viagem',true);const sk=LG.reduce((a,x)=>a+x.km,0),sm_=LG.reduce((a,x)=>a+x.mi,0),fa=LG.reduce((a,x)=>x.v>a.v?x:a),sl=LG.reduce((a,x)=>x.v<a.v?x:a),pl=c.days.reduce((a,x)=>({k:a.k+(x.km||0),m:a.m+(x.min||0)}),{k:0,m:0});
    T('Velocidade média de cada trecho: km do hodômetro ÷ tempo entre sair de uma parada e chegar na outra.',M,y-6,{sz:8.2,c:MU});y-=18;
    const bw=(CW-16)/3,box=(i,a,b_,c_)=>{const x=M+i*(bw+8);pg.drawRectangle({x,y:y-58,width:bw,height:58,borderColor:LN,borderWidth:.8});T(a,x+8,y-13,{sz:7.6,c:MU});T(b_,x+8,y-30,{sz:15,b:true});[].concat(c_).forEach((l,k)=>T(l,x+8,y-41-k*9,{sz:7.2,c:MU,w:bw-14}))};/* 14/12: texto em duas linhas, sem cortar */
    box(0,'Média nos trechos',nf(sk/(sm_/60))+' km/h',[nf(sk)+' km em '+fmin(sm_)+' (com hodômetro nas duas pontas)',pl.m?'previsto '+nf(pl.k/(pl.m/60))+' km/h':'']);box(1,'Mais rápido',nf(fa.v)+' km/h',[fa.de+' >',fa.para+' · dia '+(fa.di+1)]);box(2,'Mais lento',nf(sl.v)+' km/h',[sl.de+' >',sl.para+' · dia '+(sl.di+1)]);y-=72;
    const mx=Math.max(100,Math.ceil(Math.max(...LG.map(x=>Math.max(x.v,x.pv||0)))/10)*10),LW=150,VW=64,BW=CW-LW-VW-8;
    [...new Set(LG.map(x=>x.di))].forEach(di=>{const d=LG.find(x=>x.di===di).d;ensure(40);T('Dia '+(di+1)+' · '+wd(d.data)+' '+ddmm(d.data)+' · '+dRoute(d),M,y-12,{sz:10.5,b:true});y-=18;hline(y);y-=4;
      LG.filter(x=>x.di===di).forEach(x=>{ensure(20);T(x.de+' > '+x.para,M,y-11,{sz:8.6,w:LW-6});const bx=M+LW;pg.drawRectangle({x:bx,y:y-14,width:BW,height:11,color:BG});pg.drawRectangle({x:bx,y:y-14,width:Math.max(2,BW*Math.min(1,x.v/mx)),height:11,color:x===sl?rgb(.72,.72,.72):x===fa?rgb(.88,.63,0):AM});if(x.pv)pg.drawRectangle({x:bx+BW*Math.min(1,x.pv/mx)-1,y:y-16,width:2,height:15,color:BK});T(nf(x.v)+' km/h'+(x===fa?'  (+)':x===sl?'  (-)':''),M+LW+BW+8,y-11,{sz:8.6,b:true});y-=17});y-=6});
    ensure(16);T('Barra = real · traço preto = previsto pelo mapa (quando o trecho estava no plano) · escala 0–'+mx+' km/h.',M,y-8,{sz:7.4,c:MU});y-=18;
    ensure(40);T('Detalhe por trecho',M,y-12,{sz:10.5,b:true});y-=18;
    table([{t:'Dia',w:30},{t:'Trecho',w:CW-30-50-60-70-70},{t:'km',w:50,al:'r'},{t:'Tempo',w:60,al:'r'},{t:'Real',w:70,al:'r'},{t:'Previsto',w:70,al:'r'}],LG.map(x=>[String(x.di+1),x.de+' > '+x.para,nf(x.km),fmin(x.mi)+(x.est?'*':''),{t:nf(x.v)+' km/h',b:true},x.pv?nf(x.pv)+' km/h':'—']));
    if(LG.some(x=>x.est)){ensure(14);T('* Inclui o tempo parado na parada anterior (saída dessa parada não registrada).',M,y-6,{sz:7.4,c:MU});y-=14}}}
  /* acerto */
  if(t.pessoas.length>1&&real){H2('Acerto',true);T(`Divisão igual: ${brl(c.totReal)} ÷ ${t.pessoas.filter((_,i)=>!(t.np||[])[i]).length||1} = ${brl(pp.share)} por pessoa${(t.np||[]).some(Boolean)?' que divide':''}.`,M,y-8,{sz:8.5,c:MU});y-=16;
    table([{t:'Participante',w:CW-90-90-130},{t:'Pagou',w:90,al:'r'},{t:'Parte',w:90,al:'r'},{t:'Saldo',w:130,al:'r'}],t.pessoas.map((n,i)=>[n,brl(pp.paid[i]),brl((t.np||[])[i]?0:pp.share),pp.bal[i]>0.005?{t:'recebe '+brl(pp.bal[i]),c:DN,b:true}:pp.bal[i]<-0.005?{t:'paga '+brl(-pp.bal[i]),c:UP,b:true}:'—']));
    if(pp.tr.length){ensure(30);T('Quem paga a quem',M,y-12,{sz:11,b:true});y-=18;table([{t:'',w:CW-120},{t:'',w:120,al:'r'}],pp.tr.map(x=>[t.pessoas[x.de]+' > '+t.pessoas[x.para],{t:brl(x.v),b:true}]))}}
  /* 15/12: abastecimentos */
  if(real){const FL=fuelList(t,c);if(FL.length){const ft=fuelTot(t,c,FL);H2('Abastecimentos');const rows=FL.map(x=>[{t:ddmm(String(x.ts).slice(0,10))+' '+hhmm(x.ts),s:x.local},{t:x.hod?nf(x.hod):'—',s:x.km!=null?'+'+nf(Math.round(x.km))+' km':''},{t:nf(x.L,2),s:x.cheio?'':'parcial'},nf(x.v,2)]);rows.push(Object.assign(['Total',ft.km?nf(Math.round(ft.km))+' km':'',nf(ft.L,2),nf(ft.v,2)],{bold:true,last:true}));
   table([{t:'Quando / onde',w:CW-90-70-80},{t:'Hodômetro',w:90,al:'r'},{t:'Litros',w:70,al:'r'},{t:'Valor (R$)',w:80,al:'r'}],rows);T('Consumo médio '+(c.consReal?nf(c.consReal,1)+' km/l (de um tanque cheio a outro)':'— (precisa de 2 tanques cheios)')+(ft.L>0?' · preço médio R$\u00a0'+nf(ft.v/ft.L,2)+'/L':''),M,y-10,{sz:7.5,c:MU,w:CW});y-=16}}
  /* registros */
  if(real){H2('Registros do Diário',true);const TN={chegada:'Chegada',saida:'Saída',extra:'Parada extra',gasto:'Gasto',hod:'Hodômetro'},CN=Object.fromEntries(CATS);
    table([{t:'Quando',w:68},{t:'Dia',w:36},{t:'Registro',w:62},{t:'Detalhe',w:CW-68-36-62-62-70},{t:'Hodômetro',w:62,al:'r'},{t:'Valor',w:70,al:'r'}],
      c.regs.slice().sort((a,b)=>String(a.ts).localeCompare(String(b.ts))).map(r=>{const it=r.pid?c.items.find(i=>i.p.id===r.pid):null;const det=r.tipo==='gasto'?(CN[r.cat]||r.cat||''):(it?short(it.p.local):(r.local||''));const sub=[r.nota||r.motivo||'',r.litros?nf(r.litros,1)+' L':'',r.tipo==='gasto'&&r._v?'pago por '+(t.pessoas[+r.por]||''):''].filter(Boolean).join(' · ');
        return [ddmm(r.ts.slice(0,10))+' '+hhmm(r.ts),'Dia '+((r._dia??0)+1),TN[r.tipo]||r.tipo,sub?{t:det,s:sub}:det,+r.hod>0?nf(+r.hod):'',r._v?brl(r._v):'']}),{sz:8.4})}
  /* rodapé em todas as páginas */
  const pages=doc.getPages(),n=pages.length;pages.forEach((p,i)=>{pg=p;pg.drawLine({start:{x:M,y:70},end:{x:W-M,y:70},thickness:.6,color:LN});
    T('Gerado pelo Viajô '+APPV+' · '+t.nome+' · '+ddmm(nowL().slice(0,10))+'/'+nowL().slice(0,4),M,46,{sz:7.2,c:MU,w:220});T('Powered by Carvalhos na Estrada',M,36,{sz:7.2,c:MU,b:true});T('youtube.com/@carvalhosnaestrada',M,26,{sz:7.2,c:MU});
    if(logo){/* 14/12: logo menor e mais alto, para não ser cortado no celular */const lh=46,lw=lh*logo.width/logo.height;pg.drawImage(logo,{x:W/2-lw/2,y:20,width:lw,height:lh})}
    T(`pág. ${i+1}/${n}`,W-M,36,{sz:7.2,c:MU,al:'r'})});
  return await doc.save()}
async function pdfOut(t){if(ui.pdfBusy)return;ui.pdfBusy=true;toast('Montando o relatório…');
  try{const u8=await pdfReport(t);const nm='Viajo-'+String(t.nome||'viagem').normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^A-Za-z0-9]+/g,'-').replace(/^-|-$/g,'')+'.pdf';const r=await shareBin(nm,u8,'application/pdf');if(r!=='cancel')toast(isNative()?'Relatório pronto: '+nm:'Relatório baixado: '+nm)}
  catch(e){toast('Não deu para montar o PDF: '+(e&&e.message||e))}finally{ui.pdfBusy=false}}

const pdfBtn=()=>`<button class="btn o" data-act="pdfRel" style="width:100%;margin-top:12px">${ic('share',18)}Relatório em PDF</button>`;
const planilhasCard=t=>{return `<details class="card"><summary style="cursor:pointer"><h2 class="st" style="display:inline">Planilhas</h2></summary><div class="sec" style="margin-top:10px">${Object.entries(XLN).map(([k,l])=>`<div class="row" style="gap:8px"><span class="sm" style="flex:1">${l}</span><button class="btn o s" data-act="xls" data-k="${k}" data-f="copy">${ic('copy',16)}Copiar</button><button class="btn o s" data-act="xls" data-k="${k}" data-f="csv">CSV</button></div>`).join('')}</div></details>`};
