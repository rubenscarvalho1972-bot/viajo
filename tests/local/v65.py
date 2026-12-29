# 16/12 (Rubens, A e A): Diário mostra o que foi pago no dia; combustível do dia congelado no Resultado ao encerrar
import os,sys,json
os.environ.setdefault('UXOUT','/tmp/v65');os.environ['UXAPP']='/tmp/test.html';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir,foto
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else str(x)[:400])))
SETUP="""()=>{const S=__V.S();S.trips=[];S.casa='Rua A, 1, Chapecó - SC';S.casaGeo={lat:-27.10,lon:-52.61,label:'Chapecó (SC)'};S.car={modelo:'T',comb:'Gasolina',tanque:50,kml:{estrada:10,terra:9,offroad:6,trilha:5}};
 const t=__V.newTrip({nome:'F',inicio:'2026-12-08',fim:'2026-12-09',pessoas:['A']});t.origem='casa';t.preco=6;
 const L={lat:-27.82,lon:-50.33,label:'Lages (SC)'};
 t.dias[0].paradas=[{id:'s0',tipo:'saida',hora:'08:00',local:'Casa',custo:0,nota:'',trecho:{km:0,min:0,terreno:'estrada'}},{id:'h0',tipo:'hospedagem',hora:'13:00',local:'Lages (SC)',geo:L,custo:0,nota:'',hosp:{tipo:'amigos',valor:0},trecho:{km:300,min:300,terreno:'estrada'}}];
 t.dias[1].paradas=[{id:'s1',tipo:'saida',hora:'08:00',local:'Lages (SC)',geo:L,custo:0,nota:'',trecho:{km:0,min:0,terreno:'estrada'}},{id:'c1',tipo:'chegada',hora:'13:00',local:'Casa',custo:0,nota:'',trecho:{km:300,min:300,terreno:'estrada'}}];
 S.trips.push(t);S.cur=t.id;__V.syncOrigins(t);t.status='andamento';t.fuelAll=1;
 t.regs=[{id:'a',ts:'2026-12-08T08:00',tipo:'saida',pid:'s0',hod:1000,dia:0,start:true},
  {id:'g0',ts:'2026-12-08T07:50',tipo:'gasto',cat:'combustivel',valor:300,litros:50,hod:1000,cheio:true,dia:0,local:'Posto'},
  {id:'g1',ts:'2026-12-08T11:00',tipo:'gasto',cat:'combustivel',valor:120,litros:20,hod:1200,cheio:true,dia:0,local:'Posto 2'},
  {id:'g2',ts:'2026-12-08T11:05',tipo:'gasto',cat:'refeicao',valor:45,dia:0,local:'Lanche'},
  {id:'b',ts:'2026-12-08T13:00',tipo:'chegada',pid:'h0',hod:1300,dia:0}];
 localStorage.setItem('viajo.v1',JSON.stringify(S))}"""
pw,b,pg=abrir('vazio');err=[];pg.on('pageerror',lambda e:err.append(str(e)[:200]))
pg.evaluate(SETUP);pg.goto(pg.url.split('#')[0]+'#diario');pg.reload();pg.wait_for_timeout(1500);pg.evaluate("location.hash='#diario'");pg.wait_for_timeout(800)
tx=pg.evaluate("document.querySelector('#app').innerText").replace('\xa0',' ')
ok('Diário: "gasto do dia" = o que foi pago (R$ 465)','R$ 465' in tx and 'inclui combustível' not in tx,tx[:500])
f0=pg.evaluate("()=>__V.calc(__V.S().trips[0]).days[0].rc.combustivel")
pg.locator('#app [data-act=fech]').first.click();pg.wait_for_timeout(700);pg.locator('#sheet [data-act=sheetOk]').click();pg.wait_for_timeout(900)
if pg.locator('#ov.show').count():pg.keyboard.press('Escape');pg.wait_for_timeout(300)
st=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));t=st['trips'][0];fz=(t.get('fuelFix') or {}).get(t['dias'][0]['id'])
ok('ao encerrar, guarda o combustível do dia',fz is not None and abs(fz-f0)<0.02,(fz,f0))
# abastecimento caro no dia seguinte muda o preço médio
pg.evaluate("""()=>{const S=__V.S();const t=S.trips[0];t.regs.push({id:'c',ts:'2026-12-09T08:00',tipo:'saida',pid:'s1',hod:1300,dia:1},{id:'g3',ts:'2026-12-09T10:00',tipo:'gasto',cat:'combustivel',valor:360,litros:30,hod:1600,cheio:true,dia:1,local:'Posto 3'});localStorage.setItem('viajo.v1',JSON.stringify(S))}""")
pg.reload();pg.wait_for_timeout(1000)
f1=pg.evaluate("()=>__V.calc(__V.S().trips[0]).days[0].rc.combustivel")
ok('dia encerrado não muda depois do abastecimento do dia seguinte',abs(f1-f0)<0.02,(f0,f1))
tot=pg.evaluate("()=>{const c=__V.calc(__V.S().trips[0]);return [c.totReal,c.days.reduce((a,d)=>a+d.real,0)]}")
ok('total da viagem continua o valor pago na bomba',abs(tot[0]-825)<0.02,tot)
pg.evaluate("()=>{const a=document.createElement('a');a.dataset.act='reopenDay';a.dataset.i='0';a.href='#';document.querySelector('#app').appendChild(a);a.click()}");pg.wait_for_timeout(600)
f2=pg.evaluate("()=>__V.calc(__V.S().trips[0]).days[0].rc.combustivel")
# 29/12 (Rubens): o gasto do dia é o pago na bomba; o combustível congelado do dia não muda mais o total do dia
ok('sem erros',not err,err)
b.close();pw.stop()
print(f"{sum(c for _,c in R)}/{len(R)}"+(' ok' if all(c for _,c in R) else ''))
