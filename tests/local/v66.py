# 16/12 (usuário novo, 0.9.57): hotel pago na data da chegada conta nesse dia; gasto de parada conta no dia da parada; Dia a dia fecha com o total arredondado
import os,sys,json,re
os.environ.setdefault('UXOUT','/tmp/v66');os.environ['UXAPP']='/tmp/test.html';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else str(x)[:400])))
src=open('/home/claude/viajo-repo/tests/local/v65.py').read();SETUP=re.search(r'SETUP="""(.*?)"""',src,re.S).group(1)
pw,b,pg=abrir('vazio');err=[];pg.on('pageerror',lambda e:err.append(str(e)[:200]))
pg.evaluate(SETUP)
pg.evaluate("""()=>{const S=__V.S();const t=S.trips[0];t.dias[0].paradas[1].hosp={tipo:'hotel',valor:280};t.fech={};t.fech[t.dias[0].id]='2026-12-08T13:05';
 t.regs.push({id:'h',ts:'2026-12-08T13:30',tipo:'gasto',cat:'hospedagem',valor:280,dia:1,local:'Hotel'},{id:'c',ts:'2026-12-09T08:00',tipo:'saida',pid:'s1',hod:1300,dia:1},{id:'g3',ts:'2026-12-09T10:00',tipo:'gasto',cat:'combustivel',valor:153.55,litros:20.5,hod:1480,cheio:true,dia:1,local:'Posto 3'},{id:'g4',ts:'2026-12-09T10:05',tipo:'gasto',cat:'refeicao',valor:33.33,dia:1,em:'h0'});
 localStorage.setItem('viajo.v1',JSON.stringify(S))}""")
pg.reload();pg.wait_for_timeout(1000)
d=pg.evaluate("()=>{const c=__V.calc(__V.S().trips[0]);return {d0:c.days[0].regs.filter(r=>r.tipo==='gasto').map(r=>r.id),tot:c.totReal,days:c.days.map(x=>x.real)}}")
ok('hotel pago depois de encerrar, na data da chegada, conta no dia 1','h' in d['d0'],d)
ok('gasto lançado "aqui" numa parada do dia 1 conta no dia 1','g4' in d['d0'],d)
pg.goto(pg.url.split('#')[0]+'#resultado');pg.wait_for_timeout(1200)
rows=pg.evaluate("()=>[...document.querySelectorAll('#app table tbody tr')].map(r=>[...r.children].map(x=>x.innerText.replace(/\\s+/g,' ').trim()))")
tab=[r for r in rows if r and (r[0].startswith('Dia') or r[0].startswith('Combust') or r[0].startswith('Total'))]
num=lambda x:float(re.sub(r'[^0-9,\-−+]','',x).replace('−','-').replace('+','').replace('.','').replace(',','.') or 0)
ds=sum(num(r[2]) for r in tab if r[0].startswith('Dia'));adj=sum(num(r[2]) for r in tab if r[0].startswith('Combust'));tt=[num(r[2]) for r in tab if r[0].startswith('Total')]
ok('Dia a dia: dias + ajuste do combustível = total',tt and abs(ds+adj-tt[0])<0.01,(ds,adj,tt,tab))
ok('sem erros',not err,err)
b.close();pw.stop()
print(f"{sum(c for _,c in R)}/{len(R)}"+(' ok' if all(c for _,c in R) else ''))
