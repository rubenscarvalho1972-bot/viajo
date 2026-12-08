# Varredura das janelas que a primeira pulou: Diário em andamento, iniciar/encerrar, nova viagem, importar, backup, fechar dia, editar registro.
import sys,json,os
sys.path.insert(0,'/home/claude/tools');sys.path.insert(0,'/home/claude/viajo-repo/tests/local/edicao')
import importlib.util
spec=importlib.util.spec_from_file_location('ls',__file__.replace('varredura_janelas','varredura'))
src=open(__file__.replace('varredura_janelas','varredura')).read()
pre=src[:src.index('rep=[];seen=set()')]
exec(pre)  # Z, OUT, FX, fx, G, ZOOM_JS, CHECK_JS
rep=[];seen=set()
def check(pg,where):
    for x in pg.evaluate(CHECK_JS):
        k=(x[0],x[1],x[2])
        if k in seen:continue
        seen.add(k);rep.append([where]+x)
STEPS=[('andamento','diario',['[data-act=reg][data-k=abastecer]','[data-act=reg][data-k=gasto]','[data-act=reg][data-k=pedagio]','[data-act=reg][data-k=extra]','[data-act=reg][data-k=chegada]','[data-act=reg]:has-text("Outra")','[data-act=editReg]','[data-act=fech]','[data-act=relato]','[data-act=finish]','[data-act=addDay]']),
       ('andamento','viagens',['[data-act=newTrip]','[data-act=backup]','[data-act=impN]','[data-act=manual]']),
       ('gringo','diario',['[data-act=startTrip]','[data-act=start]']),
       ('gringo','viagens',['[data-act=newTrip]']),
       ('concluida','diario',['[data-act=editReg]','[data-act=fech]']),
       ('andamento','config',['[data-act=unlock]','[data-act=addP]'])]
with sync_playwright() as p:
    h=H(p,[]);pg=h.pg;pg.set_viewport_size({'width':393,'height':873})
    for sn,r,sels in STEPS:
        st=dict(STATES)[sn];st=json.loads(json.dumps(st))
        if not st.get('cur'):st['cur']=st['trips'][0]['id']
        for sel in sels:
            h.load(st)
            if Z!=1:pg.evaluate(ZOOM_JS,Z)
            pg.evaluate(f"location.hash='#{r}'");pg.wait_for_timeout(400)
            loc=pg.locator('#app '+sel)
            if not loc.count():rep.append([f'{sn}/{r}','NÃO ACHEI',sel,'',''] );continue
            try:loc.first.click(timeout=2000);pg.wait_for_timeout(500)
            except Exception as e:rep.append([f'{sn}/{r}','CLIQUE FALHOU',sel,str(e)[:60],'']);continue
            if not pg.locator('#ov.show').count():
                check(pg,f'{sn}/{r}>{sel} (tela)');continue
            pg.evaluate("()=>document.querySelectorAll('#sheet details').forEach(d=>d.open=true)");pg.wait_for_timeout(150)
            check(pg,f'{sn}/{r}>{sel}')
            nm=sel.replace('[data-act=','').replace(']','').replace('[data-k=','_').replace(':has-text("Outra")','_outra')
            try:pg.locator('#sheet').screenshot(path=f'{OUT}/{sn}_{r}_{nm}.png')
            except Exception:pass
    errs=list(h.err);h.b.close()
json.dump({'rep':rep,'err':errs},open(f'{OUT}/rep2_{Z}.json','w'),ensure_ascii=False,indent=0)
for x in rep:print(' | '.join(map(str,x)).replace(chr(10),' ')[:180])
print('erros js',errs[:3])
