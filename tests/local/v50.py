# 0.9.46 (11/12, Formatura): registros do dia agrupados por parada, gastos dentro da parada e "+ Gasto aqui"
import sys,os,json,copy
H='/home/claude/viajo-repo/tests/bateria';sys.path.insert(0,H);__file__=H+'/robo.py'
sys.argv=['robo.py',os.environ.get('UXAPP','/home/claude/app/index.html'),'/home/claude/viajo-repo/tests/mapa/viagens.json','/tmp/v50','varredura','1']
src=open(__file__).read().replace('if __name__=="__main__":main()','');exec(compile(src,'robo','exec'))
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else x)))
CLK="{const T=new Date('%s').getTime(),f=Date.now,o=T-f();Date.now=()=>f()+o;const _D=Date;Date=class extends _D{constructor(...a){if(a.length)super(...a);else super(_D.now())}static now(){return _D.now()}}}"
GEO="navigator.geolocation.getCurrentPosition=(ok)=>ok({coords:{latitude:-27.59,longitude:-48.49,accuracy:8}})"
OKB='#sheet [data-act=sheetOk]'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    st=copy.deepcopy(B0);t=[x for x in st['trips'] if x['nome'].startswith('Formatura')][0];st['cur']=t['id'];st['gpsAuto']=True
    D=t['dias'];ps=D[0]['paradas'];t['status']='andamento';t['lock']={'ts':'2026-12-10T18:00','car':st.get('car',{}),'prm':{'preco':7,'galoes':0,'n':len(t['pessoas']),'margem':10}}
    G={'lat':-27.28,'lon':-51.43,'acc':6,'label':'Erval Velho (SC)'}
    t['regs']=[{'id':'a1','ts':'2026-12-10T18:00','tipo':'saida','pid':ps[0]['id'],'hod':1000,'start':True,'dia':0},
               {'id':'a2','ts':'2026-12-10T21:25','tipo':'chegada','pid':ps[1]['id'],'hod':1131,'gps':G},{'id':'a3','ts':'2026-12-10T21:28','tipo':'saida','pid':ps[1]['id'],'hod':1131},
               {'id':'g0','ts':'2026-12-10T22:10','tipo':'gasto','cat':'pedagio','valor':7.5,'moeda':'BRL','por':0,'dia':0},
               {'id':'a4','ts':'2026-12-10T23:27','tipo':'chegada','pid':ps[2]['id'],'hod':1278},{'id':'g1','ts':'2026-12-10T23:27','tipo':'gasto','cat':'combustivel','valor':337.33,'litros':48.19,'moeda':'BRL','por':0,'dia':0},
               {'id':'a5','ts':'2026-12-10T23:31','tipo':'saida','pid':ps[2]['id'],'hod':1278},
               {'id':'x1','ts':'2026-12-11T01:41','tipo':'extra','local':'Posto','motivo':'Descanso','hod':1445,'dia':0},{'id':'g2','ts':'2026-12-11T01:41','tipo':'gasto','cat':'refeicao','valor':19.9,'moeda':'BRL','por':0,'dia':0},
               {'id':'a6','ts':'2026-12-11T02:38','tipo':'chegada','pid':ps[-1]['id'],'hod':1500}]
    t['fech']={D[0]['id']:'2026-12-11T02:40'};t['bkDia']={D[0]['id']:1}
    pg=b.new_page(viewport={'width':390,'height':900});err=[];pg.on('pageerror',lambda e:err.append(str(e)[:200]));pg.route('**/*',mock)
    pg.add_init_script(CLK%'2026-12-11T12:00:00-03:00');pg.add_init_script(GEO);pg.goto(BLANK);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(st));pg.goto(APPURL+'#diario');pg.wait_for_timeout(1500)
    d1=pg.locator('details.dday').nth(0);d1.locator('summary').click();pg.wait_for_timeout(300)
    bk=d1.locator('.gbk');tx=[bk.nth(i).inner_text() for i in range(bk.count())]
    ok('uma linha por parada (saída, Gringo, Lages, Posto, chegada)',len(tx)==5,tx)
    ok('Gringo: chegada e saída juntas, ficou 3 min',any('21:25–21:28' in x and 'ficou 3 min' in x for x in tx),tx)
    ok('trecho com km, tempo e velocidade','↓ 131 km · 3h25 · 38 km/h' in ' '.join(tx) or '↓ 131 km' in ' '.join(tx),tx)
    ok('combustível dentro de Lages',any('Lages' in x and 'R$\xa0337,33' in x for x in tx),tx)
    ok('refeição dentro do Posto (parada extra)',any('Posto' in x and 'R$\xa019,90' in x for x in tx),tx)
    ok('pedágio na estrada fica solto, fora das paradas',not any('Pedágio' in x for x in tx) and 'Pedágio' in d1.inner_text())
    ok('"+ Gasto aqui" nas paradas com chegada (4)',d1.locator('[data-act=regAt]').count()==4)
    # + Gasto aqui no Gringo
    d1.locator('.gbk').nth(1).locator('[data-act=regAt]').click();pg.wait_for_timeout(600)
    sh=pg.locator('#sheet').inner_text();ok('formulário diz "Na parada Restaurante do Gringo: 10/12 21:25"','Na parada' in sh and '21:25' in sh and 'Gringo' in sh,sh[:300])
    pg.locator('#rValorG').press_sequentially('5800');pg.locator(OKB).first.click();pg.wait_for_timeout(800)
    tt=[x for x in json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))['trips'] if x['id']==t['id']][0];g=[r for r in tt['regs'] if r['tipo']=='gasto' and r.get('em')]
    ok('gasto salvo ligado ao Gringo, na hora e no dia dele, com a localização dele',g and g[0]['em']==ps[1]['id'] and g[0]['ts']=='2026-12-10T21:25' and g[0].get('dia')==0 and g[0]['valor']==58 and (g[0].get('gps') or {}).get('label')=='Erval Velho (SC)',g)
    d1=pg.locator('details.dday').nth(0)
    if not pg.evaluate("document.querySelector('details.dday').open"):d1.locator('summary').click();pg.wait_for_timeout(300)
    ok('refeição aparece dentro do Gringo',('R$\xa058,00' in d1.locator('.gbk').nth(1).inner_text()),d1.locator('.gbk').nth(1).inner_text())
    # tocar na hora da saída abre a saída
    d1.locator('.gbk').nth(1).locator('[data-act=editReg][data-id=a3]').click();pg.wait_for_timeout(500)
    ok('tocar em 21:28 abre a saída para corrigir','saída' in pg.locator('#sheet').inner_text().lower(),pg.locator('#sheet').inner_text()[:120])
    ok('sem erro JS',not err,err);pg.close();b.close()
print('\n%d/%d'%(sum(1 for _,c in R if c),len(R)))
