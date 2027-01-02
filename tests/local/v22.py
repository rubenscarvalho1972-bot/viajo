import json
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
B=json.load(open('/mnt/user-data/uploads/a744a845-viajo-backup-2026-12-01-10h46.json'))['dados']
U='file:///home/claude/app/index.html'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':360,'height':780});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    W=lambda ms=300:pg.wait_for_timeout(ms);st=lambda:json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))
    pg.goto(U);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(B));pg.reload();W()
    ok('cartões com › e sem lixeira',pg.locator('#app .tchev').count()==2 and pg.locator('#app [data-act=delTripId]').count()==0)
    pg.click('[data-act=delPick]');W();ok('lista de viagens para excluir',pg.locator('#sheet [data-act=delTripId]').count()==2)
    pg.locator('#sheet [data-act=delTripId]').nth(1).click();W(400)
    tx=pg.inner_text('#sheet');ok('texto "será apagada"','será apagada' in tx,tx)
    bg=pg.evaluate("getComputedStyle(document.querySelector('.sfoot [data-act=sheetOk]')).backgroundColor");ok('botão excluir vermelho',bg=='rgb(255, 69, 58)',bg)
    ok('cancelar só ícone',pg.inner_text('.sfoot [data-act=close]').strip()=='' and pg.get_attribute('.sfoot [data-act=close]','aria-label')=='Cancelar')
    pg.click('.sfoot [data-act=sheetOk]');W();ok('viagem excluída',len(st()['trips'])==1 and st()['trips'][0]['nome']=='Férias 2027')
    pg.goto(U+'#plano');W();pg.evaluate("()=>[...document.querySelectorAll('[data-act=day]')][11].click()");W()
    fs=pg.evaluate("()=>[...document.querySelectorAll('.daycard button.row')].filter(b=>/autonomia|Dia longo/.test(b.textContent)).map(b=>getComputedStyle(b).fontSize)")
    dl=pg.evaluate("()=>{const e=[...document.querySelectorAll('.daycard .up, .daycard .warn')].find(x=>/Dia longo/.test(x.textContent));return e?getComputedStyle(e).fontSize:''}")
    ok('avisos do dia mesmo tamanho',fs and all(x=='14px' for x in fs) and dl=='14px',(fs,dl))
    # 01/01/2027: dados antigos com horários velhos podem ser reajustados na abertura — espera o dia ficar livre
    for _ in range(30):
        pg.locator('[data-act=editStop]').nth(1).click();W()
        if pg.locator('#ov.show').count():break
        W(1000)
    ok('janela: ✓ só ícone',pg.inner_text('.sfoot [data-act=sheetOk]').strip()=='' and pg.get_attribute('.sfoot [data-act=sheetOk]','aria-label')=='Salvar')
    r=pg.evaluate("getComputedStyle(document.querySelector('#sheet .chips button')).borderRadius");ok('escolha no padrão dos dias (cantos 12)',r=='12px',r)
    pg.click('.sfoot [data-act=close]');W(300)
    pg.click('[data-act=falta]');W()
    c=pg.evaluate("()=>[...document.querySelectorAll('#sheet button.row')].filter(b=>/Definir o destino/.test(b.textContent)).map(b=>getComputedStyle(b).color)")
    ok('Definir destino em amarelo',c and all(x=='rgb(245, 178, 21)' for x in c),c)
    pg.click('.sfoot [data-act=close]');W()
    pg.goto(U+'#viagens');W();pg.evaluate("localStorage.clear()");pg.reload();W();pg.click('[data-act=sample]');W(400);pg.goto(U+'#viagens');W()
    pg.click('[data-act=delPick]');W();ok('exemplo usa remoção própria',pg.locator('#sheet [data-act=delSample]').count()==1)
    ok('sem erros',not errs,errs);b.close()
f=[x for x in R if not x[1]];print(f'{len(R)-len(f)}/{len(R)} ok')
for x in f:print('FALHOU',x[0],'->',str(x[2])[:300])
