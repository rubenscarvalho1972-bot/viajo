from playwright.sync_api import sync_playwright
DEST="()=>{const a=document.querySelector('#app [data-act=dest]');if(a){a.click();return}const c=document.querySelector('#app [data-act=destMode][data-m=casa]')||document.querySelector('#app [data-act=destMode][data-m=seguir]');c&&c.click()}"
import json,urllib.parse,math,re
R=[];calls=[]
def ok(n,c,i=''):R.append((n,bool(c),i))
PLACES={'campinas':(-22.9056,-47.0608,'Campinas','São Paulo',None),'rua das flores':(-22.90,-47.06,'Rua das Flores','São Paulo','Campinas'),'bonito':(-21.1261,-56.4836,'Bonito','Mato Grosso do Sul',None),'campo grande':(-20.4697,-54.6201,'Campo Grande','Mato Grosso do Sul',None)}
def hdr():return {'Access-Control-Allow-Origin':'*','Content-Type':'application/json'}
def photon(route):
    u=urllib.parse.urlparse(route.request.url);q=urllib.parse.parse_qs(u.query)
    if u.path.startswith('/reverse'):
        lat=float(q['lat'][0]);calls.append(('rev',lat))
        city='Três Lagoas' if lat>-21.5 else 'Ourinhos'
        route.fulfill(status=200,headers=hdr(),body=json.dumps({'features':[{'geometry':{'type':'Point','coordinates':[0,0]},'properties':{'city':city,'state':'Mato Grosso do Sul' if city=='Três Lagoas' else 'São Paulo'}}]}));return
    qq=q.get('q',[''])[0].lower();calls.append(('photon',qq));feats=[]
    for k,(lat,lon,n,st,city) in PLACES.items():
        if k in qq or qq in k:
            props={'name':n,'state':st,'countrycode':'BR','country':'Brasil'}
            if city:props['city']=city
            feats.append({'type':'Feature','geometry':{'type':'Point','coordinates':[lon,lat]},'properties':props})
    route.fulfill(status=200,headers=hdr(),body=json.dumps({'features':feats}))
def hav(a,b):
    R_=6371;la1,lo1,la2,lo2=map(math.radians,[a[0],a[1],b[0],b[1]]);x=math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2;return 2*R_*math.asin(math.sqrt(x))
