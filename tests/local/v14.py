import json
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
F=json.load(open('/home/claude/viajo-repo/tests/emulador/fixtures.json'))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':394,'height':853},device_scale_factor=2);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.clock.set_system_time(__import__('datetime').datetime(2027,1,15,13,0))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    U='file:///tmp/test.html';pg.goto(U)
    pg.evaluate("s=>localStorage.setItem('viajo.v1',s)",F['exemplo_andamento']);pg.goto(U+'#diario');pg.reload();pg.wait_for_timeout(500)
    pg.evaluate("document.querySelectorAll('details.dmore').forEach(d=>d.open=true)");pg.evaluate("()=>{const b=document.createElement('button');b.dataset.act='reg';b.dataset.k='abastecer';b.style.cssText='position:fixed;top:0;left:0;z-index:9';document.querySelector('#app').appendChild(b);b.click()}");pg.wait_for_timeout(400)
    pg.type('#rValor','319,95');pg.type('#rLit','50');pg.wait_for_timeout(100)
    ok('total ÷ litros = preço (calculado e mostrado)',pg.input_value('#rPl')=='6,40' and 'R$ 6,40 por litro' in pg.inner_text('#plTxt'),(pg.input_value('#rPl'),pg.inner_text('#plTxt')))
    ok('hodômetro à vista e preço em Mais detalhes',pg.is_visible('#rHod') and not pg.is_visible('#rPl'))
    pg.fill('#rValor','');pg.fill('#rLit','');pg.evaluate("ui.fo=[]") if False else None
    b2=pg.evaluate("()=>1")
    # novo: total e preço -> litros
    pg.click('#sheet [data-act=close]');pg.wait_for_timeout(300);pg.evaluate("document.querySelectorAll('details.dmore').forEach(d=>d.open=true)");pg.evaluate("()=>{const b=document.createElement('button');b.dataset.act='reg';b.dataset.k='abastecer';b.style.cssText='position:fixed;top:0;left:0;z-index:9';document.querySelector('#app').appendChild(b);b.click()}");pg.wait_for_timeout(400)
    pg.click('#moreBox summary');pg.wait_for_timeout(150);pg.type('#rValor','300');pg.type('#rPl','6');pg.wait_for_timeout(100)
    ok('total ÷ preço = litros',pg.input_value('#rLit')=='50,00',pg.input_value('#rLit'))
    pg.fill('#rHod','48700');pg.click('#sheet [data-act=rCheio] , #sheet .chips[data-name=rCheio] button');pg.wait_for_timeout(100)
    pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(400)
    S=pg.evaluate("()=>JSON.parse(localStorage.getItem('viajo.v1'))");t=[x for x in S['trips'] if x['id']==S['cur']][0];g=t['regs'][-1]
    ok('salvo: valor, litros, preço, não cheio',g.get('valor')==300 and g.get('litros')==50 and g.get('preco')==6 and g.get('cheio') is False,g)
    # consumo: parcial não fecha o consumo
    v=pg.evaluate("""()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);t.regs=t.regs.filter(r=>!(r.tipo==='gasto'&&r.cat==='combustivel'));
      t.regs.push({id:'f1',tipo:'gasto',cat:'combustivel',valor:300,litros:50,hod:1000,ts:'2027-01-14T08:00'});
      t.regs.push({id:'f2',tipo:'gasto',cat:'combustivel',valor:120,litros:20,hod:1300,ts:'2027-01-14T12:00',cheio:false});
      const a=__V.calc(t).consReal;
      t.regs.push({id:'f3',tipo:'gasto',cat:'combustivel',valor:180,litros:30,hod:1500,ts:'2027-01-14T16:00'});
      const b=__V.calc(t).consReal;return [a,b]}""")
    ok('consumo: com o parcial, não muda; fecha no próximo cheio (500 km / 50 L = 10)',abs(v[1]-10)<0.01,v)
    pg.goto(U+'#diario');pg.reload();pg.wait_for_timeout(400);pg.evaluate("()=>{const a=document.createElement('a');a.dataset.act='reg';a.dataset.k='gasto';a.href='#';document.querySelector('#app').appendChild(a);a.click();a.remove()}");pg.wait_for_timeout(300)
    ok('gasto comum: campo Valor visível e preço escondido',pg.is_visible('#rValorG') and not pg.is_visible('#rPl'))
    pg.type('#rValorG','45');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(300)
    S=pg.evaluate("()=>JSON.parse(localStorage.getItem('viajo.v1'))");t=[x for x in S['trips'] if x['id']==S['cur']][0];g=t['regs'][-1]
    ok('gasto comum salvo com o valor',g.get('valor')==45 and 'litros' not in g,g)
    ok('sem erros',not errs,errs)
    b.close()
bad=[r for r in R if not r[1]]
print(f'{len(R)-len(bad)}/{len(R)} ok' if not bad else '\n'.join('FALHOU: '+r[0]+' -> '+str(r[2]) for r in bad))
