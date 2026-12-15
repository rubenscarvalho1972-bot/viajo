# 15/12 (Rubens): pernoite com "Abastecer: Ao chegar / Na saída de amanhã / Não"; sugere a saída (a não ser de madrugada)
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
SETUP="""(h2)=>{const S=__V.S();S.trips=[];S.casa='Rua A, 1';S.car={modelo:'T',comb:'Diesel',tanque:60,kml:{estrada:10,terra:8,offroad:5,trilha:4}};
 const t=__V.newTrip({nome:'F',inicio:'2027-03-01',fim:'2027-03-02',pessoas:['A']});t.origem='casa';t.preco=6;
 const mk=(id,tipo,hora,km)=>({id,tipo,hora,local:id,custo:0,nota:'',trecho:{km:km||0,min:km||0,terreno:'estrada'}});
 t.dias[0].paradas=[mk('S0','saida','08:00'),{...mk('E1','hospedagem','15:00',400),local:'Lages (SC)',geo:{lat:-27.8,lon:-50.3},hosp:{tipo:'hotel',valor:0}}];
 t.dias[1].paradas=[mk('S1','saida',h2),{...mk('E2','chegada','16:00',400),local:'Casa'}];
 S.trips.push(t);S.cur=t.id;__V.syncOrigins(t);localStorage.setItem('viajo.v1',JSON.stringify(S));__V.render()}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':360,'height':800});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto('file:///tmp/test.html');pg.wait_for_timeout(300);pg.evaluate(SETUP,'07:30')
    pg.goto('file:///tmp/test.html#plano');pg.wait_for_timeout(500);pg.locator('#app [data-act=dest][data-i="0"]').first.click();pg.wait_for_timeout(600);pg.evaluate("document.querySelector('#hospDet').open=true")
    st=pg.inner_text('#sheet')
    ok('pernoite: três opções de abastecer',all(x in st for x in ['Ao chegar','Na saída de amanhã','Não']),st[:600])
    ok('sugere a saída de amanhã (07:30)','Sugerido: na saída de amanhã (07:30)' in st)
    pg.evaluate("document.querySelector('#hospDet').open=true");pg.click('#sheet .chips[data-name=hAb] button[data-v=saida]');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(800)
    if pg.locator('#ov.show').count():pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(600)
    v=pg.evaluate("()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips[0];const c=__V.calc(t);const s1=c.items.find(i=>i.p===t.dias[1].paradas[0]),e1=c.items.find(i=>i.p===t.dias[0].paradas[1]);return {s1t:t.dias[1].paradas[0].tambem||[],e1t:t.dias[0].paradas[1].tambem||[],s1fill:s1&&s1.fillL,e1fill:e1&&e1.fillL}}")
    ok('a saída do dia 2 fica com abastecer; o pernoite não',('abastecimento' in v['s1t']) and ('abastecimento' not in v['e1t']),v)
    ok('o combustível enche na saída do dia 2 (40 L rodados no dia 1)',abs((v['s1fill'] or 0)-40)<0.6 and not v['e1fill'],v)
    pg.evaluate(SETUP,'04:30');pg.goto('file:///tmp/test.html#plano');pg.wait_for_timeout(500);pg.locator('#app [data-act=dest][data-i="0"]').first.click();pg.wait_for_timeout(600);pg.evaluate("document.querySelector('#hospDet').open=true")
    ok('saída de madrugada (04:30): sugere abastecer ao chegar','Sugerido: ao chegar (amanhã a saída é de madrugada, 04:30)' in pg.inner_text('#sheet'),pg.inner_text('#sheet')[:600])
    ok('sem erros',not errs,errs)
    b.close()
for n,c,x in R:
    if not c:print('FALHOU:',n,'->',x)
print(f"{sum(c for _,c,_ in R)}/{len(R)}"+(' ok' if all(c for _,c,_ in R) else ''))
