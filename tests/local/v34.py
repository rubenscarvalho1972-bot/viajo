# Perfil › Minha checklist (lista padrão) e arrastar segurando a linha
import json, datetime, copy
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
U='file:///home/claude/app/index.html'
s=json.load(open('/home/claude/viajo-repo/tests/local/v33_estado.json'))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':900});e=[];pg.on('pageerror',lambda x:e.append(str(x)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    W=lambda ms=350:pg.wait_for_timeout(ms);st=lambda:json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))
    def load(x,h):
        pg.goto(U);pg.evaluate("v=>localStorage.setItem('viajo.v1',v)",json.dumps(x));pg.goto(U+'#'+h);pg.reload();W(500)
    load(s,'perfil')
    ok('Perfil mostra Minha checklist','Minha checklist' in pg.inner_text('#app') and '5 grupos · 26 itens' in pg.inner_text('#app'))
    pg.click('a[href="#minhack"]');W()
    ok('abre a lista padrão em edição',pg.locator('[data-cki]').count()==26 and 'Lista padrão das novas viagens' in pg.inner_text('#app'))
    ok('sem Desmarcar tudo nem contagem',pg.locator('[data-act=ckClear]').count()==0)
    pg.locator('[data-cki]').first.fill('CNH digital');W()
    ok('renomear item muda a lista padrão',st()['ckModel'][0]['itens'][0]['t']=='CNH digital')
    gid=st()['ckModel'][0]['id'];pg.fill(f'#ckNew_{gid}','Passaporte');pg.click(f'[data-act=ckAddI][data-g="{gid}"]');W()
    ok('incluir item na lista padrão',st()['ckModel'][0]['itens'][-1]['t']=='Passaporte' and 'ok' not in st()['ckModel'][0]['itens'][-1])
    pg.fill('#ckNewG','Pet');pg.click('[data-act=ckAddG]');W()
    ok('criar grupo na lista padrão',st()['ckModel'][-1]['nome']=='Pet')
    t0=pg.locator('[data-cki]').nth(1);t0.click();pg.keyboard.press('End');pg.keyboard.press('Enter');W()
    ok('Enter não quebra linha no item','\n' not in st()['ckModel'][0]['itens'][1]['t'])
    # arrastar pela alça na lista padrão: 1º item para depois do 3º
    names=lambda:[i['t'] for i in st()['ckModel'][0]['itens']]
    n0=names();h=pg.locator('#ckList [data-dk=item] .hdl').first.bounding_box();tb=pg.locator('#ckList [data-dk=item]').nth(3).bounding_box()
    x=h['x']+h['width']/2;y=h['y']+h['height']/2;pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x,y+10,steps=3);pg.mouse.move(x,tb['y']+5,steps=12);W(150);pg.mouse.up();W(300)
    ok('arrastar pela alça na lista padrão',names().index(n0[0])==2,names()[:4])
    pg.click('[data-act=ckDone]');W()
    ok('✓ volta ao Perfil',pg.evaluate('location.hash')=='#perfil')
    # nova viagem usa a lista padrão nova
    load(st(),'viagens');pg.click('[data-act=newTrip]');W();pg.fill('#nNome','Nova');pg.click('#sheet [data-act=sheetOk]');W(500)
    pg.goto(U+'#checklist');W();ok('nova viagem nasce com a lista padrão','Passaporte' in pg.inner_text('#app') and 'Pet' in pg.inner_text('#app'))
    # segurar e arrastar na checklist da viagem
    load(s,'checklist')
    nm=lambda:[i['t'] for i in st()['trips'][0]['ck']['grupos'][0]['itens']]
    a0=nm();r0=pg.locator('#ckList [data-dk=item]').nth(0).bounding_box();r3=pg.locator('#ckList [data-dk=item]').nth(3).bounding_box()
    x=r0['x']+120;y=r0['y']+r0['height']/2;pg.mouse.move(x,y);pg.mouse.down();W(650);pg.mouse.move(x,y+10,steps=3);pg.mouse.move(x,r3['y']+6,steps=12);W(150);pg.mouse.up();W(400)
    a1=nm();ok('segurar e arrastar muda a ordem',a1.index(a0[0])==2,a1[:4])
    ok('arrastar não marca nem desmarca',st()['trips'][0]['ck']['grupos'][0]['itens'][a1.index(a0[0])]['ok']==s['trips'][0]['ck']['grupos'][0]['itens'][0]['ok'])
    k0=st()['trips'][0]['ck']['grupos'][0]['itens'][5]['ok'];pg.locator('#ckList [data-dk=item]').nth(5).locator('[data-act=ckTog]').click();W()
    ok('toque rápido continua marcando',st()['trips'][0]['ck']['grupos'][0]['itens'][5]['ok']!=k0)
    # segurar o título move o grupo
    g0=[g['nome'] for g in st()['trips'][0]['ck']['grupos']]
    hb=pg.locator('#ckList [data-dk=grp]').nth(1).locator(':scope > .row b').bounding_box()
    x=hb['x']+10;y=hb['y']+hb['height']/2;pg.mouse.move(x,y);pg.mouse.down();W(650);pg.mouse.move(x,y-10,steps=3);pg.mouse.move(x,60,steps=10);W(1500)
    tb=pg.locator('#ckList > [data-dk=grp]:not(.drg)').first.bounding_box();pg.mouse.move(x,tb['y']+8,steps=6);W(150);pg.mouse.up();W(300)
    g1=[g['nome'] for g in st()['trips'][0]['ck']['grupos']];ok('segurar o título move o grupo',g1[0]=='Carro',g1)
    ok('sem erros de JS',not e,e)
    b.close()
for n,c,x in R:print(('ok  ' if c else 'FALHOU ')+n+('' if c else '  '+str(x)[:300]))
print(f"{sum(c for _,c,_ in R)}/{len(R)} ok")
