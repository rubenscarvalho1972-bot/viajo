# 15/12 (Rubens, opção A): relatório de abastecimentos (hodômetro, km desde o anterior, litros, valor) no Resultado, PDF e planilha
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto('file:///tmp/test.html');pg.wait_for_timeout(300)
    pg.evaluate("""()=>{const S=__V.S();S.trips=[];S.casa='Rua A, 1';S.car={modelo:'T',comb:'Diesel',tanque:70,kml:{estrada:9,terra:7,offroad:5,trilha:5}};
      const t=__V.newTrip({nome:'F',inicio:'2026-12-10',fim:'2026-12-13',pessoas:['A']});t.origem='casa';t.preco=7;
      const mk=(id,tipo,hora,km)=>({id,tipo,hora,local:id,custo:0,nota:'',trecho:{km:km||0,min:km||0,terreno:'estrada'}});
      t.dias[0].paradas=[mk('S0','saida','18:00'),{...mk('LG','abastecimento','23:00',320),local:'Lages (SC)'},{...mk('E1','hospedagem','02:30',220),local:'Florianópolis (SC)',hosp:{tipo:'amigos',valor:0}}];
      t.dias[3].paradas=[mk('S3','saida','07:30'),{...mk('E4','chegada','17:00',540),local:'Casa'}];
      S.trips.push(t);S.cur=t.id;__V.syncOrigins(t);t.status='concluida';t.fuelAll=1;
      t.regs=[{id:'s',ts:'2026-12-10T18:10',tipo:'saida',pid:'S0',hod:228455,dia:0},
       {id:'c1',ts:'2026-12-10T23:38',tipo:'chegada',pid:'LG',hod:228776,dia:0},{id:'g1',ts:'2026-12-10T23:38',tipo:'gasto',cat:'combustivel',valor:337.33,litros:48.19,em:'LG',dia:0},
       {id:'x',ts:'2026-12-13T08:10',tipo:'extra',local:'Posto em Palhoça',hod:229193,ate:'2026-12-13T08:20',dia:3,acts:['abastecimento']},{id:'g2',ts:'2026-12-13T08:10',tipo:'gasto',cat:'combustivel',valor:351.76,litros:47.6,em:'r:x',dia:3},
       {id:'c4',ts:'2026-12-13T17:06',tipo:'chegada',pid:'E4',hod:229705,dia:3},{id:'g3',ts:'2026-12-13T17:06',tipo:'gasto',cat:'combustivel',valor:380.10,litros:54.3,hod:229705,local:'Chapecó',dia:3}];
      localStorage.setItem('viajo.v1',JSON.stringify(S));__V.render()}""")
    pg.goto('file:///tmp/test.html#resultado');pg.wait_for_timeout(800)
    tx=pg.inner_text('#app').replace('\xa0',' ')
    i=tx.lower().find('abastecimentos');seg=tx[i:i+600]
    ok('Resultado tem a tabela Abastecimentos',i>=0,tx[:2500])
    ok('hodômetros e km desde o anterior (321, 417, 512)',all(x in seg for x in ['228.776','+321 km','229.193','+417 km','229.705','+512 km']),seg)
    ok('litros e valores',all(x in seg for x in ['48,19','337,33','47,60','351,76','54,30','380,10']),seg)
    ok('total: 1.250 km, 150,09 L, 1.069,19',all(x in seg for x in ['1.250','150,09','1.069,19']),seg)
    ok('local da parada extra e do gasto',('Posto em Palhoça' in seg or 'Palhoça' in seg) and 'Lages' in seg and 'Chapecó' in seg,seg)
    ok('consumo médio e preço médio','Consumo médio 9,1 km/l' in seg and 'preço médio R$ 7,12/L' in seg,seg)
    rows=pg.evaluate("()=>__V.tblData?__V.tblData(__V.S().trips[0],'abast'):null")
    if rows is None:
        rows=pg.evaluate("()=>typeof tblData==='function'?tblData(__V.S().trips[0],'abast'):null")
    ok('planilha Abastecimentos com 3 linhas + total',rows and len(rows)==5 and rows[0][3]=='Hodômetro',rows)
    ok('sem erros',not errs,errs)
    b.close()
for n,c,x in R:
    if not c:print('FALHOU:',n,'->',x)
print(f"{sum(c for _,c,_ in R)}/{len(R)}"+(' ok' if all(c for _,c,_ in R) else ''))
