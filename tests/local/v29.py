import json
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
v=json.load(open('/mnt/user-data/uploads/113813db-Documento_de_Rubens_de_Carvalho_Jr'))
x=v['viagem'];x['regs']=[];x['pessoas']=['Rubens']
d=x['dias'][7];d['paradas'].insert(1,{'id':'s1','tipo':'refeicao','hora':'12:00','local':'Sítio','custo':0,'nota':'','trecho':{'km':20,'min':240,'terreno':'offroad'}});d['paradas'][2]['trecho']={'km':20,'min':165,'terreno':'offroad'}
S={'trips':[x],'cur':x['id']}
U='file:///home/claude/app/index.html'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':360,'height':780},device_scale_factor=2);e=[];pg.on('pageerror',lambda q:e.append(str(q)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto(U);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(S));pg.reload();pg.wait_for_timeout(300)
    pg.goto(U+'#plano');pg.wait_for_timeout(300);pg.evaluate("()=>[...document.querySelectorAll('[data-act=day]')][7].click()");pg.wait_for_timeout(400)
    txt=pg.inner_text('.daycard');ok('aviso no dia','não fecha com os trechos' in txt,txt[:400])
    ok('horário em vermelho com o calculado','≈16:15' in txt)
    pg.locator('.daycard').screenshot(path='/tmp/res/hora.png')
    pg.click('[data-act=fixHora]');pg.wait_for_timeout(300)
    ok('janela explica',('16:15' in pg.inner_text('#sheet')))
    pg.click('.sfoot [data-act=sheetOk]');pg.wait_for_timeout(400)
    txt=pg.inner_text('.daycard');ok('corrigido','não fecha' not in txt and '16:15' in txt,txt[:300])
    st=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));pe=[q for q in st['trips'][0]['dias'][7]['paradas'] if q['tipo']=='hospedagem'][0]
    ok('salvo como automático',pe.get('horaAuto') and pe['hora']=='16:15',pe.get('hora'))
    ok('sem erros',not e,e);b.close()
f=[x for x in R if not x[1]];print(f'{len(R)-len(f)}/{len(R)} ok')
for x in f:print('FALHOU',x[0],'->',str(x[2])[:300])
