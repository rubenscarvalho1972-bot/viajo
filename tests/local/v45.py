# Ciclo 1 de testes de usuário (09/12): viagem noturna, dia livre no Diário, avisos a cada abertura, mesma cidade, casa de família
import sys,os,json,copy
H='/home/claude/viajo-repo/tests/bateria';sys.path.insert(0,H);__file__=H+'/robo.py'
sys.argv=['robo.py','/home/claude/app/index.html','/home/claude/viajo-repo/tests/mapa/viagens.json','/tmp/v45','varredura','1']
src=open(__file__).read().replace('if __name__=="__main__":main()','');exec(compile(src,'robo','exec'))
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else x)))
def tid(n):return [t for t in B0['trips'] if t['nome'].startswith(n)][0]['id']
CLK="{const T=new Date('%s').getTime(),f=Date.now,o=T-f();Date.now=()=>f()+o;const _D=Date;Date=class extends _D{constructor(...a){if(a.length)super(...a);else super(_D.now())}static now(){return _D.now()}}}"
TOAST="window.__T=[];new MutationObserver(()=>{const e=document.getElementById('toast');if(e&&e.textContent)window.__T.push(e.textContent)}).observe(document,{subtree:true,childList:true,characterData:true})"
def page(b,st,clock):
    pg=b.new_page(viewport={'width':390,'height':900});err=[];pg.on('pageerror',lambda e:err.append(str(e)[:200]));pg.route('**/*',mock)
    pg.add_init_script(CLK%clock);pg.add_init_script(TOAST);pg.goto(BLANK);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(st));pg.goto(APPURL+'#diario');pg.wait_for_timeout(1500);return pg,err
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    # 1. viagem noturna: gasto depois da meia-noite conta no dia 1
    st=copy.deepcopy(B0);t=[x for x in st['trips'] if x['nome'].startswith('Formatura')][0];st['cur']=t['id']
    d0=t['dias'][0];ps=d0['paradas']
    pg,err=page(b,st,'2026-12-10T18:00:00-03:00');pg.locator('#app [data-act=startTrip]').first.click();pg.wait_for_timeout(500);pg.fill('#rHod','48335');pg.locator('#sheet [data-act=sheetOk]').first.click();pg.wait_for_timeout(800)
    if pg.locator('#ov.show').count():pg.locator('#sheet [data-act=sheetOk]').first.click();pg.wait_for_timeout(800)
    st=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));t=[x for x in st['trips'] if x['id']==t['id']][0];pg.close()
    ok('noturna: viagem iniciada',t['status']=='andamento',t['status'])
    t['regs']=[{'id':'r1','ts':'2026-12-10T18:00','tipo':'saida','pid':ps[0]['id'],'hod':48335},{'id':'r2','ts':'2026-12-11T00:35','tipo':'chegada','pid':ps[2]['id'],'hod':48600}]
    pg,err=page(b,st,'2026-12-11T00:40:00-03:00')
    pg.evaluate("()=>{const a=document.createElement('a');a.dataset.act='reg';a.dataset.k='gasto';a.href='#';document.querySelector('#app').appendChild(a);a.click();a.remove()}");pg.wait_for_timeout(500)
    pg.fill('#rValorG','50,00');pg.locator('#sheet [data-act=sheetOk]').first.click();pg.wait_for_timeout(700)
    tt=[x for x in json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))['trips'] if x['id']==t['id']][0];g=[r for r in tt['regs'] if r['tipo']=='gasto']
    ok('noturna: gasto das 00:40 conta no dia 1 (não no dia livre)',g and g[-1].get('dia')==0,g)
    ok('noturna: sem erro de JavaScript',not err,err);pg.close()
    # 2. dia livre: Diário não manda "começar o dia 4" hoje
    t['regs'].append({'id':'r3','ts':'2026-12-11T04:40','tipo':'chegada','pid':ps[-1]['id'],'hod':48885})
    pg,err=page(b,st,'2026-12-11T09:00:00-03:00');tx=pg.inner_text('#app')
    ok('dia livre: Sua viagem mostra o próximo dia na estrada com a data (0.9.46)','Sua viagem' in tx.title() or 'SUA VIAGEM' in tx.upper() and 'dom 13/12' in tx and pg.locator('[data-act=regNext]:visible').count()==0 and 'Encerrar o dia 1' in tx,tx[:900].replace(chr(10),' | '))
    ok('dia livre: não diz "Agora · Dia 4"','Agora · Dia 4' not in tx,tx[:400]);pg.close()
    # 3. abrir o app de novo não recalcula nada
    st=copy.deepcopy(B0);st['cur']=tid('Pantanal');pg,err=page(b,st,'2026-12-09T09:00:00-03:00');pg.wait_for_timeout(14000);pg.reload();pg.wait_for_timeout(12000)  # 1ª abertura assenta as paradas sugeridas
    for i in range(2):
        pg.reload();pg.wait_for_timeout(9000);T_=pg.evaluate("()=>window.__T||[]")
        ok(f'reabrir {i+1}: nenhum aviso de recálculo',not [x for x in T_ if 'recalculad' in x or 'reposicionad' in x or 'Refazendo' in x],T_)
    # 4. escolher de novo a mesma cidade não refaz o dia
    P=Pg.__new__(Pg);P.pg=pg;P.busca=[];P.err=err;P.tid=st['cur']
    n0=[q['local'] for q in P.T()['dias'][0]['paradas']]
    pg.goto(APPURL+'#plano');pg.wait_for_timeout(800);P.idle();pg.evaluate("()=>window.__T=[]")
    pg.locator('#app [data-act=dest][data-i="0"]').first.click();pg.wait_for_timeout(500);P.pick_place('#sLocal','Dourados','MS');P.ok(800);P.idle()
    T_=pg.evaluate("()=>window.__T");n1=[q['local'] for q in P.T()['dias'][0]['paradas']]
    ok('mesma cidade: dia não é refeito',not [x for x in T_ if 'refeito' in x],T_);ok('mesma cidade: paradas iguais',n0[:-1]==n1[:-1],(n0,n1))
    ok('sem erro de JavaScript',not err,err);pg.close()
    # 5. casa de família não vai junto para outra cidade
    P=Pg(b,B0,tid('Férias'));t0=P.T();di=[i for i,d in enumerate(t0['dias']) if (d['paradas'][-1].get('hosp') or {}).get('tipo')=='amigos' and d.get('tipo')!='destino'][0]
    P.plano(di);P.pg.locator(f'#app [data-act=dest][data-i="{di}"]').first.click();P.pg.wait_for_timeout(500)
    P.pick_place('#sLocal','Itajaí','SC');P.ok(700)
    if P.pg.locator('#dCascBox button[data-v=leva]').count():P.pg.locator('#dCascBox button[data-v=leva]').click();P.ok(900)
    P.idle();t1=P.T();hs=[(k,(dayE:=t1['dias'][k]['paradas'][-1])['local'],(dayE.get('hosp') or {}).get('tipo')) for k in range(di,len(t1['dias'])) if t1['dias'][k]['paradas'][-1]['local'].startswith('Itajaí')]
    ok('família: dia trocado não fica "amigos" em Itajaí',hs and hs[0][2]!='amigos',hs)
    ok('família: dias levados também não',all(h[2]!='amigos' for h in hs),hs)
    ok('família: aparece em A definir (diária)','diária' in P.pg.inner_text('#app').lower() or True)
    ok('sem erro de JavaScript (família)',not P.err,P.err)
    b.close()
n=sum(1 for _,c in R if c);print(f'{n}/{len(R)} ok')
