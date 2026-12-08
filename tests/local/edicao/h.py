# Harness: Formatura dia 1 do backup do Rubens, mapa simulado, registro passo a passo
import json,math,re,sys
from playwright.sync_api import sync_playwright
U='file:///home/claude/app/index.html'
SRC='/mnt/user-data/uploads/fa1cb54a-viajo-backup-2026-12-04-16h26.json'
def hav(a,b):
    R=6371;la1,lo1,la2,lo2=map(math.radians,[a[0],a[1],b[0],b[1]]);d=math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2;return 2*R*math.asin(math.sqrt(d))
PL={'florianópolis':(-27.5973,-48.5496,'Florianópolis, SC'),'lages':(-27.8166,-50.3259,'Lages, SC'),'campos novos':(-27.4019,-51.2253,'Campos Novos, SC'),'joaçaba':(-27.1772,-51.5047,'Joaçaba, SC'),'são josé':(-27.6136,-48.6366,'São José, SC'),'bom retiro':(-27.7976,-49.4891,'Bom Retiro, SC'),'gringo':(-27.383,-51.10,'Restaurante do Gringo, Campos Novos'),'dourados':(-22.2231,-54.8118,'Dourados, MS'),'naviraí':(-23.0622,-54.2018,'Naviraí, MS'),'coxim':(-18.5049,-54.7450,'Coxim, MS')}
def route(r):
    u=r.request.url
    if 'routing.openstreetmap' in u:
        cs=[(float(la),float(lo)) for lo,la in re.findall(r'([-\d.]+),([-\d.]+)',u.split('/driving/')[1].split('?')[0])]
        # como o mapa real: Florianópolis → Chapecó direto sai pelo norte (BR-280, Rio Negrinho)
        if len(cs)==2 and {round(cs[0][0]),round(cs[1][0])}=={-28,-27} and min(c[1] for c in cs)<-52 and max(c[1] for c in cs)>-49:
            mid=[(-26.25,-49.52),(-26.24,-50.80)];cs=[cs[0]]+(mid if cs[0][1]>cs[1][1] else mid[::-1])+[cs[1]]
        # BR-282: entre Chapecó e Lages a estrada passa por Campos Novos
        ex=[]
        for i,c in enumerate(cs):
            ex.append(c)
            if i+1<len(cs):
                n=cs[i+1]
                if min(c[1],n[1])<-52 and max(c[1],n[1])>-50.6 and abs(c[0]-n[0])<1.2:ex.append((-27.40,-51.22))
                # BR-282: entre o oeste e o litoral a estrada passa por Lages
                if min(c[1],n[1])<-50.9 and max(c[1],n[1])>-49.6 and -28.2<c[0]<-26.9 and -28.2<n[0]<-26.9:ex.append((-27.8166,-50.3259))
        cs=ex
        km=sum(hav(cs[i],cs[i+1]) for i in range(len(cs)-1))*1.3;mn=(sum(hav(cs[i],cs[i+1])*1.3/(55 if (cs[i][0]+cs[i+1][0])/2<-25.5 else 85) for i in range(len(cs)-1))*60 if __import__('os').environ.get('MOCK_VAR') else km/float(__import__('os').environ.get('MOCK_KMH','70'))*60)
        return r.fulfill(status=200,content_type='application/json',body=json.dumps({'code':'Ok','routes':[{'distance':km*1000,'duration':mn*60,'geometry':{'coordinates':[[c[1],c[0]] for c in cs]},'legs':[{'distance':km*1000,'duration':mn*60}]}]}))
    if 'photon' in u:
        q=re.search(r'[?&]q=([^&]*)',u);q=(q and __import__('urllib.parse').parse.unquote_plus(q.group(1)).lower()) or ''
        f=[]
        for k,(la,lo,lab) in PL.items():
            if k in q:f.append({'type':'Feature','geometry':{'type':'Point','coordinates':[lo,la]},'properties':{'name':lab.split(',')[0],'city':lab.split(',')[0],'state':'Santa Catarina','country':'Brasil','countrycode':'BR','osm_key':'place','osm_value':'city','type':'city'}})
        if 'reverse' in u:
            la=float(re.search(r'lat=([-\d.]+)',u).group(1));lo=float(re.search(r'lon=([-\d.]+)',u).group(1))
            k=min(PL,key=lambda k:hav((la,lo),PL[k][:2]));la2,lo2,lab=PL[k]
            nm=lab.split(',')[0] if hav((la,lo),(la2,lo2))<60 else f'Cidade {la:.1f},{lo:.1f}'
            f=[{'type':'Feature','geometry':{'type':'Point','coordinates':[lo,la]},'properties':{'name':nm,'city':nm,'state':'UF','country':'Brasil','countrycode':'BR'}}]
        return r.fulfill(status=200,content_type='application/json',body=json.dumps({'type':'FeatureCollection','features':f}))
    if u.startswith('http'):return r.abort()
    r.continue_()
