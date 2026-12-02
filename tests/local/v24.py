import json
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
CASA={'lat':-23.55,'lon':-46.63};FLN={'lat':-27.59,'lon':-48.55};CN={'lat':-27.40,'lon':-51.22}
routes=[]
def net(r):
    u=r.request.url
    if 'routing' in u:
        routes.append(u);return r.fulfill(status=200,content_type='application/json',body=json.dumps({'code':'Ok','routes':[{'distance':671000,'duration':34000},{'distance':560000,'duration':36000},{'distance':500000,'duration':60000}]}))
    if u.startswith('http'):return r.abort()
    return r.continue_()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/*',net)
    pg.goto('file:///tmp/test.html');pg.wait_for_timeout(200)
    st={'trips':[{'id':'t1','nome':'Formatura','inicio':'2026-12-10','fim':'2026-12-13','origem':'casa','dias':[
      {'data':'2026-12-10','paradas':[{'id':'a0','tipo':'saida','local':'Casa','geo':CASA},{'id':'a1','tipo':'refeicao','local':'Campos Novos','geo':CN,'trecho':{'km':200,'min':210}},{'id':'a2','tipo':'hospedagem','local':'Florianópolis (SC)','geo':FLN,'trecho':{'km':343,'min':359}}]},
      {'data':'2026-12-11','tipo':'livre','paradas':[{'id':'b0','tipo':'saida','local':'Florianópolis (SC)','auto':True}]},
      {'data':'2026-12-12','paradas':[{'id':'c0','tipo':'saida','local':'Florianópolis (SC)','auto':True}]},
      {'data':'2026-12-13','paradas':[{'id':'d0','tipo':'saida','local':'Florianópolis (SC)','auto':True},{'id':'d1','tipo':'chegada','local':'Casa','geo':CASA}]}]}],'cur':'t1','casa':'Rua X','casaGeo':CASA}
    pg.evaluate("s=>__V.setS(s)",st)
    m=pg.evaluate(f"()=>__V.mirrorRoute(__V.S().trips[0],{json.dumps(FLN)},{json.dumps(CASA)},3)")
    ok('volta usa a ida',m and m['km']==543 and m['min']==569 and m['mirror']==0,m)
    m2=pg.evaluate(f"()=>__V.mirrorRoute(__V.S().trips[0],{json.dumps(CASA)},{json.dumps(FLN)},3)")
    ok('mesmo sentido não espelha',m2 is None,m2)
    m3=pg.evaluate(f"()=>__V.mirrorRoute(__V.S().trips[0],{json.dumps(FLN)},{json.dumps(CASA)},0)")
    ok('ida não copia a volta',m3 is None,m3)
    r=pg.evaluate(f"()=>__V.roadRoute({json.dumps(FLN)},{json.dumps(CN)},3)")
    ok('rota mais curta sem aceitar a muito demorada',r['km']==560,r)
    ok('pede alternativas ao mapa','alternatives=3' in routes[-1],routes[-1:])
    r2=pg.evaluate(f"()=>__V.roadRoute({json.dumps(FLN)},{json.dumps(CASA)},3)")
    ok('roadRoute devolve a ida',r2['km']==543 and len(routes)==1,(r2,len(routes)))
    ok('sem erros',not errs,errs);b.close()
f=[x for x in R if not x[1]];print(f'{len(R)-len(f)}/{len(R)} ok')
for x in f:print('FALHOU',x[0],'->',str(x[2])[:300])
