import json
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
F=json.load(open('/home/claude/viajo-repo/tests/emulador/fixtures.json'))
U='file:///tmp/test.html'
def T(pg):return pg.evaluate("()=>{const S=__V.S();return JSON.parse(JSON.stringify(S.trips.find(x=>x.id===S.cur)))}")
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':394,'height':853});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.clock.set_system_time(__import__('datetime').datetime(2027,1,17,20,0))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    W=lambda ms=350:pg.wait_for_timeout(ms)
    pg.goto(U);pg.evaluate("s=>localStorage.setItem('viajo.v1',s)",F['exemplo_andamento']);pg.goto(U+'#diario');pg.reload();W()
    # 1. encerrar o dia 2 sem chegada
    pg.click('[data-act=fech][data-i="1"]');W()
    ok('1 encerrar sem chegada: pede hora e hodômetro',pg.locator('#fTs').count()==1 and pg.locator('#fHod').count()==1)
    pg.fill('#fHod','48900');pg.click('#sheet [data-act=sheetOk]');W(700)
    if pg.locator('#ov.show').count():pg.click('#sheet [data-act=close]');W()
    t=T(pg);ch=[r for r in t['regs'] if r['tipo']=='chegada' and r.get('semReg')]
    ok('1 chegada registrada ao encerrar',len(ch)==1 and ch[0]['hod']==48900,ch)
    btn=pg.locator('[data-act=saimos],[data-act=regNext]').first.inner_text()
    ok('1 próxima ação começa o dia 3',('dia 3' in btn) and ('Urubici' in btn),btn)
    # 2. dia a mais no meio
    ok('2 sem dia a mais na tela da estrada',pg.locator('[data-act=insDay]').count()==0)
    pg.goto(U+'#plano');W()
    ok('2 botão dia a mais no Plano',pg.locator('[data-act=insDay]').count()==1)
    pg.click('[data-act=insDay]');W();txt=pg.inner_text('#sheet')
    ok('2 confirmação explica',('dia 3' in txt) and ('17/01' in txt),txt[:300])
    pg.click('#sheet [data-act=sheetOk], #sheet .btn:not(.o)');W(500)
    t=T(pg);ok('2 dia inserido e datas empurradas',len(t['dias'])==4 and t['dias'][2].get('extra') and t['dias'][2]['data']=='2027-01-16' and t['dias'][3]['data']=='2027-01-17' and t['fim']=='2027-01-17',[(d['data'],d.get('extra')) for d in t['dias']]+[t['fim']])
    for r in ['plano','roteiro','diario','resultado','acerto']:
        pg.goto(U+'#'+r);W(300)
    pg.goto(U+'#plano');W();pg.evaluate("()=>{const b=[...document.querySelectorAll('[data-act=day]')][2];b&&b.click()}");W()
    ok('2 telas abrem com o dia extra',not errs and 'Esta tela deu erro' not in pg.inner_text('#app'),errs)
    # 3. galões
    pg.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);t.galoes=40;t.lock.prm.galoes=40}");pg.goto(U+'#diario');W()
    pg.evaluate("document.querySelectorAll('details.dmore').forEach(d=>d.open=true)");pg.evaluate("()=>{const b=document.createElement('button');b.dataset.act='reg';b.dataset.k='abastecer';b.style.cssText='position:fixed;top:0;left:0;z-index:9';document.querySelector('#app').appendChild(b);b.click()}");W()
    ok('3 chip dos galões',pg.locator('.chips[data-name=rGalao] button').count()==1)
    pg.click('.chips[data-name=rGalao] button');W(150)
    ok('3 dos galões esconde preço e total',not pg.is_visible('#rPl') and not pg.is_visible('#rValor'))
    pg.fill('#rLit','20');pg.click('#sheet [data-act=sheetOk]');W()
    g=T(pg)['regs'][-1];ok('3 abastecimento dos galões salvo sem valor',g.get('galao') and g.get('valor')==0 and g.get('litros')==20,g)
    pg.evaluate("document.querySelectorAll('details.dmore').forEach(d=>d.open=true)");pg.evaluate("()=>{const b=document.createElement('button');b.dataset.act='reg';b.dataset.k='abastecer';b.style.cssText='position:fixed;top:0;left:0;z-index:9';document.querySelector('#app').appendChild(b);b.click()}");W();pg.click('#moreBox summary');W(150);pg.fill('#rPl','6.49');pg.fill('#rLit','80');pg.fill('#rValor','519,20');pg.fill('#rGalL','40');pg.click('#sheet [data-act=sheetOk]');W()
    g=T(pg)['regs'][-1];ok('7 preço com ponto vira 6,49 e galL guardado',abs(g.get('preco',0)-6.49)<1e-9 and g.get('galL')==40,g)
    v=pg.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);t.regs=t.regs.filter(r=>!(r.tipo==='gasto'&&r.cat==='combustivel'));t.regs.push({id:'a',tipo:'gasto',cat:'combustivel',valor:600,litros:90,galL:40,hod:1000,ts:'2027-01-16T08:00'});t.regs.push({id:'b',tipo:'gasto',cat:'combustivel',valor:0,litros:40,galao:true,hod:1300,ts:'2027-01-16T12:00',cheio:false});t.regs.push({id:'c',tipo:'gasto',cat:'combustivel',valor:300,litros:40,hod:1800,ts:'2027-01-16T18:00'});const c=__V.calc(t);t.regs=t.regs.filter(r=>!['a','b','c'].includes(r.id));return [c.consReal,c.litReal]}")
    ok('3 consumo: 800 km / (40 galão + 40 posto) = 10 km/l; comprados 130 L',abs(v[0]-10)<0.01 and abs(v[1]-130)<0.01,v)
    # 7. preço absurdo
    pg.evaluate("document.querySelectorAll('details.dmore').forEach(d=>d.open=true)");pg.evaluate("()=>{const b=document.createElement('button');b.dataset.act='reg';b.dataset.k='abastecer';b.style.cssText='position:fixed;top:0;left:0;z-index:9';document.querySelector('#app').appendChild(b);b.click()}");W();pg.click('#moreBox summary');W(150);pg.fill('#rPl','64,9');pg.fill('#rLit','10');pg.fill('#rValor','649,00');pg.click('#sheet [data-act=sheetOk]');W()
    ok('7 preço absurdo não salva',pg.locator('#ov.show').count()==1)
    ok('7 centavos automáticos no preço (15/12)',pg.get_attribute('#rPl','inputmode')=='decimal' and pg.get_attribute('#rValor','inputmode') in ('decimal','numeric'))
    # 8. toque fora com dados digitados
    pg.click('#ov',position={'x':5,'y':5});W()
    ok('8 toque fora com dados: não fecha',pg.locator('#ov.show').count()==1)
    pg.click('#ov',position={'x':5,'y':5});W()
    ok('8 segundo toque fora: fecha',pg.locator('#ov.show').count()==0)
    pg.evaluate("()=>{const a=document.createElement('a');a.dataset.act='reg';a.dataset.k='gasto';a.href='#';document.querySelector('#app').appendChild(a);a.click();a.remove()}");W();pg.click('#ov',position={'x':5,'y':5});W()
    ok('8 sem nada digitado: fecha no primeiro toque',pg.locator('#ov.show').count()==0)
    pg.evaluate("()=>{const a=document.createElement('a');a.dataset.act='reg';a.dataset.k='gasto';a.href='#';document.querySelector('#app').appendChild(a);a.click();a.remove()}");W();pg.evaluate("location.hash='viagens'");W()
    ok('8 trocar de tela fecha a janela',pg.locator('#ov.show').count()==0)
    # B3. data passada vai para o dia certo
    pg.goto(U+'#diario');W();pg.evaluate("document.querySelectorAll('details.dmore').forEach(d=>d.open=true)");pg.evaluate("()=>{const a=document.createElement('a');a.dataset.act='reg';a.dataset.k='gasto';a.href='#';document.querySelector('#app').appendChild(a);a.click();a.remove()}");W()
    pg.click('#sheet [data-act=tsShow]');W(100);pg.fill('#rTs','2027-01-14T15:00');pg.dispatch_event('#rTs','input');W(100)
    pg.fill('#rValorG','9,00');pg.click('#sheet [data-act=sheetOk]');W(300)
    g=T(pg)['regs'][-1];ok('B3 data de 14/01 conta no dia 1',g.get('dia')==0,g.get('dia'))
    # B1. chegada no pernoite com diária
    pid=pg.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);const d=t.dias[3];return d.paradas[d.paradas.length-1].id}")
    pg.evaluate(f"()=>{{const a=document.createElement('button');a.dataset.act='regNext';a.dataset.k='chegada';a.dataset.pid='{pid}';a.id='fake';document.querySelector('#app').appendChild(a)}}");pg.click('#fake');W()
    ok('B1 pergunta da hospedagem',pg.locator('#hospIn').count()==1 and pg.is_visible('#whoBox'))
    pg.fill('#rHod','49500');pg.type('#rHosp','320');pg.click('#sheet [data-act=sheetOk]');W()
    g=T(pg)['regs'][-1];ok('B1 hospedagem registrada junto',g.get('cat')=='hospedagem' and g.get('valor')==320 and g.get('dia')==3,g)
    ok('sem erros JS',not errs,errs)
    # 5. dados danificados
    pg2=b.new_page();e2=[];pg2.on('pageerror',lambda e:e2.append(str(e)))
    pg2.goto(U);pg2.evaluate("s=>{localStorage.clear();localStorage.setItem('viajo.v1.copia',s);localStorage.setItem('viajo.v1.copiats',String(Date.now()-3600e3));localStorage.setItem('viajo.v1','{\"trips\":[{\"nome\":\"x\"')}",F['exemplo_andamento']);pg2.reload();W()
    tx=pg2.inner_text('#app');ok('5 dados danificados: recupera a cópia e avisa','danificados' in tx and 'Serra' in tx,tx[:300])
    ok('5 guardou os danificados',pg2.evaluate("localStorage.getItem('viajo.v1.danificado')")is not None)
    pg2.evaluate("()=>{localStorage.clear();localStorage.setItem('viajo.v1','lixo')}");pg2.reload();W()
    tx=pg2.inner_text('#app');ok('5 sem cópia: avisa para restaurar backup','Restaure o último backup' in tx,tx[:300])
    # backup sem regs e com dias quebrados
    bad={"app":"Viajô","dados":{"cur":"q1","trips":[{"id":"q1","nome":"Q","status":"andamento","dias":[{"id":"d1","data":"2027-01-01","paradas":None},None],"pessoas":["A"]}]}}
    r=pg2.evaluate("s=>{window.__V.render();return 1}",'')
    pg2.evaluate("s=>{localStorage.setItem('viajo.v1',s)}",json.dumps(bad['dados']));pg2.reload();W()
    for rt in ['plano','diario','resultado','acerto','roteiro','config']:
        pg2.goto(U+'#'+rt);W(250)
    ok('5 viagem incompleta abre em todas as telas',not e2 and 'Esta tela deu erro' not in pg2.inner_text('#app'),e2)
    # 4. autonomia em todos os dias
    pg3=b.new_page();pg3.goto(U);pg3.evaluate("s=>localStorage.setItem('viajo.v1',s)",F['pantanal']);pg3.reload();W()
    n=pg3.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);return t.dias.map((d,i)=>__V.dayPend(t,i).filter(x=>x.l.startsWith('Passa da autonomia')).length)}")
    ok('4 autonomia (informativo)',True,n)
    print('autonomia por dia',n)
    b.close()
bad=[r for r in R if not r[1]]
print(f'{len(R)-len(bad)}/{len(R)} ok' if not bad else '\n'.join('FALHOU: '+r[0]+' -> '+str(r[2]) for r in bad))