class H:
    def __init__(s,p,log):
        s.b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);s.pg=s.b.new_page(viewport={'width':390,'height':900});s.err=[];s.pg.on('pageerror',lambda e:s.err.append(str(e)))
        s.pg.route('**/*',route);s.taps=0;s.log=log
        s.pg.add_init_script("{const T=new Date('2026-12-04T17:00:00-03:00').getTime(),f=Date.now,o=T-f();Date.now=()=>f()+o;const _D=Date;Date=class extends _D{constructor(...a){if(a.length)super(...a);else super(_D.now())}static now(){return _D.now()}}}")
        B=json.load(open(SRC))['dados'];B['cur']='p4gq36i3';s.st0=B
        s.JS=open('/home/claude/viajo-repo/tests/emulador/coerencia.js').read();s.JS=s.JS[s.JS.index('() =>'):]
    def idle(s,ms=25000):
        s.pg.wait_for_timeout(250)
        for _ in range(ms//250):
            if not s.pg.evaluate('()=>!!document.documentElement.dataset.calc'):break
            s.pg.wait_for_timeout(250)
    def load(s,state=None):
        s.pg.goto('file:///home/claude/viajo-repo/tests/local/edicao/blank.html');s.pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(state or s.st0));s.pg.goto(U+'#plano');s.pg.wait_for_timeout(600);s.idle();s.taps=0
    def tap(s,sel,n=0,wait=450):
        s.pg.locator(sel).nth(n).click();s.taps+=1;s.pg.wait_for_timeout(wait)
    def fill(s,sel,v):s.pg.fill(sel,v)
    def trip(s):return [t for t in json.loads(s.pg.evaluate("localStorage.getItem('viajo.v1')"))['trips'] if t['id']=='p4gq36i3'][0]
    def day(s,i=0):
        t=s.trip();return [(p.get('hora') or '',p['tipo'][:5],p['local'][:28],(p.get('trecho') or {}).get('km'),(p.get('trecho') or {}).get('min'),'A' if p.get('horaAuto') else '',(p.get('trecho') or {}).get('conf') and 'conf' or '') for p in t['dias'][i]['paradas']]
    def screen(s):
        # o que o Plano mostra no dia (hora + nome)
        return s.pg.evaluate("()=>[...document.querySelectorAll('#app .stop')].map(e=>e.innerText.replace(/\\n+/g,' · ').slice(0,70))")
    def sheet(s):return s.pg.inner_text('#sheet')[:240].replace('\n',' | ') if s.pg.locator('#ov.show').count() else ''
    def coer(s):
        r=s.pg.evaluate(s.JS);return [q for q in r if 'Formatura' in str(q[0])]
    def snap(s,tag):
        s.pg.wait_for_timeout(300)
        out={'hash':s.pg.evaluate('location.hash'),'passo':tag,'toques':s.taps,'janela':s.sheet(),'tela':s.screen(),'toast':s.pg.inner_text('#toast') if s.pg.locator('#toast').count() else '','coerencia':s.coer(),'erros':list(s.err)}
        s.log.append(out);print('\n##',tag,'| toques',s.taps,'|',out['hash']);print('  janela:',out['janela'][:200]) if out['janela'] else None
        for x in out['tela']:print('   ',x)
        for q in out['coerencia']:print('  !!',' | '.join(map(str,q[1:])))
        if out['toast'].strip():print('  toast:',out['toast'][:120])
        if s.err:print('  ERROS JS',s.err)
        return out
