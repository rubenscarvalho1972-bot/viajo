# 0.9.49 (14/12, modelo aprovado): Diário "tudo é PARADA" — um hodômetro, várias coisas marcadas, campos de cada uma embaixo,
# cartão "Parados desde", + Acrescentar nesta parada, SAÍ; refeição só Lanche / Café e Almoço / Janta
import sys,os,json,copy
H='/home/claude/viajo-repo/tests/bateria';sys.path.insert(0,H);__file__=H+'/robo.py'
sys.argv=['robo.py',os.environ.get('UXAPP','/home/claude/app/index.html'),'/home/claude/viajo-repo/tests/mapa/viagens.json','/tmp/v52','varredura','1']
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
    t['regs']=[{'id':'a1','ts':'2026-12-10T18:00','tipo':'saida','pid':ps[0]['id'],'hod':1000,'start':True,'dia':0}]
    pg,err=page(b,st,'2026-12-10T19:30:00-03:00')
    ok('em movimento: botão PARADA no cartão de cima',pg.locator('#app [data-act=parada]:visible').count()==1)
    ok('em movimento: sem os botões Abastecer/Pedágio/Parada extra à vista',pg.locator('#app [data-act=reg][data-k=abastecer]:visible').count()==0 and pg.locator('#app [data-act=reg][data-k=extra]:visible').count()==0)
    ok('16/12: sem "Gasto sem parada" no dia de estrada (todo gasto é de uma parada)',pg.locator('#app [data-act=reg][data-k=gasto]:visible').count()==0)
    # 1. parada fora do plano (22/12: chegada curta, sem valores; os gastos vão no SAÍ)
    pg.locator('[data-act=parada]').click();pg.wait_for_timeout(600)
    ok('chegada: hora como "Agora · HH:MM · mudar"','Agora' in pg.inner_text('#sheet') and pg.locator('#pTsBox.hid').count()==1)
    pg.click('#sheet [data-act=pOndeTroca]');pg.wait_for_timeout(200)
    pg.locator('#sheet .chips[data-name=pOnde] button[data-v=outro]').click()
    ok('Outro lugar: desmarca o que veio da planejada',pg.locator('#sheet .chips[data-name=pAct] button.on').count()==0)
    pg.locator(OKB).click();pg.wait_for_timeout(400);ok('Outro lugar sem nome não salva',pg.locator('#ov.show').count()==1 and not [r for r in trip(pg,t['id'])['regs'] if r['tipo']=='extra'])
    pg.fill('#rLocal','Posto Graal')
    ok('24/12: sem Abastecer, o hodômetro fica escondido e há a estimativa',pg.locator('#pHodW.hid').count()==1 and 'só é preciso ao abastecer' in pg.inner_text('#pKmEst'))
    for k in ['abastecimento','refeicao','descanso']:
        b_=pg.locator(f'#sheet .chips[data-name=pAct] button[data-v={k}]')
        if 'on' not in (b_.get_attribute('class') or ''):b_.click()
    ok('24/12: com Abastecer, o hodômetro aparece',pg.locator('#pHodW.hid').count()==0)
    pg.locator(OKB).click();pg.wait_for_timeout(400);ok('24/12: abastecer sem hodômetro não salva',pg.locator('#ov.show').count()==1)
    pg.fill('#rHod','1050')
    ok('chegada: sem campos de valor; aviso "valores no SAÍ"',pg.locator('#sheet .psec:visible').count()==0 and pg.locator('#pValHint:visible').count()==1)
    ok('botão Cheguei','Cheguei' in pg.locator(OKB).inner_text())
    pg.locator(OKB).click();pg.wait_for_timeout(800)
    tt=trip(pg,t['id']);ex=[r for r in tt['regs'] if r['tipo']=='extra'];g=[r for r in tt['regs'] if r['tipo']=='gasto']
    ok('parada extra salva com as 3 coisas e o hodômetro, sem gasto',ex and ex[0]['local']=='Posto Graal' and set(ex[0]['acts'])=={'abastecimento','refeicao','descanso'} and ex[0]['hod']==1050 and not g,ex)
    tx=pg.locator('#app').inner_text()
    ok('cartão "Parados desde 19:30" com "valor na saída"','Parados desde 19:30' in tx and 'Posto Graal' in tx and 'valor na saída' in tx,tx[:400])
    # 2. acrescentar nesta parada
    pg.locator('[data-act=paradaAdd]').click();pg.wait_for_timeout(500);ok('29/12: "Lançar gasto, ainda aqui" abre os gastos que faltam',pg.inner_text('#shT').startswith('Gastos'))
    if pg.locator('#sheet [data-act=pActShow]').count():pg.click('#sheet [data-act=pActShow]');pg.wait_for_timeout(200)
    pg.locator('#sheet .chips[data-name=pAct] button[data-v=compras]').click();pg.locator('#pV_compras').press_sequentially('15,50');pg.locator(OKB).click();pg.wait_for_timeout(700)
    g=[r for r in trip(pg,t['id'])['regs'] if r['tipo']=='gasto'];ok('acrescentar: compras R$ 15,50 na mesma parada',any(x['valor']==15.5 and x.get('em')=='r:'+ex[0]['id'] and x.get('nota')=='Compras' for x in g),g)
    # 3. SAÍ pergunta Abastecer e Refeição
    pg.locator('[data-act=paradaSai]').click();pg.wait_for_timeout(700)
    ok('SAÍ abre "Saindo" com Abastecer e Refeição',pg.locator('#ps_abastecimento:visible').count()==1 and pg.locator('#ps_refeicao:visible').count()==1 and pg.locator('#ps_compras:visible').count()==0)
    ok('refeição só com Lanche / Café e Almoço / Janta',[x.strip() for x in pg.locator('#ps_refeicao .chips[data-name=pRef] button').all_inner_texts()]==['Lanche / Café','Almoço / Janta'])
    ok('"Pagou" numa linha só',pg.locator('#pPayW:visible').count()==1 and pg.locator('#sheet .chips[data-name^=pP_]').count()==0)
    pg.fill('#pLit','40');pg.locator('#pV_abastecimento').press_sequentially('280');pg.locator('#pV_refeicao').press_sequentially('72');pg.locator('#ps_refeicao button[data-v=lanche]').click()
    ok('preço do litro calculado (R$ 7,00)','7,00' in pg.locator('#pPl').inner_text(),pg.locator('#pPl').inner_text())
    pg.locator(OKB).click();pg.wait_for_timeout(800)
    tt=trip(pg,t['id']);e2=[r for r in tt['regs'] if r['tipo']=='extra'][0];g=[r for r in tt['regs'] if r['tipo']=='gasto']
    ok('saída gravada + combustível 280 com 40 L e hodômetro; lanche 72',e2.get('ate','').startswith('2026-12-10T19:30') and any(x['cat']=='combustivel' and x['valor']==280 and x['litros']==40 and x.get('hod')==1050 for x in g) and any(x['cat']=='refeicao' and x['valor']==72 and x.get('ref')=='lanche' for x in g),(e2,g))
    ok('depois do SAÍ volta o PARADA',pg.locator('#app [data-act=parada]:visible').count()==1);pg.close()
    # 4. parada planejada (refeição): chegada; SAÍ com o valor; saída com o mesmo hodômetro
    st2=copy.deepcopy(st);t2=[x for x in st2['trips'] if x['id']==t['id']][0];rf=ps[1];[x for x in t2['dias'][0]['paradas'] if x['id']==rf['id']][0]['tipo']='refeicao'
    pg,err2=page(b,st2,'2026-12-10T21:25:00-03:00');pg.locator('[data-act=parada]').click();pg.wait_for_timeout(600)
    ok('planejada vem em Onde e com Refeição marcada',pg.locator('#sheet .chips[data-name=pOnde] button.on').get_attribute('data-v')==rf['id'] and 'on' in (pg.locator('#sheet .chips[data-name=pAct] button[data-v=refeicao]').get_attribute('class') or ''))
    ok('24/12: refeição sem hodômetro à vista',pg.locator('#pHodW.hid').count()==1);pg.click('#sheet [data-act=pHodShow]');pg.wait_for_timeout(200)
    pg.fill('#rHod','1131');pg.locator(OKB).click();pg.wait_for_timeout(800)
    tt=trip(pg,t['id']);ch=[r for r in tt['regs'] if r['tipo']=='chegada' and r['pid']==rf['id']]
    ok('chegada na planejada com hodômetro',ch and ch[0]['hod']==1131,ch)
    pg.locator('[data-act=paradaSai]').click();pg.wait_for_timeout(700);pg.locator('#pV_refeicao').press_sequentially('58');pg.locator(OKB).click();pg.wait_for_timeout(800)
    tt=trip(pg,t['id']);g=[r for r in tt['regs'] if r['tipo']=='gasto'];sa=[r for r in tt['regs'] if r['tipo']=='saida' and r['pid']==rf['id']]
    ok('gasto de R$ 58 ligado à parada planejada',any(x['valor']==58 and x.get('em')==rf['id'] for x in g),g)
    ok('SAÍ cria a saída com o mesmo hodômetro',sa and sa[0]['hod']==1131,sa)
    # 5. só pedágio: entra e sai junto, sem hodômetro
    pg.locator('[data-act=parada]').click();pg.wait_for_timeout(600);pg.click('#sheet [data-act=pOndeTroca]');pg.locator('#sheet .chips[data-name=pOnde] button[data-v=outro]').click();pg.fill('#rLocal','Pedágio Lages')
    pg.locator('#sheet .chips[data-name=pAct] button[data-v=pedagio]').click();pg.wait_for_timeout(200)
    ok('só pedágio: valor aparece e botão "Pago, seguir"',pg.locator('#ps_pedagio:visible').count()==1 and 'Pago, seguir' in pg.locator(OKB).inner_text())
    pg.locator('#pV_pedagio').press_sequentially('8,90');pg.locator(OKB).click();pg.wait_for_timeout(800)
    tt=trip(pg,t['id']);pe=[r for r in tt['regs'] if r['tipo']=='extra' and r.get('local')=='Pedágio Lages']
    ok('pedágio: parada já fechada com o gasto',pe and pe[0].get('ate') and any(x['cat']=='pedagio' and abs(x['valor']-8.9)<1e-6 and x.get('em')=='r:'+pe[0]['id'] for x in tt['regs'] if x['tipo']=='gasto'),pe)
    d1=pg.locator('details.dday').nth(0)
    if not pg.evaluate("document.querySelector('details.dday').open"):d1.locator('summary').click();pg.wait_for_timeout(300)
    ok('Sua viagem: bloco da parada com Refeição e R$ 58','R$\xa058,00' in d1.inner_text() and 'Refeição' in d1.inner_text(),d1.inner_text()[:500])
    ok('sem erro JS',not(err or err2),(err,err2));pg.close();b.close()
print('\n%d/%d'%(sum(1 for _,c in R if c),len(R)))
