# Robô da bateria: faz no app, pela tela, as mudanças do dia a dia do planejamento e confere as regras (regras.js) depois de cada uma.
# Uso: python3 robo.py <index.html> <viagens.json> <saida_dir> [varredura|aleatorio] [seed] [passos]
# Mapa: simulado (padrão) ou real (MAPA=real). VIAGEM=parte do nome limita a uma viagem. ACOES=a,b limita as ações.
import json,os,sys,time,math,random,re,copy,subprocess,urllib.parse
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from cidades import C,UFN
SRC_APP,SRC,OUT=sys.argv[1],sys.argv[2],sys.argv[3];MODO=sys.argv[4] if len(sys.argv)>4 else 'varredura'
SEED=int(sys.argv[5]) if len(sys.argv)>5 else 1;PASSOS=int(sys.argv[6]) if len(sys.argv)>6 else 12
REAL=os.environ.get('MAPA')=='real';ONLY=os.environ.get('VIAGEM','');ACOES=[x for x in os.environ.get('ACOES','').split(',') if x]
CHROME=os.environ.get('CHROME','/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else '')
OUT=os.path.abspath(OUT);os.makedirs(OUT,exist_ok=True);APP=os.path.join(OUT,'app_bateria.html')
subprocess.run([sys.executable,os.path.join(HERE,'prep.py'),SRC_APP,APP],check=True)
RULES=open(os.path.join(HERE,'regras.js')).read();RULES=RULES[RULES.index('() =>'):].rstrip().rstrip(';')
# o app é servido por http://localhost (como no APK, que roda em https://localhost): o Nominatim recusa pedidos de file://
import shutil,threading,http.server,socketserver,functools
shutil.copy(os.path.join(HERE,'..','local','edicao','blank.html'),os.path.join(OUT,'blank.html'))
# arquivos que o app carrega ao lado do index (biblioteca do PDF, logos, fontes, manual)
for _d in ('lib','marca','fonts','manual'):
    _s=os.path.join(os.path.dirname(os.path.abspath(SRC_APP)),_d)
    if os.path.isdir(_s):shutil.copytree(_s,os.path.join(OUT,_d),dirs_exist_ok=True)
class _Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
_srv=socketserver.ThreadingTCPServer(('127.0.0.1',0),functools.partial(_Q,directory=OUT));_srv.daemon_threads=True
threading.Thread(target=_srv.serve_forever,daemon=True).start()
BASE=f'http://localhost:{_srv.server_address[1]}/';BLANK=BASE+'blank.html';APPURL=BASE+'app_bateria.html'
B0=json.load(open(SRC))['dados']
def hav(a,b):
    R=6371;la1,lo1,la2,lo2=map(math.radians,[a[0],a[1],b[0],b[1]]);d=math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2;return 2*R*math.asin(math.sqrt(d))
# ---------- mapa simulado: estrada = linha reta × 1,3; mais lenta no sul (como o real) ----------
def feat(nm,la,lo,uf,kind='city'):
    return {'type':'Feature','geometry':{'type':'Point','coordinates':[lo,la]},'properties':{'name':nm,'city':nm,'state':UFN.get(uf,uf),'country':'Brasil','countrycode':'BR','osm_key':'place','osm_value':kind,'type':kind}}
# mapa "do contra" (09/12): cada cidade e cada rua têm homônimos em outros estados, que vêm ANTES do certo; às vezes a busca demora ou falha
CONTRA=os.environ.get('MAPA','contra')=='contra'
NET={'down':False,'n':0}
HOMO=[('CE',-4.1,-38.45),('MG',-15.0,-42.9),('BA',-12.6,-39.1),('GO',-16.7,-49.3),('PA',-1.4,-48.5)]
def contra_feats(q):
    import unicodedata
    nq=unicodedata.normalize('NFD',q.lower());nq=''.join(c for c in nq if unicodedata.category(c)!='Mn')
    def nn(x):x=unicodedata.normalize('NFD',x.lower());return ''.join(c for c in x if unicodedata.category(c)!='Mn')
    cities=[k for k in C if nn(k) in nq]
    rua=re.match(r'\s*((rua|r\.|av\.?|avenida|rodovia|estrada|travessa)\s+[^,0-9]+)',q,re.I)
    out=[]
    if rua:
        nm=rua.group(1).strip().title()
        for uf,la,lo in HOMO[:3]:out.append(feat(nm,la,lo,uf,'street'))
        for k in cities:la,lo,uf=C[k];out.append(feat(nm,la+0.012,lo+0.009,uf,'street'))
        return out
    for k in cities:
        for uf,la,lo in HOMO[:3]:out.append(feat(k,la+0.3,lo+0.3,uf))
    for k in cities:out.append(feat(k,*C[k]))
    return out
def mock(r):
    u=r.request.url
    if u.startswith(BASE):return r.continue_()
    if NET['down'] and u.startswith('http'):return r.abort()
    if 'routing.openstreetmap' in u or 'router.project-osrm' in u:
        cs=[(float(la),float(lo)) for lo,la in re.findall(r'([-\d.]+),([-\d.]+)',u.split('/driving/')[1].split('?')[0])]
        km=sum(hav(cs[i],cs[i+1]) for i in range(len(cs)-1))*1.3
        mn=sum(hav(cs[i],cs[i+1])*1.3/(62 if (cs[i][0]+cs[i+1][0])/2<-25.5 else 82) for i in range(len(cs)-1))*60
        return r.fulfill(status=200,content_type='application/json',body=json.dumps({'code':'Ok','routes':[{'distance':km*1000,'duration':mn*60,'geometry':{'coordinates':[[c[1],c[0]] for c in cs]},'legs':[{'distance':km*1000,'duration':mn*60}]}]}))
    if 'photon' in u or 'nominatim' in u:
        if 'reverse' in u:
            la=float(re.search(r'lat=([-\d.]+)',u).group(1));lo=float(re.search(r'lon=([-\d.]+)',u).group(1))
            k=min(C,key=lambda k:hav((la,lo),C[k][:2]));la2,lo2,uf=C[k];nm=k if hav((la,lo),(la2,lo2))<45 else 'Lugarejo'
            f=[feat(nm,la,lo,uf)]
        else:
            q=re.search(r'[?&]q=([^&]*)',u);q0=(q and urllib.parse.unquote_plus(q.group(1))) or '';q=q0.lower()
            NET['n']+=1
            if CONTRA and 'photon' in u and NET['n']%9==0:return r.abort()  # às vezes o Photon falha: o app tem que ir ao Nominatim
            f=contra_feats(q0) if CONTRA else [feat(k,*C[k]) for k in C if k.lower() in q or q.split(',')[0].strip()==k.lower()]
        if 'nominatim' in u:
            return r.fulfill(status=200,content_type='application/json',body=json.dumps([{'lat':str(x['geometry']['coordinates'][1]),'lon':str(x['geometry']['coordinates'][0]),'display_name':x['properties']['name']+', '+x['properties']['state']+', Brasil','name':x['properties']['name'],'address':{'city':x['properties']['name'],'state':x['properties']['state'],'country_code':'br'},'class':'place','type':'city'} for x in f]))
        return r.fulfill(status=200,content_type='application/json',body=json.dumps({'type':'FeatureCollection','features':f}))
    if u.startswith('http'):return r.abort()
    r.continue_()
# ---------- página ----------
class Pg:
    def __init__(s,b,state,tid):
        s.tid=tid;s.pg=b.new_page(viewport={'width':390,'height':900});s.err=[];s.pg.on('pageerror',lambda e:s.err.append(str(e)[:200]))
        s.busca=[];s.net={'falha':0};s.pg.on('requestfailed',lambda r:s.net.__setitem__('falha',s.net['falha']+1) if ('photon' in r.url or 'routing' in r.url or 'nominatim' in r.url) else None)
        if not REAL:s.pg.route('**/*',mock)
        else:s.pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
        # relógio antes das viagens (planejamento)
        s.pg.add_init_script("{const T=new Date('2026-12-08T15:00:00-03:00').getTime(),f=Date.now,o=T-f();Date.now=()=>f()+o;const _D=Date;Date=class extends _D{constructor(...a){if(a.length)super(...a);else super(_D.now())}static now(){return _D.now()}}}")
        st=copy.deepcopy(state);st['cur']=tid
        s.pg.goto(BLANK);s.pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(st));s.pg.goto(APPURL+'#plano');s.pg.wait_for_timeout(700);s.idle()
    def idle(s,ms=None):
        ms=ms or (240000 if REAL else 40000);s.pg.wait_for_timeout(350);t0=time.time()
        while (time.time()-t0)*1000<ms:
            if not s.pg.evaluate('()=>!!document.documentElement.dataset.calc'):
                s.pg.wait_for_timeout(300)
                if not s.pg.evaluate('()=>!!document.documentElement.dataset.calc'):return True
            s.pg.wait_for_timeout(300)
        return False
    def T(s):return [t for t in json.loads(s.pg.evaluate("localStorage.getItem('viajo.v1')"))['trips'] if t['id']==s.tid][0]
    def rules(s):
        nm=s.T()['nome'];return [tuple(x) for x in s.pg.evaluate(RULES) if x[0]==nm]
    def sheet(s):return s.pg.locator('#ov.show').count()>0
    def stitle(s):return s.pg.inner_text('#shT') if s.pg.locator('#shT').count() else ''
    def ok(s,w=500):s.pg.locator('#sheet [data-act=sheetOk]').first.click();s.pg.wait_for_timeout(w)
    def close(s):
        for _ in range(3):
            if not s.sheet():return
            b=s.pg.locator('#sheet button[data-act=close]')
            if b.count():b.first.click()
            else:s.pg.keyboard.press('Escape')
            s.pg.wait_for_timeout(300)
    def plano(s,di):
        s.close()
        if s.pg.evaluate('location.hash')!='#plano':s.pg.goto(APPURL+'#plano');s.pg.wait_for_timeout(500)
        s.pg.evaluate(f"()=>{{const b=[...document.querySelectorAll('#app [data-act=day]')][{di}];b&&b.click()}}");s.pg.wait_for_timeout(300)
    def stop(s,pid,w=400):
        l=s.pg.locator(f'#app [data-id="{pid}"][data-act=editStop]')
        if not l.count():l=s.pg.locator(f'#app .stop[data-id="{pid}"]')
        l.first.click();s.pg.wait_for_timeout(w)
    def toast(s):return s.pg.inner_text('#toast').strip() if s.pg.locator('#toast').count() else ''
    def pick_place(s,field,name,uf=None,typed=None):
        log=[];t0=time.time()
        def rq(r):
            if 'photon' in r.url or 'nominatim' in r.url:log.append(f"{round(time.time()-t0,1)}s pede {r.url.split('/')[2]}")
        def rs(r):
            if 'photon' in r.url or 'nominatim' in r.url:log.append(f"{round(time.time()-t0,1)}s {r.status} {r.url.split('/')[2]}")
        def rf(r):
            if 'photon' in r.url or 'nominatim' in r.url:log.append(f"{round(time.time()-t0,1)}s FALHOU {r.url.split('/')[2]} {r.failure}")
        s.pg.on('request',rq);s.pg.on('response',rs);s.pg.on('requestfailed',rf)
        try:
            uf=uf or (C[name][2] if name in C else None)
            s.pg.fill(field,'');s.pg.type(field,typed or name,delay=20);s.pg.wait_for_timeout(2500 if REAL else 900)
            for _ in range(50 if REAL else 8):
                g=s.pg.locator('#geoList [data-act=geoPick]')
                if uf and g.count():  # como uma pessoa: escolhe a do estado certo, não a primeira
                    gu=s.pg.locator(f'#geoList [data-act=geoPick]:has-text("({uf})")')
                    if gu.count():g=gu
                if g.count():
                    s.busca.append(f'{name}: achou em {round(time.time()-t0,1)} s');g.first.click();s.pg.wait_for_timeout(400);return True
                s.pg.wait_for_timeout(700)
            s.busca.append(f'{name}: NÃO achou em {round(time.time()-t0,1)} s · '+' · '.join(log[-8:]))
            return False
        finally:
            s.pg.remove_listener('request',rq);s.pg.remove_listener('response',rs);s.pg.remove_listener('requestfailed',rf)
