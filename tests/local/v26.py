import json
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
B=json.load(open('/mnt/user-data/uploads/a744a845-viajo-backup-2026-12-01-10h46.json'))['dados']
U='file:///home/claude/app/index.html'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    # 1) gera um .viajo
    pg=b.new_page();pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto('file:///tmp/test.html');pg.wait_for_timeout(200);pg.evaluate("s=>__V.setS(JSON.parse(s))",json.dumps(B))
    viajo=json.dumps(pg.evaluate("()=>__V.tripExport(__V.S().trips[0],'casa')"));pg.close()
    def run(launch,content,listen=None):
        pg=b.new_page(viewport={'width':360,'height':780});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
        mock="""window.__cb={};window.Capacitor={isNativePlatform:()=>true,getPlatform:()=>'android',PluginHeaders:[{name:'App'},{name:'Filesystem'}],
 nativeCallback:(pl,m,o,cb)=>{window.__cb[o.eventName]=cb;return 'x'},
 nativePromise:(pl,m,o)=>{if(pl==='App'&&m==='getLaunchUrl')return Promise.resolve(%s);if(pl==='Filesystem'&&m==='readFile')return Promise.resolve({data:%s});return Promise.reject(new Error('x'))}};"""%(json.dumps({'url':launch}) if launch else 'null',json.dumps(content))
        pg.add_init_script(mock)
        pg.goto(U);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(B));pg.reload();pg.wait_for_timeout(800)
        if listen:pg.evaluate("u=>window.__cb.appUrlOpen({url:u})",listen);pg.wait_for_timeout(800)
        return pg,errs
    pg,errs=run('content://com.whatsapp/x/Ferias.viajo',viajo)
    ok('abrir com o app fechado mostra Importar',pg.locator('#shT').count() and pg.inner_text('#shT')=='Importar viagem')
    ok('sem erros 1',not errs,errs);pg.close()
    pg,errs=run(None,viajo,'content://com.whatsapp/x/Ferias.viajo')
    ok('abrir com o app aberto mostra Importar',pg.locator('#shT').count() and pg.inner_text('#shT')=='Importar viagem')
    pg.click('.sfoot [data-act=sheetOk]');pg.wait_for_timeout(400)
    ok('importa',pg.evaluate("()=>JSON.parse(localStorage.getItem('viajo.v1')).trips.filter(t=>t.importada).length")==1)
    pg.close()
    pg,errs=run('content://x/foto.jpg','ÿØ binario')
    t=pg.inner_text('body');ok('arquivo que não é viagem só avisa','não é uma viagem' in t and (pg.locator('#shT').count()==0 or pg.inner_text('#shT')!='Importar viagem'),t[-300:])
    ok('sem erros 3',not errs,errs);b.close()
f=[x for x in R if not x[1]];print(f'{len(R)-len(f)}/{len(R)} ok')
for x in f:print('FALHOU',x[0],'->',str(x[2])[:300])
