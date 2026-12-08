# Datas da viagem: mudar o Início leva o Fim junto (mesma duração); mudar o Fim muda a duração
import sys,json;sys.path.insert(0,'/home/claude/viajo-repo/tests/local/edicao')
from h import *
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
V=json.load(open('/home/claude/viajo-repo/tests/mapa/viagens.json'))['dados'];pt=[t for t in V['trips'] if 'Pantanal' in t['nome']][0];V['cur']=pt['id']
def setd(pg,sel,v):pg.fill(sel,v);pg.dispatch_event(sel,'change');pg.wait_for_timeout(500)
with sync_playwright() as p:
    h=H(p,[]);pg=h.pg
    T=lambda:[t for t in json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))['trips'] if t['id']==pt['id']][0]
    h.load(V);t0=T();n0=len(t0['dias']);p0=[len(d['paradas']) for d in t0['dias']]
    pg.evaluate("location.hash='#config'");pg.wait_for_timeout(500)
    i0,f0=pg.input_value('#cIni'),pg.input_value('#cFim')
    setd(pg,'#cIni','2027-07-12');t=T()
    ok('início 12/07 leva o fim para 25/07',pg.input_value('#cFim')=='2027-07-25' and t['inicio']=='2027-07-12' and t['fim']=='2027-07-25',(i0,f0,pg.input_value('#cFim'),t['inicio'],t['fim']))
    ok('mesmo número de dias e as paradas no mesmo dia',len(t['dias'])==n0 and [len(d['paradas']) for d in t['dias']]==p0)
    setd(pg,'#cIni','2027-07-14');t=T()
    ok('depois 14/07 leva o fim para 27/07',t['inicio']=='2027-07-14' and t['fim']=='2027-07-27' and len(t['dias'])==n0,(t['inicio'],t['fim']))
    setd(pg,'#cFim','2027-07-28');t=T()
    ok('mudar o fim acrescenta um dia vazio',len(t['dias'])==n0+1 and len(t['dias'][-1]['paradas'])<=1,(len(t['dias']),t['fim']))
    # Nova viagem: início e fim começam iguais; mudar o início mantém 1 dia
    pg.evaluate("location.hash='#viagens'");pg.wait_for_timeout(400);pg.locator('#app [data-act=newTrip]').first.click();pg.wait_for_timeout(500)
    setd(pg,'#nFim','2027-02-05');setd(pg,'#nIni','2027-02-10')
    ok('nova viagem: fim anda com o início',pg.input_value('#nFim')>=pg.input_value('#nIni'),(pg.input_value('#nIni'),pg.input_value('#nFim')))
    ok('sem erros de JS',not h.err,h.err)
    h.b.close()
for n,c,x in R:print(('ok ' if c else 'FALHOU'),n,'' if c else str(x)[:300])
print(f"{sum(c for _,c,_ in R)}/{len(R)} ok")