class Skip(Exception):pass
hh=lambda m:f'{(m//60)%24:02d}:{m%60:02d}'
def hm(x):
    try:a,b=str(x).split(':');return int(a)*60+int(b)
    except Exception:return None
def driving_days(t):
    out=[]
    for di,d in enumerate(t['dias']):
        ps=d['paradas'];km=sum(float((p.get('trecho') or {}).get('km') or 0) for p in ps[1:])
        if len(ps)>1 and ps[-1]['tipo'] in('hospedagem','chegada') and d.get('tipo')!='destino' and km>150:out.append(di)
    return out
def mids(d):return [p for p in d['paradas'][1:-1]]
def end_city(d):
    e=d['paradas'][-1];g=e.get('geo')
    return (g['lat'],g['lon']) if g else None
def city_near(rnd,ll,lo_km,hi_km,avoid=()):
    c=[k for k,v in C.items() if lo_km<=hav(ll,v[:2])<=hi_km and k not in avoid]
    if not c:raise Skip('sem cidade perto')
    return rnd.choice(c)
# ---------- ações do dia a dia ----------
def a_saida(P,rnd,di,dlt):
    d=P.T()['dias'][di];s0=d['paradas'][0];h=hm(s0.get('hora') or '08:00') or 480;nh=max(240,min(1260,h+dlt))
    P.plano(di);P.stop(s0['id'])
    if not P.pg.locator('#sHora').count():raise Skip('sem campo de hora na saída')
    P.pg.fill('#sHora',hh(nh));P.ok();return f'saída {s0.get("hora")} → {hh(nh)}'
