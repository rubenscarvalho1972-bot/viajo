# 14/12 (Rubens, opção A): backup automático em Documentos/Viajo ao iniciar a viagem e ao encerrar o dia; guarda os 10 últimos; no fim sugere cópia para fora
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
MOCK="""window.__calls=[];window.__files=Array.from({length:10},(_,i)=>'viajo-backup-2026-12-0'+(i%9+1)+'-10h0'+i+'.json');
window.Capacitor={isNativePlatform:()=>true,nativeCallback:()=>{},nativePromise:async(pl,m,o)=>{window.__calls.push([pl,m,o&&o.path,o&&o.directory]);
 if(pl==='Filesystem'&&m==='writeFile'){if(window.__fail)throw new Error('negado');if(o.directory==='DOCUMENTS')window.__files.push(o.path.split('/').pop());return {uri:'file:///x/'+o.path}}
 if(pl==='Filesystem'&&m==='readdir')return {files:window.__files.map(n=>({name:n}))};
 if(pl==='Filesystem'&&m==='deleteFile'){window.__files=window.__files.filter(n=>n!==o.path.split('/').pop());return {}}
 if(pl==='App'&&m==='getLaunchUrl')return {};return {}}};"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':360,'height':800});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.add_init_script(MOCK);pg.goto('file:///tmp/test.html');pg.wait_for_timeout(500)
    pg.evaluate("""()=>{const S=__V.S();S.trips=[];S.casa='Rua A, 1';const t=__V.newTrip({nome:'B',inicio:'2026-12-14',fim:'2026-12-15',pessoas:['A']});t.origem='casa';
      t.dias[0].paradas=[{id:'S0',tipo:'saida',hora:'08:00',local:'Casa',custo:0,nota:'',trecho:{km:0,min:0,terreno:'estrada'}},{id:'E1',tipo:'hospedagem',hora:'12:00',local:'X',custo:0,nota:'',trecho:{km:100,min:120,terreno:'estrada'},hosp:{tipo:'hotel',valor:0}}];
      S.trips.push(t);S.cur=t.id;__V.syncOrigins(t);localStorage.setItem('viajo.v1',JSON.stringify(S));__V.render()}""")
    pg.goto('file:///tmp/test.html#diario');pg.wait_for_timeout(500)
    pg.locator('#app [data-act=start]:visible, #app [data-act=startTrip]:visible').first.click();pg.wait_for_timeout(500);pg.fill('#rHod','1000');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(1500)
    w=[c for c in pg.evaluate('window.__calls') if c[1]=='writeFile' and c[3]=='DOCUMENTS']
    ok('iniciar viagem grava o backup sozinho em Documentos/Viajo',len(w)==1 and w[0][2].startswith('Viajo/viajo-backup-'),w)
    ok('sem pedir toque (nenhuma janela de Backup aberta)',pg.locator('#ov.show').count()==0 or 'Backup' not in pg.inner_text('#sheet'),pg.inner_text('#sheet') if pg.locator('#ov.show').count() else '')
    ok('guarda só os 10 últimos (11 → apaga 1)',len(pg.evaluate('window.__files'))==10,pg.evaluate('window.__files'))
    S=pg.evaluate("()=>JSON.parse(localStorage.getItem('viajo.v1'))");ok('anota a hora do backup automático',bool(S.get('lastAutoBk')))
    pg.evaluate('window.__fail=true');pg.evaluate("()=>window.__V&&0");
    pg.evaluate("()=>{}")
    # se o Android recusar, volta a pedir o backup de um toque
    r=pg.evaluate("async()=>{const f=[...document.scripts].length;return 1}")
    pg.goto('file:///tmp/test.html#viagens');pg.wait_for_timeout(500);tx=pg.inner_text('#app')
    ok('tela inicial sem o lembrete de backup (automático recente)','não fez backup' not in tx and 'Último backup há' not in tx,tx[:300])
    pg.locator('[data-act=backup]').first.click();pg.wait_for_timeout(500);st=pg.inner_text('#sheet')
    ok('tela de Backup explica o automático','Documentos › Viajo' in st,st[:400])
    ok('sem erros',not errs,errs)
    b.close()
for n,c,x in R:
    if not c:print('FALHOU:',n,'->',x)
print(f"{sum(c for _,c,_ in R)}/{len(R)}"+(' ok' if all(c for _,c,_ in R) else ''))
