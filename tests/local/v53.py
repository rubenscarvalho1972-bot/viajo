# 0.9.51: carro na Nova viagem, dia livre com o mesmo lugar, dica do Diário antes de iniciar
import json
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
U='file:///tmp/test.html'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':360,'height':800});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    W=lambda ms=300:pg.wait_for_timeout(ms)
    pg.goto(U);pg.evaluate("()=>localStorage.clear()");pg.reload();W(600)
    pg.locator('[data-act=newTrip]').first.click();W(500)
    st=pg.inner_text('#sheet');ok('primeira vez: pede o carro','Seu carro' in st and pg.locator('#nKml').count()==1 and pg.locator('#nTq').count()==1,st[:300])
    pg.fill('#nNome','Serra');pg.fill('#nIni','2027-05-01');pg.fill('#nFim','2027-05-03');pg.fill('#nKml','9,5');pg.fill('#nTq','55');pg.fill('#nPreco','6,49')
    pg.locator('#sheet .chips[data-name=nComb] button[data-v=Diesel]').click()
    pg.fill('#nCasa','Rua Teste, 1, Chapecó - SC');pg.click('#sheet [data-act=sheetOk]');W(800)
    S=pg.evaluate("()=>JSON.parse(localStorage.getItem('viajo.v1'))");c=S['car']
    ok('carro salvo no Perfil',c['kml']['estrada']==9.5 and c['tanque']==55 and c['comb']=='Diesel' and c['modelo']=='Meu carro',c)
    ok('outros terrenos na mesma proporção',abs(c['kml']['terra']-9*9.5/12)<0.06,c['kml'])
    pg.goto(U+'#viagens');W();pg.locator('[data-act=newTrip]').first.click();W(500)
    st=pg.inner_text('#sheet');ok('segunda vez: só a linha do carro','Carro: Meu carro · Diesel · 9,5 km/l' in st and not pg.is_visible('#nKml'),st[:400])
    pg.click('#sheet [data-act=close]');W()
    # dia livre: mesmo lugar da noite anterior
    pg.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);const d=t.dias[0];d.paradas.push({id:'h1',tipo:'hospedagem',local:'Gramado (RS)',hora:'16:00',custo:0,nota:'',geo:{lat:-29.37,lon:-50.87},trecho:{km:400,min:420,terreno:'estrada'},hosp:{tipo:'hotel',cafe:true,nome:'Pousada Teste',valor:300}});__V.render()}")
    pg.goto(U+'#plano');W();pg.evaluate("()=>{const b=[...document.querySelectorAll('[data-act=day]')][1];b.click()}");W()
    pg.click('[data-act=destMode][data-m=ficar]');W(500)
    st=pg.inner_text('#sheet');ok('dia livre: mesmo lugar, recolhido, com trocar','Mesmo lugar: Pousada Teste' in st and 'trocar' in st and not pg.evaluate("document.querySelector('#hospDet').open"),st[:300])
    pg.click('#sheet [data-act=sheetOk]');W(500)
    S=pg.evaluate("()=>JSON.parse(localStorage.getItem('viajo.v1'))");t=[x for x in S['trips'] if x['id']==S['cur']][0];e=t['dias'][1]['paradas'][-1]
    ok('dia livre salvo com o mesmo hotel',(e.get('hosp') or {}).get('nome')=='Pousada Teste',e)
    pg.goto(U+'#plano');W();pg.evaluate("()=>{const b=[...document.querySelectorAll('[data-act=day]')][2];b.click()}");W()
    pg.click('[data-act=destMode][data-m=seguir]');W(500)
    ok('cidade nova não herda o hotel da noite anterior',pg.input_value('#hNome')=='' and 'Pousada Teste' not in pg.inner_text('#sheet'),pg.input_value('#hNome'))
    pg.click('#sheet [data-act=close]');W()
    pg.goto(U+'#diario');W();tx=pg.inner_text('#app')
    ok('16/12: Diário antes de iniciar sem texto de explicação (vai para o manual)','Pronto para sair?' in tx and 'toque em Iniciar viagem' not in tx,tx[:300])
    ok('sem erros',not errs,errs)
    b.close()
for n,c,x in R:
    if not c:print('FALHOU:',n,'->',x)
print(f"{sum(c for _,c,_ in R)}/{len(R)}"+(' ok' if all(c for _,c,_ in R) else ''))
