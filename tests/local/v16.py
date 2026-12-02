import json
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
F=json.load(open('/home/claude/viajo-repo/tests/emulador/fixtures.json'))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':400,'height':860});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto('file:///tmp/test.html');pg.wait_for_timeout(200)
    pg.evaluate("s=>{const S=JSON.parse(s);const t=S.trips.find(x=>x.id===S.cur)||S.trips[0];const d=t.dias[0];d.paradas[1].trecho=Object.assign({},d.paradas[1].trecho,{terreno:'trilha',km:30});d.paradas[2].trecho=Object.assign({},d.paradas[2].trecho,{terreno:'estrada',km:50});__V.setS(S)}",F['pantanal'])
    pg.evaluate("location.hash='plano'");pg.wait_for_timeout(300)
    ids=pg.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);return t.dias[0].paradas.map(p=>p.id)}")
    ok('sem Maps no trecho de trilha',pg.locator(f'a.maps[data-id="{ids[1]}"]').count()==0)
    pg.evaluate(f"__V.legSheet?1:0")
    pg.locator(f'[data-act=leg][data-id="{ids[1]}"]').click();pg.wait_for_timeout(200)
    pg.locator(f'[data-act=legOne][data-id="{ids[1]}"]').click();pg.wait_for_timeout(300)
    ok('janela trecho: Maps escondido',not pg.locator('#mapsBtn').is_visible())
    ok('janela trecho: aviso visível',pg.locator('#geoOff').is_visible())
    pg.locator('#sheet .chips[data-name=sTer] button[data-v=estrada]').click();pg.wait_for_timeout(150)
    ok('troca p/ estrada: Maps volta',pg.locator('#mapsBtn').is_visible() and not pg.locator('#geoOff').is_visible())
    ok('sem erros',not errs,errs)
    b.close()
bad=[r for r in R if not r[1]]
print(f'{len(R)-len(bad)}/{len(R)} ok' if not bad else '\n'.join('FALHOU: '+r[0]+' -> '+str(r[2]) for r in bad))
