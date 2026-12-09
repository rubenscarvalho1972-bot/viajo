# Varredura de layout: todas as telas e janelas do app, com letra normal e letra grande (Android textZoom simulado).
import sys,json,os,re
sys.path.insert(0,'/home/claude/viajo-repo/tests/local/edicao')
from h import *
Z=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
OUT=sys.argv[2] if len(sys.argv)>2 else '/tmp/lay'
SHOTS=os.environ.get('SHOTS','1')=='1'
os.makedirs(OUT,exist_ok=True)
FX=json.load(open('/home/claude/viajo-repo/tests/emulador/fixtures.json'))
def fx(k):
    v=FX[k];d=json.loads(v) if isinstance(v,str) else v;return d.get('dados',d)
G=json.load(open('/home/claude/viajo-repo/tests/local/v37_gringo.json'))['dados'];G['cur']='p4gq36i3'
STATES=[('andamento',fx('exemplo_andamento')),('concluida',fx('exemplo_concluida')),('gringo',G),('pantanal',fx('rubens_pantanal'))]
ZOOM_JS="""(Z)=>{if(window.__zz)return;window.__zz=1;
 const sc=root=>{const els=[root,...root.querySelectorAll('*')].filter(e=>e.nodeType===1&&!e.dataset.zz);
  const fs=els.map(e=>{const p=e.parentElement;const c=parseFloat(getComputedStyle(e).fontSize);const pc=p?parseFloat(getComputedStyle(p).fontSize):0;return [c,p&&p.dataset.zz&&Math.abs(c-pc)<0.01]});
  els.forEach((e,i)=>{e.dataset.zz=1;if(!fs[i][1])e.style.fontSize=(fs[i][0]*Z)+'px'})};
 sc(document.body);new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(n=>{if(n.nodeType===1)sc(n)}))).observe(document.body,{childList:true,subtree:true})}"""
CHECK_JS="""()=>{const W=document.documentElement.clientWidth,out=[];
 const vis=e=>{const r=e.getBoundingClientRect();if(r.width<2||r.height<2)return false;const s=getComputedStyle(e);return s.visibility!=='hidden'&&s.display!=='none'&&s.opacity!=='0'};
 const nm=e=>(e.id?'#'+e.id:e.tagName.toLowerCase()+(e.className&&typeof e.className==='string'?'.'+e.className.trim().split(/\\s+/).slice(0,2).join('.'):''))+(e.dataset.act?'[act='+e.dataset.act+']':'');
 const root=document.querySelector('#ov.show #sheet')||document.querySelector('#app');
 for(const e of root.querySelectorAll('*')){if(!vis(e))continue;const s=getComputedStyle(e),r=e.getBoundingClientRect(),tx=(e.innerText||e.value||'').trim().replace(/\\s+/g,' ').slice(0,40);
  if(r.right>W+1&&s.position!=='fixed')out.push(['sai da tela',nm(e),tx,Math.round(r.right-W)]);
  {const box=e.parentElement&&e.parentElement.closest('.card,.stop[data-act],button,.act');/* 09/12: a hora saía do quadro da parada com a letra grande */
   if(box&&box!==e&&tx&&!e.children.length){const b=box.getBoundingClientRect();if(r.left<b.left-1||r.right>b.right+1)out.push(['sai do quadro',nm(e),tx,Math.round(Math.max(b.left-r.left,r.right-b.right))])}}
  const clip=(s.overflowX!=='visible'||s.textOverflow==='ellipsis')&&e.scrollWidth>e.clientWidth+1&&e.tagName!=='INPUT'&&e.tagName!=='TEXTAREA'&&!['auto','scroll'].includes(s.overflowX);
  if(clip&&tx)out.push(['texto cortado',nm(e),tx,e.scrollWidth-e.clientWidth]);
  if((e.tagName==='BUTTON'||e.dataset.act)&&e.scrollWidth>e.clientWidth+1&&!['auto','scroll'].includes(s.overflowX))out.push(['botão estourado',nm(e),tx,e.scrollWidth-e.clientWidth]);
  if((e.tagName==='BUTTON'||e.tagName==='A'||e.dataset.act)&&(r.height<40||r.width<40)&&!e.closest('.ckrow')&&tx!=='' )out.push(['toque pequeno',nm(e),tx,Math.round(r.width)+'x'+Math.round(r.height)]);
 }
 return out}"""
