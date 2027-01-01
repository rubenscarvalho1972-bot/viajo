# 01/01/2027 (Rubens): em viagem, os dias que ainda não começaram podem ser replanejados; planejado dia a dia (0.9.69): cada dia vale o plano que tinha quando começou; o plano de antes da saída fica como referência no Resultado
import os,sys,json;os.environ.setdefault('UXOUT','/tmp/v80');os.makedirs(os.environ['UXOUT'],exist_ok=True);os.environ['UXTRIP']='Pantanal';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir,foto
pw,b,pg=abrir('viagens');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
ok=0;N=0
def chk(n,c,x=''):
    global ok,N;N+=1;ok+=bool(c);print(('ok  ' if c else 'FALHOU ')+n,'' if c else x)
def st():
    S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));return [x for x in S['trips'] if x['id']==S['cur']][0]
pg.goto(pg.url.split('#')[0]+'#plano');pg.wait_for_timeout(1200)
# congela os trechos calculados (como uma viagem real já iniciada) e inicia no dia 1 de hoje
pg.evaluate("""()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.id===S.cur);t.status='andamento';t.dias.forEach((d,i)=>{const x=new Date(Date.UTC(2026,11,9+i));d.data=x.toISOString().slice(0,10)});t.inicio=t.dias[0].data;t.fim=t.dias[t.dias.length-1].data;
t.lock={ts:t.dias[0].data+'T07:30',car:S.car,prm:{preco:+t.preco||6,galoes:0,meal:t.refeicao||{},n:t.pessoas.length||1,margem:+t.margem||0,ritmo:1}};t.regs=[{id:'s1',tipo:'saida',pid:t.dias[0].paradas[0].id,ts:t.dias[0].data+'T07:30',hod:228400}];localStorage.setItem('viajo.v1',JSON.stringify(S))}""")
pg.reload();pg.wait_for_timeout(1500)
tot0=pg.evaluate("""()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));return S.trips.find(x=>x.id===S.cur).dias.length}""")
pg.locator('#app [data-act=day][data-i="0"]').click();pg.wait_for_timeout(500)
chk('dia de hoje continua travado',('Plano travado' in pg.inner_text('#app')) and pg.locator('#app [data-act=addStop]').count()==0,pg.inner_text('#app')[:200])
pg.locator('#app [data-act=day][data-i="1"]').click();pg.wait_for_timeout(700);foto(pg,'dia2_livre')
tx=pg.inner_text('#app')
chk('dia 2: aviso "ainda não começou: dá para mudar"','ainda não começou' in tx,tx[:300])
chk('dia 2: botão + Parada',pg.locator('#app [data-act=addStop]').count()==1)
n0=len(st()['dias'][1]['paradas'])
pg.goto(pg.url.split('#')[0]+'#resultado');pg.wait_for_timeout(900);res0=pg.inner_text('#app')
pg.goto(pg.url.split('#')[0]+'#plano');pg.wait_for_timeout(900);pg.locator('#app [data-act=day][data-i="1"]').click();pg.wait_for_timeout(500)
pg.click('#app [data-act=addStop]');pg.wait_for_timeout(700);foto(pg,'nova_parada')
chk('formulário de parada nova abre',pg.locator('#ov.show').count()==1)
# tipo refeição + lugar digitado
if pg.locator('#sheet .chips[data-name=sTipo] button[data-v=refeicao]').count():pg.locator('#sheet .chips[data-name=sTipo] button[data-v=refeicao]').click()
inp=[i for i in ['#sLocal','#sNome','#sOnde'] if pg.locator(i).count()]
pg.fill('#sLocal','Campo Grande');pg.wait_for_timeout(2500)
gp=pg.locator('#sheet [data-act=geoPick]')
chk('busca do lugar mostra opções',gp.count()>0)
if gp.count():gp.first.click();pg.wait_for_timeout(1500)
if pg.locator('#sHora').count():pg.fill('#sHora','12:00')
pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(2500)
t=st();n1=len(t['dias'][1]['paradas']);print('PAR',[(p.get('hora'),p['tipo'],p.get('local'),p.get('est')) for p in t['dias'][1]['paradas']])
chk('parada acrescentada no dia 2',any((p.get('local') or '')=='Campo Grande' for p in t['dias'][1]['paradas']),(n0,n1,pg.inner_text('#sheet')[:200] if pg.locator('#ov.show').count() else ''))
chk('plano original guardado (lock.dias0)',bool(t['lock'].get('dias0')) and len(t['lock']['dias0'][1]['paradas'])==n0 and not any((p.get('local') or '')=='Campo Grande' for p in t['lock']['dias0'][1]['paradas']))
import re as _r
def pv():
    m=_r.search(r'Previsto\s*R\$\s*([\d.]+)',pg.inner_text('#app'));return m.group(1) if m else None
pg.goto(pg.url.split('#')[0]+'#plano');pg.wait_for_timeout(900);pg.locator('#app [data-act=day][data-i="1"]').click();pg.wait_for_timeout(600);foto(pg,'dia2_depois')
pg.wait_for_timeout(5000);t=st();np_=[p for p in t['dias'][1]['paradas'] if 'Campo Grande'==(p.get('local') or '')]
chk('trecho da parada nova calculado pelo mapa',np_ and (np_[0].get('trecho') or {}).get('km',0)>0 and np_[0].get('geo'),json.dumps(np_,ensure_ascii=False)[:300])
PV2=pv();chk('Plano do dia 2 mostra o previsto novo (mudou com a parada)',PV2 and PV2!='978',PV2)
pg.goto(pg.url.split('#')[0]+'#resultado');pg.wait_for_timeout(900);res1=pg.inner_text('#app')
import re
def prev(x):
    m=re.search(r'Viagem toda: R\$\s*([\d.]+)',x);return m.group(1) if m else None
chk('Resultado: previsto = plano atual (mudou com a parada)',prev(res1) and prev(res0) and prev(res1)!=prev(res0),(prev(res0),prev(res1)))
chk('Resultado: plano de antes da saída como referência',_r.search(r'Plano de antes da saída: R\$\s*'+_r.escape(prev(res0)),res1) is not None,res1[:500])
dia2=_r.search(r'Dia 2 10/12\s+([\d.]+)',res1);chk('Resultado: Dia 2 com o previsto novo',dia2 and dia2.group(1)==PV2,(dia2.group(1) if dia2 else None,PV2))
# o dia 2 começa: fica travado com o plano novo
pg.evaluate("""()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.id===S.cur);t.regs.push({id:'s2',tipo:'saida',pid:t.dias[1].paradas[0].id,ts:t.dias[1].data+'T06:40',hod:228900,_dia:1});localStorage.setItem('viajo.v1',JSON.stringify(S))}""")
pg.reload();pg.wait_for_timeout(1500);pg.goto(pg.url.split('#')[0]+'#plano');pg.wait_for_timeout(900);pg.locator('#app [data-act=day][data-i="1"]').click();pg.wait_for_timeout(600)
chk('dia 2 começou: travado',pg.locator('#app [data-act=addStop]').count()==0 and 'ainda não começou' not in pg.inner_text('#app'))
chk('dia 2 travado mantém o previsto novo',pv() and pv()!='978',pv())
chk('sem erros',not errs,errs)
print(f'{ok}/{N}');b.close();pw.stop()
