# 17/12 (Rubens, A): dia livre com passeio planejado continua livre — PARADA e Gasto, sem "começar o dia", passeio no "Onde"
import os,sys,json,re
os.environ.setdefault('UXOUT','/tmp/v69');os.environ['UXAPP']='/tmp/test.html';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir,foto
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else str(x)[:400])))
src=open('/home/claude/viajo-repo/tests/local/v64.py').read();SETUP=re.search(r'SETUP="""(.*?)"""',src,re.S).group(1)
pw,b,pg=abrir('vazio');err=[];pg.on('pageerror',lambda e:err.append(str(e)[:200]))
pg.evaluate(SETUP)
pg.evaluate("""()=>{const S=__V.S();const t=S.trips[0];const d=t.dias[1];d.paradas.splice(1,0,{id:'pv',tipo:'passeio',hora:'10:00',local:'Cânion Fortaleza',custo:80,nota:'',geo:{lat:-29.1,lon:-49.9},trecho:{km:40,min:60,terreno:'terra'}});localStorage.setItem('viajo.v1',JSON.stringify(S))}""")
pg.reload();pg.wait_for_timeout(800);pg.evaluate("location.hash='#diario'");pg.wait_for_timeout(1000)
tx=pg.inner_text('#app');foto(pg,'1_livre')
ok('dia livre com passeio: sem "começar o dia"','começar o dia' not in tx,tx[:500])
ok('dia livre com passeio: PARADA e Gasto',pg.locator('#app [data-act=parada][data-livre="1"]').count()==1 and pg.locator('#app [data-act=reg][data-k=gasto]').count()>=1,tx[:500])
pg.locator('#app [data-act=parada]').first.click();pg.wait_for_timeout(900);pg.evaluate("document.querySelector('#pOndeBox')?.classList.remove('hid')");sh=pg.inner_text('#sheet');foto(pg,'2_onde')
ok('passeio planejado aparece no "Onde"','Cânion Fortaleza' in sh,sh[:400])
pg.evaluate("document.querySelector('#pOndeBox')?.classList.remove('hid')");pg.locator('#sheet [data-act=pOnde]',has_text='Cânion').first.click() if pg.locator('#sheet [data-act=pOnde]',has_text='Cânion').count() else pg.locator('#sheet button',has_text='Cânion').first.click()
pg.wait_for_timeout(200);pg.locator('#sheet [data-act=sheetOk]').click();pg.wait_for_timeout(800)
st=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));rg=[r for r in st['trips'][0]['regs'] if r.get('pid')=='pv']
ok('registra a chegada no passeio planejado',len(rg)==1 and rg[0]['tipo']=='chegada',rg)
tx=pg.inner_text('#app')
ok('sem "saiu … depois do previsto" no dia livre','depois do previsto' not in tx.split('Sua viagem')[0],tx[:600])
ok('sem erros',not err,err)
b.close();pw.stop()
print(f"{sum(c for _,c in R)}/{len(R)}"+(' ok' if all(c for _,c in R) else ''))
