import json
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
F=json.load(open('/home/claude/viajo-repo/tests/emulador/fixtures.json'));U='file:///tmp/test.html'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto(U);pg.evaluate("s=>localStorage.setItem('viajo.v1',s)",F['pantanal']);pg.reload();pg.wait_for_timeout(300)
    v=pg.evaluate("""()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);const i=t.dias.findIndex((d,k)=>k>0&&d.tipo==='destino');const pe=__V.dayEnd(t.dias[i-1]);pe.local='Cidade D (MS)';delete pe.geo;pe.hosp=Object.assign({},pe.hosp,{nome:'Hotel D',end:'Rua D, 1'});__V.syncOrigins(t);const e=__V.dayEnd(t.dias[i]);return [e.local,e.hosp.nome,e.hosp.end]}""")
    ok('A02 dia livre acompanha cidade e hotel da noite anterior',v==['Cidade D (MS)','Hotel D','Rua D, 1'],v)
    v=pg.evaluate("""()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);const d0=t.dias[0];const end=__V.dayEnd(d0);d0.paradas=d0.paradas.filter(x=>x!==end);__V.syncOrigins(t);const s1=t.dias[1].paradas[0];return [s1.local,s1.why]}""")
    ok('A03 sem destino no dia 1: saída do dia 2 fica pendente',v[0]=='' and 'defina' in v[1],v)
    pg.reload();pg.evaluate("s=>localStorage.setItem('viajo.v1',s)",F['pantanal']);pg.reload();pg.wait_for_timeout(300)
    n0=pg.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);return [t.dias.length,t.fim]}")
    pg.goto(U+'#config');pg.wait_for_timeout(300);pg.fill('#cFim',pg.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);return t.dias[3].data}"));pg.dispatch_event('#cFim','change');pg.click('[data-act=saveCfg]');pg.wait_for_timeout(400)
    n1=pg.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);return [t.dias.length,t.fim]}")
    ok('A04 encurtar com paradas nos dias cortados é recusado',n0==n1,(n0,n1))
    v=pg.evaluate("""()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);const c=__V.calc(t);const s=c.days.reduce((a,d)=>a+d.min,0);return [Math.round(c.mins),Math.round(s)]}""")
    ok('A05 tempo total = soma dos dias',abs(v[0]-v[1])<=2,v)
    pg.goto(U+'#diario');pg.wait_for_timeout(200)
    pg.evaluate("s=>localStorage.setItem('viajo.v1',s)",F['exemplo_andamento']);pg.reload();pg.wait_for_timeout(300)
    pg.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);t.moedas=[{cod:'USD',taxa:0}]}")
    pg.evaluate("()=>{const a=document.createElement('a');a.dataset.act='reg';a.dataset.k='gasto';a.href='#';document.querySelector('#app').appendChild(a);a.click();a.remove()}");pg.wait_for_timeout(300)
    if pg.locator('.chips[data-name=rMoe] button[data-v=USD]').count():
        pg.click('.chips[data-name=rMoe] button[data-v=USD]');pg.fill('#rValorG','100,00');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(300)
        ok('A06 moeda sem câmbio não salva',pg.locator('#ov.show').count()==1)
        pg.click('#sheet [data-act=close]');pg.wait_for_timeout(200)
    else: ok('A06 moeda (chip não apareceu)',False)
    r=pg.evaluate("()=>{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);const h=t.regs.filter(x=>+x.hod>0).sort((a,b)=>a.ts<b.ts?-1:1);return [h[0].id,h[0].hod,h[1].hod,h.length]}")
    pg.evaluate(f"()=>{{const a=document.createElement('button');a.dataset.act='editReg';a.dataset.id='{r[0]}';a.id='fk';document.querySelector('#app').appendChild(a)}}");pg.click('#fk');pg.wait_for_timeout(300)
    if pg.locator('#rHod').count():
        pg.fill('#rHod',str(r[2]+500));pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(300)
        h=pg.evaluate(f"()=>{{const S=__V.S(),t=S.trips.find(x=>x.id===S.cur);return t.regs.find(x=>x.id==='{r[0]}').hod}}")
        ok('A09 edição com hodômetro maior que o seguinte é recusada e o original fica',pg.locator('#ov.show').count()==1 and h==r[1],(h,r))
    else: ok('A09 (janela de edição não abriu)',False,pg.inner_text('#app')[:100])
    ok('sem erros',not errs,errs);b.close()
bad=[r for r in R if not r[1]]
print(f'{len(R)-len(bad)}/{len(R)} ok' if not bad else '\n'.join('FALHOU: '+r[0]+' -> '+str(r[2]) for r in bad))
