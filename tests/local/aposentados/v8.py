from playwright.sync_api import sync_playwright
import json
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
bk=json.load(open('/home/claude/viajo-backup-expedicao-pantanal-2027-revisado.json'))['dados']
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':800});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto('file:///tmp/test.html');pg.wait_for_timeout(400)
    r=pg.evaluate("""(D)=>{const V=window.__V;V.setS(Object.assign(V.S(),D));const t=V.S().trips[0];const d4=()=>V.calc(t).days[3];
      const a=d4().cc.refeicao;t.dias[3].almocoV=45;const b2=d4().cc.refeicao;t.dias[3].almocoV=null;
      const d6=V.calc(t).days[5].cc.refeicao;return {a,b2,d6}}""",bk)
    ok('dia livre (Cuiabá) soma jantar 100 + almoço 70',abs(r['a']-170)<.01,r)
    ok('almoço do dia digitado substitui o automático',abs(r['b2']-145)<.01,r)
    ok('dia de deslocamento não ganha almoço automático',r['d6']==0,r)
    pg.goto('file:///home/claude/app/index.html');pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(bk));pg.reload();pg.goto('file:///home/claude/app/index.html#plano');pg.wait_for_timeout(300)
    pg.click('[data-act=day][data-i="3"]');pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('#app details:not(.card)')?.setAttribute('open','')");pg.wait_for_timeout(200)
    tx=pg.inner_text('#app');ok('linha Almoço aparece nos custos do dia livre','Almoço' in tx and 'dia livre · sem parada de refeição' in tx)
    pg.click('[data-act=ceEdit][data-k=almocoV]');pg.wait_for_timeout(300);ok('campo Almoço do dia no cartão',pg.locator('#ceIn').count()==1)
    ok('sem erros',not errs,errs);b.close()
f=[x for x in R if not x[1]];print(f'{len(R)-len(f)}/{len(R)} ok')
for x in f:print('FALHOU',x)