def a_saida_cedo(P,rnd,di):return a_saida(P,rnd,di,-60)
def a_saida_tarde(P,rnd,di):return a_saida(P,rnd,di,+90)
def a_refazer(P,rnd,di):
    P.plano(di);b=P.pg.locator('#app [data-act=redoDay]')
    if not b.count():raise Skip('sem botão Refazer')
    b.first.click();P.pg.wait_for_timeout(300);P.ok(300);return 'Refazer o dia'
def a_destino(P,rnd,di,lo,hi,tag):
    d=P.T()['dias'][di];ll=end_city(d)
    if not ll:raise Skip('destino sem lugar')
    s0=d['paradas'][0].get('geo');nm=city_near(rnd,ll,lo,hi,avoid=[d['paradas'][-1]['local'].split(' (')[0]])
    if s0 and hav((s0['lat'],s0['lon']),C[nm][:2])<80:raise Skip('cidade perto demais da saída')
    P.plano(di);P.pg.locator(f'#app [data-act=dest][data-i="{di}"]').first.click();P.pg.wait_for_timeout(500)
    if P.pg.locator('#sheet .chips[data-name=dModo] button[data-v=seguir]').count():P.pg.locator('#sheet .chips[data-name=dModo] button[data-v=seguir]').click();P.pg.wait_for_timeout(200)
    if not P.pick_place('#sLocal',nm):raise Skip(f'mapa não achou {nm}')
    P.ok(700)
    if P.pg.locator('#dCascBox button[data-v=leva]').count():P.pg.locator('#dCascBox button[data-v=leva]').click();P.ok(700)
    return f'{tag}: destino {d["paradas"][-1]["local"]} → {nm}'
