import json
FT=lambda pg:pg.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);return __V.faltaList(t).map(x=>x.l).join(' | ')}")
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
F=json.load(open('/home/claude/viajo-repo/tests/emulador/fixtures.json'));U='file:///tmp/test.html'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto(U);pg.evaluate("s=>localStorage.setItem('viajo.v1',s)",F['pantanal']);pg.reload();pg.wait_for_timeout(300)
    pg.evaluate("()=>{const S=__V.S();const t=__V.newTrip({nome:'Férias',inicio:'2027-12-22',fim:'2027-12-24'});S.trips.push(t);S.cur=t.id}");pg.goto(U+'#plano');pg.wait_for_timeout(300)
    ok('aviso aparece',('vieram de' in FT(pg)))
    pg.goto(U+'#config');pg.wait_for_timeout(300);pg.fill('#mAlm','60');pg.dispatch_event('#mAlm','input');pg.dispatch_event('#mAlm','change');pg.wait_for_timeout(600)
    pg.goto(U+'#plano');pg.wait_for_timeout(300)
    ok('mudar um valor tira o aviso','vieram de' not in FT(pg),FT(pg))
    pg.evaluate("()=>{const S=__V.S();const t=S.trips.find(x=>x.id===S.cur);delete t.refeicaoOk;}");pg.goto(U+'#viagens');pg.goto(U+'#plano');pg.wait_for_timeout(300)
    ok('valores já diferentes da origem (caso do Rubens): sem aviso','vieram de' not in FT(pg))
    v=pg.evaluate("()=>{const S=__V.S();const t=S.trips.find(x=>/Pantanal/.test(x.nome));for(let i=0;i<t.dias.length;i++){const d=t.dias[i],e=__V.dayEnd(d);if(d.tipo==='destino'&&e&&e.tipo==='hospedagem'){const h0=JSON.stringify(e.hosp);e.hosp=Object.assign({},e.hosp,{tipo:'amigos'});const a=__V.dayMeals(t,i).alm;e.hosp=JSON.parse(h0);const b=__V.dayMeals(t,i).alm;return [a,b,i]}}return null}")
    ok('dia livre com anfitriões: almoço zero; em hotel continua',v and v[0]['v']==0 and v[1]['v']>0,v)
    v=pg.evaluate("()=>{const S=__V.S();const t=S.trips.find(x=>/Pantanal/.test(x.nome));const i=t.dias.findIndex((d,k)=>k>0&&d.tipo==='destino');if(i<0)return null;const pd=t.dias[i-1],e0=__V.dayEnd(pd);e0.local='Cidade Nova (MS)';delete e0.geo;__V.syncOrigins(t);return [__V.dayEnd(t.dias[i]).local,i]}")
    ok('dia livre acompanha o destino do dia anterior',v and v[0]=='Cidade Nova (MS)',v)
    pg2=b.new_page();pg2.goto(U);pg2.evaluate("s=>localStorage.setItem('viajo.v1',s)",F['pantanal']);pg2.reload();pg2.wait_for_timeout(300)
    pg2.evaluate("()=>{const S=__V.S();const t=__V.newTrip({nome:'Outra',inicio:'2027-12-22',fim:'2027-12-24'});S.trips.push(t);S.cur=t.id}");pg2.goto(U+'#plano');pg2.wait_for_timeout(300)
    a1='vieram de' in FT(pg2);pg2.goto(U+'#config');pg2.wait_for_timeout(300);pg2.click('[data-act=saveCfg]');pg2.wait_for_timeout(400);pg2.goto(U+'#plano');pg2.wait_for_timeout(300)
    ok('Pronto em Dados confirma as refeições',a1 and 'vieram de' not in FT(pg2))
    ok('sem erros',not errs,errs);b.close()
bad=[r for r in R if not r[1]]
print(f'{len(R)-len(bad)}/{len(R)} ok' if not bad else '\n'.join('FALHOU: '+r[0]+' -> '+str(r[2]) for r in bad))
