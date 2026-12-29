# Harness de "usuário novo": abre o Viajô num celular simulado (390×844, letra 1,3×), com relógio fixo e mapa simulado.
# Recriado em 29/12/2026 dentro do repositório (o original ficava em /tmp/ux e se perdeu na troca do ambiente em 25/12).
# Uso: sys.path.insert(0,'<repo>/tests/ux'); from ux import abrir, foto
#   pw,b,pg = abrir('viagens')   # com as 3 viagens de tests/mapa/viagens.json; UXTRIP escolhe a atual (parte do nome)
#   pw,b,pg = abrir('vazio')     # app sem nenhuma viagem
# Variáveis: UXAPP (html do app; padrão /tmp/test.html, gerado por tests/local/mktest.py), UXOUT (pasta das fotos e do servidor),
#   UXTRIP (Pantanal | Férias | Formatura), UXCLOCK (ISO; padrão 2026-12-09T09:00:00-03:00), MAPA=contra (homônimos antes do certo).
import os,sys,json,re,math,shutil,threading,functools,http.server,socketserver,urllib.parse,unicodedata,copy
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));REPO=os.path.abspath(os.path.join(HERE,'..','..'))
sys.path.insert(0,os.path.join(REPO,'tests','bateria'))
from cidades import C,UFN
ZOOM_JS="document.addEventListener('DOMContentLoaded',()=>{document.documentElement.style.zoom='1.3'})"
CHROME=os.environ.get('CHROME','/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else '')
def hav(a,b):
    R=6371;la1,lo1,la2,lo2=map(math.radians,[a[0],a[1],b[0],b[1]]);d=math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2;return 2*R*math.asin(math.sqrt(d))
def _nn(x):x=unicodedata.normalize('NFD',x.lower());return ''.join(c for c in x if unicodedata.category(c)!='Mn')
def feat(nm,la,lo,uf,kind='city'):
    return {'type':'Feature','geometry':{'type':'Point','coordinates':[lo,la]},'properties':{'name':nm,'city':nm,'state':UFN.get(uf,uf),'country':'Brasil','countrycode':'BR','osm_key':'place','osm_value':kind,'type':kind}}
HOMO=[('CE',-4.1,-38.45),('MG',-15.0,-42.9),('BA',-12.6,-39.1)]
def _feats(q):
    nq=_nn(q);cities=[k for k in C if _nn(k) in nq];out=[]
    contra=os.environ.get('MAPA','contra')=='contra'
    rua=re.match(r'\s*((rua|r\.|av\.?|avenida|rodovia|estrada|travessa)\s+[^,0-9]+)',q,re.I)
    if rua:
        nm=rua.group(1).strip().title()
        if contra:
            for uf,la,lo in HOMO:out.append(feat(nm,la,lo,uf,'street'))
        for k in cities:la,lo,uf=C[k];out.append(feat(nm,la+0.012,lo+0.009,uf,'street'))
        return out
    if contra:
        for k in cities:
            for uf,la,lo in HOMO:out.append(feat(k,la+0.3,lo+0.3,uf))
    for k in cities:out.append(feat(k,*C[k]))
    return out
def _mock(base,r):
    u=r.request.url
    if u.startswith(base):return r.continue_()
    if 'routing.openstreetmap' in u or 'router.project-osrm' in u:
        cs=[(float(la),float(lo)) for lo,la in re.findall(r'([-\d.]+),([-\d.]+)',u.split('/driving/')[1].split('?')[0])]
        km=sum(hav(cs[i],cs[i+1]) for i in range(len(cs)-1))*1.3
        mn=sum(hav(cs[i],cs[i+1])*1.3/(62 if (cs[i][0]+cs[i+1][0])/2<-25.5 else 82) for i in range(len(cs)-1))*60
        return r.fulfill(status=200,content_type='application/json',body=json.dumps({'code':'Ok','routes':[{'distance':km*1000,'duration':mn*60,'geometry':{'coordinates':[[c[1],c[0]] for c in cs]},'legs':[{'distance':km*1000,'duration':mn*60}]}]}))
    if 'photon' in u or 'nominatim' in u:
        if 'reverse' in u:
            la=float(re.search(r'lat=([-\d.]+)',u).group(1));lo=float(re.search(r'lon=([-\d.]+)',u).group(1))
            k=min(C,key=lambda k:hav((la,lo),C[k][:2]));la2,lo2,uf=C[k];f=[feat(k if hav((la,lo),(la2,lo2))<45 else 'Lugarejo',la,lo,uf)]
        else:
            q=re.search(r'[?&]q=([^&]*)',u);f=_feats((q and urllib.parse.unquote_plus(q.group(1))) or '')
        if 'nominatim' in u:
            return r.fulfill(status=200,content_type='application/json',body=json.dumps([{'lat':str(x['geometry']['coordinates'][1]),'lon':str(x['geometry']['coordinates'][0]),'display_name':x['properties']['name']+', '+x['properties']['state']+', Brasil','name':x['properties']['name'],'address':{'city':x['properties']['name'],'state':x['properties']['state'],'country_code':'br'},'class':'place','type':'city'} for x in f]))
        return r.fulfill(status=200,content_type='application/json',body=json.dumps({'type':'FeatureCollection','features':f}))
    if u.startswith('http'):return r.abort()
    r.continue_()
class _Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
def _serve(app,out):
    srv=os.path.join(out,'_srv');os.makedirs(srv,exist_ok=True)
    h0=open(app,encoding='utf-8').read()
    if os.environ.get('MAPA')!='real':h0=h0.replace('const dl=1100-(Date.now()-lastReq)','const dl=0')  # mapa simulado: sem espera entre pedidos (como na bateria)
    open(os.path.join(srv,'index.html'),'w',encoding='utf-8').write(h0)
    shutil.copy(os.path.join(REPO,'tests','local','edicao','blank.html'),os.path.join(srv,'blank.html'))
    for d in ('lib','marca','manual'):
        s=os.path.join(REPO,'www',d)
        if os.path.isdir(s):shutil.copytree(s,os.path.join(srv,d),dirs_exist_ok=True)
    h=socketserver.ThreadingTCPServer(('127.0.0.1',0),functools.partial(_Q,directory=srv));h.daemon_threads=True
    threading.Thread(target=h.serve_forever,daemon=True).start();return f'http://localhost:{h.server_address[1]}/'
def estado(modo='viagens'):
    if modo=='vazio':return None
    st=json.load(open(os.path.join(REPO,'tests','mapa','viagens.json')))['dados'];st=copy.deepcopy(st)
    want=os.environ.get('UXTRIP','Pantanal')
    t=[x for x in st['trips'] if _nn(want) in _nn(x['nome'])]
    if t:st['cur']=t[0]['id']
    return st
def abrir(modo='viagens'):
    app=os.environ.get('UXAPP','/tmp/test.html');out=os.path.abspath(os.environ.get('UXOUT','/tmp/ux_out'));os.makedirs(out,exist_ok=True)
    base=_serve(app,out);pw=sync_playwright().start()
    b=pw.chromium.launch(**({'executable_path':CHROME} if CHROME else {}),args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,locale='pt-BR',timezone_id='America/Sao_Paulo')
    clock=os.environ.get('UXCLOCK','2026-12-09T09:00:00-03:00')
    ctx.add_init_script("{const T=new Date('"+clock+"').getTime(),f=Date.now,o=T-f();Date.now=()=>f()+o;const _D=Date;Date=class extends _D{constructor(...a){if(a.length)super(...a);else super(_D.now())}static now(){return _D.now()}}}")
    ctx.add_init_script(ZOOM_JS)
    pg=ctx.new_page();pg.route('**/*',functools.partial(_mock,base))
    st=estado(modo);pg.goto(base+'blank.html')
    pg.evaluate("x=>{localStorage.clear();if(x)localStorage.setItem('viajo.v1',x)}",json.dumps(st) if st else None)
    pg.goto(base+'index.html#viagens');pg.wait_for_timeout(900)
    return pw,b,pg
def foto(pg,nome):
    out=os.path.abspath(os.environ.get('UXOUT','/tmp/ux_out'));os.makedirs(out,exist_ok=True)
    pg.screenshot(path=os.path.join(out,nome+'.png'),full_page=True)
