import re
# 0.9.46 (11/12, Formatura): Diário com "Hoje" + "Sua viagem"; dias livres seguem o calendário;
# "Navegar até" coerente com o km mostrado; centavos automáticos nos campos de dinheiro
import sys,os,json,copy
H='/home/claude/viajo-repo/tests/bateria';sys.path.insert(0,H);__file__=H+'/robo.py'
sys.argv=['robo.py',os.environ.get('UXAPP','/home/claude/app/index.html'),'/home/claude/viajo-repo/tests/mapa/viagens.json','/tmp/v49','varredura','1']
src=open(__file__).read().replace('if __name__=="__main__":main()','');exec(compile(src,'robo','exec'))
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else x)))
CLK="{const T=new Date('%s').getTime(),f=Date.now,o=T-f();Date.now=()=>f()+o;const _D=Date;Date=class extends _D{constructor(...a){if(a.length)super(...a);else super(_D.now())}static now(){return _D.now()}}}"
def page(b,st,clock,h='#diario'):
    pg=b.new_page(viewport={'width':390,'height':900});err=[];pg.on('pageerror',lambda e:err.append(str(e)[:200]));pg.route('**/*',mock)
    pg.add_init_script(CLK%clock);pg.goto(BLANK);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(st));pg.goto(APPURL+h);pg.wait_for_timeout(1500);return pg,err
