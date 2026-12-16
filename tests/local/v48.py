# 0.9.45 (11/12, achados da Formatura): hodômetro só na chegada, preço do litro só em combustível,
# aviso de valor fora do normal, GPS de gasto lançado depois, backup do dia pedido uma vez
import sys,os,json,copy
H='/home/claude/viajo-repo/tests/bateria';sys.path.insert(0,H);__file__=H+'/robo.py'
sys.argv=['robo.py',os.environ.get('UXAPP','/home/claude/app/index.html'),'/home/claude/viajo-repo/tests/mapa/viagens.json','/tmp/v48','varredura','1']
src=open(__file__).read().replace('if __name__=="__main__":main()','');exec(compile(src,'robo','exec'))
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else x)))
CLK="{const T=new Date('%s').getTime(),f=Date.now,o=T-f();Date.now=()=>f()+o;const _D=Date;Date=class extends _D{constructor(...a){if(a.length)super(...a);else super(_D.now())}static now(){return _D.now()}}}"
TOAST="window.__T=[];new MutationObserver(()=>{const e=document.getElementById('toast');if(e&&e.textContent)window.__T.push(e.textContent)}).observe(document,{subtree:true,childList:true,characterData:true})"
GEO="navigator.geolocation.getCurrentPosition=(ok)=>ok({coords:{latitude:-27.59,longitude:-48.49,accuracy:8}})"
def page(b,st,clock,h='#diario'):
    pg=b.new_page(viewport={'width':390,'height':900});err=[];pg.on('pageerror',lambda e:err.append(str(e)[:200]));pg.route('**/*',mock)
    pg.add_init_script(CLK%clock);pg.add_init_script(TOAST);pg.add_init_script(GEO);pg.goto(BLANK);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(st));pg.goto(APPURL+h);pg.wait_for_timeout(1500);return pg,err