def a_destino_perto(P,rnd,di):return a_destino(P,rnd,di,40,140,'trocar destino (outra cidade perto)')
def a_destino_longe(P,rnd,di):return a_destino(P,rnd,di,150,320,'trocar destino (cidade mais longe)')
def a_apagar(P,rnd,di):
    ms=mids(P.T()['dias'][di])
    if not ms:raise Skip('sem parada no meio')
    p=rnd.choice(ms);P.plano(di);P.stop(p['id'])
    if not P.pg.locator('#sheet [data-act=sheetDel]').count():raise Skip('sem lixeira')
    P.pg.locator('#sheet [data-act=sheetDel]').click();P.pg.wait_for_timeout(300);P.ok();return f'apagar parada {p["local"]}'
def a_mover(P,rnd,di):
    ms=mids(P.T()['dias'][di])
    if len(ms)<2:raise Skip('poucas paradas')
    k=rnd.randrange(len(ms));p=ms[k];dd=1 if k==0 else -1;P.plano(di);P.stop(p['id'])
    b=P.pg.locator(f'#sheet [data-act=mv][data-d="{dd}"]')
    if not b.count() or not b.first.is_enabled():raise Skip('sem botão mover')
    b.first.click();P.pg.wait_for_timeout(500)
    if P.sheet():P.ok()
    return f'{"descer" if dd>0 else "subir"} parada {p["local"]}'
def a_nova_hora(P,rnd,di):
    t=P.T();d=t['dias'][di];h0=hm(d['paradas'][0].get('hora') or '08:00') or 480;he=hm(d['paradas'][-1].get('hora') or '') or h0+300
    if he<h0:he+=1440
    if he-h0<120:raise Skip('dia curto')
    nh=h0+rnd.randrange(60,he-h0-30)//15*15;P.plano(di)
    if not P.pg.locator('#app [data-act=addStop]').count():raise Skip('sem + Parada')
    P.pg.locator('#app [data-act=addStop]').first.click();P.pg.wait_for_timeout(400)
    tipo=rnd.choice(['Abastecer','Descanso','Refeição','Passeio'])
    b=P.pg.locator(f'#sheet .chips button:has-text("{tipo}")')
    if b.count():b.first.click()
    P.pg.fill('#sHora',hh(nh));P.ok(600);return f'nova parada ({tipo}) só com hora {hh(nh)}'
