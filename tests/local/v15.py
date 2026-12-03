import json
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
F=json.load(open('/home/claude/viajo-repo/tests/emulador/fixtures.json'))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':400,'height':860});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto('file:///tmp/test.html');pg.wait_for_timeout(200)
    pg.evaluate("s=>{const S=JSON.parse(s);__V.setS(S)}",F['pantanal'])
    pg.evaluate("location.hash='viagens'");pg.wait_for_timeout(200)
    ok('excluir separado do cartão',pg.locator('#app [data-act=delTripId]').count()==0 and pg.locator('[data-act=delPick] svg').count()>=1)
    pg.screenshot(path='/tmp/s_home.png')
    pg.evaluate("location.hash='plano'");pg.wait_for_timeout(300)
    n=pg.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);let k=t.dias.findIndex(d=>d.paradas.length>2);return k}")
    for i in range(n): 
        pg.evaluate(f"document.querySelectorAll('.days button, [data-act=day]')[{n}]?.click()")
    pg.wait_for_timeout(200)
    pg.locator('[data-act=dest]').first.click() if pg.locator('[data-act=dest]').count() else None
    pg.wait_for_timeout(300)
    ok('janela destino aberta','Destino' in pg.inner_text('#shT'),pg.inner_text('#shT') if pg.locator('#shT').count() else '')
    ok('sem a lista de todos os trechos na janela',pg.locator('#dLegs').count()==0)
    ok('pernoite como bloco que abre',pg.locator('#hospDet').count()==1)
    pg.screenshot(path='/tmp/s_dest.png')
    ok('lixeira no rodapé',pg.locator('.sfoot [data-act=sheetDel] svg').count()==1)
    pg.screenshot(path='/tmp/s_legs.png')
    ok('sem erros',not errs,errs)
    b.close()
bad=[r for r in R if not r[1]]
print(f'{len(R)-len(bad)}/{len(R)} ok' if not bad else '\n'.join('FALHOU: '+r[0]+' -> '+str(r[2]) for r in bad))
