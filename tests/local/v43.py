# Decisões de 08/12: 1-A (destino que afeta dias seguintes), 2-A (combustível de todo o km), 3-B (inserir/tirar dia), 5-A (preço na Nova viagem)
import sys,os,json
H='/home/claude/viajo-repo/tests/bateria';sys.path.insert(0,H);__file__=H+'/robo.py'
sys.argv=['robo.py','/home/claude/app/index.html','/home/claude/viajo-repo/tests/mapa/viagens.json','/tmp/v43','varredura','1']
src=open(__file__).read().replace('\nmain()\n','\n').replace('if __name__=="__main__":main()','');exec(compile(src,'robo','exec'))
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else x)))
def tid(n):return [t for t in B0['trips'] if t['nome'].startswith(n)][0]['id']
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    # 2-A: combustível = litros × preço; último item "completar o tanque"
    P=Pg(b,B0,tid('Formatura'))
    r=P.pg.evaluate("""()=>{const B=window.__B;return B.S().trips.filter(t=>t.status==='plano').map(t=>{const c=B.calc(t),L=c.items.reduce((a,it)=>a+it.L,0);return [t.nome,Math.round(c.pc.combustivel),Math.round(L*(+t.preco||0))]})}""")
    for n,a,e in r:ok(f'2-A combustível de todo o km ({n})',abs(a-e)<=2,f'{a} × {e}')
    P.plano(3);ok('decisão A (14/12): o último dia não concentra o "completar o tanque"','completar o tanque' not in P.pg.inner_text('#app'),P.pg.inner_text('#app')[:300])
    # 5-A: preço na Nova viagem
    P.close();P.pg.goto(APPURL+'#viagens');P.pg.wait_for_timeout(500);P.pg.locator('#app [data-act=newTrip]').first.click();P.pg.wait_for_timeout(400)
    v=P.pg.input_value('#nPreco') if P.pg.locator('#nPreco').count() else None
    ok('5-A Nova viagem tem preço do litro preenchido',v not in (None,''),v)
    P.pg.fill('#nNome','Teste preço');P.pg.fill('#nPreco','6,79');P.ok(800)
    t=[x for x in json.loads(P.pg.evaluate("localStorage.getItem('viajo.v1')"))['trips'] if x['nome']=='Teste preço'][0]
    ok('5-A preço salvo na viagem',abs(float(t['preco'])-6.79)<0.001,t.get('preco'));ok('5-A viagem nova com combustível de todo o km',t.get('fuelAll')==1)
    P.pg.close()
    # 3-B: inserir e tirar dia
    P=Pg(b,B0,tid('Pantanal'));t0=P.T();n0=len(t0['dias']);f0=t0['fim']
    P.plano(2);P.pg.locator('#app [data-act=dayMore][data-i="2"]').first.click();P.pg.wait_for_timeout(500)
    ok('3-B botões no ⋯ do dia',P.pg.locator('#sheet [data-act=dayIns]').count()==1 and P.pg.locator('#sheet [data-act=dayDel]').count()==1)
    P.pg.locator('#sheet [data-act=dayIns]').click();P.pg.wait_for_timeout(400);ok('3-B pede confirmação','dia livre' in P.pg.inner_text('#sheet').lower());P.ok(800);P.idle()
    t1=P.T();d3=t1['dias'][3]
    ok('3-B um dia a mais',len(t1['dias'])==n0+1,len(t1['dias']));ok('3-B Fim +1',t1['fim']>f0,t1['fim'])
    ok('3-B dia novo é dia livre na mesma cidade',d3.get('tipo')=='destino' and d3['paradas'][-1]['local']==t0['dias'][2]['paradas'][-1]['local'],d3)
    ok('3-B dia seguinte sai de lá',t1['dias'][4]['paradas'][0]['local']==t0['dias'][2]['paradas'][-1]['local'])
    ok('3-B datas em sequência',all(t1['dias'][i]['data']>t1['dias'][i-1]['data'] for i in range(1,len(t1['dias']))))
    errs=[x for x in P.rules() if x[4]=='erro' and x[2] in('número de dias ≠ datas','datas fora de sequência','saída ≠ pernoite da véspera','dia 1 fora do início')];ok('3-B regras de datas ok',not errs,errs)
    P.plano(3);P.pg.locator('#app [data-act=dayMore][data-i="3"]').first.click();P.pg.wait_for_timeout(500);P.pg.locator('#sheet [data-act=dayDel]').click();P.pg.wait_for_timeout(400);P.ok(800);P.idle()
    t2=P.T();ok('3-B tirar dia volta ao original',len(t2['dias'])==n0 and t2['fim']==f0,(len(t2['dias']),t2['fim']))
    ok('3-B sem erro de JavaScript',not P.err,P.err);P.pg.close()
    # 1-A: destino que afeta dias seguintes (Férias: dia 12 em Tavares, dias 13+ livres em Tavares)
    P=Pg(b,B0,tid('Férias'));t0=P.T();di=[i for i,d in enumerate(t0['dias']) if d['paradas'][-1]['local'].startswith('Tavares') and d.get('tipo')!='destino'][0]
    livres=[k for k in range(di+1,len(t0['dias'])) if t0['dias'][k].get('tipo')=='destino']
    P.plano(di);P.pg.locator(f'#app [data-act=dest][data-i="{di}"]').first.click();P.pg.wait_for_timeout(500)
    P.pick_place('#sLocal','Mostardas');P.ok(600)
    ok('1-A pergunta na janela',P.pg.locator('#dCascBox').count()==1 and P.sheet(),P.toast())
    txt=P.pg.inner_text('#dCascBox') if P.pg.locator('#dCascBox').count() else '';ok('1-A cita os dias',f'{di+2}' in txt,txt)
    P.pg.locator('#dCascBox button[data-v=leva]').click();P.ok(800);P.idle()
    t1=P.T();ends=[t1['dias'][k]['paradas'][-1]['local'] for k in range(di+1,di+1+len(livres[:3]))]
    ok('1-A levar: dias livres foram para Mostardas',all(e.startswith('Mostardas') for e in ends),ends)
    ok('1-A sem erro de JavaScript',not P.err,P.err);P.pg.close()
    # 1-A "só este dia"
    P=Pg(b,B0,tid('Férias'));P.plano(di);P.pg.locator(f'#app [data-act=dest][data-i="{di}"]').first.click();P.pg.wait_for_timeout(500)
    P.pick_place('#sLocal','Mostardas');P.ok(600);P.pg.locator('#dCascBox button[data-v=so]').click();P.ok(800);P.idle()
    t1=P.T();ok("1-A só o dia: dia seguinte volta para Tavares (viagem)",t1["dias"][di+1]["paradas"][-1]["local"].startswith("Tavares") and t1["dias"][di+1].get("tipo")!="destino" and t1["dias"][di+1]["paradas"][0]["local"].startswith("Mostardas") and t1["dias"][di+2]["paradas"][-1]["local"].startswith("Tavares"),t1['dias'][di+1]['paradas'][-1]['local'])
    ok('1-A só o dia: destino trocado',t1['dias'][di]['paradas'][-1]['local'].startswith('Mostardas'));P.pg.close()
    b.close()
print(f"{sum(1 for _,c in R if c)}/{len(R)} ok")
