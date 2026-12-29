# 24/12 (Rubens, "Faça tudo"): hodômetro só no abastecimento (estimativa no resto) e valores sugeridos no SAÍ
import os,sys,json;os.environ.setdefault('UXOUT','/tmp/v74');os.makedirs(os.environ['UXOUT'],exist_ok=True);os.environ['UXTRIP']='Férias';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir,foto
pw,b,pg=abrir('viagens');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
ok=0;N=0
def chk(n,c,x=''):
    global ok,N;N+=1;ok+=bool(c);print(('ok  ' if c else 'FALHOU ')+n,'' if c else x)
def st():
    S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));return [x for x in S['trips'] if x['nome']=='Férias 2027'][0]
def setup(regs):
    pg.evaluate("""(er)=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.nome==='Férias 2027');t.status='andamento';t.np=3;const d=t.dias[0];const s=d.paradas[0];
t.regs=[{id:'s1',tipo:'saida',pid:s.id,ts:d.data+'T07:30',hod:228400}].concat(JSON.parse(er).map(r=>({...r,ts:r.ts.replace('D',d.data)})));localStorage.setItem('viajo.v1',JSON.stringify(S))}""",json.dumps(regs))
    pg.goto(pg.url.split('#')[0]+'#diario');pg.reload();pg.wait_for_timeout(1300)
F0={'id':'g0','tipo':'gasto','cat':'combustivel','valor':300,'litros':50,'preco':6,'hod':228000,'moeda':'BRL','em':'x','ts':'DT06:00','dia':0,'por':2}
P0={'id':'g1','tipo':'gasto','cat':'pedagio','valor':8.9,'local':'Praça Itatiaia','moeda':'BRL','em':'y','ts':'DT07:00','dia':0,'por':2}
setup([F0,P0,{'id':'x1','tipo':'extra','ts':'DT08:50','hod':228500,'local':'Posto Graal','acts':['abastecimento'],'dia':0}])
pg.click('#app [data-act=paradaSai]');pg.wait_for_timeout(700);foto(pg,'sai_sug')
lit=pg.input_value('#pLit');v=pg.input_value('#pV_abastecimento')
chk('litros sugeridos pelos km (500 km) e consumo',lit not in ('','0'),lit)
chk('valor = litros × 6,00',v and abs(float(v.replace('.','').replace(',','.'))-float(lit.replace(',','.'))*6)<0.02,(lit,v))
chk('aviso "sugerido · confira"','sugerido' in pg.inner_text('#sheet') and 'confira' in pg.inner_text('#sheet'))
chk('quem paga de costume','de costume' in pg.inner_text('#pPayLbl') or pg.locator('#sheet .chips[data-name=pPay] button.on').get_attribute('data-v')=='2',pg.inner_text('#pPayW'))
pg.click('#pLit');pg.wait_for_timeout(150);pg.keyboard.type('40');pg.wait_for_timeout(200)
chk('digitar por cima tira o aviso dos litros','km' not in (pg.locator('#pLit + .pSug').inner_text() if pg.locator('#pLit + .pSug').count() else ''))
pg.fill('#pV_abastecimento','');pg.locator('#pV_abastecimento').press_sequentially('260');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(700)
g=[r for r in st()['regs'] if r['tipo']=='gasto' and r.get('em')=='r:x1']
chk('grava o que foi digitado',g and g[0]['litros']==40 and g[0]['valor']==260 and g[0]['hod']==228500,g)
# pedágio igual à última vez na mesma praça
setup([F0,P0,{'id':'x2','tipo':'extra','ts':'DT08:50','local':'Praça Itatiaia','acts':['pedagio','refeicao'],'dia':0}])
pg.click('#app [data-act=paradaSai]');pg.wait_for_timeout(700)
chk('pedágio sugerido 8,90 (mesma praça)',pg.input_value('#pV_pedagio')=='8,90',pg.input_value('#pV_pedagio'))
chk('refeição sem sugestão',pg.input_value('#pV_refeicao')=='')
pg.keyboard.press('Escape');pg.wait_for_timeout(300)
# sem histórico: nada sugerido
setup([{'id':'x3','tipo':'extra','ts':'DT08:50','hod':228500,'local':'Posto Novo','acts':['abastecimento'],'dia':0}])
pg.click('#app [data-act=paradaSai]');pg.wait_for_timeout(700)
chk('sem histórico, nada sugerido',pg.input_value('#pLit')=='' and 'sugerido' not in pg.inner_text('#sheet'))
pg.keyboard.press('Escape');pg.wait_for_timeout(300)
# chegada sem abastecer: sem hodômetro, grava sem ele, não pede depois
setup([])
pg.locator('#app [data-act=parada]').first.click();pg.wait_for_timeout(600)
pg.click('#sheet [data-act=pOndeTroca]');pg.wait_for_timeout(200);pg.locator('#sheet .chips[data-name=pOnde] button[data-v=outro]').click()
pg.fill('#rLocal','Mirante');pg.locator('#sheet .chips[data-name=pAct] button[data-v=passeio]').click()
chk('sem abastecer: hodômetro escondido',pg.locator('#pHodW.hid').count()==1)
pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(700);t=st()
chk('parada gravada sem hodômetro',any(r['tipo']=='extra' and r.get('local')=='Mirante' and not r.get('hod') for r in t['regs']),t['regs'][-1])

if pg.locator('#app [data-act=paradaSai]').count():pg.click('#app [data-act=paradaSai]');pg.wait_for_timeout(600)
if pg.locator('#ov.show').count():pg.click('#sheet [data-act=paradaSaiSem]');pg.wait_for_timeout(600)
tx=pg.inner_text('#app');q=''
if pg.locator('#app [data-act=pendOpen]').count():pg.click('#app [data-act=pendOpen]');pg.wait_for_timeout(600);q=pg.inner_text('#sheet')
chk('"O que falta" não pede hodômetro dessa parada','odômetro' not in q,(tx[:200],q[:200]))
# usuário novo (S2): abastecer acrescentado no SAÍ de parada sem hodômetro pede o hodômetro
setup([{'id':'x5','tipo':'extra','ts':'DT08:50','local':'Restaurante X','acts':['refeicao'],'dia':0}])
pg.click('#app [data-act=paradaSai]');pg.wait_for_timeout(700);pg.click('#sheet [data-act=pActShow]');pg.wait_for_timeout(200)
pg.locator('#sheet .chips[data-name=pAct] button[data-v=abastecimento]').click();pg.wait_for_timeout(200)
chk('SAÍ: abastecer pede hodômetro',pg.locator('#pHodS:visible').count()==1)
pg.fill('#pLit','40');pg.fill('#pV_abastecimento','240');pg.fill('#pV_refeicao','50');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(500)
chk('sem hodômetro não sai',pg.locator('#ov.show').count()==1)
pg.fill('#pHodS','228700');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(700);t=st()
chk('combustível com hodômetro e parada atualizada',any(g['tipo']=='gasto' and g['cat']=='combustivel' and g.get('hod')==228700 for g in t['regs']) and [r for r in t['regs'] if r['id']=='x5'][0].get('hod')==228700)
chk('sem erros',not errs,errs)
print(f'{ok}/{N}');b.close();pw.stop()
