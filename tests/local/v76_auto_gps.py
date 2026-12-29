# 24/12 (Rubens, modelos 5 e 6): com o app aberto, o GPS percebe a parada, a saída e a chegada ao hotel (pergunta, não grava sozinho)
import os,sys,json;os.environ.setdefault('UXOUT','/tmp/v76');os.makedirs(os.environ['UXOUT'],exist_ok=True);os.environ['UXTRIP']='Pantanal';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir,foto
pw,b,pg=abrir('viagens');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
ok=0;N=0
def chk(n,c,x=''):
    global ok,N;N+=1;ok+=bool(c);print(('ok  ' if c else 'FALHOU ')+n,'' if c else x)
def st():
    S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));return [x for x in S['trips'] if x['id']==S['cur']][0]
pg.goto(pg.url.split('#')[0]+'#diario');pg.wait_for_timeout(1200)
pg.evaluate("""()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.id===S.cur);t.status='andamento';t.dias.forEach((d,i)=>{const x=new Date(Date.UTC(2026,11,9+i));d.data=x.toISOString().slice(0,10)});t.inicio=t.dias[0].data;t.fim=t.dias[t.dias.length-1].data;
const d0=t.dias[0];t.regs=[{id:'s1',tipo:'saida',pid:d0.paradas[0].id,ts:d0.data+'T07:30',hod:228400}];localStorage.setItem('viajo.v1',JSON.stringify(S))}""")
pg.reload();pg.wait_for_timeout(1300)
T0=pg.evaluate("Date.now()")
def feed(lat,lon,mins):pg.evaluate(f"window.__gpsFeed({{lat:{lat},lon:{lon},acc:10,t:{T0}+{int(mins*60000)}}})");pg.wait_for_timeout(120)
# andando, depois parado 9 min num ponto fora do plano
for i in range(5):feed(-22.0+i*0.02,-54.5,i)
chk('andando: sem pergunta',pg.locator('#autoCard').count()==0)
for m in [5,7,9,11,14]:feed(-21.8,-54.5,m)
foto(pg,'parou')
chk('parado 9 min: "Parou?"',pg.locator('#autoCard').count()==1 and 'Parou?' in pg.inner_text('#autoCard'),pg.inner_text('#app')[:200])
pg.click('#app [data-act=autoParou]');pg.wait_for_timeout(600)
chk('Registrar parada abre a PARADA com a hora em que parou',pg.locator('#ov.show').count()==1 and pg.input_value('#rTs').endswith(pg.evaluate(f"(()=>{{const d=new Date({T0}+5*60000);return String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')}})()")),pg.input_value('#rTs'))
pg.click('#sheet [data-act=pOndeTroca]');pg.wait_for_timeout(200);pg.locator('#sheet .chips[data-name=pOnde] button[data-v=outro]').click()
pg.fill('#rLocal','Mirante do Rio');pg.locator('#sheet .chips[data-name=pAct] button[data-v=passeio]').click();pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(700)
t=st();x=[r for r in t['regs'] if r['tipo']=='extra']
chk('parada gravada (com a posição)',x and x[-1].get('local')=='Mirante do Rio' and x[-1].get('gps'),x[-1:] )
chk('com a parada aberta, sem "Parou?"',pg.locator('#autoCard').count()==0)
# saiu: longe > 400 m por mais de 1 min
for m in [16,17,18.5]:feed(-21.75,-54.5,m)
chk('longe por 1 min: "Saíram?"',pg.locator('#autoCard').count()==1 and 'Saíram' in pg.inner_text('#autoCard'),pg.inner_text('#app')[:200])
pg.click('#app [data-act=autoSai]');pg.wait_for_timeout(700)
if pg.locator('#ov.show').count():pg.click('#sheet [data-act=paradaSaiSem]');pg.wait_for_timeout(600)
t=st();x=[r for r in t['regs'] if r['tipo']=='extra'][-1]
chk('saída gravada com a hora em que se afastou',bool(x.get('ate')),x)
# Não: some e não volta para o mesmo ponto
for m in [20,25,29,31]:feed(-21.6,-54.5,m)
chk('parou de novo: pergunta',pg.locator('#autoCard').count()==1)
pg.click('#app [data-act=autoNao]');pg.wait_for_timeout(300);feed(-21.6,-54.5,33)
chk('"Não" some e não volta no mesmo ponto',pg.locator('#autoCard').count()==0)
# hotel: perto do pernoite do dia
g=pg.evaluate("""()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.id===S.cur);const P=t.dias[0].paradas,e=P[P.length-1];e.hgeo=1;if(!(e.geo||e.cgeo))e.geo={lat:-22.2211,lon:-54.8056};localStorage.setItem('viajo.v1',JSON.stringify(S));return e.geo||e.cgeo}""")
pg.reload();pg.wait_for_timeout(1300)
feed(g['lat']+0.001,g['lon'],40)
chk('hotel: um sinal só não pergunta',pg.locator('#autoCard').count()==0)
feed(g['lat']+0.001,g['lon'],43)
chk('perto do hotel: "Chegaram ao …?"',pg.locator('#autoCard').count()==1 and 'Chegaram' in pg.inner_text('#autoCard'),pg.inner_text('#app')[:200])
pg.locator('#app [data-act=autoHotel]').scroll_into_view_if_needed();pg.click('#app [data-act=autoHotel]');pg.wait_for_timeout(700);foto(pg,'hotel')
chk('Chegamos abre o Encerrar com a hora da chegada',pg.locator('#ov.show').count()==1 and 'Encerrar' in pg.inner_text('#shT') and pg.locator('#fTs').count()==1 and pg.input_value('#fTs').startswith(pg.evaluate(f"(()=>{{const d=new Date({T0}+40*60000);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')}})()")),pg.inner_text('#sheet')[:200])
chk('sem erros',not errs,errs)
print(f'{ok}/{N}');b.close();pw.stop()
