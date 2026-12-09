# Teste com o MAPA REAL (OSRM + Photon de verdade), para rodar no GitHub Actions.
# Para cada viagem e cada dia: abre o Plano, anota o que a conferência acha; aperta "Refazer o dia",
# espera terminar e anota de novo (paradas, horários, km, conferência do app e verificador independente).
# Uso: python3 real.py <index.html> <viagens.json> <saida_dir>
import json,os,sys,time,math
from playwright.sync_api import sync_playwright
APP=os.path.abspath(sys.argv[1]);SRC=sys.argv[2];OUT=sys.argv[3];os.makedirs(OUT,exist_ok=True)
HERE=os.path.dirname(os.path.abspath(__file__))
JS=open(os.path.join(HERE,'..','emulador','coerencia.js')).read();JS=JS[JS.index('() =>'):]
B0=json.load(open(SRC))['dados']
ONLY=os.environ.get('VIAGEM','') or (open(os.path.join(HERE,'so_viagem.txt')).read().strip() if os.path.exists(os.path.join(HERE,'so_viagem.txt')) else '')
CHROME=os.environ.get('CHROME','')
rep=[];t0=time.time()
def hav(a,b):
    R=6371;la1,lo1,la2,lo2=map(math.radians,[a[0],a[1],b[0],b[1]]);d=math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2;return 2*R*math.asin(math.sqrt(d))
with sync_playwright() as p:
    kw={'args':['--no-sandbox']}
    if CHROME:kw['executable_path']=CHROME
    b=p.chromium.launch(**kw)
    for trip in B0['trips']:
        if ONLY and ONLY.lower() not in trip['nome'].lower():continue
        pg=b.new_page(viewport={'width':390,'height':900});err=[];pg.on('pageerror',lambda e:err.append(str(e)))
        net={'ok':0,'falha':0}
        calls=[];cons=[]
        def onresp(r):
            if 'routing' in r.url or 'photon' in r.url:
                k=str(r.status);net[k]=net.get(k,0)+1
                try:body=r.text()
                except Exception:body=''
                kind='rota' if 'routing' in r.url else ('reverso' if 'reverse' in r.url else 'busca')
                calls.append(f"{kind} {r.status} {len(body)}b "+(r.url.split('?')[-1][:80] if kind!='rota' else str(r.url.count(';')+1)+' pontos')+(' '+body[:160].replace(chr(10),' ') if kind=='reverso' else ''))
        pg.on('console',lambda m:cons.append(m.type+': '+m.text[:200]) if m.type in('error','warning') else None)
        pg.on('request',lambda r:calls.append('pedido '+r.url.split('/')[2]+' '+r.url.split('?')[-1][:90]) if ('photon' in r.url or 'nominatim' in r.url) else None)
        pg.on('requestfailed',lambda r:calls.append('FALHOU '+r.url[:80]+' '+str(r.failure)) if ('photon' in r.url or 'routing' in r.url or 'nominatim' in r.url) else None)
        pg.on('requestfinished',lambda r:calls.append('ok '+r.url.split('/')[2]+' '+str(round(r.timing.get('responseEnd',0)))+'ms') if ('photon' in r.url and '/api/' in r.url) or 'nominatim' in r.url else None)
        pg.on('response',onresp)
        pg.on('requestfailed',lambda r:net.__setitem__('falha',net['falha']+1) if ('osrm' in r.url or 'routing' in r.url or 'photon' in r.url) else None)
        B=json.loads(json.dumps(B0));B['cur']=trip['id']
        pg.goto('file://'+os.path.join(HERE,'..','local','edicao','blank.html'))
        pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(B))
        pg.goto('file://'+APP+'#plano');pg.wait_for_timeout(1500)
        def idle(ms=120000):
            pg.wait_for_timeout(400)
            for _ in range(ms//400):
                if not pg.evaluate('()=>!!document.documentElement.dataset.calc'):return True
                pg.wait_for_timeout(400)
            return False
        def T():return [t for t in json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))['trips'] if t['id']==trip['id']][0]
        def foto(di):
            d=T()['dias'][di];txt=pg.inner_text('#app')
            raw=[{k:q.get(k) for k in ('tipo','local','est','sug','custo','custoAuto','nota','lanche','hora','horaAuto','tambem')} for q in d['paradas']]
            ps=[{'hora':q.get('hora'),'tipo':q['tipo'],'local':q.get('local'),'km':(q.get('trecho') or {}).get('km'),'min':(q.get('trecho') or {}).get('min'),'terreno':(q.get('trecho') or {}).get('terreno'),'est':bool(q.get('est')),'vermelho':bool((q.get('trecho') or {}).get('bad')),'geo':[q['geo']['lat'],q['geo']['lon']] if q.get('geo') else None} for q in d['paradas']]
            tela=pg.evaluate("()=>[...document.querySelectorAll('#app .stop')].map(e=>e.innerText.replace(/\\n+/g,' · ').slice(0,90))")
            coer=[q for q in pg.evaluate(JS) if q[0]==trip['nome'] and q[1]==f'dia {di+1}']
            alerta=[l for l in txt.split('\n') if 'Algo não fecha' in l or 'vermelho' in l.lower()]
            return {'raw':raw,'paradas':ps,'tela':tela,'verificador':[q[2:] for q in coer],'alertas_do_app':alerta}
        idle()
        for di in range(len(trip['dias'])):
            dd={'viagem':trip['nome'],'dia':di+1}
            try:
                pg.goto('file://'+APP+'#plano');pg.wait_for_timeout(500)
                pg.locator(f'#app [data-act=day][data-i="{di}"]').first.click();pg.wait_for_timeout(600);idle()
                dd['antes']=foto(di)
                bt=pg.locator('#app [data-act=redoDay]')
                if bt.count():
                    s=time.time();bt.first.click();pg.wait_for_timeout(500)
                    pg.locator('#sheet [data-act=sheetOk]').first.click()
                    fim=''
                    for _ in range(1200):
                        tt=pg.inner_text('#toast') if pg.locator('#toast').count() else ''
                        if 'Dia refeito' in tt or 'Sem internet' in tt or 'Não consegui' in tt:fim=tt;break
                        pg.wait_for_timeout(300)
                    idle();pg.wait_for_timeout(1500);idle()
                    dd['refazer']={'segundos':round(time.time()-s),'aviso':fim or 'NÃO TERMINOU'}
                    dd['depois']=foto(di)
                else:dd['refazer']=None
            except Exception as e:dd['erro_teste']=str(e)[:300]
            dd['erros_js']=list(err);err.clear();dd['mapa']=list(calls);calls.clear();dd['console']=list(cons);cons.clear()
            rep.append(dd);print(trip['nome'],'dia',di+1,'ok' if not dd.get('erro_teste') else 'ERRO',flush=True)
        rep.append({'viagem':trip['nome'],'rede':net})
        pg.close()
    b.close()
