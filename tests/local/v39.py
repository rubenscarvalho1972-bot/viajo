# Roteiros de uso completos (05/12), mapa simulado. Cada roteiro termina com o verificador e a conferência do app limpos.
import sys,json;sys.path.insert(0,'/home/claude/viajo-repo/tests/local/edicao')
from h import *
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
G=json.load(open('/home/claude/viajo-repo/tests/local/v37_gringo.json'))['dados'];G['cur']='p4gq36i3'
def alerts(h):return [l for l in h.pg.inner_text('#app').split('\n') if 'Algo não fecha' in l]
def waitredo(h):
    for _ in range(160):
        if any(k in h.pg.inner_text('#toast') for k in ('Dia refeito','Não consegui')):break
        h.pg.wait_for_timeout(250)
    h.idle();h.pg.wait_for_timeout(600);h.idle()
with sync_playwright() as p:
    h=H(p,[])
    T=lambda i=0:h.trip()['dias'][i]['paradas']
    # R1 · apagar tudo do dia 1 (saída 18:00) e aceitar as sugestões
    h.load(G)
    while True:
        n=h.pg.locator('#app .stop[data-act]').count()
        if n<=2:break
        h.tap('#app .stop[data-act]',1);h.tap('#sheet [data-act=sheetDel]');h.tap('#sheet [data-act=sheetOk]',0,1500);h.idle()
    ok('R1 sobra só saída e pernoite',len(T())==2,[q['local'] for q in T()])
    if h.pg.locator('#app [data-act=toSug]').count():
        h.tap('#app [data-act=toSug]',0,600)
        if h.pg.locator('#sheet [data-act=sugAll]').count():h.tap('#sheet [data-act=sugAll]',0,4000)
    h.idle();h.pg.wait_for_timeout(1500);h.idle()
    ps=T();ok('R1 sugestões aceitas criam paradas',len(ps)>2,[q['local'] for q in ps])
    ok('R1 paradas no caminho (longitude entre casa e destino)',all(-52.7<q['geo']['lon']<-48.4 for q in ps if q.get('geo')),[(q['local'],q.get('geo')) for q in ps])
    ok('R1 verificador limpo',not h.coer(),h.coer());ok('R1 app sem alerta',not alerts(h),alerts(h))
    tt=[int(x[:2])*60+int(x[3:5]) for x in h.screen() if x[:2].isdigit() and x[2:3]==':'];ok('R1 horários sobem (uma virada da meia-noite no máximo; sem "+1" desde 09/12)',sum(1 for a,b in zip(tt,tt[1:]) if b<a)<=1,h.screen())
    # R2 · trocar o destino do dia 1 (Florianópolis → Lages): estimadas recolocadas, trechos refeitos
    h.load(G);n=h.pg.locator('#app .stop[data-act]').count();h.tap('#app .stop[data-act]',n-1,700)
    if h.pg.locator('#sLocal').count():
        h.fill('#sLocal','Lages');h.pg.wait_for_timeout(1200)
        if h.pg.locator('#sheet [data-act=geoPick]').count():h.tap('#sheet [data-act=geoPick]',0,600)
        h.tap('#sheet [data-act=sheetOk]',0,2500)
        ok('R2 pergunta dos dias livres (2 e 3 em Florianópolis)',h.pg.locator('#dCascBox').count()==1)
        if h.pg.locator('#dCascBox button[data-v=leva]').count():h.tap('#dCascBox button[data-v=leva]',0,300)
        for _ in range(5):
            if not h.pg.locator('#ov.show').count():break
            h.tap('#sheet [data-act=sheetOk]',0,1500)
        h.idle();h.pg.wait_for_timeout(1500);h.idle()
        ps=T();ok('R2 dia termina em Lages',ps[-1]['local'].startswith('Lages'),[q['local'] for q in ps])
        ok('R2 nada passa de Lages para o leste',all(q['geo']['lon']<-50.2 for q in ps[:-1] if q.get('geo')),[(q['local'],q.get('geo')) for q in ps])
        ok('R2 verificador limpo',not h.coer(),h.coer());ok('R2 app sem alerta',not alerts(h),alerts(h))
    else:ok('R2 pernoite abre o campo Onde fica',False,h.sheet())
    # R3 · dia livre (2 e 3 em Florianópolis): sem alerta, sem botão Refazer
    h.load(G);h.tap('#app [data-act=day][data-i="1"]',0,600);h.idle()
    ok('R3 dia livre sem alerta',not alerts(h),alerts(h));ok('R3 dia livre sem Refazer o dia',h.pg.locator('#app [data-act=redoDay]').count()==0)
    # R4 · Refazer o dia em todos os dias com estrada, duas vezes: o segundo não muda nada
    for di in (0,3):
        h.load(G);h.tap(f'#app [data-act=day][data-i="{di}"]',0,600);h.idle()
        h.tap('#app [data-act=redoDay]',0,500);h.tap('#sheet [data-act=sheetOk]',0,300);waitredo(h)
        a=[(q['local'],q['tipo']) for q in T(di)]
        def mins(x):
            h=x.split(' · ')[0];return int(h[:2])*60+int(h[3:5])+(1440 if int(h[:2])<12 else 0) if h[:2].isdigit() else None
        sc=h.screen();gap=[(a,b) for a,b in zip(sc,sc[1:]) if ' · Descanso · ' in a and 'Refeição' in b and mins(a) is not None and mins(b) is not None and mins(b)-mins(a)<=60]
        ok(f'R4 dia {di+1} sem descanso até 1 h antes do almoço',not gap,(gap,sc))
        ok(f'R4 dia {di+1} refeito sem problema',not h.coer() and not alerts(h),(h.coer(),alerts(h)))
        h.tap('#app [data-act=redoDay]',0,500);h.tap('#sheet [data-act=sheetOk]',0,300);waitredo(h)
        b=[(q['local'],q['tipo']) for q in T(di)]
        ok(f'R4 dia {di+1} refeito de novo dá o mesmo resultado',a==b,(a,b))
    # R5 · fora de estrada (Pantanal): Refazer não mexe nos trechos off-road
    V=json.load(open('/home/claude/viajo-repo/tests/mapa/viagens.json'))['dados']
    pt=[t for t in V['trips'] if 'Pantanal' in t['nome']][0];V['cur']=pt['id']
    dis=[i for i,d in enumerate(pt['dias']) if any((q.get('trecho') or {}).get('terreno') in ('offroad','trilha') for q in d['paradas'][1:]) and any((q.get('trecho') or {}).get('terreno','estrada')=='estrada' and (q.get('trecho') or {}).get('km',0)>0 for q in d['paradas'][1:])]
    if dis:
        di=dis[0];h.load(V)
        PT=lambda:[t for t in json.loads(h.pg.evaluate("localStorage.getItem('viajo.v1')"))['trips'] if t['id']==pt['id']][0]['dias'][di]['paradas']
        off0=[(q['id'],q['trecho']['km']) for q in PT() if (q.get('trecho') or {}).get('terreno') in ('offroad','trilha')]
        h.idle(120000);h.tap(f'#app [data-act=day][data-i="{di}"]',0,600);h.idle(120000)
        if h.pg.locator('#app [data-act=redoDay]').count():
            h.tap('#app [data-act=redoDay]',0,500);h.tap('#sheet [data-act=sheetOk]',0,300);waitredo(h)
            off1=[(q['id'],q['trecho']['km']) for q in PT() if (q.get('trecho') or {}).get('terreno') in ('offroad','trilha')]
            km=lambda L:sum(k for _,k in L)
            ok('R5 km fora de estrada continua igual',km(off0)==km(off1) and [x for x in off0 if x[1]>0]==[x for x in off1 if x[1]>0],(off0,off1))
            ok('R5 dia continua com refeição',any(q['tipo']=='refeicao' or 'refeicao' in (q.get('tambem') or []) for q in PT()),[(q['tipo'],q['local'][:20],q.get('hora')) for q in PT()])
        else:ok('R5 dia misto tem Refazer o dia',False)
    else:ok('R5 Pantanal tem dia com estrada e fora de estrada',False)
    ok('sem erros de JS',not h.err,h.err)
    h.b.close()
for n,c,x in R:print(('ok ' if c else 'FALHOU'),n,'' if c else str(x)[:500])
print(f"{sum(c for _,c,_ in R)}/{len(R)} ok")
