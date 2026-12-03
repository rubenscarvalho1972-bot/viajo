from playwright.sync_api import sync_playwright
import json
R=[]
def ok(n,c,i=''):R.append((n,bool(c),i))
bk=open('/mnt/user-data/uploads/aa78ab2a-attachment.txt').read().strip()
def hdr():return {'Access-Control-Allow-Origin':'*','Content-Type':'application/json'}
def photon(route):
    route.fulfill(status=200,headers=hdr(),body=json.dumps({'features':[{'geometry':{'type':'Point','coordinates':[0,0]},'properties':{'city':'Cascavel','state':'Paraná'}}]}))
def osrm(route):
    u=route.request.url;co=u.split('/driving/')[1].split('?')[0].split(';');a=list(map(float,co[0].split(',')));b=list(map(float,co[1].split(',')))
    r={'distance':607000,'duration':32340,'geometry':{'type':'LineString','coordinates':[[a[0]+(b[0]-a[0])*i/20,a[1]+(b[1]-a[1])*i/20] for i in range(21)]}}
    route.fulfill(status=200,headers=hdr(),body=json.dumps({'code':'Ok','routes':[r]}))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':844});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/fonts.googleapis.com/**',lambda r:r.abort());pg.route('https://photon.komoot.io/**',photon);pg.route('https://routing.openstreetmap.de/**',osrm)
    U='file:///home/claude/app/index.html';W=lambda ms=250:pg.wait_for_timeout(ms)
    pg.goto(U);W()
    txt=pg.inner_text('#app')
    ok('tela inicial vazia mostra Perfil, Backup e Manual',('Perfil' in txt) and ('Backup' in txt) and ('Manual' in txt) and ('Tema' not in txt))
    ok('versão saiu do topo da tela inicial','versão 0.9' not in txt)
    ok('sem a dica repetida de cadastrar carro e casa','cadastre o carro e o endereço de casa' not in txt)
    pg.click('#app .empty [data-act=backup]');W();pg.click('#sheet details summary');pg.fill('#bkIn',bk);pg.click('[data-act=bkPaste]');W();pg.click('[data-act=sheetOk]');W(400)
    s=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))
    ok('restaurar backup sem criar viagem',s['trips'][0]['nome']=='Pantanal 2027')
    pg.goto(U+'#plano');W(300)
    ok('sem botão estimar (automático)',pg.locator('[data-act=estAll]').count()==0)
    W(9000)
    s=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));locs=[x['local'] for x in s['trips'][0]['dias'][0]['paradas']]
    ok('paradas antigas recebem a cidade estimada',sum(1 for l in locs if l.startswith('Perto de'))==3,locs)
    tx=pg.inner_text('#app');ok('estimadas mostram perto de',tx.count('perto de')>=3,tx[:800])
    ok('sem logo no topo do Plano',pg.evaluate("!document.querySelector('.hd svg')||!document.querySelector('.hd svg').innerHTML.includes('rotate(35')"))
    pg.goto(U+'#viagens');W(300)
    ok('logo 5.3 no topo da tela inicial',pg.evaluate("document.querySelector('.hd svg').innerHTML.includes('rotate(35')"))
    ok('sem erros',not errs,errs)
    b.close()
fails=[r for r in R if not r[1]]
print(f'{len(R)-len(fails)}/{len(R)} ok')
for f in fails:print('FALHOU:',f[0],'->',str(f[2])[:300])
