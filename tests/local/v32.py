# ordem das paradas pelo horário (pergunta), Subir/Descer, trecho off-road, recalcular com valor muito diferente
import json
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
F=json.load(open('/home/claude/viajo-repo/tests/emulador/fixtures.json'))
U='file:///home/claude/app/index.html'
s=json.loads(F['rubens_pantanal'])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':900});e=[];pg.on('pageerror',lambda x:e.append(str(x)))
    ROUTE={'km':45,'min':853}
    def rt(r):
        u=r.request.url
        if 'routing' in u or 'router' in u or 'osrm' in u:
            return r.fulfill(status=200,content_type='application/json',body=json.dumps({'code':'Ok','routes':[{'distance':ROUTE['km']*1000,'duration':ROUTE['min']*60,'geometry':{'coordinates':[[-56.6,-16.2],[-56.5,-16.6]]}}]}))
        if u.startswith('http'):return r.abort()
        r.continue_()
    pg.route('**/*',rt)
    W=lambda ms=400:pg.wait_for_timeout(ms);st=lambda:json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))['trips'][0]
    pg.goto(U);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(s));pg.reload();W();pg.goto(U+'#plano');W()
    pg.evaluate("()=>[...document.querySelectorAll('[data-act=day]')][4].click()");W()
    names=lambda:[q['local'][:12] for q in st()['dias'][4]['paradas']]
    n0=names()
    pg.locator('.stop[data-act]').nth(2).click();W()   # Porto Jofre
    ok('Subir e Descer com nome',pg.locator('#sheet .mvrow [data-act=mv]').count()==2 and 'Descer' in pg.inner_text('#sheet .mvrow'))
    pg.fill('#sHora','06:00');pg.click('#sheet [data-act=sheetOk]');W(600)
    ok('horário fora da ordem pergunta',pg.locator('#ov.show').count()==1 and 'Ordem das paradas' in pg.inner_text('#shT') and 'Manter a ordem' in pg.inner_text('#sheet'),pg.inner_text('#sheet') if pg.locator('#ov.show').count() else '')
    pg.click('#sheet [data-act=close]');W()
    ok('manter a ordem não mexe nas paradas',names()==n0,names())
    pg.locator('.stop[data-act]').nth(2).click();W();pg.fill('#sHora','06:00');pg.click('#sheet [data-act=sheetOk]');W(600)
    pg.click('#sheet [data-act=sheetOk]');W(500)
    n1=names();ok('mover põe Porto Jofre antes do Poconé',n1.index('Porto Jofre ')<n1.index('Poconé (MT)'),n1)
    d=st()['dias'][4]['paradas'];ok('trechos que mudaram ficam a conferir',sum(1 for q in d if (q.get('trecho') or {}).get('conf'))>=2,[q.get('trecho') for q in d])
    # desfaz pela setinha nomeada
    pg.goto(U);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(s));pg.reload();W();pg.goto(U+'#plano');W()
    pg.evaluate("()=>[...document.querySelectorAll('[data-act=day]')][4].click()");W()
    pg.locator('.stop[data-act]').nth(1).click();W();pg.click('#sheet .mvrow [data-act=mv][data-d="1"]');W()
    ok('Descer avisa o que fez','desceu para depois de' in pg.inner_text('#toast'),pg.inner_text('#toast'))
    # trecho off-road a conferir: Confirmar km, sem mapa
    s2=json.loads(json.dumps(s));s2['trips'][0]['dias'][4]['paradas'][3]['trecho']['conf']=True
    pg.goto(U);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(s2));pg.reload();W();pg.goto(U+'#plano');W()
    pg.evaluate("()=>[...document.querySelectorAll('[data-act=day]')][4].click()");W()
    ok('off-road a conferir: Confirmar km, sem Recalcular',pg.locator('.daycard [data-act=legOk]').count()==1 and pg.locator('.daycard [data-act=legCalc]').count()==0)
    pg.click('.daycard [data-act=legOk]');W()
    ok('confirmar tira o aviso',not st()['dias'][4]['paradas'][3]['trecho'].get('conf'))
    pg.evaluate("()=>document.querySelector('#app [data-act=dest]').click()");W(600)
    ok('janela destino off-road sem Recalcular pelo mapa',not pg.is_visible('#trBtns [data-act=geoRoute]') and pg.is_visible('#gpxBtn'))
    pg.click('#sheet [data-act=close]');W()
    # recalcular com valor muito diferente pergunta
    s3=json.loads(json.dumps(s));s3['trips'][0]['dias'][4]['paradas'][2]['trecho']['conf']=True
    pg.goto(U);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(s3));pg.reload();W();pg.goto(U+'#plano');W()
    pg.evaluate("()=>[...document.querySelectorAll('[data-act=day]')][4].click()");W()
    pg.click('.daycard [data-act=legCalc]');W(1500)
    ok('valor muito diferente: mostra os dois e pergunta',pg.locator('#ov.show').count()==1 and 'O mapa achou outro valor' in pg.inner_text('#shT') and '147 km' in pg.inner_text('#sheet'),pg.inner_text('#sheet') if pg.locator('#ov.show').count() else pg.inner_text('#toast'))
    pg.click('#sheet [data-act=close]');W()
    ok('manter não troca o trecho',st()['dias'][4]['paradas'][2]['trecho']['km']==147)
    ok('sem erros',not e,e);b.close()
f=[x for x in R if not x[1]];print(f'{len(R)-len(f)}/{len(R)} ok')
for x in f:print('FALHOU',x[0],'->',str(x[2])[:300])
