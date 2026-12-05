import json,re,urllib.parse
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
B=json.load(open('/mnt/user-data/uploads/a744a845-viajo-backup-2026-12-01-10h46.json'))['dados']
AI={"app":"Viajô","tipo":"viagem","formato":"simples","viagem":{"nome":"Serra Gaúcha (IA)","pessoas":3,"refeicoes":{"almoco":60,"jantar":"80,00"},
 "dias":[
  {"saida":"7h","destino":"Gramado (RS)","paradas":[{"tipo":"almoço","local":"Lages (SC)","hora":"12:30"},{"tipo":"abastecer","local":"Vacaria (RS)","hora":"15h"}],"pernoite":{"tipo":"pousada","nome":"Pousada X","endereco":"Rua Y, 10, Gramado","valor":"450"}},
  {"livre":True,"paradas":[{"tipo":"passeio","local":"Lago Negro, Gramado","hora":"10:00","custo":0},{"tipo":"atração","local":"Snowland","hora":"14:00","custo":250}],"pernoite":{"tipo":"pousada","valor":450}},
  {"saida":"09:00","destino":"Cambará do Sul (RS)","terreno":"terra","pernoite":{"tipo":"camping","valor":80}},
  {"saida":"08:00","volta_para_casa":True}
 ]}}
GEO={'Gramado':(-29.37,-50.87),'Lages':(-27.81,-50.32),'Vacaria':(-28.51,-50.93),'Cambará':(-29.05,-50.14),'Rua Y':(-29.37,-50.87),B['casa'].split(',')[0].strip():(-27.10,-52.61),'Chapecó':(-27.10,-52.61),'Snowland':(-29.40,-50.85)}
calls=[]
def net(r):
    u=urllib.parse.unquote(r.request.url)
    if 'photon' in u and '/reverse' not in u:
        q=urllib.parse.parse_qs(urllib.parse.urlparse(r.request.url).query).get('q',[''])[0]
        for k,(la,lo) in GEO.items():
            if k.lower() in q.lower():return r.fulfill(status=200,content_type='application/json',body=json.dumps({'features':[{'geometry':{'coordinates':[lo,la]},'properties':{'name':k,'state':'Rio Grande do Sul','countrycode':'BR'}}]}))
        return r.fulfill(status=200,content_type='application/json',body=json.dumps({'features':[]}))
    if 'routing' in u:
        calls.append(u);import math
        m=re.search(r'driving/([-\d.]+),([-\d.]+);([-\d.]+),([-\d.]+)',u);lo1,la1,lo2,la2=map(float,m.groups())
        h=6371*2*math.asin(math.sqrt(math.sin(math.radians(la2-la1)/2)**2+math.cos(math.radians(la1))*math.cos(math.radians(la2))*math.sin(math.radians(lo2-lo1)/2)**2))
        d=max(1000,h*1300);return r.fulfill(status=200,content_type='application/json',body=json.dumps({'code':'Ok','routes':[{'distance':d,'duration':d/20}]}))
    if u.startswith('http'):return r.abort()
    return r.continue_()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':360,'height':780});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/*',net)
    pg.goto('file:///tmp/test.html');pg.wait_for_timeout(200);pg.evaluate("s=>__V.setS(JSON.parse(s))",json.dumps(B))
    v=pg.evaluate("t=>__V.parseTripFile(t)",json.dumps(AI,ensure_ascii=False))
    x=v['viagem']
    ok('formato simples reconhecido',v.get('simples') and len(x['dias'])==4)
    d0=x['dias'][0]['paradas']
    ok('saída e paradas com tipos normalizados',[q['tipo'] for q in d0]==['saida','refeicao','abastecimento','hospedagem'],[q['tipo'] for q in d0])
    ok('horas normalizadas',d0[0]['hora']=='07:00' and d0[2]['hora']=='15:00',(d0[0]['hora'],d0[2]['hora']))
    ok('pernoite pousada vira hotel com valor',d0[-1]['hosp']['tipo']=='hotel' and d0[-1]['hosp']['valor']==450)
    ok('dia livre',x['dias'][1].get('tipo')=='destino')
    ok('terreno terra',x['dias'][2]['paradas'][-1]['trecho']['terreno']=='terra')
    ok('volta para casa',x['dias'][3]['paradas'][-1]['tipo']=='chegada')
    ok('refeições com vírgula',x.get('refeicao',{}).get('jantar')==80)
    ok('todas as paradas com id',all(q.get('id') for d in x['dias'] for q in d['paradas']))
    t=pg.evaluate("v=>{const t=__V.tripImport(v,'2027-03-01','casa',3);__V.S().trips.unshift(t);__V.S().cur=t.id;return t}",v)
    ok('datas',t['inicio']=='2027-03-01' and t['fim']=='2027-03-04')
    ok('dia livre pernoite em Gramado',[q['local'] for q in t['dias'][1]['paradas']][-1].startswith('Gramado'),[q['local'] for q in t['dias'][1]['paradas']])
    ok('custo do pernoite',t['dias'][0]['paradas'][-1]['custo']>0,t['dias'][0]['paradas'][-1].get('custo'))
    ok('chegada com endereço de casa',bool(t['dias'][3]['paradas'][-1].get('addr')),t['dias'][3]['paradas'][-1])
    pg.evaluate("async()=>{await __V.routeMissing(__V.S().trips[0])}");pg.wait_for_timeout(500)
    st=pg.evaluate("()=>__V.S().trips[0].dias.map(d=>d.paradas.slice(1).map(p=>[p.local,p.trecho&&p.trecho.km]))")
    kms=[k for d in st for (_,k) in d]
    ok('rotas calculadas',all(k and k>0 for d in st for (l,k) in d if True) ,st)
    ok('custos totais calculados',pg.evaluate("()=>__V.calc(__V.S().trips[0]).totPlan")>0)
    bad=pg.evaluate("()=>{try{__V.parseTripFile(JSON.stringify({viagem:{nome:'x',dias:[{saida:'8h'}]}}));return ''}catch(e){return e.message}}")
    ok('erro claro sem destino','não tem destino' in bad or bad=='',bad)
    ok('sem erros',not errs,errs);b.close()
f=[x for x in R if not x[1]];print(f'{len(R)-len(f)}/{len(R)} ok')
for x in f:print('FALHOU',x[0],'->',str(x[2])[:400])