def a_nova_lugar(P,rnd,di):
    t=P.T();d=t['dias'][di];a=d['paradas'][0].get('geo');e=end_city(d)
    if not a or not e:raise Skip('sem lugares')
    a=(a['lat'],a['lon']);D=hav(a,e)
    c=[k for k,v in C.items() if hav(a,v[:2])>40 and hav(e,v[:2])>40 and hav(a,v[:2])+hav(v[:2],e)<D*1.15]
    if not c:raise Skip('sem cidade no caminho')
    nm=rnd.choice(c);P.plano(di);P.pg.locator('#app [data-act=addStop]').first.click();P.pg.wait_for_timeout(400)
    tipo=rnd.choice(['Passeio','Refeição','Compras'])
    b=P.pg.locator(f'#sheet .chips button:has-text("{tipo}")')
    if b.count():b.first.click()
    if not P.pg.locator('#sLocal').count():raise Skip('sem campo de lugar')
    if not P.pick_place('#sLocal',nm):raise Skip(f'mapa não achou {nm}')
    P.ok(700);return f'nova parada ({tipo}) em {nm}, sem hora'
def a_hora_parada(P,rnd,di):
    t=P.T();d=t['dias'][di];ms=mids(d)
    if not ms:raise Skip('sem parada no meio')
    p=rnd.choice(ms);h=hm(p.get('hora') or '')
    if h is None:raise Skip('parada sem hora')
    nh=h+rnd.choice([-45,30,60]);P.plano(di);P.stop(p['id'])
    if not P.pg.locator('#sHora').count():raise Skip('sem campo hora')
    P.pg.fill('#sHora',hh(nh));P.ok(600)
    if P.sheet():
        tt=P.stitle();P.ok(500);return f'hora de {p["local"]} {p.get("hora")} → {hh(nh)} · janela "{tt[:30]}" → confirmar'
    return f'hora de {p["local"]} {p.get("hora")} → {hh(nh)}'
def a_trecho_km(P,rnd,di):
    t=P.T();d=t['dias'][di];ps=d['paradas'];i=rnd.randrange(1,len(ps));p=ps[i];tr=p.get('trecho') or {}
    km=float(tr.get('km') or 0)
    if km<20:raise Skip('trecho curto')
    nk=round(km*rnd.choice([1.1,1.3]));nm=int((float(tr.get('min') or km/80*60))*nk/km)
    P.plano(di);l=P.pg.locator(f'#app [data-act=leg][data-id="{p["id"]}"]')
    if not l.count():raise Skip('sem botão do trecho')
    l.first.click();P.pg.wait_for_timeout(400)
    if P.pg.locator('#sheet [data-act=trEdit]').count():P.pg.locator('#sheet [data-act=trEdit]').first.click();P.pg.wait_for_timeout(200)
    k=P.pg.locator(f'#lk_{p["id"]}');m=P.pg.locator(f'#lm_{p["id"]}')
    if not k.count():raise Skip('sem campo km')
    k.first.fill(str(nk))
    if m.count():m.first.fill(f'{nm//60}:{nm%60:02d}')
    P.ok(600);return f'trecho até {p["local"]}: {km:g} km → {nk} km à mão'
def a_terreno(P,rnd,di):
    t=P.T();d=t['dias'][di];ps=d['paradas'];i=rnd.randrange(1,len(ps));p=ps[i]
    P.plano(di);l=P.pg.locator(f'#app [data-act=leg][data-id="{p["id"]}"]')
    if not l.count():raise Skip('sem botão do trecho')
    l.first.click();P.pg.wait_for_timeout(400)
    b=P.pg.locator(f'#sheet .chips[data-name="lt_{p["id"]}"] button:has-text("Terra")')
    if not b.count():raise Skip('sem escolha de terreno')
    b.first.click();P.ok(600);return f'trecho até {p["local"]} → terra'
def a_aceitar(P,rnd,di):
    P.plano(di);b=P.pg.locator('#app [data-act=toSug]')
    if not b.count():raise Skip('nenhuma sugestão')
    b.first.click();P.pg.wait_for_timeout(400);a=P.pg.locator('#sheet [data-act=sugAll]')
    if not a.count():raise Skip('sem Aceitar todas')
    a.first.click();P.pg.wait_for_timeout(600);return 'aceitar todas as sugestões'
