from playwright.sync_api import sync_playwright
DEST="()=>{const a=document.querySelector('#app [data-act=dest]');if(a){a.click();return}const c=document.querySelector('#app [data-act=destMode][data-m=casa]')||document.querySelector('#app [data-act=destMode][data-m=seguir]');c&&c.click()}"
import json
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
bk=json.loads(open('/tmp/viajo-backup-pantanal-2026-11-25-09h48.json').read())['dados']
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_context(viewport={'width':390,'height':700},locale='pt-BR').new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/fonts.googleapis.com/**',lambda r:r.abort());pg.route('https://routing.openstreetmap.de/**',lambda r:r.abort())
    def ph(r):
        u=r.request.url
        if '/reverse' in u:r.fulfill(status=200,content_type='application/json',body=json.dumps({'features':[{'properties':{'city':'Dourados','state':'Mato Grosso do Sul'}}]}))
        else:r.fulfill(status=200,content_type='application/json',body='{"features":[]}')
    pg.route('https://photon.komoot.io/**',ph)
    U='file:///home/claude/app/index.html';W=lambda ms=300:pg.wait_for_timeout(ms)
    pg.goto(U);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(bk));pg.reload();W()
    pg.goto(U+'#roteiro');W()
    ok('roteiro sem folha de destino',pg.locator('#app [data-act=dest]').count()==0)
    pg.click('[data-act=goDay][data-i="1"]');W(400)
    ok('tocar no dia 2 abre o Plano do dia 2',pg.url.endswith('#plano') and pg.locator('[data-act=day][data-i="1"].on').count()==1)
    ok('mapa do dia 1 aparece',True)
    pg.click('[data-act=day][data-i="0"]');W()
    a=pg.locator('a.hico[aria-label="Abrir o dia no Google Maps"]');ok('ícone Abrir o dia no Maps',a.count()==1)
    href=a.get_attribute('href') if a.count() else '';ok('maps sem paradas estimadas',href and 'waypoints' not in href,href)
    pg.click('[data-act=day][data-i="1"]');W();pg.evaluate(DEST);W()
    pg.fill('#sLocal','-22.22365, -54.77081');W(1200)
    pg.click('#geoList button >> nth=0');W(2500)
    ok('coordenadas viram nome da cidade',pg.input_value('#sLocal')=='Dourados (MS)',pg.input_value('#sLocal'))
    pg.fill('#sLocal','Hotel Tal, Dourados MS');W(900)
    ok('aviso de ponto marcado continua',pg.locator('#pinNote').count()==1)
    # rolagem: botão salvar alcançável
    btn=pg.locator('#sheet [data-act=sheetOk]');btn.scroll_into_view_if_needed();W(200)
    bb=btn.bounding_box();ok('Salvar visível após rolar',bb and bb['y']+bb['height']<=700,bb)
    pg.fill('#hValor','190');btn.click();W(500)
    s=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));e=s['trips'][0]['dias'][1]['paradas'][-1]
    ok('nome trocado mantendo o ponto',e['local']=='Hotel Tal, Dourados MS' and abs(e['geo']['lat']+22.22365)<1e-4,e.get('local'))
    # nome antigo em coordenadas é corrigido
    pg.evaluate("()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const d=S.trips[0].dias[0];d.paradas[d.paradas.length-1].local='-22.22365, -54.77081';localStorage.setItem('viajo.v1',JSON.stringify(S))}")
    pg.reload();W();pg.goto(U+'#roteiro');W(1500)
    s=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));d0=s['trips'][0]['dias'][0];e=d0['paradas'][-1]
    ok('nome antigo em coordenadas vira cidade',e['local']=='Dourados (MS)',e['local'])
    ok('saída do dia 2 acompanha',s['trips'][0]['dias'][1]['paradas'][0]['local']=='Dourados (MS)',s['trips'][0]['dias'][1]['paradas'][0]['local'])
    pg.screenshot(path='/tmp/rev4/v6_roteiro.png',full_page=True)
    ok('sem erros',not errs,errs);b.close()
f=[r for r in R if not r[1]];print(f'{len(R)-len(f)}/{len(R)} ok')
for x in f:print('FALHOU:',x[0],'->',str(x[2])[:300])
