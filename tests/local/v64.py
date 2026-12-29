# 16/12 (Rubens, 1A e 2A): GPS em linha discreta, posição nova e nome completado depois; dia livre com PARADA e hodômetro no encerramento
import os,sys,json
os.environ.setdefault('UXOUT','/tmp/v64');os.environ['UXAPP']='/tmp/test.html';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir,foto
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else str(x)[:400])))
SETUP="""()=>{const S=__V.S();S.trips=[];S.casa='Rua A, 1, Chapecó - SC';S.casaGeo={lat:-27.10,lon:-52.61,label:'Chapecó (SC)'};S.gpsAuto=true;S.car={modelo:'T',comb:'Gasolina',tanque:50,kml:{estrada:12,terra:9,offroad:6,trilha:5}};
 const t=__V.newTrip({nome:'L',inicio:'2026-12-08',fim:'2026-12-10',pessoas:['A','B']});t.origem='casa';t.preco=6.5;
 const L={lat:-27.82,lon:-50.33,label:'Lages (SC)'};
 t.dias[0].paradas=[{id:'s0',tipo:'saida',hora:'08:00',local:'Casa',custo:0,nota:'',trecho:{km:0,min:0,terreno:'estrada'}},{id:'h0',tipo:'hospedagem',hora:'13:00',local:'Lages (SC)',geo:L,custo:0,nota:'',hosp:{tipo:'hotel',valor:200},trecho:{km:311,min:300,terreno:'estrada'}}];
 t.dias[1].tipo='destino';t.dias[1].paradas=[{id:'s1',tipo:'saida',hora:'',local:'Lages (SC)',geo:L,custo:0,nota:'',trecho:{km:0,min:0,terreno:'estrada'}},{id:'h1',tipo:'hospedagem',hora:'08:00',local:'Lages (SC)',geo:L,custo:0,nota:'',hosp:{tipo:'hotel',valor:200},trecho:{km:0,min:0,terreno:'estrada'}}];
 t.dias[2].paradas=[{id:'s2',tipo:'saida',hora:'08:00',local:'Lages (SC)',geo:L,custo:0,nota:'',trecho:{km:0,min:0,terreno:'estrada'}},{id:'c2',tipo:'chegada',hora:'13:00',local:'Casa',custo:0,nota:'',trecho:{km:311,min:300,terreno:'estrada'}}];
 S.trips.push(t);S.cur=t.id;__V.syncOrigins(t);t.status='andamento';
 t.regs=[{id:'a',ts:'2026-12-08T08:05',tipo:'saida',pid:'s0',hod:1000,dia:0,start:true,gps:{lat:-27.10,lon:-52.61,acc:9}},{id:'b',ts:'2026-12-08T13:10',tipo:'chegada',pid:'h0',hod:1311,dia:0,gps:{lat:-27.82,lon:-50.33,acc:7,label:'Lages (SC)'}}];
 t.fech={};t.fech[t.dias[0].id]='2026-12-08T13:20';localStorage.setItem('viajo.v1',JSON.stringify(S))}"""