def a_ignorar(P,rnd,di):
    P.plano(di);b=P.pg.locator('#app [data-act=toSug]')
    if not b.count():raise Skip('nenhuma sugestão')
    b.first.click();P.pg.wait_for_timeout(400);n=P.pg.locator('#sheet [data-act=sugNo]')
    if not n.count():raise Skip('sem Ignorar')
    n.first.click();P.pg.wait_for_timeout(500);P.close();return 'ignorar uma sugestão'
def cfg(P):
    P.close();P.pg.goto(APPURL+'#config');P.pg.wait_for_timeout(600)
    if not P.pg.locator('#cIni').count():raise Skip('sem Dados da viagem')
def cfg_save(P):
    P.pg.locator('#app [data-act=saveCfg]').first.click();P.pg.wait_for_timeout(700)
def setdate(P,sel,v):
    P.pg.evaluate("([s,v])=>{const e=document.querySelector(s);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}",[sel,v])
def addd(iso,n):
    import datetime;return (datetime.date.fromisoformat(iso)+datetime.timedelta(days=n)).isoformat()
def a_inicio(P,rnd,di):
    t=P.T();cfg(P);n=rnd.choice([-2,3,7]);setdate(P,'#cIni',addd(t['inicio'],n));cfg_save(P);return f'início {t["inicio"]} → {addd(t["inicio"],n)} (fim deve ir junto)'
def a_mais_dia(P,rnd,di):
    t=P.T();cfg(P);setdate(P,'#cFim',addd(t['fim'],1));cfg_save(P);return f'viagem com mais um dia (fim {t["fim"]} → {addd(t["fim"],1)})'
def a_menos_dia(P,rnd,di):
    t=P.T();cfg(P);setdate(P,'#cFim',addd(t['fim'],-1));cfg_save(P);return f'viagem com um dia a menos (fim {t["fim"]} → {addd(t["fim"],-1)})'
def a_dia_livre(P,rnd,di):
    t=P.T()
    if di==0 or di>=len(t['dias'])-1:raise Skip('dia sem opção de dia livre')
    P.plano(di);P.pg.locator(f'#app [data-act=dest][data-i="{di}"]').first.click();P.pg.wait_for_timeout(500)
    b=P.pg.locator('#sheet .chips[data-name=dModo] button[data-v=ficar]')
    if not b.count():raise Skip('sem Dia livre')
    b.click();P.pg.wait_for_timeout(200);P.ok(700);return f'dia {di+1} vira dia livre'
def a_hosp(P,rnd,di):
    P.plano(di);P.pg.locator(f'#app [data-act=dest][data-i="{di}"]').first.click();P.pg.wait_for_timeout(500)
    if P.T()['dias'][di]['paradas'][-1]['tipo']!='hospedagem':P.close();raise Skip('dia sem pernoite')
    if not P.pg.locator('#sheet .chips[data-name=hTipo]').count():raise Skip('sem pernoite')
    if P.pg.locator('#hospDet').count():P.pg.evaluate("()=>document.getElementById('hospDet').open=true")
    v=rnd.choice(['camping','airbnb']);b=P.pg.locator(f'#sheet .chips[data-name=hTipo] button[data-v={v}]')
    if not b.count():raise Skip('sem tipo')
    b.click();P.pg.wait_for_timeout(200);P.ok(700);return f'pernoite → {v}'
def perfil(P):
    P.close();P.pg.goto(APPURL+'#perfil');P.pg.wait_for_timeout(600)
def a_almoco(P,rnd,di):
    perfil(P);P.pg.fill('#pAlm','12:00');P.pg.fill('#pAlmF','13:00');P.pg.locator('#app [data-act=savePerfil]').click();P.pg.wait_for_timeout(600);return 'Perfil: almoço 12:00–13:00'
def a_descanso(P,rnd,di):
    perfil(P);P.pg.fill('#pDes','2:00');P.pg.locator('#app [data-act=savePerfil]').click();P.pg.wait_for_timeout(600);return 'Perfil: descanso a cada 2:00'
def a_consumo(P,rnd,di):
    perfil(P);P.pg.fill('#kml_estrada','7');P.pg.locator('#app [data-act=savePerfil]').click();P.pg.wait_for_timeout(600);return 'Perfil: consumo na estrada 7 km/l'
def a_inserir_dia(P,rnd,di):
    t=P.T()
    if t['dias'][di]['paradas'][-1]['tipo']!='hospedagem':raise Skip('dia sem pernoite')
    P.plano(di);P.pg.locator(f'#app [data-act=dayMore][data-i="{di}"]').first.click();P.pg.wait_for_timeout(500)
    b=P.pg.locator('#sheet [data-act=dayIns]')
    if not b.count():P.close();raise Skip('sem botão Dia livre depois')
    b.click();P.pg.wait_for_timeout(400);P.ok(700);return f'+ dia livre depois do dia {di+1}'