def trip(pg,tid):return [x for x in json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))['trips'] if x['id']==tid][0]
OKB='#sheet [data-act=sheetOk]'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    st=copy.deepcopy(B0);t=[x for x in st['trips'] if x['nome'].startswith('Formatura')][0];st['cur']=t['id'];st['gpsAuto']=True;st['gpsV']=2
    ps=t['dias'][0]['paradas'];mid=ps[2]
    t['status']='andamento';t['lock']={'ts':'2026-12-10T18:00','car':st.get('car',{}),'prm':{'preco':7,'galoes':0,'n':len(t['pessoas']),'margem':10}}
    t['regs']=[{'id':'r1','ts':'2026-12-10T18:00','tipo':'saida','pid':ps[0]['id'],'hod':48335,'start':True,'dia':0},{'id':'r2','ts':'2026-12-10T21:25','tipo':'chegada','pid':mid['id'],'hod':48500}]
    # 1. saída de parada do meio: hodômetro não aparece e é copiado da chegada
    pg,err=page(b,st,'2026-12-10T21:40:00-03:00')
    pg.evaluate("p=>{const b=document.createElement('button');b.dataset.act='regNext';b.dataset.k='saida';b.dataset.pid=p;b.id='xx';document.getElementById('app').appendChild(b)}",mid['id']);pg.click('#xx');pg.wait_for_timeout(600)
    ok('saída do meio: sem campo de hodômetro visível',pg.locator('#sheet #rHod[type=hidden]').count()==1 and pg.locator('#sheet input#rHod:visible').count()==0)
    pg.locator(OKB).first.click();pg.wait_for_timeout(700);tt=trip(pg,t['id']);s=[r for r in tt['regs'] if r['tipo']=='saida' and r['pid']==mid['id']]
    ok('saída do meio: hodômetro copiado da chegada (48500)',s and s[-1].get('hod')==48500,s);ok('saída do meio: sem erro JS',not err,err);pg.close()
    # 1b. saída do dia continua pedindo
    st2=copy.deepcopy(st);t2=[x for x in st2['trips'] if x['id']==t['id']][0];t2['regs']=t2['regs'][:0]
    pg,err=page(b,st2,'2026-12-10T17:55:00-03:00')
    pg.evaluate("p=>{const b=document.createElement('button');b.dataset.act='regNext';b.dataset.k='saida';b.dataset.pid=p;b.id='xx';document.getElementById('app').appendChild(b)}",ps[0]['id']);pg.click('#xx');pg.wait_for_timeout(600)
    ok('saída do dia: hodômetro continua visível',pg.locator('#sheet input#rHod:visible').count()==1);pg.close()
    # 2. gasto de refeição: sem preço do litro; aviso de valor; ✓ de novo salva
    pg,err=page(b,st,'2026-12-11T03:15:00-03:00')
    pg.evaluate("()=>{const a=document.createElement('a');a.dataset.act='reg';a.dataset.k='gasto';a.href='#';document.querySelector('#app').appendChild(a);a.click();a.remove()}");pg.wait_for_timeout(600)
    pg.evaluate("document.querySelectorAll('#sheet details').forEach(d=>d.open=true)");pg.wait_for_timeout(200)
    ok('refeição: preço do litro escondido',pg.locator('#sheet #rPl:visible').count()==0)
    pg.fill('#rValorG','19900,00');pg.locator(OKB).first.click();pg.wait_for_timeout(600)
    T_=pg.evaluate('window.__T');ok('valor 19.900 em refeição: aviso e não salva',any('Centavos' in x for x in T_) and pg.locator('#ov.show').count()==1,T_)
    pg.fill('#rValorG','19,90');pg.locator(OKB).first.click();pg.wait_for_timeout(600);tt=trip(pg,t['id']);g=[r for r in tt['regs'] if r['tipo']=='gasto']
    ok('valor corrigido 19,90 salva',g and abs(g[-1]['valor']-19.9)<.001,g);pg.close()
    pg,err=page(b,st,'2026-12-11T03:15:00-03:00')
    pg.evaluate("()=>{const a=document.createElement('a');a.dataset.act='reg';a.dataset.k='gasto';a.href='#';document.querySelector('#app').appendChild(a);a.click();a.remove()}");pg.wait_for_timeout(600);pg.fill('#rValorG','1800,00');pg.locator(OKB).first.click();pg.wait_for_timeout(500);pg.locator(OKB).first.click();pg.wait_for_timeout(700)
    tt=trip(pg,t['id']);g=[r for r in tt['regs'] if r['tipo']=='gasto']
    ok('valor alto confirmado (✓ duas vezes) salva',g and g[-1]['valor']==1800,g);ok('gasto agora: com GPS',g and g[-1].get('gps'),g[-1] if g else None)
    # 3. gasto lançado depois (hora trocada para 21:25 de ontem): sem o GPS de agora
    pg.evaluate("()=>{const a=document.createElement('a');a.dataset.act='reg';a.dataset.k='gasto';a.href='#';document.querySelector('#app').appendChild(a);a.click();a.remove()}");pg.wait_for_timeout(600)
    pg.locator('#sheet [data-act=tsShow]').first.click();pg.wait_for_timeout(200);pg.fill('#rTs','2026-12-10T21:25');pg.fill('#rValorG','58,00');pg.locator(OKB).first.click();pg.wait_for_timeout(700)
    tt=trip(pg,t['id']);g=[r for r in tt['regs'] if r['tipo']=='gasto' and r['ts']=='2026-12-10T21:25']
    ok('gasto lançado depois: no dia 1 e sem GPS de agora',g and g[0].get('dia')==0 and not g[0].get('gps'),g);ok('gastos: sem erro JS',not err,err);pg.close()
    # 4. backup do dia: pedido ao encerrar; ao reencerrar depois de reabrir, não pede de novo
    st3=copy.deepcopy(st);t3=[x for x in st3['trips'] if x['id']==t['id']][0];end=ps[-1]
    t3['regs']+=[{'id':'r3','ts':'2026-12-10T21:30','tipo':'saida','pid':mid['id'],'hod':48500},{'id':'r4','ts':'2026-12-11T02:38','tipo':'chegada','pid':end['id'],'hod':48900}]
    def fechar(pg):
        pg.locator('#app [data-act=fech]').first.click();pg.wait_for_timeout(600);pg.locator(OKB).first.click();pg.wait_for_timeout(900)
        a=pg.locator('#ov.show').count()>0 and 'Backup' in pg.locator('#sheet').inner_text();
        if pg.locator('#ov.show').count():pg.locator('#sheet [data-act=sheetX], #sheet [data-act=close]').first.click();pg.wait_for_timeout(400)
        return a
    pg,err=page(b,st3,'2026-12-11T02:39:00-03:00');a1=fechar(pg);ok('encerrar o dia 1: pede backup',a1)
    s4=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));t4=[x for x in s4['trips'] if x['id']==t['id']][0];pg.close()
    del t4['fech'][t4['dias'][0]['id']]
    pg,err=page(b,s4,'2026-12-11T03:14:00-03:00');a2=fechar(pg);ok('reencerrar o dia 1: não pede backup de novo',not a2);ok('backup: sem erro JS',not err,err);pg.close()
    b.close()
print('\n%d/%d'%(sum(1 for _,c in R if c),len(R)))