SKIP=re.compile(r'^(sheetDel|delPick|delSample|delTripId|backup|bkSave|bkPick|bkPaste|copyBk|copyWa|shareTrip|xls|maps|gps|gpsAuto|gpxPick|pinClear|ckClear|ckReset|ckDelG|ckDelI|reopen|reopenDay|unlock|finish|start|startId|startTrip|redoDay|sugAll|sugNo|sugOk|sugReset|sample|sampleM|impTrip|useDays|waMore|newTrip|back|close|day|goDay|open|sel|tsShow|ckTog|ckNa|ckNaG|acTog|mv|regNext|fech)$')
rep=[];seen=set()
def shot(pg,name):
    if SHOTS:
        try:pg.screenshot(path=f'{OUT}/{name}.png',full_page=True)
        except Exception:pass
def check(pg,where):
    for x in pg.evaluate(CHECK_JS):
        k=(x[0],x[1],x[2]);
        if k in seen:continue
        seen.add(k);rep.append([where]+x)
with sync_playwright() as p:
    h=H(p,[]);pg=h.pg;pg.set_viewport_size({'width':393,'height':873})
    for sn,st in STATES:
        st=json.loads(json.dumps(st));
        if 'cur' not in st or not st.get('cur'):st['cur']=st['trips'][0]['id']
        h.load(st)
        if Z!=1:pg.evaluate(ZOOM_JS,Z)
        for r in ['viagens','plano','roteiro','checklist','diario','resultado','acerto','perfil','config','minhack','minhacamp']:
            try:
                pg.evaluate(f"location.hash='#{r}'");pg.wait_for_timeout(350)
                where=f'{sn}/{r}';check(pg,where);shot(pg,f'{sn}_{r}')
                acts=pg.evaluate("()=>[...document.querySelectorAll('#app [data-act]')].map((e,i)=>[i,e.dataset.act,(e.innerText||'').trim().slice(0,30)])")
                done=set()
                for i,a,tx in acts:
                    if SKIP.match(a) or (a,tx[:12]) in done:continue
                    done.add((a,tx[:12]))
                    if len(done)>18:break
                    try:
                        el=pg.locator('#app [data-act]').nth(i)
                        if not el.is_visible():continue
                        el.click(timeout=1500);pg.wait_for_timeout(350)
                        if pg.locator('#ov.show').count():
                            pg.evaluate("()=>document.querySelectorAll('#sheet details').forEach(d=>d.open=true)");pg.wait_for_timeout(150)
                            w=f'{where}>{a}:{tx[:18]}';check(pg,w)
                            if SHOTS:
                                try:pg.locator('#sheet').screenshot(path=f"{OUT}/{sn}_{r}_{a}_{len(rep)}.png")
                                except Exception:pass
                            pg.evaluate("()=>{const c=document.querySelector('#sheet [data-act=close]');if(c)c.click();else document.querySelector('#ov')?.classList.remove('show')}");pg.wait_for_timeout(250)
                            if pg.locator('#ov.show').count():pg.keyboard.press('Escape');pg.wait_for_timeout(150)
                        if pg.evaluate("location.hash")!='#'+r:pg.evaluate(f"location.hash='#{r}'");pg.wait_for_timeout(250)
                    except Exception as e:pass
            except Exception as e:rep.append([f'{sn}/{r}','ERRO TESTE',str(e)[:100],'',''])
    errs=list(h.err)
    h.b.close()
json.dump({'rep':rep,'err':errs},open(f'{OUT}/rep_{Z}.json','w'),ensure_ascii=False,indent=0)
from collections import Counter
print('Z',Z,'problemas',len(rep),Counter(x[1] for x in rep),'erros js',len(errs))
