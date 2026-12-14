# decisão A (14/12): combustível previsto e real ficam no dia em que se roda
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x));near=lambda a,b,e=0.6:abs((a or 0)-b)<=e
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':360,'height':800});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto('file:///tmp/test.html');pg.wait_for_timeout(300)
    v=pg.evaluate("""()=>{const S=__V.S();S.trips=[];S.casa='Rua A, 1';S.car={modelo:'T',comb:'Diesel',tanque:60,kml:{estrada:10,terra:8,offroad:5,trilha:4}};
      const t=__V.newTrip({nome:'F',inicio:'2027-02-01',fim:'2027-02-02',pessoas:['A','B']});t.origem='casa';t.preco=6;
      const mk=(id,tipo,hora,km)=>({id,tipo,hora,local:id,custo:0,nota:'',trecho:{km:km||0,min:km?km:0,terreno:'estrada'}});
      t.dias[0].paradas=[mk('S0','saida','07:00'),{...mk('E1','hospedagem','15:00',400),hosp:{tipo:'hotel',valor:0}}];
      t.dias[1].paradas=[mk('S1','saida','08:00'),mk('A2','abastecimento','09:00',100),{...mk('E2','chegada','14:00',300)}];
      S.trips.push(t);S.cur=t.id;__V.syncOrigins(t);let c=__V.calc(t);
      const plan=c.days.map(d=>d.cc.combustivel),tot=c.pc.combustivel,a2=c.items.find(i=>i.p.id==='A2');
      t.status='andamento';t.regs=[{id:'s',ts:'2027-02-01T07:00',tipo:'saida',pid:'S0',hod:1000},{id:'c',ts:'2027-02-01T15:00',tipo:'chegada',pid:'E1',hod:1400},
        {id:'g',ts:'2027-02-02T09:00',tipo:'gasto',cat:'combustivel',valor:350,litros:50,dia:1,hod:1500},{id:'c2',ts:'2027-02-02T14:00',tipo:'chegada',pid:'E2',hod:1800}];
      c=__V.calc(t);return {plan,tot,a2fill:a2.fillL,real:c.days.map(d=>d.rc.combustivel),fkm:c.days.map(d=>d.fkm),totReal:c.rc.combustivel}}""")
    ok('previsto: dia 1 = 400 km = 40 L × 6',near(v['plan'][0],240),v)
    ok('previsto: dia 2 = 400 km = 40 L × 6',near(v['plan'][1],240),v)
    ok('total do combustível = todo o km (80 L × 6)',near(v['tot'],480),v)
    ok('o posto do dia 2 continua dizendo quanto abastecer (50 L)',near(v['a2fill'],50),v)
    ok('real: km do dia pelo hodômetro (400 e 400)',v['fkm']==[400,400],v)
    ok('real do dia 1 conta o combustível rodado, mesmo pago no dia 2 (400 km ÷ 10 × R$ 7)',near(v['real'][0],280),v)
    ok('real do dia 2 idem (não leva os R$ 350 da bomba inteiros)',near(v['real'][1],280),v)
    ok('total real da viagem continua o valor pago na bomba',near(v['totReal'],350),v)
    pg.evaluate("()=>{__V.render()}");pg.goto('file:///tmp/test.html#resultado');pg.wait_for_timeout(600);tx=pg.inner_text('#app')
    ok('Resultado: linha que fecha a conta (pago na bomba − rodado: 350 − 560 = −210)','pago na bomba − rodado nos dias' in tx and '−210' in tx,tx[:900])
    ok('Resultado: explica o combustível pelo km rodado','pelo km rodado' in tx)
    ok('sem erros',not errs,errs)
    b.close()
for n,c,x in R:
    if not c:print('FALHOU:',n,'->',x)
print(f"{sum(c for _,c,_ in R)}/{len(R)}"+(' ok' if all(c for _,c,_ in R) else ''))
