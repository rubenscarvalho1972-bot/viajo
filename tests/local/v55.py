# simulação da Formatura (14/12): km dos dias livres, ao volante sem paradas fora do plano, consumo só com 2 tanques cheios
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x));near=lambda a,b,e=0.6:abs((a or 0)-b)<=e
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':360,'height':800});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto('file:///tmp/test.html');pg.wait_for_timeout(300)
    v=pg.evaluate("""()=>{const S=__V.S();S.trips=[];S.casa='Rua A, 1';S.car={modelo:'T',comb:'Diesel',tanque:70,kml:{estrada:9,terra:7,offroad:5,trilha:5}};
      const t=__V.newTrip({nome:'F',inicio:'2027-02-01',fim:'2027-02-04',pessoas:['A','B']});t.origem='casa';t.preco=7;
      const mk=(id,tipo,hora,km)=>({id,tipo,hora,local:id,custo:0,nota:'',trecho:{km:km||0,min:km||0,terreno:'estrada'}});
      t.dias[0].paradas=[mk('S0','saida','18:00'),{...mk('E1','hospedagem','02:00',540),hosp:{tipo:'amigos',valor:0}}];
      t.dias[1].tipo='destino';t.dias[1].paradas=[mk('S1','saida',''),{...mk('E2','hospedagem','08:00',0),hosp:{tipo:'amigos',valor:0}}];
      t.dias[2].tipo='destino';t.dias[2].paradas=[mk('S2','saida',''),{...mk('E3','hospedagem','08:00',0),hosp:{tipo:'amigos',valor:0}}];
      t.dias[3].paradas=[mk('S3','saida','08:00'),{...mk('E4','chegada','18:00',540)}];
      S.trips.push(t);S.cur=t.id;__V.syncOrigins(t);t.status='andamento';
      t.regs=[{id:'s',ts:'2027-02-01T18:00',tipo:'saida',pid:'S0',hod:1000,dia:0},
        {id:'f1',ts:'2027-02-01T21:00',tipo:'gasto',cat:'combustivel',valor:337,litros:48,hod:1300,dia:0},
        {id:'x',ts:'2027-02-01T23:00',tipo:'extra',local:'Posto',hod:1400,ate:'2027-02-01T23:30',dia:0,acts:['descanso']},
        {id:'c',ts:'2027-02-02T01:00',tipo:'chegada',pid:'E1',hod:1540,dia:0},
        {id:'s3',ts:'2027-02-04T08:00',tipo:'saida',pid:'S3',hod:1714,dia:3},
        {id:'c4',ts:'2027-02-04T16:00',tipo:'chegada',pid:'E4',hod:2254,dia:3}];
      t.fech={[t.dias[0].id]:'2027-02-02T01:10',[t.dias[1].id]:'2027-02-02T20:00',[t.dias[2].id]:'2027-02-03T20:00'};
      const c=__V.calc(t);const it1=c.items.find(i=>i.p.id==='E1');
      return {fkm:c.days.map(d=>d.fkm),minR:it1.minR,cons:c.consReal,fuel0:c.days[0].rc.combustivel}}""")
    ok('dia 1: 540 km pelo hodômetro',near(v['fkm'][0],540),v)
    ok('174 km rodados entre o dia 1 e o dia 4 repartidos entre os dias livres (87 + 87)',near(v['fkm'][1],87) and near(v['fkm'][2],87),v)
    ok('dia 4 só com o próprio km (540)',near(v['fkm'][3],540),v)
    ok('ao volante do trecho sem os 30 min parados no posto fora do plano (7h00 − 0h30 = 390 min)',near(v['minR'],390,1),v)
    ok('combustível do dia 1 pelo consumo do plano (540 ÷ 9 × preço pago 7,02 ≈ 421), não pelo 1º abastecimento (6,25 km/l daria 607)',near(v['fuel0'],421.25,1),v)
    ok('sem erros',not errs,errs)
    b.close()
for n,c,x in R:
    if not c:print('FALHOU:',n,'->',x)
print(f"{sum(c for _,c,_ in R)}/{len(R)}"+(' ok' if all(c for _,c,_ in R) else ''))
