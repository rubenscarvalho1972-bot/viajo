# 01/01/2027 (Rubens): relato do dia por voz, igual ao da parada — botão Falar no Relato do dia (Diário e Encerrar); o que falar entra no texto
import os,sys,json;os.environ.setdefault('UXOUT','/tmp/v82');os.makedirs(os.environ['UXOUT'],exist_ok=True);os.environ['UXTRIP']='Férias';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir,foto
pw,b,pg=abrir('viagens');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
ok=0;N=0
def chk(n,c,x=''):
    global ok,N;N+=1;ok+=bool(c);print(('ok  ' if c else 'FALHOU ')+n,'' if c else x)
MOCK="""()=>{window.Capacitor=Object.assign(window.Capacitor||{},{isNativePlatform:()=>true,Plugins:Object.assign((window.Capacitor||{}).Plugins||{},{SpeechRecognition:{available:async()=>({available:true}),checkPermissions:async()=>({speechRecognition:'granted'}),requestPermissions:async()=>({speechRecognition:'granted'}),start:async()=>({matches:['estrada boa e o almoço foi ótimo']}),stop:async()=>{},addListener:async()=>({remove(){}})}})})}"""
pg.goto(pg.url.split('#')[0]+'#diario');pg.wait_for_timeout(1500)
pg.evaluate("""()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.id===S.cur);t.status='andamento';t.dias.forEach((d,i)=>{const x=new Date(Date.UTC(2026,11,9+i));d.data=x.toISOString().slice(0,10)});t.inicio=t.dias[0].data;t.fim=t.dias[t.dias.length-1].data;const d0=t.dias[0],D=d0.data;t.regs=[{id:'s1',tipo:'saida',pid:d0.paradas[0].id,ts:D+'T07:30',hod:228400}];localStorage.setItem('viajo.v1',JSON.stringify(S))}""")
pg.reload();pg.wait_for_timeout(1300)
# Encerrar: Relato do dia com Falar
pg.evaluate(MOCK);pg.locator('#app [data-act=fech]').first.scroll_into_view_if_needed();pg.locator('#app [data-act=fech]').first.click(timeout=10000);pg.wait_for_timeout(800)
if pg.locator('#sheet [data-act=relOpen]').count():pg.click('#sheet [data-act=relOpen]');pg.wait_for_timeout(300)
chk('Encerrar: Relato do dia tem botão Falar relato',pg.locator('#sheet [data-act=falar][data-t=rRel]').is_visible() and 'Falar relato' in pg.locator('#sheet [data-act=falar][data-t=rRel]').inner_text())
pg.locator('#sheet [data-act=falar][data-t=rRel]').scroll_into_view_if_needed();pg.click('#sheet [data-act=falar][data-t=rRel]');pg.wait_for_timeout(1200);foto(pg,'encerrar')
chk('Encerrar: fala entra no relato',pg.input_value('#rRel')=='estrada boa e o almoço foi ótimo',pg.input_value('#rRel'))
pg.keyboard.press('Escape');pg.wait_for_timeout(500)
if pg.locator('#ov.show').count():pg.keyboard.press('Escape');pg.wait_for_timeout(400)
if pg.locator('[data-act=relato]').count():
    pg.evaluate(MOCK);pg.locator('[data-act=relato]').first.click();pg.wait_for_timeout(700)
    chk('Relato (Diário): tem botão Falar',pg.locator('#sheet [data-act=falar][data-t=rRel]').count()==1)
    pg.fill('#rRel','Saímos cedo.');pg.click('#sheet [data-act=falar][data-t=rRel]');pg.wait_for_timeout(1200);foto(pg,'relato')
    chk('fala entra no fim do texto',pg.input_value('#rRel')=='Saímos cedo. estrada boa e o almoço foi ótimo',pg.input_value('#rRel'))
    pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(700)
    S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));t=[x for x in S['trips'] if x['id']==S['cur']][0]
    chk('relato salvo',any('almoço foi ótimo' in v for v in (t.get('relatos') or {}).values()),t.get('relatos'))
chk('sem erros',not errs,errs)
print(f'{ok}/{N}');b.close();pw.stop()
