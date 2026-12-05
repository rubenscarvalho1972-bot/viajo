# Falhas do revisor independente (05/12): cada item com um teste
import sys,json;sys.path.insert(0,'/home/claude/viajo-repo/tests/local/edicao')
from h import *
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
JT="(()=>{const s=JSON.parse(localStorage.getItem('viajo.v1'));return s.trips.find(t=>t.id==='p4gq36i3')})()"
with sync_playwright() as p:
    h=H(p,[]);h.load()
    T=lambda i=0:h.trip()['dias'][i]['paradas']
    E=lambda js:h.pg.evaluate(js)
    # hora do dia seguinte (viagem à noite) cai perto da hora de referência
    # nova parada com hora: entra pela hora, as outras não mudam de ordem
    n0=[q['local'][:10] for q in T()]
    h.tap('#app [data-act=addStop]',0,600);h.fill('#sLocal','Bom Retiro');h.pg.wait_for_timeout(1200)
    if h.pg.locator('#sheet [data-act=geoPick]').count():h.tap('#sheet [data-act=geoPick]',0,600)
    h.fill('#sHora','15:30');h.tap('#sheet [data-act=sheetOk]',0,1500);h.idle()
    if h.pg.locator('#ov.show').count():h.tap('#sheet [data-act=sheetOk]',0,1500);h.idle()
    n1=[q['local'][:10] for q in T()]
    ok('nova parada entra sem embaralhar as outras',[x for x in n1 if not x.startswith('Bom Retiro')]==n0,(n0,n1))
    ok('nova parada fica entre Lages e o destino',n1.index('Bom Retiro')==n1.index('Lages (SC)')+1,n1)
    ok('trechos em volta da nova parada recalculados',not any((q.get('trecho') or {}).get('conf') for q in T()),[(q['local'][:10],q['trecho']) for q in T()])
    ok('sem problema depois de incluir',not h.coer(),h.coer())
    # Refazer o dia não joga fora o que o usuário escreveu numa parada estimada
    h.load();h.tap('#app .stop[data-act]',1);h.fill('#sCusto','88') if h.pg.locator('#sCusto').count() else None
    if h.pg.locator('#sNota').count():h.fill('#sNota','Levar marmita')
    h.tap('#sheet [data-act=sheetOk]',0,1500);h.idle()
    if h.pg.locator('#ov.show').count():h.tap('#sheet [data-act=close]',0,500)
    st=[q for q in T() if q.get('nota')=='Levar marmita']
    ok('nota gravada na estimada',len(st)==1,[(q['local'],q.get('nota'),q.get('custo')) for q in T()])
    h.tap('#app [data-act=redoDay]',0,500);h.tap('#sheet [data-act=sheetOk]',0,300)
    # enquanto refaz, editar fica bloqueado
    h.tap('#app .stop[data-act]',1,400)
    ok('editar durante o refazer avisa para esperar','Espere' in h.pg.inner_text('#toast') and not h.pg.locator('#ov.show').count(),h.pg.inner_text('#toast'))
    for _ in range(120):
        if 'Dia refeito' in h.pg.inner_text('#toast'):break
        h.pg.wait_for_timeout(250)
    h.idle()
    st=[q for q in T() if q.get('nota')=='Levar marmita']
    ok('Refazer o dia mantém a parada com nota do usuário',len(st)==1,[(q['local'],q.get('nota')) for q in T()])
    ok('sem problema depois de refazer',not h.coer(),h.coer())
    # subir/descer à mão: salvar a parada depois não desfaz a ordem escolhida
    B=json.load(open('/home/claude/viajo-repo/tests/local/v37_gringo.json'))['dados'];B['cur']='p4gq36i3';h.load(B)
    h.tap('#app .stop[data-act]',2);h.tap('#sheet [data-act=sheetOk]',0,4500);h.idle()
    a=[q['local'][:12] for q in T()]
    gi=[i for i,x in enumerate(a) if x.startswith('Restaurante')][0]
    h.tap('#app .stop[data-act]',gi);
    if h.pg.locator('#sheet [data-act=mv][data-d="1"]').count():
        h.tap('#sheet [data-act=mv][data-d="1"]',0,1500);h.idle()
        b=[q['local'][:12] for q in T()]
        h.tap('#app .stop[data-act]',gi+1);h.tap('#sheet [data-act=sheetOk]',0,3000);h.idle()
        if h.pg.locator('#ov.show').count():h.tap('#sheet [data-act=close]',0,500)
        c=[q['local'][:12] for q in T()]
        g=lambda L:[i for i,x in enumerate(L) if x.startswith('Restaurante')][0];ok('ordem escolhida com Descer não é desfeita ao salvar',g(b)==g(c)==g(a)+1,(a,b,c))
    else:ok('botão Descer existe',False,h.sheet())
    # espelho da ida não vale para pontos a menos de 20 km
    r=E("(()=>{const t="+JT+";return mirrorRoute(t,{lat:-27.6,lon:-48.55},{lat:-27.61,lon:-48.63},3)})()")
    ok('volta pela ida não vale para trecho curto',r is None,r)
    ok('sem erros de JS',not h.err,h.err)
    h.b.close()
for n,c,x in R:print(('ok ' if c else 'FALHOU'),n,'' if c else str(x)[:400])
print(f"{sum(c for _,c,_ in R)}/{len(R)} ok")
