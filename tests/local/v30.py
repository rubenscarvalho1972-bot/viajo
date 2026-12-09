# Nome × Onde fica na parada; linha de confirmação; lugar fora do caminho
import json,re
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
F=json.load(open('/home/claude/viajo-repo/tests/emulador/fixtures.json'));S=F['caso_sitio_hora']
U='file:///home/claude/app/index.html'
_s=json.loads(S);_d=_s['trips'][0]['dias'][7]
_d['paradas'][0]['geo']={'lat':-16.25,'lon':-56.62,'label':'Poconé'}
for _i,_q in enumerate(_d['paradas']):
    if _i>1 and not _q.get('geo'):_q['geo']={'lat':-16.6,'lon':-56.7,'label':'Pantanal'}
S=json.dumps(_s)
FAR={'features':[{'geometry':{'coordinates':[-52.2,-3.2]},'properties':{'name':'Sítio','city':'Altamira','state':'Pará','countrycode':'BR'}}]}
NEAR={'features':[{'geometry':{'coordinates':[-56.62,-16.25]},'properties':{'name':'Poconé','city':'Poconé','state':'Mato Grosso','countrycode':'BR'}}]}
def route(r):
    u=r.request.url
    if 'photon' in u or '/api?' in u or 'reverse' in u:
        if 'reverse' in u:return r.fulfill(status=200,content_type='application/json',body=json.dumps(NEAR))
        return r.fulfill(status=200,content_type='application/json',body=json.dumps(FAR if 'S%C3%ADtio' in u or 'Sítio' in u else NEAR))
    if u.startswith('http'):return r.abort()
    r.continue_()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':1900});e=[];pg.on('pageerror',lambda q:e.append(str(q)))
    pg.route('**/*',route)
    pg.goto(U);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",S);pg.reload();pg.wait_for_timeout(300);pg.goto(U+'#plano');pg.wait_for_timeout(400)
    pg.evaluate("()=>[...document.querySelectorAll('[data-act=day]')][7].click()");pg.wait_for_timeout(300)
    # o dia 8 precisa de pontos: anterior e seguinte com geo
    op=lambda:(pg.evaluate("()=>[...document.querySelectorAll('#app [data-act=editStop]')].find(e=>/Sítio/.test(e.textContent)).click()"),pg.wait_for_timeout(1500))
    op()
    ok('dois campos',pg.locator('#sNome').count()==1 and pg.locator('#sLocal').count()==1)
    ok('nome preenchido',pg.input_value('#sNome')=='Sítio')
    c=pg.inner_text('#geoConf');ok('pelo nome: fora do caminho, em vermelho',('fora do caminho' in c) and pg.locator('#geoConf .gconf.bad').count()==1,c)
    ok('pelo nome não trava salvar',pg.evaluate("()=>document.querySelector('#geoConf').dataset.far")=='',)
    pg.locator('#sheet').screenshot(path='/tmp/cmp11/t_nome_longe.png')
    g0=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))['trips'][0]['dias'][7]['paradas'][0]['geo'];CO=f"{g0['lat']-0.1:.4f}, {g0['lon']:.4f}";print('prev',g0)
    pg.fill('#sLocal',CO);pg.wait_for_timeout(1200)
    c=pg.inner_text('#geoConf');ok('coordenadas mostram cidade e km',('Poconé' in c) and 'km em linha reta' in c and 'pelas coordenadas' in c,c)
    pg.locator('#sheet').screenshot(path='/tmp/cmp11/t_coord.png')
    pg.fill('#sNome','Sítio do Zé');pg.click('.sfoot [data-act=sheetOk]');pg.wait_for_timeout(500)
    st=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));q=[x for x in st['trips'][0]['dias'][7]['paradas'] if x['id']=='s1'][0]
    ok('salvou nome, lugar e ponto',q['local']=='Sítio do Zé' and q.get('addr')==CO and abs(q['geo']['lat']-(g0['lat']-0.1))<1e-3,q)
    ok('plano mostra o nome','Sítio do Zé' in pg.inner_text('.daycard'))
    # reabrir: linha volta com o ponto salvo
    pg.evaluate("()=>[...document.querySelectorAll('#app [data-act=editStop]')].find(e=>/Sítio do Zé/.test(e.textContent)).click()");pg.wait_for_timeout(1200)
    ok('reabre com o ponto','Poconé' in pg.inner_text('#geoConf'),pg.inner_text('#geoConf'))
    # lugar longe escolhido em Onde fica trava o salvar
    pg.fill('#sLocal','Sítio');pg.wait_for_timeout(1500)
    if pg.locator('#geoList button').count():pg.click('#geoList button');pg.wait_for_timeout(600)
    c=pg.inner_text('#geoConf');ok('onde fica longe = vermelho',pg.locator('#geoConf .gconf.bad').count()==1,c)
    pg.locator('#sheet').screenshot(path='/tmp/cmp11/t_onde_longe.png')
    pg.click('.sfoot [data-act=sheetOk]');pg.wait_for_timeout(400)
    ok('não salvou lugar longe',pg.locator('#ov.show').count()==1)
    st=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));q=[x for x in st['trips'][0]['dias'][7]['paradas'] if x['id']=='s1'][0]
    ok('ponto antigo mantido',abs(q['geo']['lat']-(g0['lat']-0.1))<1e-3,q.get('geo'))
    # Recalcular com lugar longe não muda o trecho
    km0=pg.input_value('#sKm') if pg.locator('#sKm').count() else ''
    if pg.locator('[data-act=geoRoute]').count():
        pg.evaluate("()=>document.querySelector('[data-act=geoRoute]').click()");pg.wait_for_timeout(1200)
        ok('recalcular avisa fora do caminho','fora do caminho' in pg.inner_text('#sheet'))
        ok('km mantido',pg.input_value('#sKm')==km0)
    pg.evaluate("()=>closeSheet()") if False else None
    pg.keyboard.press('Escape');pg.wait_for_timeout(300);pg.keyboard.press('Escape');pg.wait_for_timeout(300)
    # pernoite: Onde fica com linha de confirmação
    pg.evaluate("()=>[...document.querySelectorAll('[data-act=day]')][2].click()");pg.wait_for_timeout(300)
    for _ in range(120):
        if not pg.evaluate('()=>!!document.documentElement.dataset.calc'):break
        pg.wait_for_timeout(250)
    pg.evaluate("()=>{const b=document.querySelector('#app [data-act=dest],#app [data-act=destMode]');b.click()}");pg.wait_for_timeout(800)
    if not pg.evaluate("document.getElementById('hospDet')?.open"):pg.click('#hospDet summary');pg.wait_for_timeout(150)
    ok('pernoite com Endereço','Endereço' in pg.inner_html('#sheet'))
    g3=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))['trips'][0]['dias'][2]['paradas'][-1].get('geo')
    if g3:
        if not pg.locator('#hEnd').is_visible():pg.evaluate("()=>{const d=document.querySelector('#hospBox details');if(d)d.open=true}")
        pg.fill('#hEnd','-3.2, -52.2');pg.wait_for_timeout(1500)
        ok('pernoite longe = vermelho',pg.locator('#hConf .gconf.bad').count()==1,pg.inner_text('#hConf'))
        pg.click('.sfoot [data-act=sheetOk]');pg.wait_for_timeout(400);ok('não salva pernoite longe',pg.locator('#ov.show').count()==1)
        pg.fill('#hEnd',f"{g3['lat']+0.01:.4f}, {g3['lon']:.4f}");pg.wait_for_timeout(1500)
        ok('pernoite perto = normal',pg.locator('#hConf .gconf').count()==1 and pg.locator('#hConf .gconf.bad').count()==0,pg.inner_text('#hConf'))
        pg.locator('#sheet').screenshot(path='/tmp/cmp11/t_pern.png')
    else: ok('dia 3 sem ponto no pernoite',False)
    ok('sem erros',not e,e);b.close()
f=[x for x in R if not x[1]];print(f'{len(R)-len(f)}/{len(R)} ok')
for x in f:print('FALHOU',x[0],'->',str(x[2])[:300])
