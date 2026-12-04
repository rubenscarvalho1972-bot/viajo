from playwright.sync_api import sync_playwright
import json
R=[]
def ok(n,c,i=''):R.append((n,bool(c),i))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':390,'height':844},has_touch=True);pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
    U='file:///home/claude/app/index.html';W=lambda ms=200:pg.wait_for_timeout(ms)
    st=lambda:json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))
    pg.goto(U);W();pg.click('[data-act=newTrip]');pg.fill('#nNome','CK');pg.click('[data-act=sheetOk]');W(400)
    pg.goto(U+'#roteiro');W();txt=pg.inner_text('#app');ok('roteiro mostra cartão da checklist','0 de 114 itens' in txt)
    pg.goto('file:///home/claude/app/index.html#roteiro');W();pg.click('a[href="#checklist"]');W()
    ok('checklist com os 12 grupos padrão',pg.locator('#ckList > [data-dk=grp]').count()==12)
    ok('grupos temáticos na lista padrão',any('Off-road' in x for x in pg.locator('#ckList b').all_inner_texts()))
    pg.click('[data-act=ckTog] >> nth=0');W();ok('marcar item com um toque',pg.locator('.ckb.on').count()==1)
    ok('contador do grupo',('1 de 10' in pg.inner_text('#ckList')))
    pg.click('[data-act=ckEdit]');W()  # alças só no Editar (0.9.31)
    ok('alça com touch-action none',pg.eval_on_selector('.hdl','e=>getComputedStyle(e).touchAction')=='none')
    def drag(src,dst_y_fn):
        h=pg.locator(src).bounding_box();x=h['x']+h['width']/2;y=h['y']+h['height']/2
        pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x,y+10,steps=3)
        ty=dst_y_fn();pg.mouse.move(x,ty,steps=12);W(150);pg.mouse.up();W(250)
    names=lambda gi:pg.evaluate(f"()=>JSON.parse(localStorage.getItem('viajo.v1')).trips[0].ck.grupos[{gi}].itens.map(i=>i.t)")
    g0=names(0)
    # arrastar 1º item de Documentos para depois do 3º
    third=pg.locator('#ckList > [data-dk=grp] >> nth=0').locator('[data-dk=item] >> nth=3').bounding_box()
    drag('#ckList > [data-dk=grp]:nth-child(1) [data-dk=item]:nth-child(1) .hdl',lambda:third['y']+5)
    g1=names(0);ok('arrastar muda a ordem dentro do grupo',g1[:3]==g0[1:3]+[g0[0]] or g1.index(g0[0])==2,(g0[:4],g1[:4]))
    # arrastar item para o grupo Carro
    car=pg.locator('#ckList > [data-dk=grp] >> nth=1').locator('[data-dk=item] >> nth=1').bounding_box()
    drag('#ckList > [data-dk=grp]:nth-child(1) [data-dk=item]:nth-child(1) .hdl',lambda:car['y']+5)
    ok('arrastar item para outro grupo',len(names(0))==9 and len(names(1))==9,(len(names(0)),len(names(1))))
    # arrastar grupo Bagagem para o topo
    hsel='#ckList > [data-dk=grp]:nth-child(3) > .row .hdl';pg.locator(hsel).scroll_into_view_if_needed();W(100)
    h=pg.locator(hsel).bounding_box();x=h['x']+h['width']/2;y=h['y']+h['height']/2
    pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x,y-10,steps=3);pg.mouse.move(x,60,steps=10);W(1500)
    tb=pg.locator('#ckList > [data-dk=grp]:not(.drg) >> nth=0').bounding_box();pg.mouse.move(x,tb['y']+8,steps=6);W(150);pg.mouse.up();W(250)
    gs=pg.evaluate("()=>JSON.parse(localStorage.getItem('viajo.v1')).trips[0].ck.grupos.map(g=>g.nome)");ok('arrastar grupo muda a ordem dos grupos',gs[0]=='Carro – Revisão',gs)
    # editar
    pg.fill('#ckNewG','Audiovisual');pg.click('[data-act=ckAddG]');W()
    gid=pg.evaluate("()=>JSON.parse(localStorage.getItem('viajo.v1')).trips[0].ck.grupos.at(-1).id")
    pg.fill(f'#ckNew_{gid}','Câmera');pg.keyboard.press('Enter');W();pg.fill(f'#ckNew_{gid}','Baterias');pg.keyboard.press('Enter');W()
    g=pg.evaluate("()=>JSON.parse(localStorage.getItem('viajo.v1')).trips[0].ck.grupos.at(-1)")
    ok('criar grupo e itens (Enter adiciona)',g['nome']=='Audiovisual' and [i['t'] for i in g['itens']]==['Câmera','Baterias'],g)
    first_inp=pg.locator('[data-cki]').first;first_inp.fill('Roupas de frio');W()
    ok('renomear item',st()['trips'][0]['ck']['grupos'][0]['itens'][0]['t']=='Roupas de frio')
    n0=len(st()['trips'][0]['ck']['grupos'][0]['itens']);pg.click('[data-act=ckDelI] >> nth=0');W();ok('apagar item',len(st()['trips'][0]['ck']['grupos'][0]['itens'])==n0-1)
    pg.click('[data-act=ckEdit]');W()
    pg.click('[data-act=ckSaveModel]');W()
    ok('salvar como minha lista',[x['nome'] for x in st()['ckModel']][-1]=='Audiovisual')
    pg.click('[data-act=ckClear]');W();pg.click('[data-act=sheetOk]');W()
    ok('desmarcar tudo',pg.locator('.ckb.on').count()==0)
    pg.goto(U+'#viagens');W();pg.click('[data-act=newTrip]');pg.fill('#nNome','CK2');pg.click('[data-act=sheetOk]');W(400)
    pg.goto(U+'#checklist');W();ok('nova viagem usa a minha lista',('Audiovisual' in pg.inner_text('#ckList')) and pg.locator('.ckb.on').count()==0)
    ov=pg.evaluate("()=>document.documentElement.scrollWidth>innerWidth+1");ok('checklist sem rolagem lateral',not ov)
    pg.click('[data-act=ckEdit]');W();ov=pg.evaluate("()=>document.documentElement.scrollWidth>innerWidth+1");ok('edição sem rolagem lateral',not ov)
    pg.screenshot(path='/tmp/s_ck_edit.png',full_page=True);pg.click('[data-act=ckEdit]');W();pg.screenshot(path='/tmp/s_ck.png',full_page=True)
    ok('sem erros',not errs,errs)
    b.close()
fails=[r for r in R if not r[1]]
print(f'{len(R)-len(fails)}/{len(R)} ok')
for f in fails:print('FALHOU:',f[0],'->',str(f[2])[:400])