pw,b,pg=abrir('vazio');err=[];pg.on('pageerror',lambda e:err.append(str(e)[:200]))
pg.context.grant_permissions(['geolocation']);pg.context.set_geolocation({'latitude':-27.80,'longitude':-50.30})
pg.evaluate(SETUP);pg.goto(pg.url.split('#')[0]+'#diario');pg.reload();pg.wait_for_timeout(8000)
# nome completado depois (o registro de saída não tinha nome)
st=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));g=st['trips'][0]['regs'][0]['gps']
ok('1A: nome do lugar completado depois (sem internet na hora)',bool(g.get('label')),g)
tx=pg.inner_text('#app');foto(pg,'1_dia_livre')
ok('2A: dia livre com PARADA e Gasto',pg.locator('#app [data-act=parada][data-livre="1"]').count()==1 and pg.locator('#app [data-act=reg][data-k=gasto]').count()>=1,tx[:400])
ok('2A: sem o botão Abastecer solto no dia livre',pg.locator('#app [data-act=reg][data-k=abastecer]').count()==0)
pg.locator('#app [data-act=parada]').first.click();pg.wait_for_timeout(1500);sh=pg.inner_text('#sheet');foto(pg,'2_parada_livre')
sh=pg.evaluate("document.querySelector('#gpsMsg')?.textContent||''");ok('1A: localização em linha discreta (22/12: escondida, só aparece com erro), sem o botão',pg.locator('#sheet button[data-act=gps]').count()==0 and '📍' in sh and pg.locator('#pGpsW.hid').count()==1,sh[:300])
pg.wait_for_timeout(1500);sh=pg.evaluate("document.querySelector('#gpsMsg')?.textContent||''")
ok('1A: GPS marcado sozinho com o nome e "atualizar"','atualizar' in sh and ('Lages' in sh or 'marcada' in sh),pg.inner_text('#gpsMsg'))
ok('2A: hodômetro opcional na PARADA do dia livre','Hodômetro *' not in sh)
pg.fill('#rLocal','Praia');pg.locator('#sheet [data-name=pAct] [data-v=passeio]').click();pg.locator('#sheet [data-act=sheetOk]').click();pg.wait_for_timeout(800)
tx=pg.inner_text('#app');foto(pg,'3_parados')
ok('2A: parada do dia livre gravada sem hodômetro e mostra SAÍ','Parados desde' in tx and pg.locator('#app [data-act=paradaSai]').count()==1,tx[:400])
pg.locator('#app [data-act=paradaSai]').click();pg.wait_for_timeout(800)
if pg.locator('#ov.show').count():pg.locator('#sheet [data-act=sheetOk]').click();pg.wait_for_timeout(600)
ok('2A: depois do SAÍ volta o PARADA',pg.locator('#app [data-act=parada][data-livre="1"]').count()==1)
# encerrar o dia livre com hodômetro
pg.locator('#app [data-act=fech]').first.click();pg.wait_for_timeout(800);foto(pg,'4_encerrar_livre')
ok('2A: Encerrar o dia livre pede "Hodômetro agora" (24/12: já com o último, no topo)',pg.locator('#fHodL').count()==1 and pg.input_value('#fHodL')=='1311',pg.inner_text('#sheet')[:300])
ok('24/12: hodômetro no topo do Encerrar',pg.evaluate("(()=>{const h=document.querySelector('#fHodL'),r=document.querySelector('#sheet .card, #sheet table, #sheet [data-act=relOpen]');return !!h&&!!r&&(h.compareDocumentPosition(r)&4)>0})()"))
ok('24/12: mostra "Rodou hoje: 0 km · confira"','Rodou hoje: 0 km' in pg.inner_text('#fHodLRod'),pg.inner_text('#fHodLRod'))
pg.fill('#fHodL','1352');pg.wait_for_timeout(200)
ok('24/12: ao digitar vira "Rodou hoje: 41 km"','Rodou hoje: 41 km' in pg.inner_text('#fHodLRod'),pg.inner_text('#fHodLRod'))
pg.fill('#fHodL','1200');pg.locator('#sheet [data-act=sheetOk]').click();pg.wait_for_timeout(500)
ok('2A: hodômetro menor que o último é recusado',pg.locator('#ov.show').count()==1)
pg.fill('#fHodL','1352');pg.locator('#sheet [data-act=sheetOk]').click();pg.wait_for_timeout(900)
st=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));t=st['trips'][0];hr=[r for r in t['regs'] if r['tipo']=='hod']
ok('2A: grava o hodômetro do dia livre',len(hr)==1 and hr[0]['hod']==1352 and hr[0]['dia']==1,hr)
km=pg.evaluate("()=>{const t=__V.S().trips[0];const c=__V.calc(t);return c.days[1].fkm??c.days[1].km??null}")
ok('2A: km do dia livre = 41 (1.352 − 1.311)',km is not None and abs(km-41)<0.6,km)
# GPS desligado: o botão volta
pg.evaluate("()=>{const S=__V.S();S.gpsAuto=false;localStorage.setItem('viajo.v1',JSON.stringify(S))}");pg.reload();pg.wait_for_timeout(1200)
pg.evaluate("()=>{const a=document.createElement('a');a.dataset.act='reg';a.dataset.k='gasto';a.href='#';document.querySelector('#app').appendChild(a);a.click()}");pg.wait_for_timeout(600)
pg.evaluate("document.querySelectorAll('#sheet details').forEach(d=>d.open=true)")
ok('1A: com o GPS automático desligado, o botão volta',pg.locator('#sheet button[data-act=gps]').count()==1)
ok('sem erros',not err,err)
b.close();pw.stop()
print(f"{sum(c for _,c in R)}/{len(R)}"+(' ok' if all(c for _,c in R) else ''))
