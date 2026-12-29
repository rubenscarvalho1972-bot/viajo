/* ---------- dados de versões anteriores ---------- */
/* 0.9.5: refeição com valor = valor por pessoa × participantes passa a ser automática (acompanha o nº de pessoas) */
function migrate3(t){if(t.fuelAll==null)t.fuelAll=t.status==='concluida'?0:1;if(t.v3)return;t.v3=1;if(t.lock)return;(t.dias||[]).forEach(d=>(d.paradas||[]).forEach(p=>{if(p.tipo==='refeicao'&&!p.custoAuto&&+p.custo>0){const per=mealFor(t,p.hora)/nP(t);if(per>0){const k=+p.custo/per;if(Math.abs(k-Math.round(k))<1e-6&&Math.round(k)>=1&&Math.round(k)<=30){p.custo=0;p.custoAuto=true}}}}))}
function migrate(t){if(t.v2)return;t.v2=1;
  (t.dias||[]).forEach((d,di)=>{const ps=d.paradas||[];ps.forEach((p,i)=>{if(i>0&&i<ps.length-1&&(p.tipo==='hospedagem'||p.tipo==='chegada'))p.tipo='passeio';if(p.tipo==='descanso'){p.custo=0;delete p.custoAuto}});
    const l=ps[ps.length-1];if(ps.length>1&&l.tipo==='chegada'&&di<t.dias.length-1)l.tipo='hospedagem';
    if(ps.length>1&&l.tipo==='hospedagem'){const h=l.hosp||{};if(!HDEF[h.tipo])h.tipo='hotel';if(h.valor==null)h.valor=+l.custo||0;if(h.cafe==null)h.cafe=!!HDEF[h.tipo].cafe;l.hosp=h}});
  if(+t.pedagios>0){const kd=t.dias.map(d=>d.paradas.reduce((a,p,i)=>a+(i?+p.trecho?.km||0:0),0)),sum=kd.reduce((a,b)=>a+b,0);t.dias.forEach((d,i)=>{d.ped=Math.round((sum?t.pedagios*kd[i]/sum:t.pedagios/t.dias.length)*100)/100});t.pedagios=0}
  if(t.relatos){const nr={};Object.entries(t.relatos).forEach(([k,v])=>{const d=t.dias.find(x=>x.data===k)||t.dias.find(x=>x.id===k);nr[d?d.id:k]=v});t.relatos=nr}
  if(t.status!=='plano'&&!t.lock){const f=[...(t.regs||[])].sort((a,b)=>ms(a.ts)-ms(b.ts))[0];lockPlan(t,f?.ts)}}
