from playwright.sync_api import sync_playwright
import json
R=[]
def ok(n,c,i=''):R.append((n,bool(c),i))
def near(a,b,t=0.011):return a is not None and abs(a-b)<=t
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
    pg.goto('file:///tmp/test.html');pg.wait_for_timeout(200)
    E=lambda js,arg=None:pg.evaluate(js,arg)
    setup="""(ht)=>{const S=__V.S();S.trips=[];S.casa='Rua A, 1';S.car={modelo:'T',comb:'Diesel',tanque:60,kml:{estrada:10,terra:8,offroad:5,trilha:4}};
      const t=__V.newTrip({nome:'C',inicio:'2027-02-01',fim:'2027-02-03',pessoas:['A','B']});t.origem='casa';t.preco=6;t.outros=50;t.margem=10;
      t.refeicao={cafe:20,lanche:10,almoco:50,jantar:80,cafeAc:8,jantarAc:30};
      const mk=(id,tipo,hora,custo,km,min)=>({id,tipo,hora,local:id,custo:custo||0,nota:'',trecho:{km:km||0,min:min||0,terreno:'estrada'}});
      const pe=(id,hora,h,km)=>{const p=mk(id,'hospedagem',hora,0,km,km?60:0);p.hosp=h;return p};
      t.dias[0].paradas=[mk('S0','saida','07:00'),mk('D1','descanso','09:00',0,200,120),mk('A1','abastecimento','10:00',0,100,60),mk('R1','refeicao','12:00',100,100,60),pe('E1','15:00',ht[0],100)];
      t.dias[1].paradas=[mk('S1','saida','08:00'),mk('P2','passeio','10:00',40,50,40),pe('E2','17:00',ht[1],50)];
      t.dias[2].paradas=[mk('S2','saida','08:00'),{...mk('E3','chegada','14:00',0,300,240)}];
      t.dias[1].ped=30;t.dias[2].ped=12;
      S.trips.push(t);S.cur=t.id;__V.syncOrigins(t);return 1}"""
    # cenário 1: hotel com café incluso, depois camping por pessoa
    E(setup,[{'tipo':'hotel','valor':400,'cafe':True},{'tipo':'camping','valor':35,'por':'pessoa'}])
    c=E("""()=>{const t=__V.S().trips[0];const c=__V.calc(t);return {days:c.days.map(d=>({plan:d.plan,cc:d.cc})),tot:c.totPlan,pc:c.pc,items:c.items.map(i=>({id:i.p.id,fillL:i.fillL,fuel:i.fuel,lan:i.lan,cafe:i.cafe,jan:i.jan,repo:!!i.repo,tot:i.tot}))}}""")
    it={x['id']:x for x in c['items']}
    # combustível: tanque sai cheio; A1 repõe 300 km = 30 L; fim completa o resto (100+50+50+300=500km=50L)
    ok('abastecimento repõe o consumido desde a saída (30 L)',near(it['A1']['fillL'],30),it['A1'])
    ok('custo do abastecimento na parada (30 L × 6)',near(it['A1']['fuel'],180))
    ok('fim da viagem completa o tanque (decisão 2-A: 60 L)',near(it['E3']['fillL'],60) and it['E3']['repo'],it['E3'])
    ok('combustível total = todo o km (90 L × 6, decisão 2-A)',near(c['pc']['combustivel'],540),c['pc'])
    ok('lanche no descanso (10 × 2)',near(it['D1']['lan'],20))
    ok('almoço na parada de almoço sem lanche extra (100 + combustível do trecho 60, decisão A 14/12)',it['R1']['lan']==0 and near(it['R1']['tot'],160))
    ok('dia 1 sem café (sai de casa)',near(it['S0']['cafe']['v'],0))
    ok('jantar no destino do dia 1 (80 × 2)',near(it['E1']['jan']['v'],160),it['E1']['jan'])
    ok('café do dia 2 incluso no hotel',near(it['S1']['cafe']['v'],0) and 'incluso' in it['S1']['cafe']['why'],it['S1']['cafe'])
    ok('jantar no camping: zero (das compras)',near(it['E2']['jan']['v'],0),it['E2']['jan'])
    ok('café após camping no acampamento: zero (das compras)',near(it['S2']['cafe']['v'],0),it['S2']['cafe'])
    ok('último dia termina em casa: sem jantar',near(it['E3']['jan']['v'],0))
    ok('camping por pessoa (35 × 2)',near(c['days'][1]['cc']['hospedagem'],70),c['days'][1]['cc'])
    ok('pedágio do dia 2 (30)',near(c['days'][1]['cc']['pedagio'],30))
    ok('pedágio do dia 3 (12)',near(c['days'][2]['cc']['pedagio'],12))
    d0=300+20+100+160+400;ok('total do dia 1 (combustível de 500 km + lanche+almoço+jantar+hotel; decisão A 14/12)',near(c['days'][0]['plan'],d0),c['days'][0])
    d1=60+40+0+70+30;ok('total do dia 2 (combustível 100 km + passeio+jantar+camping+pedágio)',near(c['days'][1]['plan'],d1),c['days'][1])
    d2=180+0+12;ok('total do dia 3 (combustível 300 km + café + pedágio; decisão A 14/12)',near(c['days'][2]['plan'],d2),c['days'][2])
    ok('soma dos dias + gastos gerais = total da viagem',near(d0+d1+d2+50,c['tot']),(d0+d1+d2+50,c['tot']))
    # cenário 2: airbnb sem café, depois selvagem
    E(setup,[{'tipo':'airbnb','valor':300,'cafe':False},{'tipo':'selvagem','valor':999}])
    c=E("()=>{const t=__V.S().trips[0];const c=__V.calc(t);return {d:c.days.map(d=>d.cc),it:c.items.map(i=>({id:i.p.id,cafe:i.cafe,jan:i.jan}))}}")
    it={x['id']:x for x in c['it']}
    ok('airbnb sem café: café do dia seguinte pago (20 × 2)',near(it['S1']['cafe']['v'],40),it['S1']['cafe'])
    ok('airbnb: jantar no destino',near(it['E1']['jan']['v'],160))
    ok('camping selvagem não cobra, mesmo com valor digitado',near(c['d'][1]['hospedagem'],0),c['d'][1])
    ok('selvagem: jantar no acampamento zero (das compras)',near(it['E2']['jan']['v'],0))
    # cenário 3: amigos e posto
    E(setup,[{'tipo':'amigos','valor':0},{'tipo':'posto','valor':25}])
    c=E("()=>{const t=__V.S().trips[0];const c=__V.calc(t);return {d:c.days.map(d=>d.cc),it:c.items.map(i=>({id:i.p.id,cafe:i.cafe,jan:i.jan}))}}")
    it={x['id']:x for x in c['it']}
    ok('amigos: jantar e café incluídos (0)',near(it['E1']['jan']['v'],0) and near(it['S1']['cafe']['v'],0))
    ok('posto: cobra o valor digitado (25)',near(c['d'][1]['hospedagem'],25),c['d'][1])
    ok('posto: jantar fora (80 × 2) e café fora',near(it['E2']['jan']['v'],160) and near(it['S2']['cafe']['v'],40))
    # ajuste manual do dia
    v=E("()=>{const t=__V.S().trips[0];t.dias[1].cafeV=15;t.dias[1].jantarV=0;const c=__V.calc(t);return [c.items.find(i=>i.p.id==='S1').cafe,c.items.find(i=>i.p.id==='E2').jan]}")
    ok('café e jantar ajustados no dia prevalecem',near(v[0]['v'],15) and near(v[1]['v'],0),v)
    # ---------- plano travado ----------
    E(setup,[{'tipo':'hotel','valor':400,'cafe':True},{'tipo':'camping','valor':35,'por':'pessoa'}])
    v=E("""()=>{const S=__V.S(),t=S.trips[0];const a=__V.calc(t).totPlan;__V.lockPlan(t,'2027-02-01T06:50');t.status='andamento';
       S.car.kml.estrada=5;S.car.tanque=99;t.preco=9;t.refeicao.jantar=500;t.refeicao.cafe=99;t.pessoas.push('C','D');t.margem=30;S.casa='Outro lugar';__V.syncOrigins(t);
       const c=__V.calc(t);return {a,b:c.totPlan,lim:c.limite,origin:t.dias[0].paradas[0].addr,ts:t.lock.ts}}""")
    ok('plano travado: mudar carro, preço, refeições e participantes não muda o previsto',near(v['a'],v['b']),v)
    ok('plano travado: margem congelada (10%)',near(v['lim'],v['a']*1.1),v)
    ok('plano travado: endereço de casa não altera a origem',v['origin']=='Rua A, 1',v['origin'])
    v=E("()=>{const t=__V.S().trips[0];const sm=__V.simulate(t);return sm.cr && true}")
    # ---------- dia da viagem dos gastos ----------
    v=E("""()=>{const t=__V.S().trips[0];const P=t.dias.flatMap(d=>d.paradas);t.regs=[];
       const R=(id,ts,o)=>t.regs.push({id,ts,...o});
       R('a','2027-02-01T07:05',{tipo:'saida',pid:'S0',hod:1000});R('g1','2027-02-01T12:10',{tipo:'gasto',cat:'refeicao',valor:110,por:0,dia:0});
       R('b','2027-02-01T15:20',{tipo:'chegada',pid:'E1',hod:1500});
       let c=__V.calc(t);const before=__V.curDay(t,c);
       t.fech={[t.dias[0].id]:'2027-02-01T22:00'};c=__V.calc(t);const after=__V.curDay(t,c);
       R('g2','2027-02-01T23:30',{tipo:'gasto',cat:'outros',valor:5,por:0,dia:1});
       R('g3','2027-02-03T09:00',{tipo:'gasto',cat:'outros',valor:7,por:0});
       c=__V.calc(t);return {before,after,g1:c.regs.find(r=>r.id==='g1')._dia,b:c.regs.find(r=>r.id==='b')._dia,g3:c.regs.find(r=>r.id==='g3')._dia,d0:c.days[0].real,d0rc:c.days[0].rc.refeicao}}""")
    ok('dia em andamento = dia da última chegada (dia 1)',v['before']==0,v)
    ok('depois de encerrar o dia 1, o dia em andamento é o 2',v['after']==1,v)
    ok('gasto conta no dia informado',v['g1']==0)
    ok('chegada conta no dia da parada',v['b']==0)
    ok('gasto sem dia (dados antigos) usa a data do calendário',v['g3']==2,v)
    ok('real do dia 1 soma só os gastos do dia 1 (refeição 110)',near(v['d0rc'],110),v)
    # ---------- placeByTime ----------
    E(setup,[{'tipo':'hotel','valor':400,'cafe':True},{'tipo':'camping','valor':35,'por':'pessoa'}])
    v=E("""()=>{const t=__V.S().trips[0];const pl=__V.placeByTime(t,2,'10:00');return pl?{p:pl.p.id,km:pl.km,kmDay:pl.kmDay}:null}""")
    ok('placeByTime: 2 h depois da saída, no trecho de 300 km / 4 h → km 150',v and v['p']=='E3' and near(v['km'],150,0.5),v)
    v=E("""()=>{const t=__V.S().trips[0];const pl=__V.placeByTime(t,2,'20:00');return pl}""")
    ok('placeByTime: horário fora do trajeto → nada',v is None)
    v=E("""()=>{const t=__V.S().trips[0],d=t.dias[2];const pl=__V.placeByTime(t,2,'10:00');const np={id:'N',tipo:'refeicao',local:'x',custo:0};__V.splitInsert(d,pl.p,pl.km,pl.min,pl.hadMin,pl.terreno,np);return d.paradas.map(p=>[p.id,p.trecho.km,p.trecho.min])}""")
    ok('splitInsert divide km e tempo do trecho',v[1]==['N',150,120] and v[2]==['E3',150,120],v)
    # ---------- pointAt ----------
    v=E("()=>__V.pointAt({pts:[[0,0],[0,1],[0,2]],cum:[0,111.2,222.4]},50,100)")
    ok('pointAt: metade da rota → meio da geometria',v and near(v['lon'],1,0.01),v)
    # ---------- migração ----------
    v=E("""()=>{const t={id:'old',nome:'Old',inicio:'2026-05-01',fim:'2026-05-02',pessoas:['A'],margem:10,preco:6,moedas:[],pedagios:100,outros:0,status:'andamento',regs:[{id:'r',ts:'2026-05-01T08:00',tipo:'saida',pid:'s0'}],relatos:{'2026-05-02':'bom dia'},
       dias:[{id:'d1',data:'2026-05-01',paradas:[{id:'s0',tipo:'saida',local:'A',trecho:{km:0}},{id:'h',tipo:'hospedagem',local:'Mid',custo:50,trecho:{km:10}},{id:'x',tipo:'chegada',local:'B',custo:0,trecho:{km:290}}]},
             {id:'d2',data:'2026-05-02',paradas:[{id:'s1',tipo:'saida',local:'B',trecho:{km:0}},{id:'y',tipo:'hospedagem',local:'C',custo:300,hosp:{tipo:'outro'},trecho:{km:100}}]}]};
       __V.migrate(t);return {mid:t.dias[0].paradas[1].tipo,end1:t.dias[0].paradas[2].tipo,ped:t.dias.map(d=>d.ped),tp:t.pedagios,rel:t.relatos,hosp:t.dias[1].paradas[1].hosp,lock:!!t.lock,lts:t.lock&&t.lock.ts}}""")
    ok('migração: hospedagem no meio do dia vira passeio',v['mid']=='passeio',v)
    ok('migração: "Destino" no fim de um dia vira pernoite',v['end1']=='hospedagem',v)
    ok('migração: pedágio da viagem dividido pelos dias por km (75/25)',near(v['ped'][0],75) and near(v['ped'][1],25) and v['tp']==0,v)
    ok('migração: relato por data passa a ser por dia',v['rel']=={'d2':'bom dia'},v)
    ok('migração: tipo "outro" vira hotel, valor vem do custo',v['hosp']['tipo']=='hotel' and v['hosp']['valor']==300,v)
    ok('migração: viagem em andamento fica travada no 1º registro',v['lock'] and v['lts']=='2026-05-01T08:00',v)
    # ---------- exemplo ----------
    E("()=>{const S=__V.S();S.trips=[];S.car={modelo:'',comb:'Flex',tanque:50,kml:{estrada:12,terra:9,offroad:7,trilha:5}}}")
    v=E("""()=>{document.querySelector('[data-act=sample]')||__V.render();const b=document.querySelector('[data-act=sample]');b.click();const t=__V.S().trips[0];const c=__V.calc(t);return {lock:!!t.lock,days:c.days.map(d=>[Math.round(d.plan),Math.round(d.real)]),tot:Math.round(c.totPlan),cd:__V.curDay(t,c)}}""")
    ok('exemplo: travado, com dia 1 encerrado e dia 2 em andamento',v['lock'] and v['cd']==1,v)
    ok('exemplo: dia 1 tem previsto e real',v['days'][0][0]>0 and v['days'][0][1]>0,v)
    print(json.dumps(v,ensure_ascii=False))
    ok('sem erros de página',not errs,errs)
    b.close()
fails=[r for r in R if not r[1]]
print(f'{len(R)-len(fails)}/{len(R)} ok')
for f in fails:print('FALHOU:',f[0],'->',f[2])
