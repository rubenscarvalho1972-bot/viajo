import os,sys,json;os.environ['UXOUT']='/tmp/v71';os.environ['UXTRIP']='Férias';sys.path.insert(0,'/tmp/ux');from ux import abrir,foto
pw,b,pg=abrir('viagens');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
ok=0;N=0
def chk(n,c,x=''):
    global ok,N;N+=1;ok+=bool(c);print(('ok  ' if c else 'FALHOU ')+n,'' if c else x)
pg.goto(pg.url.split('#')[0]+'#plano');pg.wait_for_timeout(1000)
pg.click('#app [data-act=lugOpen]');pg.wait_for_timeout(500)
msg="Hotel Mar Azul\nhttps://www.google.com/maps/place/Hotel+Mar+Azul/@-27.44,-48.50,17z/data=!3d-27.4400!4d-48.5000\nPousada Sol da Ilha\nhttps://www.google.com/maps/place/Pousada+Sol+da+Ilha/data=!3d-27.4300!4d-48.4600\nHotel Beira-Mar https://maps.google.com/?q=-27.58,-48.55\nRestaurante do Porto\n-28.02, -48.62"
pg.fill('#lugIn',msg);pg.wait_for_timeout(2500);foto(pg,'l1')
chk('preview com 4 lugares','4 lugares' in pg.inner_text('#lugPrev'),pg.inner_text('#lugPrev'))
pg.click('#sheet [data-act=lugSave]');pg.wait_for_timeout(500);foto(pg,'l2')
S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));t=[x for x in S['trips'] if x['nome']=='Férias 2027'][0]
L=t.get('lugares',[]);chk('4 guardados',len(L)==4,L);chk('tipos',[l['tipo'] for l in L]==['hotel','hotel','hotel','refeicao'],[l['tipo'] for l in L])
txt=pg.inner_text('#lugList');print(txt[:400])
chk('grupo de hotéis com a cidade do dia','Hotéis · Florianópolis' in txt or 'HOTÉIS · FLORIANÓPOLIS' in txt.upper(),txt)
# repetido
pg.fill('#lugIn','-28.02, -48.62');pg.wait_for_timeout(2000);pg.click('#sheet [data-act=lugSave]');pg.wait_for_timeout(300)
S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));t=[x for x in S['trips'] if x['nome']=='Férias 2027'][0];chk('não duplica',len(t['lugares'])==4)
pg.keyboard.press('Escape');pg.wait_for_timeout(300);pg.reload();pg.wait_for_timeout(1200)
# pernoite do dia 1
pg.locator('#app [data-act=dest]').first.click();pg.wait_for_timeout(900)
pg.evaluate("document.querySelector('#hospDet').open=true");pg.wait_for_timeout(200)
hl=pg.inner_text('#hLug');print('hLug:',hl.replace('\n',' | '))
chk('guardados no pernoite','Hotel Mar Azul' in hl and 'Beira-Mar' in hl,hl)
pg.locator('#sheet [data-act=hLugUse]',has_text='Mar Azul').click();pg.wait_for_timeout(600);foto(pg,'l3')
chk('nome preenchido',pg.input_value('#hNome')=='Hotel Mar Azul',pg.input_value('#hNome'))
hl=pg.inner_text('#hLug');chk('reservas listadas','Reservas' in hl,hl)
pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(800)
S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));t=[x for x in S['trips'] if x['nome']=='Férias 2027'][0]
e=[p for p in t['dias'][0]['paradas'] if p['tipo']=='hospedagem'][-1]
mar=[l for l in t['lugares'] if l['nome']=='Hotel Mar Azul'][0]
chk('pernoite ligado ao guardado',e['hosp'].get('lug')==mar['id'],e['hosp'])
chk('ponto do dia é o hotel',abs(e['geo']['lat']+27.44)<1e-3 and e.get('hgeo')==1,e.get('geo'))
# lista mostra principal
pg.click('#app [data-act=lugOpen]');pg.wait_for_timeout(500);txt=pg.inner_text('#lugList');foto(pg,'l4')
chk('lista: pernoite do dia 1 e reservas','pernoite do dia 1' in txt and 'reserva do dia 1' in txt,txt)
# usar reserva pela lista
pg.locator('#sheet [data-act=lugItem]',has_text='Sol da Ilha').click();pg.wait_for_timeout(500)
pg.click('#sheet [data-act=lugMain]');pg.wait_for_timeout(700)
S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));t=[x for x in S['trips'] if x['nome']=='Férias 2027'][0]
e=[p for p in t['dias'][0]['paradas'] if p['tipo']=='hospedagem'][-1]
chk('troca pela lista',e['hosp']['nome']=='Pousada Sol da Ilha' and abs(e['geo']['lat']+27.43)<1e-3,e['hosp'])
chk('Desfazer aparece',pg.locator('#undoBar.show').count()==1)
pg.click('#undoBar [data-act=undoChg]');pg.wait_for_timeout(500)
S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));t=[x for x in S['trips'] if x['nome']=='Férias 2027'][0]
e=[p for p in t['dias'][0]['paradas'] if p['tipo']=='hospedagem'][-1];chk('desfeito',e['hosp']['nome']=='Hotel Mar Azul',e['hosp'])
# parada do plano: escolher dos guardados
pg.locator('#app [data-act=editStop]').nth(1).click();pg.wait_for_timeout(800);print('form:',pg.inner_text('#shT'))
sl=pg.locator('#sheet [data-act=sLugUse]');chk('parada: guardados aparecem',sl.count()==1)
if sl.count():
    sl.first.click();pg.wait_for_timeout(400);chk('parada: nome e ponto',pg.input_value('#sNome')=='Restaurante do Porto' and pg.input_value('#sLocal')!='',pg.input_value('#sNome'))
pg.keyboard.press('Escape');pg.wait_for_timeout(300);pg.keyboard.press('Escape');pg.reload();pg.wait_for_timeout(1000)
# Diário: viagem em andamento, a caminho do pernoite
pg.evaluate("""()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.nome==='Férias 2027');t.status='andamento';const s=t.dias[0].paradas[0];t.regs=[{id:'s1',tipo:'saida',pid:s.id,ts:t.dias[0].data+'T08:00',hod:1000}];localStorage.setItem('viajo.v1',JSON.stringify(S))}""")
pg.goto(pg.url.split('#')[0]+'#diario');pg.reload();pg.wait_for_timeout(1500)
lb=pg.locator('#app [data-act=lugLot]');chk('Diário: botão Lotado',lb.count()==1,pg.inner_text('#app')[:600])
if lb.count():
    print(lb.inner_text());foto(pg,'l5');lb.click();pg.wait_for_timeout(600)
    S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));t=[x for x in S['trips'] if x['nome']=='Férias 2027'][0]
    e=[p for p in t['dias'][0]['paradas'] if p['tipo']=='hospedagem'][-1];chk('Diário: trocado',e['hosp']['nome']!='Hotel Mar Azul',e['hosp'])
    nav=pg.locator('#app a',has_text='Navegar até').first.get_attribute('href');pass
chk('sem erros',not errs,errs)
print(f'{ok}/{N}');b.close();pw.stop()
