# Saindo do acampamento: cartão no Diário só depois de Camping/Selvagem, marcações por manhã, não trava o Saí; checklist da viagem no Diário durante a viagem
import json,copy
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
U='file:///home/claude/app/index.html'
base=json.load(open('/home/claude/viajo-repo/tests/local/v36_estado.json'))
def com(tipo):
    s=copy.deepcopy(base)
    for p in s['trips'][0]['dias'][0]['paradas']:
        if p['tipo']=='hospedagem':p['hosp']['tipo']=tipo
    return s
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':900});e=[];pg.on('pageerror',lambda x:e.append(str(x)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.add_init_script("{const T=new Date('2027-01-15T06:40:00-03:00').getTime(),f=Date.now,o=T-f();Date.now=()=>f()+o;const _D=Date;Date=class extends _D{constructor(...a){if(a.length)super(...a);else super(_D.now())}static now(){return _D.now()}}}")
    W=lambda ms=350:pg.wait_for_timeout(ms);st=lambda:json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))
    def load(x,h):
        pg.goto(U);pg.evaluate("v=>localStorage.setItem('viajo.v1',v)",json.dumps(x));pg.goto(U+'#'+h);pg.reload();W(500)
    load(com('hotel'),'diario');ok('depois de hotel não aparece',pg.locator('[data-act=acOpen]').count()==0)
    load(com('selvagem'),'diario');ok('depois de Selvagem aparece','Saindo do acampamento' in pg.inner_text('#app') and '0 de 13' in pg.inner_text('#app'))
    load(com('camping'),'diario');ok('depois de Camping aparece',pg.locator('[data-act=acOpen]').count()==1)
    y1=pg.locator('[data-act=acOpen]').bounding_box()['y'];y2=pg.locator('#app [data-act=go]').first.bounding_box()['y'] if pg.locator('#app [data-act=go]').count() else 9999
    pg.click('[data-act=acOpen]');W()
    ok('abre a lista','Saindo do acampamento' in pg.inner_text('#shT') and pg.locator('#sheet [data-act=acTog]').count()==13)
    pg.locator('#sheet [data-act=acTog]').nth(0).click();W();pg.locator('#sheet [data-act=acTog]').nth(3).click();W()
    ok('marca sem fechar a janela',pg.locator('#ov.show').count()==1 and pg.locator('#sheet .ckb.on').count()==2)
    pg.click('#sheet button[data-act=close]');W()
    ok('cartão mostra a conta','2 de 13' in pg.inner_text('#app'))
    d=st()['trips'][0];did=d['dias'][1]['id'];ok('marcações guardadas por dia',len(d['acOk'][did])==2)
    # saí sem conferir: segue normal e o cartão some
    pg.click('#app [data-act=regNext]');W(600)
    if pg.locator('#ov.show').count():
        h=pg.locator('#sheet input[id*=Hod], #sheet input[id*=hod]')
        if h.count():h.first.fill('48420')
        pg.click('#sheet [data-act=sheetOk]');W(600)
        for _ in range(2):
            if pg.locator('#ov.show').count():pg.click('#sheet [data-act=sheetOk]');W(600)
    ok('Saí não é travado e o cartão some',pg.locator('[data-act=acOpen]').count()==0 and sum(1 for r in st()['trips'][0]['regs'] if r['tipo']=='saida')==4,pg.inner_text('#app')[:200])
    ok('checklist da viagem no fim do Diário durante a viagem',pg.locator('#app a[href="#checklist"]').count()==1)
    # Perfil e edição
    load(com('camping'),'perfil');ok('Perfil mostra a lista do acampamento','Saindo do acampamento' in pg.inner_text('#app') and '13 itens' in pg.inner_text('#app'))
    pg.click('a[href="#minhacamp"]');W()
    ok('editor sem apagar o grupo',pg.locator('[data-act=ckDelG]').count()==0 and pg.locator('[data-cki]').count()==13)
    pg.fill('#ckNew_ac','Tirar o lixo da fogueira');pg.click('[data-act=ckAddI][data-g="ac"]');W()
    ok('incluir item na lista do acampamento',st()['ckAc']['itens'][-1]['t']=='Tirar o lixo da fogueira')
    pg.click('[data-act=ckDelI] >> nth=0');W();ok('apagar item com a lixeira',len(st()['ckAc']['itens'])==13)
    pg.click('[data-act=ckDone]');W();ok('✓ volta ao Perfil',pg.evaluate('location.hash')=='#perfil')
    ok('sem erros de JS',not e,e)
    b.close()
for n,c,x in R:print(('ok  ' if c else 'FALHOU ')+n+('' if c else '  '+str(x)[:300]))
print(f"{sum(c for _,c,_ in R)}/{len(R)} ok")
