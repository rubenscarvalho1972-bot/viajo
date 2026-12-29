# 17/12 (Rubens, A): editar a parada mostra chegada e saída juntas; a saída pode ser corrigida (também na parada fora do plano)
import os,sys,json,re
os.environ.setdefault('UXOUT','/tmp/v67');os.environ['UXAPP']='/tmp/test.html';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir,foto
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else str(x)[:400])))
src=open('/home/claude/viajo-repo/tests/local/v65.py').read();SETUP=re.search(r'SETUP="""(.*?)"""',src,re.S).group(1)
pw,b,pg=abrir('vazio');err=[];pg.on('pageerror',lambda e:err.append(str(e)[:200]))
pg.evaluate(SETUP)
pg.evaluate("""()=>{const S=__V.S();const t=S.trips[0];t.dias[0].paradas.splice(1,0,{id:'gr',tipo:'refeicao',hora:'10:00',local:'Restaurante do Gringo',custo:0,nota:'',trecho:{km:150,min:150,terreno:'estrada'}});
 t.regs.push({id:'gc',ts:'2026-12-08T10:00',tipo:'chegada',pid:'gr',hod:1150,dia:0},{id:'gs',ts:'2026-12-08T10:03',tipo:'saida',pid:'gr',hod:1150,dia:0},{id:'ex',ts:'2026-12-08T11:30',tipo:'extra',local:'Posto BR',motivo:'Descanso',hod:1250,dia:0,ate:'2026-12-08T11:32'});
 localStorage.setItem('viajo.v1',JSON.stringify(S))}""")
pg.reload();pg.wait_for_timeout(800);pg.evaluate("location.hash='#diario'");pg.wait_for_timeout(900)
pg.evaluate("document.querySelectorAll('details.dday').forEach(d=>d.open=true)")
g=pg.locator('#app button.ghd',has_text='Gringo').first;bb=g.bounding_box();g.click(position={'x':bb['width']-20,'y':bb['height']-8});pg.wait_for_timeout(700)
sh=pg.inner_text('#sheet');foto(pg,'1_editar')
ok('tocar na parada abre "Editar · Restaurante do Gringo" com Chegou e Saiu','Restaurante do Gringo' in sh and 'Chegou' in sh and 'Saiu' in sh and 'ficou 3 min' in sh,sh[:300])
pg.click('[data-act=tsShow2]');pg.fill('#rTsSai','2026-12-08T10:45');pg.locator('#sheet [data-act=sheetOk]').click();pg.wait_for_timeout(700)
st=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));gs=[r for r in st['trips'][0]['regs'] if r['id']=='gs'][0]
ok('saída corrigida para 10:45',gs['ts'].startswith('2026-12-08T10:45'),gs)
ok('Diário mostra ficou 45 min','ficou 45 min' in pg.inner_text('#app'),pg.inner_text('#app')[:600])
g=pg.locator('#app button.ghd',has_text='Gringo').first;bb=g.bounding_box();g.click(position={'x':bb['width']-20,'y':bb['height']-8});pg.wait_for_timeout(600)
pg.click('[data-act=tsShow2]');pg.fill('#rTsSai','2026-12-08T09:30');pg.locator('#sheet [data-act=sheetOk]').click();pg.wait_for_timeout(500)
ok('saída antes da chegada é recusada',pg.locator('#ov.show').count()==1)
pg.keyboard.press('Escape');pg.wait_for_timeout(400)
if pg.locator('#ov.show').count():pg.locator('#sheet [data-act=close]').first.click();pg.wait_for_timeout(300)
e=pg.locator('#app button.ghd',has_text='Posto BR').first;bb=e.bounding_box();e.click(position={'x':bb['width']-20,'y':bb['height']-8});pg.wait_for_timeout(600)
sh=pg.inner_text('#sheet')
ok('parada fora do plano também mostra a saída','Saiu' in sh and 'Posto BR' in sh,sh[:300])
pg.click('[data-act=tsShow2]');pg.fill('#rTsSai','2026-12-08T12:00');pg.locator('#sheet [data-act=sheetOk]').click();pg.wait_for_timeout(700)
st=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));ex=[r for r in st['trips'][0]['regs'] if r['id']=='ex'][0]
ok('saída da parada fora do plano corrigida para 12:00',str(ex.get('ate','')).startswith('2026-12-08T12:00'),ex)
ok('sem erros',not err,err)
b.close();pw.stop()
print(f"{sum(c for _,c in R)}/{len(R)}"+(' ok' if all(c for _,c in R) else ''))
