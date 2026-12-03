import json,sys
from playwright.sync_api import sync_playwright
APP=sys.argv[1] if len(sys.argv)>1 else '/home/claude/app/index.html'
F=json.load(open('/home/claude/viajo-repo/tests/emulador/fixtures.json'))
v=json.load(open('/mnt/user-data/uploads/113813db-Documento_de_Rubens_de_Carvalho_Jr'));x=v['viagem'];x.setdefault('regs',[])
F['rubens_pantanal']=json.dumps({'trips':[x],'cur':x['id']})
import copy;y=copy.deepcopy(x);d=y['dias'][7];d['paradas'].insert(1,{'id':'s1','tipo':'refeicao','hora':'12:00','local':'Sítio','custo':0,'nota':'','trecho':{'km':20,'min':240,'terreno':'offroad'}});d['paradas'][2]['trecho']={'km':20,'min':165,'terreno':'offroad'}
F['caso_sitio']=json.dumps({'trips':[y],'cur':y['id']})
JS=open('/home/claude/viajo-repo/tests/emulador/coerencia.js').read()
JS=JS[JS.index('() =>'):]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page();e=[];pg.on('pageerror',lambda q:e.append(str(q)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    for k,s in F.items():
        if not s:continue
        pg.goto('file://'+APP);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",s);pg.reload();pg.wait_for_timeout(300)
        pg.goto('file://'+APP+'#plano');pg.wait_for_timeout(300)
        r=pg.evaluate(JS);print(f'== {k}: {len(r)} problemas')
        for q in r[:25]:print('  ',' | '.join(map(str,q)))
    print('erros js',e);b.close()
