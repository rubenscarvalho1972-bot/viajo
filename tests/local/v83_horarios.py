# 01/01/2027 (Rubens): horários do dia em cadeia (só a Saída é digitada), minutos exatos, chegada – saída no cartão, horário fixado com espera/atraso,
# parada nova só com horário acha o lugar; só com local entra na sequência; botão Recalcular o dia
import os,sys,json,re;os.environ.setdefault('UXOUT','/tmp/v83');os.makedirs(os.environ['UXOUT'],exist_ok=True);os.environ['UXTRIP']='Pantanal';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir,foto
pw,b,pg=abrir('viagens');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
ok=0;N=0
def chk(n,c,x=''):
    global ok,N;N+=1;ok+=bool(c);print(('ok  ' if c else 'FALHOU ')+n,'' if c else x)
def st():
    S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));return [x for x in S['trips'] if x['id']==S['cur']][0]
pg.goto(pg.url.split('#')[0]+'#plano');pg.wait_for_timeout(1300)
# dia 1 do jeito do Rubens: saída 08:00; trecho 3h18 fica 45; trecho 18 min fica 1h; trecho 52 min fica 1h; horários antigos salvos (11:00, 12:30, 17:00)
pg.evaluate("""()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.id===S.cur);const d=t.dias[0];const s0=d.paradas[0],e=d.paradas[d.paradas.length-1];s0.hora='08:00';
const mk=(id,tipo,local,lat,lon,min,km,fica,hora)=>({id,tipo,local,fica,hora,trecho:{km,min,terreno:'estrada',ok:true}});
d.paradas=[s0,mk('pA','compras','Loja A',-24.0,-53.0,198,272,45,'11:00'),mk('pB','refeicao','Rest B',-23.9,-53.1,18,7,60,'12:30'),mk('pC','compras','Loja C',-23.5,-53.5,52,60,60,'17:00'),Object.assign(e,{trecho:{km:40,min:30,terreno:'estrada',ok:true}})];
t.sugIgn=[];t.autoOff=true;localStorage.setItem('viajo.v1',JSON.stringify(S))}""")
pg.reload();pg.wait_for_timeout(1800)
if not pg.locator('#app [data-act=editStop][data-id=pA]').count():pg.locator('#app [data-act=day][data-i="0"]').click();pg.wait_for_timeout(800)
foto(pg,'dia1')
t=st();P={p['id']:p for p in t['dias'][0]['paradas']}
print('PAR',[(p.get('hora'),p['tipo'],p.get('local')) for p in t['dias'][0]['paradas']])
chk('11:18 / 12:21 / 14:13 (horários antigos viraram calculados)',P.get('pA',{}).get('hora')=='11:18' and P.get('pB',{}).get('hora')=='12:21' and P.get('pC',{}).get('hora')=='14:13',[P.get(k,{}).get('hora') for k in ['pA','pB','pC']])
tx=pg.inner_text('#app')
chk('cartão mostra chegada e saída (11:18 – 12:03, 14:13 – 15:13)','– 12:03' in tx and '– 15:13' in tx and '14:13' in tx,tx[:600])
# muda a permanência da loja A para 1h: tudo depois anda 15 min
pg.click('#app [data-act=editStop][data-id=pA]');pg.wait_for_timeout(700);pg.fill('#sFica','1:00');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(1200)
t=st();P={p['id']:p for p in t['dias'][0]['paradas']}
chk('permanência muda e as seguintes recalculam (12:36, 14:28)',P['pB']['hora']=='12:36' and P['pC']['hora']=='14:28',(P['pB']['hora'],P['pC']['hora']))
# horário fixado na loja C: 15:00 → espera 32 min e segue do fixado
pg.click('#app [data-act=editStop][data-id=pC]');pg.wait_for_timeout(700)
chk('formulário: horário em branco com o calculado de dica',pg.input_value('#sHora')=='' and '14:28' in (pg.get_attribute('#sHora','placeholder') or ''),(pg.input_value('#sHora'),pg.get_attribute('#sHora','placeholder')))
pg.fill('#sHora','15:00');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(1200);foto(pg,'fixo')
t=st();P={p['id']:p for p in t['dias'][0]['paradas']};tx=pg.inner_text('#app')
chk('fixado: espera 32 min e saída 16:00',P['pC'].get('fixa') is True and 'espera 32 min' in tx and '– 16:00' in tx,tx[:700])
# atraso: fixa 14:00
pg.click('#app [data-act=editStop][data-id=pC]');pg.wait_for_timeout(700);pg.fill('#sHora','14:00');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(1200);tx=pg.inner_text('#app')
chk('fixado antes da chegada: atraso de 28 min e segue da chegada real (– 15:28)','atraso de 28 min' in tx and '– 15:28' in tx,tx[:700])
# tirar o horário volta a calcular
pg.click('#app [data-act=editStop][data-id=pC]');pg.wait_for_timeout(700);pg.fill('#sHora','');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(1200)
t=st();P={p['id']:p for p in t['dias'][0]['paradas']}
chk('sem horário: volta a calculado',not P['pC'].get('fixa') and P['pC']['hora']=='14:28',(P['pC'].get('fixa'),P['pC']['hora']))
# mudar a saída: tudo anda
pg.click('#app [data-act=editStop][data-id=%s]'%t['dias'][0]['paradas'][0]['id']);pg.wait_for_timeout(700);pg.fill('#sHora','07:00');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(1200)
t=st();P={p['id']:p for p in t['dias'][0]['paradas']}
chk('saída 07:00: loja A 10:18',P['pA']['hora']=='10:18',P['pA']['hora'])
# parada nova só com horário (dia 2, caminho real): o app acha o lugar nesse horário
pg.locator('#app [data-act=day][data-i="1"]').click();pg.wait_for_timeout(800)
t=st();n0=len(t['dias'][1]['paradas']);ids0={p['id'] for p in t['dias'][1]['paradas']}
pg.click('#app [data-act=addStop]');pg.wait_for_timeout(700)
if pg.locator('#sheet .chips[data-name=sTipo] button[data-v=refeicao]').count():pg.locator('#sheet .chips[data-name=sTipo] button[data-v=refeicao]').click()
pg.fill('#sHora','12:30');pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(3000);foto(pg,'so_horario')
t=st();novas=[p for p in t['dias'][1]['paradas'] if p['id'] not in ids0 and p.get('usr')]
print('NOVA',[(p.get('hora'),p.get('local'),p.get('est'),p.get('fixa')) for p in novas]);print('DIA2',[(p.get('hora'),p['tipo'],(p.get('local') or '')[:22],p.get('alvo')) for p in t['dias'][1]['paradas']])
def mins(h):a,b=h.split(':');return int(a)*60+int(b)
chk('só horário: parada entra no caminho perto das 12:30 (calculada, não fixa)',len(novas)==1 and abs(mins(novas[0]['hora'])-750)<=20 and not novas[0].get('fixa'),[(p.get('hora'),p.get('local')) for p in novas])
i=[p['id'] for p in t['dias'][1]['paradas']].index(novas[0]['id']) if novas else -1
chk('só horário: fica entre duas paradas (não no fim)',0<i<len(t['dias'][1]['paradas'])-1,i)
# botão Recalcular o dia
chk('botão Recalcular o dia',pg.locator('#app [data-act=redoDay]').count()==1 and 'Recalcular' in pg.locator('#app [data-act=redoDay]').inner_text())
pg.click('#app [data-act=redoDay]');pg.wait_for_timeout(600);chk('pede confirmação com o que vai fazer','ordem do caminho' in pg.inner_text('#sheet'),pg.inner_text('#sheet')[:200])
pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(5000);t=st();d=t['dias'][1]['paradas']
hs=[p.get('hora') for p in d];print('HS',hs)
chk('depois de recalcular: horários em ordem crescente',all(mins(hs[i])<=mins(hs[i+1]) for i in range(len(hs)-1)),hs)
chk('sem erros',not errs,errs)
print(f'{ok}/{N}');b.close();pw.stop()