def a_tirar_dia(P,rnd,di):
    t=P.T()
    if len(t['dias'])<3:raise Skip('poucos dias')
    k=rnd.randrange(1,len(t['dias'])-1);P.plano(k);P.pg.locator(f'#app [data-act=dayMore][data-i="{k}"]').first.click();P.pg.wait_for_timeout(500)
    b=P.pg.locator('#sheet [data-act=dayDel]')
    if not b.count():P.close();raise Skip('sem botão Tirar este dia')
    b.click();P.pg.wait_for_timeout(400);P.ok(700);return f'tirar o dia {k+1} ({t["dias"][k]["paradas"][0]["local"][:20]} → {t["dias"][k]["paradas"][-1]["local"][:20]})'
def a_destino_livres(P,rnd,di):
    t=P.T();c=[i for i,d in enumerate(t['dias'][:-1]) if d.get('tipo')!='destino' and d['paradas'][-1]['tipo']=='hospedagem' and t['dias'][i+1].get('tipo')=='destino']
    if not c:raise Skip('sem dia seguido de dias livres')
    i=rnd.choice(c);ll=end_city(t['dias'][i])
    if not ll:raise Skip('destino sem lugar')
    nm=city_near(rnd,ll,30,120,avoid=[t['dias'][i]['paradas'][-1]['local'].split(' (')[0]]);op=rnd.choice(['leva','so'])
    P.plano(i);P.pg.locator(f'#app [data-act=dest][data-i="{i}"]').first.click();P.pg.wait_for_timeout(500)
    if not P.pick_place('#sLocal',nm):raise Skip(f'mapa não achou {nm}')
    P.ok(600)
    if not P.pg.locator('#dCascBox').count():return f'destino do dia {i+1} → {nm} · SEM PERGUNTA dos dias livres'
    P.pg.locator(f'#dCascBox button[data-v={op}]').click();P.ok(800);return f'destino do dia {i+1} → {nm}, dias livres: {"levar" if op=="leva" else "dormir e voltar"}'
ACTS=[('saida_cedo',a_saida_cedo),('saida_tarde',a_saida_tarde),('refazer',a_refazer),('destino_perto',a_destino_perto),('destino_longe',a_destino_longe),
      ('apagar',a_apagar),('mover',a_mover),('nova_hora',a_nova_hora),('nova_lugar',a_nova_lugar),('hora_parada',a_hora_parada),('trecho_km',a_trecho_km),
      ('terreno',a_terreno),('aceitar',a_aceitar),('ignorar',a_ignorar),('inicio',a_inicio),('mais_dia',a_mais_dia),('menos_dia',a_menos_dia),
      ('dia_livre',a_dia_livre),('hosp',a_hosp),('almoco',a_almoco),('descanso',a_descanso),('consumo',a_consumo),('inserir_dia',a_inserir_dia),('tirar_dia',a_tirar_dia),('destino_livres',a_destino_livres)]
if ACOES:ACTS=[a for a in ACTS if a[0] in ACOES]
# ---------- execução ----------
def settle(P,desc):
    P.idle()
    for _ in range(3):
        if not P.sheet():break
        tt=P.stitle();tw=P.toast()
        if tw and tw in desc:tw=''
        desc+=f' · janela "{tt[:40]}"'+(f' (aviso: {tw[:90]})' if tw else '')
        if P.pg.locator('#sheet [data-act=sheetOk]').count():P.ok(600)
        if P.sheet() and P.stitle()==tt:P.close();desc+=' · ficou aberta, fechei'
        P.idle()
    P.pg.wait_for_timeout(300);return desc
def run_action(P,rnd,name,fn,di):
    t0=time.time()
    nb=len(P.busca)
    try:desc=fn(P,rnd,di);desc+=''.join(f' · busca {b}' for b in P.busca[nb:]);desc=settle(P,desc);ok=True
    except Skip as e:return {'acao':name,'dia':di+1,'pulou':str(e),'busca':P.busca[-1:] if 'achou' in str(e) else []}
    except Exception as e:
        desc=f'FALHA AO TOCAR: {str(e).splitlines()[0][:140]}';ok=False
        try:P.close();P.idle()
        except Exception:pass
    return {'acao':name,'dia':di+1,'desc':desc,'toast':P.toast()[:140],'seg':round(time.time()-t0,1),'tocou':ok}
