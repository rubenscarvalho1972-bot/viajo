import json
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
F=json.load(open('/home/claude/viajo-repo/tests/emulador/fixtures.json'))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto('file:///tmp/test.html');pg.wait_for_timeout(200)
    pg.evaluate("s=>{const S=JSON.parse(s);__V.setS(S)}",F['pantanal'])
    v=pg.evaluate("""()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);__V.lockPlan(t,'2027-07-13T06:30');t.status='andamento';t.regs=[];
      const p0=t.dias[0].paradas[0];t.regs.push({id:'a',tipo:'saida',pid:p0.id,ts:'2027-07-13T06:30',hod:1000});
      let c=__V.calc(t);const r0={prog:c.prog,progP:c.progP,BP:__V.planNow(c,c.progP)};
      t.regs.push({id:'b',tipo:'gasto',cat:'combustivel',valor:250,ts:'2027-07-13T09:00',por:0});
      t.regs.push({id:'c',tipo:'gasto',cat:'pedagio',valor:9,ts:'2027-07-13T09:05',por:0});
      c=__V.calc(t);const r1={prog:c.prog,progP:c.progP,BP:__V.planNow(c,c.progP),next:c.items[1].tot,real:c.totReal};
      return {r0,r1}}""")
    ok('só a saída: previsto até aqui é o do ponto de saída',v['r0']['progP']==v['r0']['prog']==0,v)
    ok('gasto depois da saída: conta a próxima parada',v['r1']['progP']==1 and v['r1']['BP']>0,v)
    ok('sem erros',not errs,errs)
    b.close()
bad=[r for r in R if not r[1]]
print(f'{len(R)-len(bad)}/{len(R)} ok' if not bad else '\n'.join('FALHOU: '+r[0]+' -> '+str(r[2]) for r in bad))
