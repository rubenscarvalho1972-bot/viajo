# Trocar o destino do dia para uma cidade com endereço de rua que o mapa não conhece (caso Pantanal: Naviraí → Dourados, Rua Melvin Jones)
import sys,json;sys.path.insert(0,'/home/claude/viajo-repo/tests/local/edicao')
from h import *
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
V=json.load(open('/home/claude/viajo-repo/tests/mapa/viagens.json'))['dados'];pt=[t for t in V['trips'] if 'Pantanal' in t['nome']][0];V['cur']=pt['id']
d=pt['dias'][0];e=d['paradas'][-1]
e.update({'local':'Dourados','addr':'Rua Melvin Jones, 533 Dourados','hosp':dict(e.get('hosp') or {},tipo='hotel',nome='Hotel Vila Real',end='Rua Melvin Jones, 533 Dourados')});e.pop('geo',None);e['trecho']=dict(e['trecho'],conf=True)
# paradas sugeridas ainda sem lugar, como no backup do Rubens
for q in d['paradas'][1:-1]:
    if q.get('est'):q.pop('geo',None);q['local']='Local a definir'
nx=pt['dias'][1]['paradas'];nx[0].pop('geo',None);nx[0]['local']='Dourados';nx[1]['trecho']=dict(nx[1]['trecho'],conf=True)
with sync_playwright() as p:
    h=H(p,[]);pg=h.pg
    T=lambda:[t for t in json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))['trips'] if t['id']==pt['id']][0]
    h.load(V);pg.wait_for_timeout(3000);h.idle(90000);pg.wait_for_timeout(1500);h.idle(90000)
    t=T();ps=t['dias'][0]['paradas'];end=ps[-1]
    ok('destino Dourados achado pela cidade',end.get('geo') and abs(end['geo']['lat']+22.22)<0.1,end.get('geo'))
    ok('trechos do dia 1 calculados',not any((q.get('trecho') or {}).get('conf') for q in ps),[(q['local'][:18],q['trecho']) for q in ps])
    ok('paradas sugeridas do dia 1 com lugar',all(q.get('geo') for q in ps),[(q['local'][:18],bool(q.get('geo'))) for q in ps])
    ok('primeiro trecho do dia 2 calculado a partir de Dourados',not (t['dias'][1]['paradas'][1].get('trecho') or {}).get('conf'),t['dias'][1]['paradas'][1]['trecho'])
    ok('sem problema no verificador (Pantanal)',not [x for x in h.coer() if 'Pantanal' in x[0]],h.coer())
    # lugar que não existe: o dia mostra o que fazer, não "sem internet"
    t2=json.loads(json.dumps(V));e2=[x for x in t2['trips'] if x['id']==pt['id']][0]['dias'][0]['paradas'][-1];e2.update({'local':'Xyzópolis','addr':'Rua Inexistente 1, Xyzópolis'});e2.pop('geo',None);e2['trecho']=dict(e2['trecho'],conf=True)
    h.load(t2);pg.wait_for_timeout(2500);h.idle(60000);pg.wait_for_timeout(800)
    txt=pg.inner_text('#app')
    ok('lugar não achado: linha vermelha diz o que fazer','Não achei' in txt and 'sem internet' not in txt,[l for l in txt.split('\n') if 'não' in l.lower()][:4])
    ok('sem erros de JS',not h.err,h.err)
    h.b.close()
for n,c,x in R:print(('ok ' if c else 'FALHOU'),n,'' if c else str(x)[:400])
print(f"{sum(c for _,c,_ in R)}/{len(R)} ok")
