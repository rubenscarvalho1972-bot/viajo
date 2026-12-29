# 22/12 (Rubens, modelo aprovado): o gasto da parada se lança no SAÍ
import os,sys,json;os.environ.setdefault('UXOUT','/tmp/v72');os.makedirs(os.environ['UXOUT'],exist_ok=True);os.environ['UXTRIP']='Férias';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir,foto
pw,b,pg=abrir('viagens');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
ok=0;N=0
def chk(n,c,x=''):
    global ok,N;N+=1;ok+=bool(c);print(('ok  ' if c else 'FALHOU ')+n,'' if c else x)
def st():
    S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));return [x for x in S['trips'] if x['nome']=='Férias 2027'][0]
def setup(acts,extra_regs=''):
    pg.evaluate("""([acts,er])=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.nome==='Férias 2027');t.status='andamento';const d=t.dias[0];const s=d.paradas[0];const ts=d.data+'T08:50';
t.regs=[{id:'s1',tipo:'saida',pid:s.id,ts:d.data+'T07:30',hod:228400},{id:'x1',tipo:'extra',ts,hod:228480,local:'Restaurante Serra Verde',motivo:'refeicao',acts,dia:0}];if(er)t.regs.push(...JSON.parse(er));localStorage.setItem('viajo.v1',JSON.stringify(S))}""",[acts,extra_regs])
    pg.goto(pg.url.split('#')[0]+'#diario');pg.reload();pg.wait_for_timeout(1300)
# 1: refeição sem valor -> cartão avisa, SAÍ pergunta
setup(['refeicao'])
chk('cartão: valor na saída','valor na saída' in pg.inner_text('#app'))
pg.click('#app [data-act=paradaSai]');pg.wait_for_timeout(600)
chk('SAÍ abre Saindo','Saindo' in pg.inner_text('#shT'),pg.inner_text('#shT') if pg.locator('#shT').count() else '')
chk('refeição marcada',pg.locator('#sheet .chips[data-name=pAct] button[data-v=refeicao].on').count()==1)
pg.locator('#pV_refeicao').press_sequentially('85,90');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(700)
t=st();x=[r for r in t['regs'] if r['id']=='x1'][0];g=[r for r in t['regs'] if r['tipo']=='gasto']
chk('saída gravada',bool(x.get('ate')),x);chk('gasto 85,90 na parada',len(g)==1 and abs(g[0]['valor']-85.9)<0.001 and g[0]['em']=='r:x1' and g[0]['cat']=='refeicao',g)
chk('gasto não antes da chegada',g and g[0]['ts']>=x['ts'])
# 2: sair sem gasto
setup(['refeicao']);pg.click('#app [data-act=paradaSai]');pg.wait_for_timeout(600);pg.click('#sheet [data-act=paradaSaiSem]');pg.wait_for_timeout(600)
t=st();x=[r for r in t['regs'] if r['id']=='x1'][0];chk('Sair sem gasto: saída sem gasto',x.get('ate') and not [r for r in t['regs'] if r['tipo']=='gasto'],t['regs'])
# 3: só descanso -> um toque
setup(['descanso']);pg.click('#app [data-act=paradaSai]');pg.wait_for_timeout(600)
t=st();x=[r for r in t['regs'] if r['id']=='x1'][0];chk('só descanso: SAÍ de um toque',x.get('ate') and pg.locator('#ov.show').count()==0)
# 4: refeição já paga -> um toque
setup(['refeicao'],json.dumps([{'id':'g0','tipo':'gasto','cat':'refeicao','valor':50,'moeda':'BRL','em':'r:x1','ts':'2026-12-22T09:00','dia':0,'por':0}]))
pg.click('#app [data-act=paradaSai]');pg.wait_for_timeout(600);t=st();x=[r for r in t['regs'] if r['id']=='x1'][0];chk('já com valor: SAÍ de um toque',x.get('ate') and pg.locator('#ov.show').count()==0)
# 5: parada planejada (chegada) também
pg.evaluate("""()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.nome==='Férias 2027');const d=t.dias[0];const q=d.paradas[1];const ts=d.data+'T08:50';t.regs=[{id:'s1',tipo:'saida',pid:d.paradas[0].id,ts:d.data+'T07:30',hod:228400},{id:'c1',tipo:'chegada',pid:q.id,ts,hod:228500,acts:['abastecimento','compras']}];localStorage.setItem('viajo.v1',JSON.stringify(S))}""")
pg.reload();pg.wait_for_timeout(1300);pg.click('#app [data-act=paradaSai]');pg.wait_for_timeout(600)
chk('planejada: SAÍ pergunta',pg.locator('#ov.show').count()==1 and 'Saindo' in pg.inner_text('#shT'))
pg.locator('#pV_compras').press_sequentially('30');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(700)
t=st();chk('planejada: saída + compras',any(r['tipo']=='saida' and r.get('pid')==[r2 for r2 in t['regs'] if r2['id']=='c1'][0]['pid'] for r in t['regs']) and any(r['tipo']=='gasto' and r['valor']==30 for r in t['regs']),t['regs'])
# 22/12 usuário novo: saída antes da chegada é recusada; "ficaram" acompanha a hora; encerrar parado avisa
setup(['refeicao']);pg.click('#app [data-act=paradaSai]');pg.wait_for_timeout(600);pg.click('#sheet [data-act=pTsMudar]')
pg.fill('#rTs','2026-12-22T09:20');pg.wait_for_timeout(300);chk('ficaram acompanha a hora','ficaram 30 min' in pg.inner_text('#sheet'),pg.inner_text('#sheet')[:200])
pg.fill('#rTs','2026-12-22T08:40');pg.wait_for_timeout(300);chk('antes da chegada aparece','antes da chegada' in pg.inner_text('#sheet'))
pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(500);t=st();x=[r for r in t['regs'] if r['id']=='x1'][0];chk('saída antes da chegada recusada',not x.get('ate'),x)
pg.keyboard.press('Escape');pg.wait_for_timeout(300);setup(['refeicao'])
pg.click('#app [data-act=fech]');pg.wait_for_timeout(700);chk('encerrar parado avisa e oferece o SAÍ','ainda estão parados' in pg.inner_text('#sheet') and pg.locator('#sheet [data-act=fechSai]').count()==1,pg.inner_text('#sheet')[:300])
pg.click('#sheet [data-act=fechSai]');pg.wait_for_timeout(700);chk('Fazer o SAÍ abre Saindo','Saindo' in pg.inner_text('#shT'))
chk('sem erros',not errs,errs)
print(f'{ok}/{N}');b.close();pw.stop()
