# 01/01/2027 (Rubens, B): (também: perto do TRAJETO, não só das paradas) na parada nova, os guardados perto do dia vêm primeiro; os demais da viagem ficam em "Ver todos os guardados (N)"
import os,sys,json;os.environ.setdefault('UXOUT','/tmp/v81');os.makedirs(os.environ['UXOUT'],exist_ok=True);os.environ['UXTRIP']='Pantanal';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir,foto
pw,b,pg=abrir('viagens');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
ok=0;N=0
def chk(n,c,x=''):
    global ok,N;N+=1;ok+=bool(c);print(('ok  ' if c else 'FALHOU ')+n,'' if c else x)
pg.goto(pg.url.split('#')[0]+'#plano');pg.wait_for_timeout(1200)
g=pg.evaluate("""()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.id===S.cur);const q=t.dias[0].paradas.find(p=>p.geo);
const G=t.dias[0].paradas.filter(p=>p.geo).map(p=>[+p.geo.lat,+p.geo.lon]);const H=(a,b)=>{const R=6371,r=x=>x*Math.PI/180,dl=r(b[0]-a[0]),dn=r(b[1]-a[1]);return 2*R*Math.asin(Math.sqrt(Math.sin(dl/2)**2+Math.cos(r(a[0]))*Math.cos(r(b[0]))*Math.sin(dn/2)**2))};let bi=0,bd=0;for(let i=0;i+1<G.length;i++){const x=H(G[i],G[i+1]);if(x>bd){bd=x;bi=i}}const M=[(G[bi][0]+G[bi+1][0])/2+0.05,(G[bi][1]+G[bi+1][1])/2];window.__minD=Math.min(...G.map(g=>H(g,M)));
t.lugares=[{id:'lg4',nome:'Posto do Meio',tipo:'posto',lat:M[0],lon:M[1],end:'Rodovia Inventada km 50'},{id:'lg1',nome:'Churrascaria e Mercado Perto de Dourados Grande',tipo:'mercado',lat:+q.geo.lat+0.05,lon:+q.geo.lon,end:'Rua Teste, 1'},{id:'lg2',nome:'Supermercado Longe',tipo:'mercado',lat:-29.88,lon:-50.27,end:'Av. Inventada, 100'},{id:'lg3',nome:'Hotel Longe',tipo:'hotel',lat:-29.9,lon:-50.3}];localStorage.setItem('viajo.v1',JSON.stringify(S));return [q.geo,window.__minD]}""")
pg.reload();pg.wait_for_timeout(1500)
pg.locator('#app [data-act=day][data-i="0"]').click();pg.wait_for_timeout(500)
pg.click('#app [data-act=addStop]');pg.wait_for_timeout(800)
sh=pg.inner_text('#sheet')
chk('perto do dia aparece primeiro','guardados perto deste dia' in sh.lower() and 'Churrascaria e Mercado Perto' in sh,sh[:300])
chk('perto do trajeto (longe das paradas) aparece entre os de perto',g[1]>60 and pg.locator('#sheet [data-act=sLugUse][data-id=lg4]').is_visible(),g[1])
chk('longe fica escondido','Supermercado Longe' not in sh or not pg.locator('#sheet [data-act=sLugUse][data-id=lg2]').is_visible())
chk('botão Ver todos (1) — hotel fora','ver todos os guardados (1)' in sh.lower(),sh[:400])
pg.locator('#sheet [data-act=sLugAll]').scroll_into_view_if_needed();foto(pg,'antes')
bb=pg.locator('#sheet [data-act=sLugUse][data-id=lg1]').bounding_box();vw=pg.evaluate('innerWidth');chk('nome longo não passa da borda',bb and bb['x']+bb['width']<=vw+1,(bb,vw))
pg.click('#sheet [data-act=sLugAll]');pg.wait_for_timeout(400)
chk('Ver todos mostra o de longe',pg.locator('#sheet [data-act=sLugUse][data-id=lg2]').is_visible() and pg.locator('#sheet [data-act=sLugAll]').count()==0)
pg.locator('#sheet [data-act=sLugUse][data-id=lg2]').scroll_into_view_if_needed();foto(pg,'depois')
pg.click('#sheet [data-act=sLugUse][data-id=lg2]');pg.wait_for_timeout(600)
chk('escolher o de longe preenche Onde fica e Nome',pg.input_value('#sLocal')=='Av. Inventada, 100' and pg.input_value('#sNome')=='Supermercado Longe',(pg.input_value('#sLocal'),pg.input_value('#sNome')))
chk('sem erros',not errs,errs)
print(f'{ok}/{N}');b.close();pw.stop()
