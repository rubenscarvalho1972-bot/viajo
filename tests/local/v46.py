# Tempo de permanência ("Fica") e tipo "Passar por" (Rubens, 09/12)
import sys,os,json,copy
H='/home/claude/viajo-repo/tests/bateria';sys.path.insert(0,H);__file__=H+'/robo.py'
sys.argv=['robo.py','/home/claude/app/index.html','/home/claude/viajo-repo/tests/mapa/viagens.json','/tmp/v46','varredura','1']
src=open(__file__).read().replace('if __name__=="__main__":main()','');exec(compile(src,'robo','exec'))
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else x)))
def tid(n):return [t for t in B0['trips'] if t['nome'].startswith(n)][0]['id']
SIM="""(a)=>{const B=window.__B,t=B.S().trips.find(x=>x.id===a.tid),sm=B.simulate(t),d=t.dias[a.di];return d.paradas.map(p=>[p.tipo,p.local,sm.arr[p.id],sm.dep[p.id]])}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    P=Pg(b,B0,tid('Formatura'));pg=P.pg
    s0=pg.evaluate(SIM,{'tid':P.tid,'di':0})
    ok('padrões iguais aos de antes (refeição 60, abastecer 15)',all((x[3]-x[2])==({'refeicao':60,'abastecimento':15}.get(x[0],x[3]-x[2])) for x in s0[1:-1] if x[2] is not None),s0)
    g=[q for q in P.T()['dias'][0]['paradas'] if q['tipo']=='refeicao'][0]
    P.plano(0);pg.locator(f'#app [data-act=editStop][data-id="{g["id"]}"]').click();pg.wait_for_timeout(500)
    ok('Fica mostra o padrão 1:00',pg.input_value('#sFica')=='1:00',pg.input_value('#sFica'))
    ok('Não para só no Passar por',not pg.is_visible('#npBox'))
    pg.fill('#sFica','0:30');P.ok(700);P.idle()
    s1=pg.evaluate(SIM,{'tid':P.tid,'di':0});i=[k for k,x in enumerate(s1) if x[0]=='refeicao'][0]
    ok('Fica 0:30 salva e vale na conta',s1[i][3]-s1[i][2]==30 and [q for q in P.T()['dias'][0]['paradas'] if q['id']==g['id']][0].get('fica')==30,s1[i])
    ok('horários seguintes adiantam 30 min',abs((s0[-1][2]-s1[-1][2])-30)<=1,(s0[-1],s1[-1]))
    ok('cartão mostra "fica 30 min"','fica 30 min' in pg.inner_text('#app').replace('\n',' '),pg.inner_text('#app')[:600])
    pg.locator(f'#app [data-act=editStop][data-id="{g["id"]}"]').click();pg.wait_for_timeout(500);pg.fill('#sFica','40');P.ok(700);P.idle()
    ok('Fica aceita só minutos ("40")',[q for q in P.T()['dias'][0]['paradas'] if q['id']==g['id']][0].get('fica')==40)
    pg.locator(f'#app [data-act=editStop][data-id="{g["id"]}"]').click();pg.wait_for_timeout(500);pg.fill('#sFica','1:00');P.ok(700);P.idle()
    ok('voltar ao padrão apaga o valor próprio','fica' not in [q for q in P.T()['dias'][0]['paradas'] if q['id']==g['id']][0])
    # Passar por
    pg.locator('#app [data-act=addStop]').first.click();pg.wait_for_timeout(500);pg.locator('#sheet .chips[data-name=sTipo] button[data-v=passar]').click();pg.wait_for_timeout(300)
    ok('Passar por: Fica 0:10 e botão Não para',pg.input_value('#sFica')=='0:10' and pg.is_visible('#npBox'),pg.input_value('#sFica'))
    ok('Passar por: sem campo de custo',not pg.is_visible('#sCusto'))
    pg.fill('#sNome','Casa do Sogro');P.pick_place('#sLocal','Xanxerê','SC');P.ok(900);P.idle()
    ps=P.T()['dias'][0]['paradas'];sp=[q for q in ps if q['tipo']=='passar']
    ok('Passar por salvo no caminho',len(sp)==1 and ps.index(sp[0])==1,[(q['tipo'],q['local']) for q in ps])
    s2=pg.evaluate(SIM,{'tid':P.tid,'di':0});j=[k for k,x in enumerate(s2) if x[0]=='passar'][0]
    ok('Passar por fica 10 min',s2[j][3]-s2[j][2]==10,s2[j])
    c=pg.evaluate("(a)=>{const B=window.__B,t=B.S().trips.find(x=>x.id===a);const c=B.calc(t);const it=c.items.find(i=>i.p.tipo==='passar');return [it.tot,it.custo,it.lan||0]}",P.tid)
    ok('Passar por sem custo (exceto combustível do trecho)',c[1]==0 and c[2]==0,c)
    sug=pg.evaluate("(a)=>{const B=window.__B,t=B.S().trips.find(x=>x.id===a);return B.simulate(t).sug.filter(x=>x.di===0&&x.kind==='add'&&t.dias[0].paradas.find(p=>p.id===x.pid)?.tipo==='passar').length}",P.tid)
    ok('nenhuma sugestão (almoço/abastecer) presa no Passar por',sug==0,sug)
    pg.locator(f'#app [data-act=editStop][data-id="{sp[0]["id"]}"]').click();pg.wait_for_timeout(500);pg.locator('#npBox button').click();pg.wait_for_timeout(200)
    ok('Não para: 0:00 e quadro travado',pg.input_value('#sFica')=='0:00' and pg.is_disabled('#sFica'))
    pg.locator('#npBox button').click();pg.wait_for_timeout(200);ok('desligar Não para volta 0:10',pg.input_value('#sFica')=='0:10',pg.input_value('#sFica'))
    pg.locator('#npBox button').click();pg.wait_for_timeout(200);P.ok(700);P.idle()
    sp=[q for q in P.T()['dias'][0]['paradas'] if q['tipo']=='passar'][0];ok('Não para salvo (fica 0)',sp.get('fica')==0,sp)
    pg.locator(f'#app [data-act=editStop][data-id="{sp["id"]}"]').click();pg.wait_for_timeout(500)
    ok('reabrir: Não para ligado',pg.locator('#npBox button.on').count()==1 and pg.input_value('#sFica')=='0:00');P.close()
    ok('linha do tempo: "Passar por · Casa do Sogro"','Passar por · Casa do Sogro' in pg.inner_text('#app').replace('\n',' '))
    # descanso: Passar por não zera o tempo ao volante
    r=pg.evaluate("""(a)=>{const B=window.__B,t=JSON.parse(JSON.stringify(B.S().trips.find(x=>x.id===a)));const d=t.dias[0];d.paradas=[d.paradas[0],{id:'x1',tipo:'passar',local:'P',trecho:{km:150,min:110,terreno:'estrada'},fica:0},{id:'x2',tipo:'hospedagem',local:'F',trecho:{km:150,min:110,terreno:'estrada'},hosp:{tipo:'hotel',valor:0}}];t.dias=[d];const sm=B.simulate(t);return sm.sug.filter(x=>x.pur.includes('descanso')).length}""",P.tid)
    ok('Passar por não conta como descanso (sugere descanso em 3h40 de estrada)',r>=1,r)
    ok('sem erro de JavaScript',not P.err,P.err)
    b.close()
n=sum(1 for _,c in R if c);print(f'{n}/{len(R)} ok')