def trip(pg,tid):return [x for x in json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))['trips'] if x['id']==tid][0]
OKB='#sheet [data-act=sheetOk]'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    st=copy.deepcopy(B0);t=[x for x in st['trips'] if x['nome'].startswith('Formatura')][0];st['cur']=t['id']
    D=t['dias'];ps=D[0]['paradas'];t['status']='andamento';t['lock']={'ts':'2026-12-10T18:00','car':st.get('car',{}),'prm':{'preco':7,'galoes':0,'n':len(t['pessoas']),'margem':10}}
    t['regs']=[{'id':'a1','ts':'2026-12-10T18:00','tipo':'saida','pid':ps[0]['id'],'hod':1000,'start':True,'dia':0},
               {'id':'a2','ts':'2026-12-10T21:25','tipo':'chegada','pid':ps[1]['id'],'hod':1180},{'id':'a3','ts':'2026-12-10T21:30','tipo':'saida','pid':ps[1]['id'],'hod':1180},
               {'id':'a4','ts':'2026-12-11T02:30','tipo':'chegada','pid':ps[-1]['id'],'hod':1543},
               {'id':'g1','ts':'2026-12-10T21:26','tipo':'gasto','cat':'refeicao','valor':58,'moeda':'BRL','por':0,'dia':0}]
    t['fech']={D[0]['id']:'2026-12-11T02:40'};t['bkDia']={D[0]['id']:1}
    # sexta (dia livre 2)
    pg,err=page(b,st,'2026-12-11T11:00:00-03:00');tx=pg.locator('#app').inner_text()
    ok('sexta: topo "Hoje · sex 11/12 · Dia 2 de 4"','Hoje · sex 11/12 · Dia 2 de 4' in tx,tx[:300]);ok('sexta: "Dia livre em Florianópolis"','Dia livre em Florianópolis' in tx)
    ok('sexta: lista "Sua viagem" com 4 dias',pg.locator('details.dday').count()==4)
    ok('sexta: dia 1 feito com km, tempo e gasto',re.search(r'543 km · 8h30 · R\$\xa0[0-9.]+',tx) is not None,tx)
    ok('sexta: dia 2 marcado HOJE',pg.locator('details.dday').nth(1).locator('.dhj').count()==1)
    ok('sexta: dia 4 com saída e km previstos',bool(__import__('re').search(r'Dia 4 · dom 13/12[\s\S]*saída [0-9—:]+ · [\d.]+ km',tx)))
    ok('sexta: "Saí… começar o dia 4" escondido',pg.locator('[data-act=regNext]:visible').count()==0)
    pg.locator('details.dday').nth(3).locator('summary').click();pg.wait_for_timeout(300)
    ok('sexta: tocar no dia 4 mostra o Saí',pg.locator('[data-act=regNext]:visible').count()==1)
    ok('sexta: sem Pedágio/Parada extra no topo',pg.locator('[data-act=reg][data-k=pedagio]').count()==0)
    # centavos automáticos
    pg.locator('[data-act=reg][data-k=gasto]').first.click();pg.wait_for_timeout(500)
    pg.locator('#rValorG').press_sequentially('19,90');v=pg.input_value('#rValorG');ok('centavos: 1990 vira 19,90',v=='19,90',v)
    pg.locator(OKB).first.click();pg.wait_for_timeout(700);tt=trip(pg,t['id']);g=[r for r in tt['regs'] if r['tipo']=='gasto' and r['id']!='g1']
    ok('centavos: salvo 19,90 no dia 2',g and abs(g[-1]['valor']-19.9)<.001 and g[-1].get('dia')==1,g);pg.close()
    # sábado: dia 3 sem ter encerrado o dia 2
    pg,err2=page(b,st,'2026-12-12T10:00:00-03:00');tx=pg.locator('#app').inner_text()
    ok('sábado: topo "Hoje · sáb 12/12 · Dia 3 de 4"','Hoje · sáb 12/12 · Dia 3 de 4' in tx,tx[:200])
    pg.locator('[data-act=reg][data-k=gasto]').first.click();pg.wait_for_timeout(500);pg.locator('#rValorG').press_sequentially('58')
    ok('vírgula: 58 vira 58,00',(pg.evaluate("document.activeElement.blur()") or pg.input_value('#rValorG'))=='58,00');pg.locator(OKB).first.click();pg.wait_for_timeout(700)
    g=[r for r in trip(pg,t['id'])['regs'] if r['tipo']=='gasto' and r['id']!='g1']
    ok('sábado: gasto vai para o dia 3',g and g[-1].get('dia')==2 and g[-1]['valor']==58,g)
    # editar gasto antigo mantém o valor
    pg.locator('details.dday').nth(0).locator('summary').click();pg.wait_for_timeout(300)
    pg.locator('details.dday').nth(0).locator('[data-act=editReg][data-id=g1]').first.click();pg.wait_for_timeout(500)
    ok('editar gasto: campo mostra 58,00',pg.input_value('#rValorG')=='58,00',pg.input_value('#rValorG'))
    pg.locator(OKB).first.click();pg.wait_for_timeout(600);g1=[r for r in trip(pg,t['id'])['regs'] if r['id']=='g1'][0]
    ok('editar gasto: valor continua 58',g1['valor']==58,g1);pg.close()
    # domingo: cartão de estrada no topo, "Até X" coerente com o Navegar
    pg,err3=page(b,st,'2026-12-13T07:30:00-03:00');tx=pg.locator('#app').inner_text()
    ok('domingo: Saí do dia 4 no topo',pg.locator('[data-act=regNext]:visible').count()==1)
    nav=pg.locator('a.btn:has-text("Navegar até")').first.inner_text().replace('Navegar até','').strip()
    ok('domingo: km mostrado é até o mesmo lugar do Navegar',('Até '+nav) in tx,(nav,tx[:400]))
    ok('domingo: dia 4 HOJE e aberto',pg.locator('details.dday[open]').count()==1 and pg.locator('details.dday[open] .dhj').count()==1)
    # combustível: centavos no total e conta automática
    pg.evaluate("document.querySelectorAll('details.dmore').forEach(d=>d.open=true)");pg.evaluate("()=>{const b=document.createElement('button');b.dataset.act='reg';b.dataset.k='abastecer';b.style.cssText='position:fixed;top:0;left:0;z-index:9';document.querySelector('#app').appendChild(b);b.click()}");pg.wait_for_timeout(500)
    if pg.locator('#rPl').count():
        pg.evaluate("""()=>{for(const [i,v] of [['rPl','6,49'],['rLit','10']]){const e=document.getElementById(i);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}}""");pg.wait_for_timeout(200)
        ok('combustível: total calculado 64,90',pg.input_value('#rValor')=='64,90',pg.input_value('#rValor'))
    pg.close()
    # domingo depois do Saí: próxima parada é sugerida (sem endereço); o Navegar continua, até a próxima parada de verdade (0.9.47)
    st4=copy.deepcopy(st);t4=[x for x in st4['trips'] if x['id']==t['id']][0];p4=t4['dias'][3]['paradas']
    t4['regs'].append({'id':'s4','ts':'2026-12-13T07:50','tipo':'saida','pid':p4[0]['id'],'hod':1543,'start':True,'dia':3})
    pg,err4=page(b,st4,'2026-12-13T07:55:00-03:00');nv=pg.locator('a.btn:has-text("Navegar até")')
    ok('depois do Saí: botão Navegar visível',nv.count()==1 and nv.first.is_visible(),pg.locator('#app').inner_text()[:300])
    ok('depois do Saí: Navegar vai até Casa (a sugerida não tem endereço)',nv.count()==1 and 'Casa' in nv.first.inner_text())
    ok('sem erro JS',not(err or err2 or err3 or err4),(err,err2,err3,err4));pg.close()
    b.close()
print('\n%d/%d'%(sum(1 for _,c in R if c),len(R)))