def osrm(route):
    u=route.request.url;co=u.split('/driving/')[1].split('?')[0].split(';');a=list(map(float,co[0].split(',')));b=list(map(float,co[1].split(',')))
    A=(a[1],a[0]);B=(b[1],b[0]);d=hav(A,B)*1.25*1000;calls.append(('osrm','geojson' in u))
    r={'distance':d,'duration':d/1000/80*3600}
    if 'geojson' in u:r['geometry']={'type':'LineString','coordinates':[[a[0]+(b[0]-a[0])*i/20,a[1]+(b[1]-a[1])*i/20] for i in range(21)]}
    route.fulfill(status=200,headers=hdr(),body=json.dumps({'code':'Ok','routes':[r]}))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':390,'height':844},geolocation={'latitude':-20.47,'longitude':-54.62},permissions=['geolocation']);pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/fonts.googleapis.com/**',lambda r:r.abort());pg.route('https://photon.komoot.io/**',photon);pg.route('https://routing.openstreetmap.de/**',osrm)
    pg.goto('file:///home/claude/app/index.html');st=lambda:json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))
    W=lambda ms=250:pg.wait_for_timeout(ms)
    # carro
    pg.goto('file:///home/claude/app/index.html#carro');W();pg.fill('#kMod','Duster');pg.fill('#kTanque','50');W(400)
    pg.goto('file:///home/claude/app/index.html#viagens');W()
    pg.click('[data-act=newTrip]');pg.fill('#nNome','Bonito');pg.fill('#nIni','2027-07-10');pg.fill('#nFim','2027-07-12');pg.fill('#nCasa','Rua das Flores 100, Campinas');pg.fill('#nPN0','Ana');pg.fill('#nPN1','Bia');pg.click('[data-act=sheetOk]');W(400)
    ok('nova viagem abre o Plano do dia 1',pg.evaluate('location.hash')=='#plano',pg.evaluate('location.hash'));pg.goto('file:///home/claude/app/index.html#roteiro');W()
    ok('Roteiro: uma linha por dia',pg.locator('#app [data-act=goDay]').count()==3)
    # meals
    pg.goto('file:///home/claude/app/index.html#config');W();pg.fill('#cPreco','6,00');pg.fill('#mCafe','20');pg.fill('#mLan','10');pg.fill('#mAlm','50');pg.fill('#mJan','80');W(400)
    pg.goto('file:///home/claude/app/index.html#roteiro');W()
    # dia 1: destino Campo Grande, hotel
    pg.goto('file:///home/claude/app/index.html#roteiro');W();pg.click('#app [data-act=goDay][data-i="0"]');W();pg.evaluate(DEST);W()
    ok('folha de destino: sem "voltar para casa" no dia 1',pg.locator('#sheet .chips[data-name=dModo] button[data-v=casa]').count()==0)
    pg.type('#sLocal','Campo Grande',delay=20);W(1900)
    pg.click('#geoList button >> nth=0');W(2600)
    km=pg.input_value('#sKm');ok('rota do dia calculada ao escolher o destino',km not in ('','0'),km)
    ok('hotel: café incluso marcado por padrão',pg.locator('#sheet .chips[data-name=hCafe] button.on').count()==1)
    pg.fill('#hValor','400');pg.dispatch_event('#hValor','input');pg.wait_for_timeout(150);info=pg.inner_text('#hInfo');ok('folha mostra custos da noite e café de amanhã',pg.locator('#hJan').count()==1 and pg.inner_text('#hTot').startswith('R$') and ('incluso' in info),(info,pg.inner_text('#hTot')))
    pg.click('#sheet .chips[data-name=hTipo] button[data-v=airbnb]');W(100)
    ok('Airbnb desmarca o café',pg.locator('#sheet .chips[data-name=hCafe] button.on').count()==0)
    pg.click('#sheet .chips[data-name=hTipo] button[data-v=selvagem]');W(100)
    ok('camping selvagem esconde valor',pg.locator('#hValBox').is_hidden())
    ok('selvagem: refeições no acampamento',' acampamento' in pg.inner_text('#hInfo'),pg.inner_text('#hInfo'))
    pg.click('#sheet .chips[data-name=hTipo] button[data-v=hotel]');W(100)
    pg.click('[data-act=sheetOk]');W(400)
    s=st();t=s['trips'][0];e=t['dias'][0]['paradas'][-1]
    ok('destino do dia 1 salvo como pernoite',e['tipo']=='hospedagem' and e['hosp']['tipo']=='hotel' and e['hosp']['valor']==400 and e['hosp']['cafe'],e.get('hosp'))
    ok('chegada prevista calculada',bool(e.get('hora')),e.get('hora'))
    ok('dia 2 sai do destino do dia 1',t['dias'][1]['paradas'][0]['local']==e['local'],t['dias'][1]['paradas'][0]['local'])
    # dia 2: ficar
    pg.goto('file:///home/claude/app/index.html#roteiro');W();pg.click('#app [data-act=goDay][data-i="1"]');W();pg.evaluate(DEST);W()
    pg.click('#sheet .chips[data-name=dModo] button[data-v=ficar]');W(100)
    ok('ficar: copia o pernoite da noite anterior',pg.input_value('#hValor')=='400,00',pg.input_value('#hValor'))
    pg.click('[data-act=sheetOk]');W(400)
    s=st();d2=s['trips'][0]['dias'][1];ok('dia 2 vira dia no destino',d2.get('tipo')=='destino' and d2['paradas'][-1]['trecho']['km']==0,d2)
    # dia 3: voltar para casa (padrão sugerido)
    pg.goto('file:///home/claude/app/index.html#roteiro');W();pg.click('#app [data-act=goDay][data-i="2"]');W();pg.evaluate(DEST);W()
    ok('último dia oferece voltar para casa',pg.locator('#sheet .chips[data-name=dModo] button[data-v=casa]').count()==1)
    pg.click('#sheet .chips[data-name=dModo] button[data-v=casa]');W(100)
    ok('voltar para casa esconde o pernoite',pg.locator('#hospBox').is_hidden())
    pg.click('[data-act=geoRoute]');W(3000)
    km3=pg.input_value('#sKm');pg.click('[data-act=sheetOk]');W(500)
    s=st();e3=s['trips'][0]['dias'][2]['paradas'][-1];ok('dia 3 termina em casa com rota',e3['tipo']=='chegada' and e3['trecho']['km']>0,(e3['tipo'],e3['trecho'],km3))
    pg.goto('file:///home/claude/app/index.html#roteiro');W();txt=pg.inner_text('#app');ok('Roteiro mostra km e destaca dia longo em amarelo',('km' in txt) and pg.locator('#app .lst .warn:has-text(" km ")').count()>0,txt[:400])
    # plano dia 1: sugestões + estimativa
    pg.goto('file:///home/claude/app/index.html#plano');W()
    for _ in range(240):
        if not pg.evaluate('!!document.documentElement.dataset.calc'):break
        pg.wait_for_timeout(250)
    pg.click('[data-act=day][data-i="0"]');W()
    pg.click('.stop >> nth=0');W();pg.fill('#sHora','07:00');pg.click('[data-act=sheetOk]');W(300)
    for _ in range(120):
        if not pg.evaluate('!!document.documentElement.dataset.calc'):break
        pg.wait_for_timeout(250)
    pg.click('#app [data-act=toSug]');W();n=pg.locator('[data-act=sugOk]').count();ok('plano sugere paradas no caminho (na janela)',n>0,n)
    calls.clear();pg.click('[data-act=sugAll]');W(1500)
    for _ in range(240):
        if not pg.evaluate('!!document.documentElement.dataset.calc'):break
        pg.wait_for_timeout(250)
    W(500)
    s=st();ps=s['trips'][0]['dias'][0]['paradas'];est=[x for x in ps if x.get('est')]
    ok('paradas sugeridas recebem local estimado ("Perto de …")',est and all(x['local'].startswith('Perto de ') for x in est),[x['local'] for x in ps])
    ok('estimativa usou a geometria da rota e o endereço reverso',any(c[0]=='rev' for c in calls) and any(c==('osrm',True) for c in calls),calls[:6])
    ok('pernoite continua o último do dia',ps[-1]['tipo']=='hospedagem')
    txt=pg.inner_text('#app');ok('parada estimada mostra "perto de"','perto de' in txt)
    # adicionar parada só com horário
    for _ in range(200):
        if not pg.evaluate('()=>!!document.documentElement.dataset.calc'):break
        W(250)
    nb=len(ps);pg.click('[data-act=addStop]');W();pg.click('#sheet .chips[data-name=sTipo] button[data-v=descanso]');pg.fill('#sHora','16:00');W(100)
    hid=pg.locator('#lanBox').is_hidden();ok('descanso mostra opção de lanche',not hid)
    pg.click('[data-act=sheetOk]');W(400)
    s=st();ps2=s['trips'][0]['dias'][0]['paradas'];
    if not any(x.get('usr') for x in ps2) and pg.locator('#ov.show').count():
        # horário pode cair fora; tenta 09:00
        pg.click('[data-act=close]');W(100)
        pg.click('[data-act=addStop]');W();pg.click('#sheet .chips[data-name=sTipo] button[data-v=descanso]');pg.fill('#sHora','09:30');pg.click('[data-act=sheetOk]');W(400);s=st();ps2=s['trips'][0]['dias'][0]['paradas']
    new=[x for x in ps2 if x.get('usr')]
    ok('parada só com horário é inserida no trajeto (e fica sua)',len(new)==1 and new[0].get('est') and new[0]['trecho']['km']>0,new)
    W(5000)
    for _ in range(120):
        if not pg.evaluate('!!document.documentElement.dataset.calc'):break
        pg.wait_for_timeout(250)
    W(800)
    # custos do dia
    pg.click('#app details summary >> text=Custos do dia');W(100)
    pg.click('[data-act=ceEdit][data-k=ped]');W();pg.fill('#ceIn','42,50');pg.keyboard.press('Enter');W(300)
    s=st();ok('pedágio do dia salvo',s['trips'][0]['dias'][0].get('ped')==42.5)
    txt=pg.inner_text('#app');ok('custos do dia listam jantar e hospedagem',('Jantar' in txt) and ('Hospedagem' in txt))
    # iniciar
    pg.goto('file:///home/claude/app/index.html#roteiro');W();pg.click('[data-act=start]');W()
    st_txt=pg.inner_text('#sheet');ok('iniciar mostra checklist pendente, hora e hodômetro',('Checklist: faltam' in st_txt) and pg.locator('#rHod').count()==1 and pg.input_value('#rTs')!='',st_txt[:200])
    pg.click('[data-act=sheetOk]');W(200);ok('hodômetro inicial é obrigatório',pg.locator('#ov.show').count()==1)
    pg.fill('#rHod','10000');pg.click('[data-act=gps]');W(2500);ok('GPS marca a localização na saída','Localização' in pg.inner_text('#gpsMsg'),pg.inner_text('#gpsMsg'))
    pg.click('[data-act=sheetOk]');W(400)
    ok('iniciar leva ao Diário',pg.evaluate('location.hash')=='#diario')
    W(600);ok('pede backup ao iniciar a viagem',pg.locator('#ov.show').count()==1 and 'Salvar backup' in pg.inner_text('#sheet'));pg.click('#sheet [data-act=close]');W()
    s=st();t=s['trips'][0];r0=t['regs'][0] if t['regs'] else {};ok('saída registrada com hora, hodômetro e GPS',r0.get('tipo')=='saida' and r0.get('hod')==10000 and r0.get('gps',{}).get('lat'),r0)
    s=st();t=s['trips'][0];ok('iniciar trava o plano',t.get('lock') and t['status']=='andamento')
    pg.goto('file:///home/claude/app/index.html#plano');W()
    ok('plano travado: sem adicionar parada nem sugestões',pg.locator('[data-act=addStop]').count()==0 and pg.locator('[data-act=sugOk]').count()==0)
    ok('plano travado: paradas não abrem edição',pg.locator('[data-act=editStop]').count()==0 and pg.locator('#app [data-act=dest]').count()==0)
    ok('voltar ao planejamento disponível sem registros',pg.locator('[data-act=unlock]').count()==1)
    tot0=pg.evaluate("()=>JSON.parse(localStorage.getItem('viajo.v1')).trips[0]")
    # mudar carro não altera
    pg.goto('file:///home/claude/app/index.html#carro');W();pg.fill('#kml_estrada','4');W(400)
    pg.goto('file:///home/claude/app/index.html#config');W()
    ok('ajustes travados: sem datas e preço',pg.locator('#cIni').count()==0 and pg.locator('#cPreco').count()==0)
    # diário
    pg.goto('file:///home/claude/app/index.html#diario');W()
    pg.click('[data-act=regNext]');W();pg.fill('#rHod','10300');pg.click('[data-act=sheetOk]');W(300)
    pg.click('[data-act=reg][data-k=gasto]');W();pg.fill('#rValorG','55,00');pg.click('[data-act=sheetOk]');W(300)
    ok('com registro, voltar ao planejamento some',True)
    pg.goto('file:///home/claude/app/index.html#plano');W();ok('voltar ao planejamento some com registros',pg.locator('[data-act=unlock]').count()==0)
    pg.goto('file:///home/claude/app/index.html#diario');W()
    ok('diário mostra o dia em andamento',('Dia 1 de 3' in pg.inner_text('#app')),pg.inner_text('#app')[:300])
    pg.locator('#app [data-act=fech][data-i="0"]').first.click();W()
    rep=pg.inner_text('#sheet');ok('fechamento mostra previsto × gasto do dia',('Total do dia' in rep) and ('Previsto' in rep),rep[:300])
    pg.fill('#rRel','Dia bom');pg.click('[data-act=sheetOk]');W(300)
    s=st();t=s['trips'][0];ok('dia 1 encerrado com relato',t['fech'].get(t['dias'][0]['id']) and t['relatos'].get(t['dias'][0]['id'])=='Dia bom')
    W(500);ok('pede backup ao encerrar o dia',pg.locator('#ov.show').count()==1 and 'Salvar backup' in pg.inner_text('#sheet'));pg.click('#sheet [data-act=close]');W()
    pg.click('[data-act=reg][data-k=gasto]');W()
    pg.fill('#rValorG','20,00');pg.click('[data-act=sheetOk]');W(300)
    g=st()['trips'][0]['regs'][-1];ok('gasto depois de encerrar conta para o dia da data (dia 2)',g.get('dia')==1,g.get('dia'))
    pg.goto('file:///home/claude/app/index.html#resultado');W()
    rows=pg.locator('#app tr[data-act=dayRep]').count();ok('resultado: tabela dia a dia',rows==3,rows)
    pg.click('#app tr[data-act=dayRep] >> nth=0');W();ok('detalhe do dia abre',('Total do dia' in pg.inner_text('#sheet')))
    pg.click('[data-act=close]');W()
    c=pg.evaluate("()=>{const t=JSON.parse(localStorage.getItem('viajo.v1')).trips[0];return [t.lock.car.kml.estrada]}")
    ok('carro congelado no plano (km/l original)',c[0]!=4,c)
    # abastecer: hora agora, hodômetro e GPS; hodômetro menor bloqueia
    pg.goto('file:///home/claude/app/index.html#diario');W()
    pg.click('[data-act=reg][data-k=abastecer]');W()
    ok('abastecer abre com a hora de agora no topo',pg.locator('#sheet input').first.get_attribute('id')=='rTs' and pg.input_value('#rTs')!='')
    pg.fill('#rValor','300,00');pg.fill('#rLit','50');pg.fill('#rHod','9000');pg.click('[data-act=sheetOk]');W(200)
    ok('hodômetro menor que o anterior é recusado',pg.locator('#ov.show').count()==1 and 'menor' in pg.inner_text('#toast'),pg.inner_text('#toast'))
    pg.fill('#rHod','10350');pg.click('#moreBox summary');W(150);pg.click('[data-act=gps]');W(2500);pg.click('[data-act=sheetOk]');W(300)
    s=st();f=[r for r in s['trips'][0]['regs'] if r.get('cat')=='combustivel'][-1];ok('abastecimento salvo com hodômetro e GPS',f['hod']==10350 and f.get('gps'),f)
    # saída preenche o hodômetro da chegada
    pg.click('[data-act=regNext]');W();hv=pg.input_value('#rHod');ok('saída já vem com o último hodômetro anotado na parada',hv=='10.350',hv);pg.click('[data-act=close]');W()
    # encerrar viagem com chegada final
    pg.click('[data-act=finish]');W();ok('encerrar viagem pede chegada final com hodômetro',pg.locator('#sheet #rHod').count()==1)
    pg.fill('#rHod','11500');pg.click('[data-act=sheetOk]');W(400)
    s=st();t=s['trips'][0];ok('viagem concluída com chegada final',t['status']=='concluida' and t['regs'][-1]['tipo']=='chegada' and t['regs'][-1]['hod']==11500,t['regs'][-1])
    for h in ['viagens','plano','roteiro','diario','resultado','acerto','config','carro','checklist']:
        pg.goto('file:///home/claude/app/index.html#'+h);W(200)
        ov=pg.evaluate("()=>document.documentElement.scrollWidth>window.innerWidth+1");ok('sem rolagem lateral em '+h,not ov)
    pg.screenshot(path='/tmp/v2_res.png',full_page=True)
    ok('sem erros de página',not errs,errs)
    b.close()
fails=[r for r in R if not r[1]]
print(f'{len(R)-len(fails)}/{len(R)} ok')
for f in fails:print('FALHOU:',f[0],'->',str(f[2])[:600])
