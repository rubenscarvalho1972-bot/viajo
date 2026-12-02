from playwright.sync_api import sync_playwright
import json
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
bk=json.load(open('/home/claude/viajo-backup-expedicao-pantanal-2027-v095.json'))['dados']
U='file:///home/claude/app/index.html'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':844});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    W=lambda ms=300:pg.wait_for_timeout(ms);st=lambda:json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))
    pg.goto(U);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(bk));pg.reload();W()
    # salvar Dados da viagem não apaga pedágios
    pg.goto(U+'#config');W();pg.click('[data-act=saveCfg]');W()
    t=st()['trips'][0];ok('salvar Dados mantém pedágios',t['dias'][1].get('ped')==74.9 and t['dias'][5].get('cafeV')==0,[d.get('ped') for d in t['dias']])
    ok('galões salvos em Dados',t.get('galoes')==75)
    # dia 4 compras
    pg.goto(U+'#plano');W();pg.click('[data-act=day][data-i="3"]');W()
    tx=pg.inner_text('#app');ok('compras aparece no dia livre','Compras\nSupermercado' in tx,tx[:600])
    ok('dia livre sem pendência de km','pendência' not in tx)
    pg.click('[data-act=day][data-i="4"]');W();tx=pg.inner_text('#app');pass
    # formulário: chip galões
    pg.click('#app [data-act=editStop] >> text=Poconé');W();ok('chip encher galões no formulário',pg.locator('[data-name=sGal] button.on').count()==1);pg.click('[data-act=close]');W()
    # Viagens: excluir no cartão
    pg.goto(U+'#viagens');W();ok('cartão sem lixeira; Excluir viagem separado',pg.locator('#app [data-act=delTripId]').count()==0 and pg.locator('[data-act=delPick]').count()==1)
    pg.click('[data-act=delPick]');W();pg.click('#sheet [data-act=delTripId]');W();ok('confirmação antes de excluir',pg.locator('#sheet').is_visible());pg.click('[data-act=close]');W()
    ok('viagem continua após cancelar',len(st()['trips'])==1)
    # autonomia: tirar o abastecimento de Poconé gera pendência
    pg.evaluate("()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips[0];t.galoes=0;localStorage.setItem('viajo.v1',JSON.stringify(S))}");pg.reload();W()
    pg.goto(U+'#roteiro');W();tx=pg.inner_text('#app');ok('sem galões: aviso de autonomia vira pendência','pendência' in tx,tx[-900:])
    # Diário: navegar (viagem de exemplo em andamento)
    pg.evaluate("localStorage.clear()");pg.goto(U+'#viagens');pg.reload();W();pg.click('[data-act=sample]');W(400);pg.goto(U+'#diario');W()
    ok('botão Navegar no Diário',pg.locator('a:has-text("Navegar até")').count()==1,pg.inner_text('#app')[:500])
    ok('sem erros',not errs,errs);b.close()
f=[x for x in R if not x[1]];print(f'{len(R)-len(f)}/{len(R)} ok')
for x in f:print('FALHOU',x[0],'->',str(x[2])[:400])