def main():
    rep={'modo':MODO,'mapa':'real' if REAL else 'simulado','seed':SEED,'viagens':[]};T0=time.time()
    with sync_playwright() as p:
        kw={'args':['--no-sandbox']}
        if CHROME:kw['executable_path']=CHROME
        b=p.chromium.launch(**kw)
        for trip in B0['trips']:
            if trip.get('exemplo') or (ONLY and ONLY.lower() not in trip['nome'].lower()):continue
            rnd=random.Random(f'{SEED}-{trip["id"]}');V={'nome':trip['nome'],'base':[],'passos':[]}
            P=Pg(b,B0,trip['id']);base=set(P.rules());V['base']=sorted(base);P.pg.close()
            dds=driving_days(trip)
            if not dds:rep['viagens'].append(V);continue
            if MODO=='varredura':
                for name,fn in ACTS:
                    di=rnd.choice(dds);P=Pg(b,B0,trip['id']);b0=set(P.rules())
                    r=run_action(P,rnd,name,fn,di)
                    if 'pulou' not in r:
                        now=set(P.rules());r['novos']=sorted(now-b0);r['sumiram']=len(b0-now);r['erros_js']=P.err[:3];r['mapa_falhas']=P.net['falha']
                        r['dia_depois']=day_txt(P,di)
                    V['passos'].append(r);print(trip['nome'],'|',name,'|',r.get('desc') or r.get('pulou'),'|',len(r.get('novos',[])),'novos',flush=True)
                    P.pg.close()
            else:
                P=Pg(b,B0,trip['id']);prev=set(P.rules())
                for k in range(PASSOS):
                    name,fn=rnd.choice(ACTS);di=rnd.choice(dds)
                    r=run_action(P,rnd,name,fn,di);r['passo']=k+1
                    if 'pulou' not in r:
                        now=set(P.rules());r['novos']=sorted(now-prev);r['erros_js']=P.err[:3];P.err.clear();prev=now;r['dia_depois']=day_txt(P,di)
                    V['passos'].append(r);print(trip['nome'],'|',k+1,name,'|',r.get('desc') or r.get('pulou'),'|',len(r.get('novos',[])),'novos',flush=True)
                P.pg.close()
            rep['viagens'].append(V)
        b.close()
    rep['seg']=round(time.time()-T0)
    json.dump(rep,open(os.path.join(OUT,f'bateria_{MODO}_{SEED}.json'),'w'),ensure_ascii=False,indent=1)
    open(os.path.join(OUT,f'bateria_{MODO}_{SEED}.md'),'w').write(md(rep))
def day_txt(P,di):
    try:
        t=P.T();d=t['dias'][di]
        return [f"{p.get('hora') or '--:--'} {p['tipo'][:5]}{'+'+'+'.join(x[:4] for x in p.get('tambem') or []) if p.get('tambem') else ''} {p.get('local','')[:30]} ({(p.get('trecho') or {}).get('km')} km)" for p in d['paradas']]
    except Exception as e:return [str(e)]
def md(rep):
    L=[f"# Bateria — {rep['modo']} · mapa {rep['mapa']} · semente {rep['seed']} · {rep['seg']} s",'']
    for V in rep['viagens']:
        ps=V['passos'];fe=[x for x in ps if x.get('novos') or x.get('erros_js') or x.get('tocou') is False]
        L.append(f"## {V['nome']} — {len([x for x in ps if 'pulou' not in x])} ações, {len(fe)} com problema, {len([x for x in ps if 'pulou' in x])} puladas")
        bs=[b for x in ps for b in x.get('busca',[])]
        if bs:L.append('_Busca de lugar sem resultado: '+' | '.join(bs)+'_')
        if V['base']:L.append(f"_Já estava assim antes: {len(V['base'])}_ — "+'; '.join(f"{x[1]}: {x[2]} ({x[3][:60]})" for x in V['base'][:8]))
        for x in fe:
            L.append(f"- **{x['acao']}** (dia {x['dia']}): {x['desc']}"+(f" · aviso: {x['toast']}" if x.get('toast') else ''))
            for n in x.get('novos',[]):L.append(f"    - [{n[4]}] {n[1]}: {n[2]} — {n[3]}")
            for e in x.get('erros_js',[]):L.append(f"    - [js] {e}")
            if x.get('dia_depois'):L.append('    - dia depois: '+' | '.join(x['dia_depois']))
        L.append('')
    return '\n'.join(L)
if __name__=="__main__":main()
