# Edições no dia (pedido do Rubens 04/12): apagar junta e recalcula sozinho; link "mapa" não leva ao início;
# pergunta de ordem com vizinho sem hora; parada estimada com hora velha; parada estimada movida é recolocada; km impossível recusado
import sys,json;sys.path.insert(0,'/home/claude/viajo-repo/tests/local/edicao')
from h import *
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
with sync_playwright() as p:
    h=H(p,[]);h.load()
    T=lambda:h.trip()['dias'][0]['paradas']
    # parada estimada com hora velha: mostra a hora calculada
    ok('almoço estimado mostra a hora em que se chega (10:30)',any(x.startswith('10:30') and ('Refeição' in x or 'Almoço' in x) for x in h.screen()),h.screen())
    ok('verificador sem problema no dia 1',not h.coer(),h.coer())
    # apagar o almoço: Lages passa a sair de casa e é recalculado sozinho
    h.tap('#app .stop[data-act]',1);h.tap('#sheet [data-act=sheetDel]');h.tap('#sheet [data-act=sheetOk]',0,2500)
    ps=T();lg=[q for q in ps if q['local'].startswith('Lages')][0]
    ok('apagar recalcula o trecho seguinte pelo mapa',lg['trecho']['km']>250 and not lg['trecho'].get('conf'),lg['trecho'])
    ok('sem problema depois de apagar',not h.coer(),h.coer())
    # link "mapa" no lápis do trecho não leva para a tela inicial
    h.tap('#app [data-act=leg]',0);h.tap('#sheet [data-act=legOne]',0,500)
    ok('"mapa" do trecho continua no Plano',h.pg.evaluate('location.hash')=='#plano',h.pg.evaluate('location.hash'))
    # km impossível
    h.tap('#sheet button[data-act=close]');h.tap('#app [data-act=leg]',0)
    h.pg.locator('#sheet input[id^=lk_]').first.fill('300');h.pg.locator('#sheet input[id^=lm_]').first.fill('0:30');h.tap('#sheet [data-act=sheetOk]')
    ok('km impossível não é aceito',h.pg.locator('#ov.show').count()==1 and 'km/h' in h.pg.inner_text('#toast'),h.pg.inner_text('#toast'))
    h.tap('#sheet button[data-act=close]');
    if h.pg.locator('#ov.show').count():h.tap('#sheet [data-act=sheetOk]')
    # pergunta de ordem quando a parada seguinte não tem hora digitada
    h.load();h.tap('#app .stop[data-act]',1);h.fill('#sHora','14:00');h.tap('#sheet [data-act=sheetOk]',0,700);h.idle()
    # 01/01/2027 (Rubens): horário numa parada estimada muda a parada para onde estarei nesse horário, sem perguntar
    ok('hora nova na estimada: muda sozinha, sem perguntar a ordem',not h.pg.locator('#ov.show').count())
    h.pg.wait_for_timeout(3000)
    ps=T();rf=[q for q in ps if q['tipo']=='refeicao'][0];names=[q['local'][:12] for q in ps]
    ok('parada estimada movida é recolocada no trajeto',ps.index(rf)==2 and rf.get('geo') and rf['geo']['lon']>-50.33 and 'Campos Novos' not in rf['local'],(names,rf.get('geo')))
    h.pg.wait_for_timeout(3000)
    ok('sem problema depois de mover',not h.coer(),h.coer())
    # 05/12: lugar de verdade fora da ordem do caminho vai sozinho para a posição certa (caso Restaurante do Gringo)
    B=json.load(open('/home/claude/viajo-repo/tests/local/v37_gringo.json'))['dados'];B['cur']='p4gq36i3';h.load(B)
    h.tap('#app .stop[data-act]',2);h.tap('#sheet [data-act=sheetOk]',0,4500)
    nm=[q['local'][:12] for q in T()]
    ok('Gringo vai para antes de Lages sozinho',nm[1].startswith('Restaurante') and nm[2].startswith('Perto de Lag'),nm)
    ok('trechos refeitos e sem problema',not h.coer(),h.coer())
    # trocar só o "Onde fica" de uma parada estimada refaz os dois trechos
    h.load();h.tap('#app .stop[data-act]',1);h.pg.fill('#sLocal','Restaurante do Gringo');h.pg.wait_for_timeout(1200)
    if h.pg.locator('#sheet [data-act=geoPick]').count():h.tap('#sheet [data-act=geoPick]',0,600)
    h.tap('#sheet [data-act=sheetOk]',0,4500);ps=T()
    ok('trocar o Onde fica renomeia a estimada e refaz o trecho seguinte',ps[1]['local'].startswith('Restaurante') and not ps[1].get('est') and ps[2]['trecho']['km']!=116 and not ps[2]['trecho'].get('conf'),[(q['local'][:15],q['trecho'].get('km')) for q in ps])
    # 05/12: Refazer o dia pelo mapa (dia 4 da Formatura com almoço em São Bento do Sul)
    B=json.load(open('/home/claude/viajo-repo/tests/local/v37_gringo.json'))['dados'];B['cur']='p4gq36i3';h.load(B)
    h.pg.evaluate("()=>[...document.querySelectorAll('#app [data-act=day]')][3].click()");h.pg.wait_for_timeout(500)
    ok('botão Recalcular o dia ao lado de + Parada',h.pg.locator('#app .g2 [data-act=redoDay]').count()==1)
    h.tap('#app [data-act=redoDay]');ok('pede confirmação','Recalcular o dia 4' in h.pg.inner_text('#sheet'))
    h.tap('#sheet [data-act=sheetOk]',0,500)
    for _ in range(40):
        if 'refeito' in h.pg.inner_text('#toast'):break
        h.pg.wait_for_timeout(300)
    d4=h.trip()['dias'][3]['paradas'];km=sum((q.get('trecho')or{}).get('km',0) for q in d4)
    ok('dia 4 refeito: sem São Bento e com menos de 650 km',km<650 and not any('São Bento' in q['local'] for q in d4),(km,[q['local'][:18] for q in d4]))
    ok('dia 4 sem problema no verificador',not [q for q in h.coer() if q[1]=='dia 4'],h.coer())
    # 05/12: paradas sugeridas na volta seguem o caminho da ida (não sobem pela BR-280 / Rio Negrinho)
    B=json.load(open('/home/claude/viajo-repo/tests/local/v37_gringo.json'))['dados'];B['cur']='p4gq36i3';h.load(B)
    h.pg.evaluate("()=>[...document.querySelectorAll('#app [data-act=day]')][3].click()");h.pg.wait_for_timeout(500)
    while h.pg.locator('#app .stop[data-act]').count()>2:
        h.tap('#app .stop[data-act]',1);h.tap('#sheet [data-act=sheetDel]');h.tap('#sheet [data-act=sheetOk]',0,1500)
    h.pg.wait_for_timeout(2500)
    if h.pg.locator('#app [data-act=toSug]').count():h.tap('#app [data-act=toSug]');h.tap('#sheet button:has-text("Aceitar todas")',0,1500);h.idle(60000)
    gs=[q.get('geo',{}).get('lat') for q in h.trip()['dias'][3]['paradas'][1:-1]]
    ok('sugestões da volta ficam no caminho da ida (nada ao norte de -26,9)',gs and all(g is not None and g<-26.9 for g in gs),gs)
    ok('sem erros de JS',not h.err,h.err)
    h.b.close()
for n,c,x in R:print(('ok  ' if c else 'FALHOU ')+n+('' if c else '  '+str(x)[:300]))
print(f"{sum(c for _,c,_ in R)}/{len(R)} ok")
