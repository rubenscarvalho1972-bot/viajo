# 29/12 (Rubens, "Faça tudo" + modelos 1–4 aprovados): limpeza e menos caminhos
import os,sys,json;os.environ.setdefault('UXOUT','/tmp/v79');os.makedirs(os.environ['UXOUT'],exist_ok=True);os.environ['UXTRIP']='Pantanal';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir,foto
pw,b,pg=abrir('viagens');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
ok=0;N=0
def chk(n,c,x=''):
    global ok,N;N+=1;ok+=bool(c);print(('ok  ' if c else 'FALHOU ')+n,'' if c else x)
def st():
    S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));return [x for x in S['trips'] if x['id']==S['cur']][0]
def setup(regs,status='andamento',extra=''):
    pg.evaluate("""([er,status,extra])=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.id===S.cur);t.status=status;t.np=2;t.dias.forEach((d,i)=>{const x=new Date(Date.UTC(2026,11,9+i));d.data=x.toISOString().slice(0,10)});t.inicio=t.dias[0].data;t.fim=t.dias[t.dias.length-1].data;const D=t.dias[0].data;
t.regs=[{id:'s1',tipo:'saida',pid:t.dias[0].paradas[0].id,ts:D+'T07:30',hod:228400}].concat(JSON.parse(er).map(r=>({...r,ts:r.ts.replace('D',D),ate:r.ate?r.ate.replace('D',D):r.ate})));if(extra)eval(extra);localStorage.setItem('viajo.v1',JSON.stringify(S))}""",[json.dumps(regs),status,extra])
    pg.reload();pg.wait_for_timeout(1300)
pg.goto(pg.url.split('#')[0]+'#diario');pg.wait_for_timeout(1200)
# 3: parado com almoço pendente → "Lançar gasto, ainda aqui" = tela de gastos do SAÍ, e continua parado
setup([{'id':'x1','tipo':'extra','ts':'DT08:50','local':'Restaurante Vale','acts':['refeicao'],'dia':0}])
chk('cartão parado: "Lançar gasto, ainda aqui"','Lançar gasto, ainda aqui' in pg.inner_text('#app') and 'Acrescentar nesta parada' not in pg.inner_text('#app'))
chk('sem "+ Gasto aqui" na parada aberta','Gasto aqui' not in pg.inner_text('#app'))
pg.click('#app [data-act=paradaAdd]');pg.wait_for_timeout(600);foto(pg,'gastos_aqui')
chk('abre "Gastos · Restaurante Vale" com a refeição',pg.inner_text('#shT').startswith('Gastos') and pg.locator('#pV_refeicao:visible').count()==1,pg.inner_text('#shT'))
chk('botão "Salvar, ainda aqui"','Salvar, ainda aqui' in pg.inner_text('#sheet'))
pg.fill('#pV_refeicao','90');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(700);t=st()
chk('gasto gravado e a parada continua aberta',any(g['tipo']=='gasto' and g['valor']==90 and g.get('em')=='r:x1' for g in t['regs']) and not [r for r in t['regs'] if r['id']=='x1'][0].get('ate'))
# 5: Sair sem gasto diz o que fica sem valor; −100% vira —
setup([{'id':'x2','tipo':'extra','ts':'DT08:50','local':'Posto Graal','acts':['abastecimento','refeicao'],'hod':228500,'dia':0}])
chk('cartão do dia sem gasto: sem "−100%"','−100%' not in pg.inner_text('#app'))
pg.click('#app [data-act=paradaSai]');pg.wait_for_timeout(600)
chk('"Sair sem gasto · abastecer, refeição"','Sair sem gasto · abastecer' in pg.inner_text('#sheet') and 'refei' in pg.inner_text('#sheet [data-act=paradaSaiSem]'),pg.inner_text('#sheet [data-act=paradaSaiSem]') if pg.locator('#sheet [data-act=paradaSaiSem]').count() else '')
pg.keyboard.press('Escape');pg.wait_for_timeout(300)
# 5: Outra parada lista só as do dia
pg.evaluate("""()=>{const b=[...document.querySelectorAll('#app [data-act=reg][data-k=chegada]')];if(b[0])b[0].click()}""");pg.wait_for_timeout(600)
if pg.locator('#rPid').count():
    o=pg.evaluate("[...document.querySelectorAll('#rPid option')].map(x=>x.textContent)")
    chk('Outra parada: só paradas do Dia 1',o and all(x.startswith('Dia 1') or not x.startswith('Dia') for x in o),o)
    pg.keyboard.press('Escape');pg.wait_for_timeout(300)
else: chk('Outra parada: formulário abre',False,pg.inner_text('#app')[:200])
# 4: Encerrar: "Fechar o dia" com o que falta
setup([{'id':'x3','tipo':'extra','ts':'DT08:50','ate':'DT09:20','local':'Restaurante Vale','acts':['refeicao'],'dia':0}])
pg.locator('#app [data-act=fech]').first.scroll_into_view_if_needed();pg.locator('#app [data-act=fech]').first.click();pg.wait_for_timeout(700);foto(pg,'fechar_dia')
tx=pg.inner_text('#sheet')
chk('Encerrar: "Fechar o dia" com "Falta: refeição de Restaurante Vale"','Fechar o dia' in tx and 'Falta: refeição de Restaurante Vale' in tx,tx[:300])
pg.fill('#fDia','almoço no vale 85 reais');pg.wait_for_timeout(900);pg.click('#sheet [data-act=diaLancar]');pg.wait_for_timeout(700)
chk('depois de Lançar, a falta some','Falta:' not in pg.inner_text('#fFalta'),pg.inner_text('#fFalta'))
pg.keyboard.press('Escape');pg.wait_for_timeout(300)
# 2: viagem concluída: um quadro só
setup([],'concluida')
tx=pg.inner_text('#app')
chk('concluída: um quadro com "Ver Resultado" e "Reabrir viagem"','Viagem concluída' in tx and 'Ver Resultado' in tx and 'Reabrir viagem' in tx and 'Não há mais paradas' not in tx,tx[:300])
# 29/12 (Rubens, A): botões da estrada PARÔ e PARTIU!
setup([])
chk('andando: botão PARÔ','PARÔ' in pg.inner_text('#app') and 'PARADA' not in pg.inner_text('#app'))
setup([{'id':'x9','tipo':'extra','ts':'DT08:50','local':'Mirante','acts':['passeio'],'dia':0}])
chk('parado: botão PARTIU!',pg.locator('#app [data-act=paradaSai]').inner_text().strip().endswith('PARTIU!'))
# registro de erros
pg.evaluate("setTimeout(()=>{throw new Error('teste de erro 29/12')},0)");pg.wait_for_timeout(500)
S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))
chk('erro guardado no registro (S.errLog)',any('teste de erro' in e.get('m','') for e in S.get('errLog',[])),S.get('errLog'))
chk('sem outros erros',[e for e in errs if 'teste de erro' not in e]==[],errs)
print(f'{ok}/{N}');b.close();pw.stop()
