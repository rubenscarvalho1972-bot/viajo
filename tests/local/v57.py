# 15/12 (Rubens, opção A): no fechamento do dia, "Lançar R$ X" da hospedagem do plano e "outro valor"
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':360,'height':800});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto('file:///tmp/test.html');pg.wait_for_timeout(300)
    pg.evaluate("""()=>{const S=__V.S();S.trips=[];S.casa='Rua A, 1';const t=__V.newTrip({nome:'H',inicio:'2026-12-14',fim:'2026-12-16',pessoas:['Ana','Beto']});t.origem='casa';t.np=[false,true];
      const mk=(id,tipo,hora,km)=>({id,tipo,hora,local:id,custo:0,nota:'',trecho:{km:km||0,min:km||0,terreno:'estrada'}});
      t.dias[0].paradas=[mk('S0','saida','08:00'),{...mk('E1','hospedagem','10:00',100),local:'Xanxerê (SC)',hosp:{tipo:'hotel',valor:200,nome:'Hotel Teste'}}];
      t.dias[1].paradas=[mk('S1','saida','08:00'),{...mk('E2','hospedagem','10:00',100),local:'Joaçaba (SC)',hosp:{tipo:'hotel',valor:250,nome:'Pousada'}}];
      S.trips.push(t);S.cur=t.id;__V.syncOrigins(t);t.status='andamento';
      t.regs=[{id:'s',ts:'2026-12-14T08:00',tipo:'saida',pid:'S0',hod:1000,dia:0},{id:'c',ts:'2026-12-14T10:00',tipo:'chegada',pid:'E1',hod:1100,dia:0}];
      localStorage.setItem('viajo.v1',JSON.stringify(S));__V.render()}""")
    pg.goto('file:///tmp/test.html#diario');pg.wait_for_timeout(600)
    pg.locator('[data-act=fech]').first.click();pg.wait_for_timeout(600)
    st=pg.inner_text('#sheet').replace('\xa0',' ');ok('fechamento mostra "Lançar R$ 200" na hospedagem','Lançar R$ 200' in st and 'outro valor' in st,st[:500])
    pg.click('#sheet [data-act=hospLanc]');pg.wait_for_timeout(400)
    S=pg.evaluate("()=>JSON.parse(localStorage.getItem('viajo.v1'))");t=S['trips'][0];g=[r for r in t['regs'] if r.get('cat')=='hospedagem']
    ok('um toque grava a hospedagem de R$ 200 no dia 1, na chegada, paga por quem divide',len(g)==1 and g[0]['valor']==200 and g[0]['dia']==0 and g[0]['ts']=='2026-12-14T10:00' and g[0]['por']==0 and g[0]['local']=='Hotel Teste',g)
    ok('o fechamento reabre com o total atualizado (hospedagem 200 lançada)','Lançar R$' not in pg.inner_text('#sheet').replace('\xa0',' '),pg.inner_text('#sheet')[:400])
    ok('fechamento continua aberto',pg.locator('#ov.show').count()==1)
    # dia 2: outro valor
    pg.click('#sheet [data-act=close]');pg.wait_for_timeout(300)
    pg.evaluate("()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips[0];t.regs.push({id:'s2',ts:'2026-12-15T08:00',tipo:'saida',pid:'S1',hod:1100,dia:1},{id:'c2',ts:'2026-12-15T10:00',tipo:'chegada',pid:'E2',hod:1200,dia:1});t.fech={[t.dias[0].id]:'2026-12-14T20:00'};localStorage.setItem('viajo.v1',JSON.stringify(S));location.reload()}");pg.wait_for_timeout(900)
    pg.goto('file:///tmp/test.html#diario');pg.wait_for_timeout(600)
    pg.locator('[data-act=fech]').first.click();pg.wait_for_timeout(600)
    pg.click('#sheet [data-act=hospOutro]');pg.wait_for_timeout(300);pg.type('#hospV1','180');pg.click('#sheet [data-act=hospOk]');pg.wait_for_timeout(400)
    S=pg.evaluate("()=>JSON.parse(localStorage.getItem('viajo.v1'))");t=S['trips'][0];g=[r for r in t['regs'] if r.get('cat')=='hospedagem' and r['dia']==1]
    ok('outro valor: digita 18000 → R$ 180,00 no dia 2',len(g)==1 and g[0]['valor']==180,g)
    # outro valor digitado sem OK entra ao encerrar
    pg.evaluate("()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips[0];t.regs=t.regs.filter(r=>!(r.cat==='hospedagem'&&r.dia===1));{const c=t.regs.filter(r=>r.tipo==='chegada'&&r.dia===1);const last=c[c.length-1];if(last)t.regs=t.regs.filter(r=>r!==last)}localStorage.setItem('viajo.v1',JSON.stringify(S));location.reload()}");pg.wait_for_timeout(900)
    pg.goto('file:///tmp/test.html#diario');pg.wait_for_timeout(600);pg.locator('[data-act=fech]').first.click();pg.wait_for_timeout(600)
    hb=pg.locator('#sheet #fHod');hasH=hb.count()>0
    if hasH:hb.fill('1350')
    pg.click('#sheet [data-act=hospOutro]');pg.wait_for_timeout(300);pg.type('#hospV1','239,90');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(800)
    S=pg.evaluate("()=>JSON.parse(localStorage.getItem('viajo.v1'))");g=[r for r in S['trips'][0]['regs'] if r.get('cat')=='hospedagem' and r['dia']==1]
    ok('outro valor digitado sem OK entra ao encerrar (239,90)',len(g)==1 and abs(g[0]['valor']-239.9)<0.01,g)
    if hasH:
        ch=[r for r in S['trips'][0]['regs'] if r.get('hod')==1350];ok('hodômetro digitado não se perde com outro valor sem OK',len(ch)>=1,[r for r in S['trips'][0]['regs'] if r.get('dia')==1 and r['tipo']!='gasto'])
    pass
    ok('sem erros',not errs,errs)
    b.close()
for n,c,x in R:
    if not c:print('FALHOU:',n,'->',x)
print(f"{sum(c for _,c,_ in R)}/{len(R)}"+(' ok' if all(c for _,c,_ in R) else ''))
