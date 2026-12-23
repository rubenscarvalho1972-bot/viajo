# 23/12 (Rubens, modelo aprovado): Falar — frase que preenche a parada; "O que falta" uma pergunta por vez
import os,sys,json;os.environ.setdefault('UXOUT','/tmp/v73');os.makedirs(os.environ['UXOUT'],exist_ok=True);os.environ['UXTRIP']='Férias';sys.path.insert(0,'/tmp/ux');from ux import abrir,foto
pw,b,pg=abrir('viagens');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
ok=0;N=0
def chk(n,c,x=''):
    global ok,N;N+=1;ok+=bool(c);print(('ok  ' if c else 'FALHOU ')+n,'' if c else x)
def st():
    S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));return [x for x in S['trips'] if x['nome']=='Férias 2027'][0]
pg.evaluate("""()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.nome==='Férias 2027');t.status='andamento';t.pessoas=['Rubens','Ari','Guega'];t.np=[];const d=t.dias[0];t.regs=[{id:'s1',tipo:'saida',pid:d.paradas[0].id,ts:'2026-12-09T07:30',hod:228400}];localStorage.setItem('viajo.v1',JSON.stringify(S))}""")
pg.goto(pg.url.split('#')[0]+'#diario');pg.reload();pg.wait_for_timeout(1300)
# chegada falada
pg.locator('#app [data-act=parada]').first.click();pg.wait_for_timeout(600)
chk('botão Falar na PARADA',pg.locator('#sheet [data-act=falar]').count()==1)
pg.fill('#pFala','posto graal hodômetro 228520 abastecer e almoço');pg.wait_for_timeout(900);foto(pg,'f1')
chk('Entendi: lugar, hodômetro e atividades','Posto Graal' in pg.inner_text('#pFalaMsg') and '228.520' in pg.inner_text('#pFalaMsg'),pg.inner_text('#pFalaMsg'))
chk('campos preenchidos',pg.input_value('#rHod')=='228520' and pg.input_value('#rLocal')=='Posto Graal' and pg.locator('#sheet .chips[data-name=pAct] button.on').count()==2,(pg.input_value('#rHod'),pg.input_value('#rLocal')))
pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(700)
t=st();ex=[r for r in t['regs'] if r['tipo']=='extra'];chk('parada gravada',ex and ex[0]['local']=='Posto Graal' and ex[0]['hod']==228520 and set(ex[0]['acts'])=={'abastecimento','refeicao'},ex)
# saída falada
pg.click('#app [data-act=paradaSai]');pg.wait_for_timeout(600)
pg.fill('#pFala','abasteci 40 litros 280 reais não completei almoço 85,90 pagou Ari e um chimarrão');pg.wait_for_timeout(900);foto(pg,'f2')
chk('Não entendi: chimarrão','chimarrão' in pg.inner_text('#pFalaMsg'),pg.inner_text('#pFalaMsg'))
pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(800)
t=st();g=[r for r in t['regs'] if r['tipo']=='gasto']
chk('combustível 40 L R$ 280 não cheio, pago por Ari',any(x['cat']=='combustivel' and x['valor']==280 and x['litros']==40 and x.get('cheio') is False and x['por']==1 for x in g),g)
chk('almoço 85,90 pago por Ari',any(x['cat']=='refeicao' and abs(x['valor']-85.9)<1e-6 and x['por']==1 and x.get('ref')=='almoco' for x in g),g)
# chegada com valores: mostra as seções
pg.locator('#app [data-act=parada]').first.click();pg.wait_for_timeout(600)
pg.fill('#pFala','restaurante do vale hodômetro 228600 almoço 120 reais Guega pagou');pg.wait_for_timeout(900)
chk('chegada com valor mostra a refeição e quem pagou',pg.locator('#ps_refeicao:visible').count()==1 and 'Guega' in pg.inner_text('#pPayLbl'))
pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(700);t=st()
chk('almoço 120 já gravado na chegada',any(x['cat']=='refeicao' and x['valor']==120 and x['por']==2 for x in t['regs'] if x['tipo']=='gasto'))
pg.click('#app [data-act=paradaSai]');pg.wait_for_timeout(600);t=st()
chk('sem pendência, SAÍ de um toque',pg.locator('#ov.show').count()==0 and [r for r in t['regs'] if r['tipo']=='extra'][-1].get('ate'))
# O que falta
pg.evaluate("""()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.nome==='Férias 2027');const d=t.dias[0];t.regs.push({id:'e9',tipo:'extra',ts:'2026-12-09T08:20',ate:'2026-12-09T08:30',hod:228700,local:'Mercado Bom',acts:['compras','pedagio'],motivo:'Compras',dia:0});t.regs.push({id:'c9',tipo:'chegada',pid:d.paradas[2].id,ts:'2026-12-09T08:40',hod:0});localStorage.setItem('viajo.v1',JSON.stringify(S))}""")
pg.reload();pg.wait_for_timeout(1300)
tx=pg.inner_text('#app');chk('Diário: "Faltam 3 coisas"','Faltam 3 coisas' in tx,tx[:300])
pg.click('#app [data-act=pendOpen]');pg.wait_for_timeout(600);foto(pg,'f3')
chk('pergunta 1 de 3 com Falar','1 de 3' in pg.inner_text('#sheet') and 'Mercado Bom' in pg.inner_text('#sheet') and pg.locator('#sheet [data-act=falar]').count()==1,pg.inner_text('#sheet')[:200])
pg.fill('#pFala','45 reais pagou Ari');pg.wait_for_timeout(900);pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(800)
t=st();chk('resposta grava compras 45 por Ari na parada',any(x['tipo']=='gasto' and x['valor']==45 and x['por']==1 and x.get('em')=='r:e9' for x in t['regs']))
chk('próxima pergunta abre sozinha (2 de 3)','2 de 3' in pg.inner_text('#sheet'),pg.inner_text('#sheet')[:120])
pg.click('#sheet [data-act=pendSem]');pg.wait_for_timeout(700)
t=st();chk('Não houve gasto: marcado na parada',[r for r in t['regs'] if r['id']=='e9'][0].get('semGasto')==['pedagio'])
chk('pergunta do hodômetro','Hodômetro' in pg.inner_text('#sheet'),pg.inner_text('#sheet')[:120])
pg.fill('#pFala','228.950');pg.wait_for_timeout(900);pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(800)
t=st();chk('hodômetro gravado',[r for r in t['regs'] if r['id']=='c9'][0]['hod']==228950)
chk('nada mais faltando','Falta' not in pg.inner_text('#app'))
# 23/12 usuário novo: frase com duas pessoas; correção à mão não é desfeita; apagar a frase desfaz
pg.evaluate("""()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.nome==='Férias 2027');t.regs=t.regs.filter(r=>(r.tipo!=='extra'||r.ate)&&r.id!=='c9');localStorage.setItem('viajo.v1',JSON.stringify(S))}""");pg.reload();pg.wait_for_timeout(1200)
pg.locator('#app [data-act=parada]').first.click();pg.wait_for_timeout(600)
pg.fill('#pFala','posto ipiranga hodômetro 229000 abastecer e lanche');pg.wait_for_timeout(800);pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(700)
pg.click('#app [data-act=paradaSai]');pg.wait_for_timeout(600)
pg.fill('#pFala','Ari pagou a gasolina 300 com 45 litros e Guega pagou o lanche de 23');pg.wait_for_timeout(800)
pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(800);t=st();g=[r for r in t['regs'] if r['tipo']=='gasto']
chk('duas pessoas: gasolina por Ari, lanche por Guega',any(x['cat']=='combustivel' and x['valor']==300 and x['por']==1 for x in g) and any(x['cat']=='refeicao' and x['valor']==23 and x['por']==2 for x in g),[(x['cat'],x['valor'],x['por']) for x in g][-3:])
pg.locator('#app [data-act=parada]').first.click();pg.wait_for_timeout(600)
pg.fill('#pFala','almoço foi 98');pg.wait_for_timeout(800);pg.evaluate("document.querySelector('#pActW')?.classList.remove('hid')")
pg.fill('#pV_refeicao','98,50') if pg.locator('#pV_refeicao:visible').count() else pg.evaluate("document.querySelector('#pV_refeicao').value='98,50'")
pg.fill('#pFala','almoço foi 98 pagou Ari');pg.wait_for_timeout(800)
chk('correção à mão continua depois de falar mais',pg.input_value('#pV_refeicao')=='98,50',pg.input_value('#pV_refeicao'))
pg.fill('#pFala','pedágio');pg.wait_for_timeout(800);pg.fill('#pFala','passeio');pg.wait_for_timeout(800)
chk('trocar a frase desmarca o que ela dizia',pg.locator('#sheet .chips[data-name=pAct] button[data-v=pedagio].on').count()==0 and pg.locator('#sheet .chips[data-name=pAct] button[data-v=passeio].on').count()==1)
pg.keyboard.press('Escape');pg.wait_for_timeout(300)
if pg.locator('#ov.show').count():pg.evaluate("closeSheet&&closeSheet()")
# microfone: plugin do Android simulado
pg.evaluate("""()=>{window.Capacitor=Object.assign(window.Capacitor||{},{isNativePlatform:()=>true,Plugins:Object.assign((window.Capacitor||{}).Plugins||{},{SpeechRecognition:{available:async()=>({available:true}),checkPermissions:async()=>({speechRecognition:'granted'}),requestPermissions:async()=>({speechRecognition:'granted'}),start:async()=>({matches:['pedágio 8,90']}),stop:async()=>{}}})})}""")
pg.locator('#app [data-act=parada]').first.click();pg.wait_for_timeout(600);pg.click('#sheet [data-act=falar]');pg.wait_for_timeout(1200)
chk('microfone escreve a frase e preenche',pg.input_value('#pFala')=='pedágio 8,90' and 'Pago, seguir' in pg.locator('#sheet [data-act=sheetOk]').inner_text(),pg.input_value('#pFala'))
chk('sem erros',not errs,errs)
print(f'{ok}/{N}');b.close();pw.stop()