json.dump(rep,open(os.path.join(OUT,'relatorio.json'),'w'),ensure_ascii=False,indent=1)
# resumo legível
L=['# Teste com mapa real','',f'Tempo total: {round((time.time()-t0)/60)} min','']
prob=0
for d in rep:
    if 'rede' in d:L.append(f"_{d['viagem']}: chamadas ao mapa ok {d['rede']}_");L.append('');continue
    k=d.get('depois') or d.get('antes') or {}
    pr=(k.get('verificador') or [])+[[a] for a in (k.get('alertas_do_app') or [])]
    if d.get('erro_teste'):pr.append(['teste não conseguiu: '+d['erro_teste']])
    if d.get('erros_js'):pr.append(['erro de JS: '+d['erros_js'][0][:150]])
    if d.get('refazer') and 'pelo mapa.' not in d['refazer']['aviso']:pr.append(['Refazer: '+d['refazer']['aviso']])
    # paradas sem lugar ou fora do Brasil
    for q in k.get('paradas') or []:
        if q['geo'] and not(-34<q['geo'][0]<6 and -74<q['geo'][1]<-34):pr.append([f"{q['local']} fora do Brasil"])
    def mins(x):
        h=x.split(' · ')[0]
        return int(h[:2])*60+int(h[3:5])+(1440 if '+1' in h[:8] else 0) if h[:2].isdigit() else None
    sc=k.get('tela') or []
    for a_,b_ in zip(sc,sc[1:]):
        if ' · Descanso · ' in a_ and 'Refeição' in b_ and mins(a_) is not None and mins(b_) is not None and mins(b_)-mins(a_)<=60:pr.append(['descanso até 1 h antes do almoço: '+a_[:20]+' → '+b_[:20]])
    for x in sc:
        m_=mins(x)
        if m_ is not None and ' · Refeição' in x and 12*60+45<m_<15*60:pr.append(['almoço fora da janela: '+x[:40]])
    prob+=bool(pr)
    L.append(f"## {d['viagem']} · dia {d['dia']} {'— OK' if not pr else '— VER'}")
    if d.get('refazer'):L.append(f"Refazer o dia: {d['refazer']['segundos']} s · {d['refazer']['aviso']}")
    for x in k.get('tela') or []:L.append('- '+x)
    if os.path.exists(os.path.join(HERE,'so_viagem.txt')):
        for q in k.get('paradas') or []:L.append(f"    = {q['tipo']} {q['local'][:22]} km {q['km']} min {q['min']} hora {q['hora']} est {q['est']}")
        for q in k.get('raw') or []:L.append('    ~ '+json.dumps(q,ensure_ascii=False)[:230])
        if d.get('antes'):
            for q in d['antes'].get('raw') or []:L.append('    a '+json.dumps(q,ensure_ascii=False)[:200])
    if pr or os.environ.get('LOGALL') or os.path.exists(os.path.join(HERE,'so_viagem.txt')):
        mp=d.get('mapa') or [];mp=[x for x in mp if not x.startswith('rota')]+[x for x in mp if x.startswith('rota')]
        for x in mp[:16]:L.append('    · '+x)
        for x in (d.get('console') or [])[:4]:L.append('    · console '+x)
    for x in pr:L.append('  - **'+' · '.join(map(str,x))+'**')
    L.append('')
L.insert(3,f'Dias com algo para ver: {prob}');L.insert(4,'')
open(os.path.join(OUT,'relatorio.md'),'w').write('\n'.join(L));print('\n'.join(L[:6]))
# curto: só os dias com algo para ver
C=[];blk=[]
for x in L+['## fim']:
    if x.startswith('## '):
        if blk and '— VER' in blk[0]:C+=blk
        blk=[x]
    elif blk:blk.append(x)
    else:C.append(x)
open(os.path.join(OUT,'relatorio_curto.md'),'w').write('\n'.join(C))
