import json
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
B=json.load(open('/mnt/user-data/uploads/a744a845-viajo-backup-2026-12-01-10h46.json'))['dados']
U='file:///home/claude/app/index.html'
def net(r):
    u=r.request.url
    if 'photon' in u and '/reverse' in u: return r.fulfill(status=200,content_type='application/json',body=json.dumps({'features':[{'properties':{'city':'Florianópolis','state':'Santa Catarina'}}]}))
    if 'photon' in u: return r.fulfill(status=200,content_type='application/json',body=json.dumps({'features':[{'geometry':{'coordinates':[-48.55,-27.59]},'properties':{'name':'Rua das Palmeiras','city':'Florianópolis','state':'Santa Catarina','country':'Brasil','countrycode':'BR'}}]}))
    if 'routing' in u: return r.fulfill(status=200,content_type='application/json',body=json.dumps({'code':'Ok','routes':[{'distance':120000,'duration':5400,'legs':[]}]}))
    if u.startswith('http'): return r.abort()
    return r.continue_()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':360,'height':780});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/*',net);W=lambda ms=300:pg.wait_for_timeout(ms)
    pg.goto(U);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(B));pg.reload();W()
    pg.goto(U+'#plano');W();pg.evaluate("()=>[...document.querySelectorAll('[data-act=day]')][15].click()");W()
    pg.click('[data-act=destMode][data-m=seguir]');W(400)
    ok('cidade vazia',pg.input_value('#sLocal')=='')
    pg.fill('#hEnd','Rua das Palmeiras, 50 Florianópolis SC')
    pg.locator('button:has-text("Recalcular")').first.click();W(5000)
    msg=pg.inner_text('#geoMsg');ok('rota calculada pelo endereço','Calculado pelo mapa' in msg,msg)
    ok('cidade preenchida pelo endereço',pg.input_value('#sLocal').startswith('Florianópolis'),pg.input_value('#sLocal'))
    ok('km preenchido',pg.input_value('#sKm')!='',pg.input_value('#sKm'))
    pg.fill('#sLocal','');pg.fill('#hEnd','');pg.locator('button:has-text("Recalcular")').first.click();W(500)
    msg=pg.inner_text('#geoMsg');ok('mensagem clara sem cidade e endereço','cidade onde vocês dormem' in msg,msg)
    ok('sem erros',not errs,errs);b.close()
f=[x for x in R if not x[1]];print(f'{len(R)-len(f)}/{len(R)} ok')
for x in f:print('FALHOU',x[0],'->',str(x[2])[:300])
