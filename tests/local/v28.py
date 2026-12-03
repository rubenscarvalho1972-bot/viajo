import json,re,math
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
B=json.load(open('/mnt/user-data/uploads/a744a845-viajo-backup-2026-12-01-10h46.json'))['dados']
def net(r):
    u=r.request.url
    if 'photon' in u and '/reverse' not in u:return r.fulfill(status=200,content_type='application/json',body=json.dumps({'features':[{'geometry':{'coordinates':[-39.0,-17.0]},'properties':{'name':'Sítio','state':'Pernambuco','countrycode':'BR'}}]}))
    if 'routing' in u:return r.fulfill(status=200,content_type='application/json',body=json.dumps({'code':'Ok','routes':[{'distance':2585000,'duration':161460}]}))
    if u.startswith('http'):return r.abort()
    return r.continue_()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':360,'height':780});e=[];pg.on('pageerror',lambda x:e.append(str(x)));pg.route('**/*',net)
    U='file:///home/claude/app/index.html';pg.goto(U);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(B));pg.reload();pg.wait_for_timeout(300)
    pg.evaluate("()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>/Pantanal/.test(x.nome));S.cur=t.id;const d=t.dias[7];const p0=d.paradas[0];d.paradas.splice(1,0,{id:'sit1',tipo:'refeicao',hora:'12:00',local:'Sítio',custo:0,nota:'',trecho:{km:20,min:240,terreno:'offroad'}});localStorage.setItem('viajo.v1',JSON.stringify(S))}")
    pg.reload();pg.wait_for_timeout(300);pg.goto(U+'#plano');pg.wait_for_timeout(300)
    pg.evaluate("()=>[...document.querySelectorAll('[data-act=day]')][7].click()");pg.wait_for_timeout(300)
    pg.locator('.stop[data-act]').nth(1).click();pg.wait_for_timeout(400)
    if pg.locator('#trFold').count() and not pg.evaluate("document.getElementById('trFold').open"):pg.click('#trFold summary');pg.wait_for_timeout(100)
    pg.click('#sheet [data-act=trEdit]');pg.wait_for_timeout(100)
    pg.fill('#sLocal','Sítio');pg.click('#sheet .chips[data-name=sTer] button[data-v=estrada]');pg.wait_for_timeout(100);pg.click('#sheet button:has-text("Recalcular")');pg.wait_for_timeout(1500)
    msg=pg.inner_text('#geoMsg');km=pg.input_value('#sKm')
    ok('recusa rota absurda e não troca o km',('longe demais' in msg or 'fora do caminho' in msg) and km=='20',(msg,km))
    col=pg.evaluate("()=>{const t=[...document.querySelectorAll('.tag')].find(x=>/Off-road/.test(x.textContent));return t?getComputedStyle(t).color:''}")
    ok('terreno sem vermelho',col and col!='rgb(255, 69, 58)',col)
    ok('sem erros',not e,e);b.close()
f=[x for x in R if not x[1]];print(f'{len(R)-len(f)}/{len(R)} ok')
for x in f:print('FALHOU',x[0],'->',str(x[2])[:300])
