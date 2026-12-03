import json
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
F=json.load(open('/home/claude/viajo-repo/tests/emulador/fixtures.json'))
U='file:///tmp/test.html'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':394,'height':853});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto(U);pg.wait_for_timeout(200)
    pg.evaluate("s=>localStorage.setItem('viajo.v1',s)",F['pantanal'])
    pg.goto(U+'#config');pg.reload();pg.wait_for_timeout(400)
    tx=pg.inner_text('#app')
    ok('casa cadastrada: sem endereço na tela','Rua das Acácias' not in tx)
    ok('sem campos do acampamento',not pg.locator('#mCafeAc').count())
    ok('rótulo Café da manhã','Café da manhã' in tx)
    ok('sem botão paga com 1 participante',not pg.locator('.chips[data-name=pg0]').count())
    pg.click('[data-act=addP]');pg.wait_for_timeout(300);pg.click('[data-act=addP]');pg.wait_for_timeout(300)
    ok('botão paga com 3 participantes',pg.locator('.chips[data-name^=pg]').count()==3)
    pg.click('.chips[data-name=pg2] button');pg.wait_for_timeout(600)
    S=pg.evaluate("()=>JSON.parse(localStorage.getItem('viajo.v1'))");t=[x for x in S['trips'] if x['id']==S['cur']][0]
    ok('não paga gravado',t.get('np')==[False,False,True],t.get('np'))
    r=pg.evaluate("""()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);t.regs=[];const c={gastos:[{por:0,_v:300}],totReal:300};return __V.payers(t,c)}""")
    ok('rateio divide só entre quem paga (150)',abs(r['share']-150)<0.01 and abs(r['bal'][2])<0.01 and abs(r['bal'][1]+150)<0.01,r)
    pg.click('[data-act=rmP][data-i="0"]');pg.wait_for_timeout(300)
    S=pg.evaluate("()=>JSON.parse(localStorage.getItem('viajo.v1'))");t=[x for x in S['trips'] if x['id']==S['cur']][0]
    ok('remover participante ajusta quem não paga',t.get('np')==[False,True],t.get('np'))
    # pendência de compras
    has=pg.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);return t.dias.map((d,i)=>__V.dayPend(t,i).map(x=>x.l)).flat().filter(l=>/compras/.test(l)).length}")
    hasC=pg.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);return t.dias.some(d=>d.paradas.some(p=>p.tipo==='compras'||(p.tambem||[]).includes('compras')))}")
    ok('pendência de compras coerente',(has==0) if hasC else (has==1),(has,hasC))
    pg.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);t.dias.forEach(d=>d.paradas.forEach(p=>{if(p.tipo==='compras')p.tipo='passeio';p.tambem=(p.tambem||[]).filter(x=>x!=='compras')}))}")
    n=pg.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);return t.dias.map((d,i)=>__V.dayPend(t,i).map(x=>x.l)).flat().filter(l=>/compras/.test(l)).length}")
    ok('sem Compras e com acampamento: 1 pendência',n==1,n)
    ok('sem erros',not errs,errs)
    b.close()
bad=[r for r in R if not r[1]]
print(f'{len(R)-len(bad)}/{len(R)} ok' if not bad else '\n'.join('FALHOU: '+r[0]+' -> '+str(r[2]) for r in bad))
