# Simulador: edições aleatórias pela tela, verificador depois de cada uma
import sys,json,random,copy
sys.path.insert(0,'/tmp/edt')
from h import *
SEED=int(sys.argv[1]) if len(sys.argv)>1 else 1;N=int(sys.argv[2]) if len(sys.argv)>2 else 30
B=json.load(open('/tmp/pant/viajo-backup-2026-12-04-16h55-pantanal-gpx.json'))['dados']
EX=json.load(open('/tmp/man/state_plan.json'))
TRIPS=[('Formatura',B,'p4gq36i3'),('Férias 2027',B,'bfqynzqi'),('Pantanal 2027',B,'qzbg1cm2'),('Rumo ao Sul',EX,EX['trips'][0]['id'])]
rep=[]
def run(name,st,tid,seed):
    rnd=random.Random(seed);st=copy.deepcopy(st);st['cur']=tid
    with sync_playwright() as p:
        h=H(p,[]);h.st0=st;h.load()
        T=lambda:[t for t in json.loads(h.pg.evaluate("localStorage.getItem('viajo.v1')"))['trips'] if t['id']==tid][0]
        def issues():
            r=h.pg.evaluate(h.JS);return set(' | '.join(map(str,q[1:])) for q in r if q[0].startswith(name.split(' (')[0]))
        base=set(x for x in issues() if 'combustível não chega' not in x);hist=[]
        for k in range(N):
            t=T();nd=len(t['dias']);di=rnd.randrange(nd);d=t['dias'][di]
            if h.pg.locator('#ov.show').count():h.pg.locator('#sheet button[data-act=close]').first.click();h.pg.wait_for_timeout(200)
            if h.pg.evaluate('location.hash')!='#plano':h.pg.goto(U+'#plano');h.pg.wait_for_timeout(400)
            h.pg.evaluate(f"()=>{{const b=[...document.querySelectorAll('#app [data-act=day]')][{di}];b&&b.click()}}");h.pg.wait_for_timeout(250)
            stops=h.pg.locator('#app .stop[data-act]');ns=stops.count()
            op=rnd.choice(['del','mv','hora','saida','add','sugs','km','terreno','hora','mv','del'])
            desc=f'dia {di+1}: '
            try:
                if op in('del','mv','hora','km','terreno') and ns<3:op='add'
                if op=='del':
                    i=rnd.randrange(1,ns-1);desc+=f'apagar parada {i+1} ({d["paradas"][i]["local"][:25] if i<len(d["paradas"]) else "?"})'
                    stops.nth(i).click();h.pg.wait_for_timeout(300);h.pg.locator('#sheet [data-act=sheetDel]').click();h.pg.wait_for_timeout(250);h.pg.locator('#sheet [data-act=sheetOk]').click()
                elif op=='mv':
                    i=rnd.randrange(1,ns-1);dd=rnd.choice([-1,1]);desc+=f'{"Subir" if dd<0 else "Descer"} parada {i+1}'
                    stops.nth(i).click();h.pg.wait_for_timeout(300);b=h.pg.locator(f'#sheet .mvrow [data-act=mv][data-d="{dd}"]')
                    if b.count() and b.is_enabled():b.click()
                    else:desc+=' (sem botão)'
                elif op=='hora':
                    i=rnd.randrange(1,ns-1);hh=f'{rnd.randrange(6,21):02d}:{rnd.choice(["00","15","30","45"])}';desc+=f'hora da parada {i+1} → {hh}'
                    stops.nth(i).click();h.pg.wait_for_timeout(300)
                    if h.pg.locator('#sHora').count():h.pg.fill('#sHora',hh);h.pg.locator('#sheet [data-act=sheetOk]').click();h.pg.wait_for_timeout(500)
                    if h.pg.locator('#ov.show').count() and 'Ordem' in h.pg.inner_text('#shT'):
                        if rnd.random()<0.5:h.pg.locator('#sheet [data-act=sheetOk]').click();desc+=' · Mover'
                        else:h.pg.locator('#sheet button[data-act=close]').first.click();desc+=' · Manter'
                elif op=='saida':
                    hh=f'{rnd.randrange(5,11):02d}:{rnd.choice(["00","30"])}';desc+=f'saída → {hh}'
                    stops.nth(0).click();h.pg.wait_for_timeout(300)
                    if h.pg.locator('#sHora').count():h.pg.fill('#sHora',hh);h.pg.locator('#sheet [data-act=sheetOk]').click()
                    else:desc+=' (sem campo)'
                elif op=='add':
                    hh=f'{rnd.randrange(8,19):02d}:{rnd.choice(["00","30"])}';desc+=f'nova parada só com hora {hh}'
                    if h.pg.locator('#app [data-act=addStop]').count():
                        h.pg.locator('#app [data-act=addStop]').first.click();h.pg.wait_for_timeout(300)
                        h.pg.locator('#sheet .chips button').nth(rnd.randrange(3)).click();h.pg.fill('#sHora',hh);h.pg.locator('#sheet [data-act=sheetOk]').click()
                    else:desc+=' (sem botão)'
                elif op=='sugs':
                    desc+='aceitar todas as sugestões'
                    if h.pg.locator('#app [data-act=toSug]').count():
                        h.pg.locator('#app [data-act=toSug]').first.click();h.pg.wait_for_timeout(300)
                        b=h.pg.locator('#sheet button:has-text("Aceitar todas")')
                        if b.count():b.click()
                        else:desc+=' (nenhuma)'
                    else:desc+=' (nenhuma)'
                elif op in('km','terreno'):
                    i=rnd.randrange(1,ns);legs=h.pg.locator('#app [data-act=leg]')
                    if legs.count():
                        j=rnd.randrange(legs.count());legs.nth(j).click();h.pg.wait_for_timeout(300)
                        cards=h.pg.locator('#sheet .card[id^=lg_]');c=cards.nth(rnd.randrange(max(1,cards.count())))
                        if op=='km':
                            km=rnd.choice([5,40,120,300]);mm=f'{rnd.randrange(0,6)}:{rnd.choice(["00","30"])}';desc+=f'trecho → {km} km {mm}'
                            c.locator('input[id^=lk_]').fill(str(km));c.locator('input[id^=lm_]').fill(mm)
                        else:
                            tv=rnd.choice(['Estrada','Terra','Off-road']);desc+=f'terreno → {tv}'
                            b=c.locator(f'.chips button:has-text("{tv}")')
                            if b.count():b.first.click()
                        h.pg.locator('#sheet [data-act=sheetOk]').click()
                    else:desc+='(sem trecho)'
            except Exception as e:desc+=f' · FALHA AO TOCAR: {str(e)[:80]}'
            h.pg.wait_for_timeout(900)
            for _w in range(20):
                if not h.pg.evaluate("()=>!!document.documentElement.dataset.calc"):break
                h.pg.wait_for_timeout(300)
            for _ in range(2):
                if h.pg.locator('#ov.show').count():
                    tt=h.pg.inner_text('#shT') if h.pg.locator('#shT').count() else ''
                    desc+=f' · janela "{tt[:40]}"';
                    ok=h.pg.locator('#sheet [data-act=sheetOk]')
                    (ok.first.click() if ok.count() and rnd.random()<0.7 else h.pg.locator('#sheet button[data-act=close]').first.click());h.pg.wait_for_timeout(600)
            h.pg.wait_for_timeout(500)
            h.pg.wait_for_timeout(800)
            now=set(x for x in issues() if 'combustível não chega' not in x);new=now-base;hist.append(desc)
            hsh=h.pg.evaluate('location.hash')
            if new or h.err or hsh not in('#plano',''):
                rep.append({'viagem':name,'seed':seed,'passo':k+1,'op':desc,'novos':sorted(new),'erros':list(h.err),'hash':hsh,'antes':hist[-4:-1]})
                print(f'[{name} s{seed} #{k+1}] {desc}');[print('    ',x) for x in sorted(new)];h.err.clear()
            base=now
        h.b.close()
for name,st,tid in TRIPS:run(name,st,tid,SEED)
json.dump(rep,open(f'/tmp/edt/fuzz_{SEED}.json','w'),ensure_ascii=False,indent=1)
print('TOTAL ocorrências',len(rep))
