# Planejador (09/12): faz pela tela o planejamento do jeito do Rubens, do zero até partir, e confere a cada passo
# as regras (regras.js) e o que tem que mudar junto (dependências).
# Roteiro: origem (casa) e destino final (Porto Jofre) → ida, permanência, volta → equilibrar os km mudando o pernoite
# → atração no caminho → atração de ida e volta saindo do hotel → trocar de hotel → mesma cidade de novo → cidade
# digitada sem escolher → endereço que não existe → coordenadas → dia de estrada a mais → mudar e desfazer
# → mapa fora do ar → partir (trava) e tentar editar.
# Uso: python3 planejador.py <index.html> <saida_dir>   (MAPA=contra padrão; MAPA=real usa o mapa de verdade)
import sys,os,json,time,math,random,copy
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
APP_SRC,OUTD=sys.argv[1],sys.argv[2]
sys.argv=['robo.py',APP_SRC,os.path.join(HERE,'..','mapa','viagens.json'),OUTD,'varredura','1']
src=open(os.path.join(HERE,'robo.py')).read().replace('if __name__=="__main__":main()','')
exec(compile(src,'robo','exec'))
LOG=[];FAIL=[]
def step(nome,ok,det='',grav='erro'):
    LOG.append({'passo':nome,'ok':bool(ok),'det':str(det)[:400],'grav':grav})
    print(('ok    ' if ok else ('FALHOU' if grav=='erro' else 'AVISO '))+' '+nome+('' if ok else ' — '+str(det)[:300]),flush=True)
    if not ok and grav=='erro':FAIL.append(nome)
def kmdia(t):return [round(sum(float((p.get('trecho') or {}).get('km') or 0) for p in d['paradas'][1:])) for d in t['dias']]
def near(g,nm,km=40):return g and hav((g['lat'],g['lon']),C[nm][:2])<km
# estado inicial: o Perfil e o carro do Rubens, sem viagens, casa inventada em Chapecó
B=copy.deepcopy(B0);B['trips']=[];B['casa']='Rua das Flores, 100, Chapecó - SC';B['casaGeo']={'lat':-27.1004,'lon':-52.6152};B.pop('cur',None)
class PP(Pg):
    def __init__(s,b):
        s.tid=None;s.pg=b.new_page(viewport={'width':390,'height':900});s.err=[];s.busca=[];s.net={'falha':0}
        s.pg.on('pageerror',lambda e:s.err.append(str(e)[:200]))
        if not REAL:s.pg.route('**/*',mock)
        else:s.pg.route('**/*',lambda r:r.continue_() if r.request.url.startswith(BASE) else (r.abort() if NET['down'] or 'fonts.googleapis' in r.request.url else r.continue_()))
        s.pg.add_init_script("{const T=new Date('2026-12-09T09:00:00-03:00').getTime(),f=Date.now,o=T-f();Date.now=()=>f()+o;const _D=Date;Date=class extends _D{constructor(...a){if(a.length)super(...a);else super(_D.now())}static now(){return _D.now()}}}")
        s.pg.goto(BLANK);s.pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(B));s.pg.goto(APPURL+'#viagens');s.pg.wait_for_timeout(700)
    def T(s):
        st=json.loads(s.pg.evaluate("localStorage.getItem('viajo.v1')"));return [t for t in st['trips'] if t['id']==(s.tid or st.get('cur'))][0]
    def rules(s):
        nm=s.T()['nome'];return [tuple(x) for x in s.pg.evaluate(RULES) if x[0]==nm]
def novos(P,antes):return sorted(x for x in set(P.rules())-antes if x[4]=='erro')
def dest(P,di,cidade=None,modo=None,uf=None,typed=None,pick=True,hotel=None,end=None,expect_ok=True,label=''):
    P.plano(di);P.pg.locator(f'#app [data-act=dest][data-i="{di}"], #app [data-act=destMode][data-i="{di}"]').first.click();P.pg.wait_for_timeout(600)
    if modo:
        b=P.pg.locator(f'#sheet .chips[data-name=dModo] button[data-v={modo}]')
        if b.count():b.click();P.pg.wait_for_timeout(250)
    if cidade:
        if pick:
            if not P.pick_place('#sLocal',cidade,uf=uf,typed=typed):step(label+f': achar {cidade} na lista',False,P.busca[-1:]);P.close();return False
        else:P.pg.fill('#sLocal',typed or cidade);P.pg.wait_for_timeout(400)
    if hotel is not None or end is not None:
        P.pg.evaluate("()=>{const e=document.getElementById('hEnd');const d=e&&e.closest('details');if(d)d.open=true}")
        if hotel is not None and P.pg.locator('#hNome').count():P.pg.fill('#hNome',hotel)
        if end is not None and P.pg.locator('#hEnd').count():
            P.pg.evaluate("v=>{const e=document.getElementById('hEnd');e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}",end);P.pg.wait_for_timeout(3500 if not REAL else 9000)
    P.ok(700)
    if P.pg.locator('#dCascBox button[data-v=leva]').count():P.pg.locator('#dCascBox button[data-v=leva]').click();P.ok(700)
    aberta=P.sheet();msg=P.toast()
    if expect_ok:
        step(label+': ✓ salvou (não travou)',not aberta,msg)
        if aberta:P.close()
    P.idle()
    if ACEITAR and P.pg.locator('#app [data-act=toSug]').count():  # como o Rubens: revisa e aceita as paradas sugeridas do dia
        P.pg.locator('#app [data-act=toSug]').first.click();P.pg.wait_for_timeout(400)
        if P.pg.locator('#sheet [data-act=sugAll]').count():P.pg.locator('#sheet [data-act=sugAll]').first.click();P.pg.wait_for_timeout(600)
        P.close();P.idle()
    return not aberta
ACEITAR=True
def main():
    T0=time.time()
    with sync_playwright() as p:
        kw={'args':['--no-sandbox']}
        if CHROME:kw['executable_path']=CHROME
        b=p.chromium.launch(**kw);P=PP(b)
        # 1. viagem nova: casa → Porto Jofre, 12 dias
        P.pg.locator('#app [data-act=newTrip]').first.click();P.pg.wait_for_timeout(500)
        P.pg.fill('#nNome','Teste Porto Jofre');P.pg.evaluate("()=>{const f=(id,v)=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))};f('nIni','2027-07-13');f('nFim','2027-07-24')}")
        P.ok(800);t=P.T();P.tid=t['id'];step('1. viagem criada com 12 dias',len(t['dias'])==12,len(t['dias']))
        P.pg.goto(APPURL+'#plano');P.pg.wait_for_timeout(600)
        # 2. rascunho desequilibrado: ida curta / longa / longa; permanência; volta
        ida=[('Cascavel',None),('Campo Grande',None),('Porto Jofre',None)]
        for di,(c,_) in enumerate(ida):dest(P,di,c,hotel=f'Hotel {c}' if di==0 else None,end=f'Rua Brasil, 500, {c}' if di==0 else None,label=f'2. rascunho dia {di+1} → {c}')
        for di in range(3,7):dest(P,di,modo='ficar',label=f'2. dia {di+1} livre em Porto Jofre')
        for di,c in [(7,'Cuiabá'),(8,'Coxim'),(9,'Dourados'),(10,'Toledo')]:dest(P,di,c,label=f'2. volta dia {di+1} → {c}')
        dest(P,11,modo='casa',label='2. dia 12 volta para casa')
        t=P.T();step('2. rascunho: 12 dias, cada um termina onde o seguinte começa',all(t['dias'][i+1]['paradas'][0]['local']==t['dias'][i]['paradas'][-1]['local'] for i in range(11)),[(d['paradas'][0]['local'][:12],d['paradas'][-1]['local'][:12]) for d in t['dias']])
        base=set(P.rules());step('2. rascunho sem erro',not [x for x in base if x[4]=='erro'],[x for x in base if x[4]=='erro'][:4])
        # 3. equilibrar a ida (dias 1–3) mudando o pernoite, como o Rubens faz
        for it in range(6):
            t=P.T();k=kmdia(t)[:3];step(f'3. km da ida (volta {it+1})',True,k)
            if max(k)<=min(k)*1.35:break
            i=max(range(2),key=lambda i:abs(k[i]-k[i+1]));d0=t['dias'][i];a=d0['paradas'][0].get('geo');e2=t['dias'][i+1]['paradas'][-1].get('geo')
            if not a or not e2:step('3. equilibrar: dia sem lugar no mapa',False,i);break
            alvo=(k[i]+k[i+1])/2/(k[i]+k[i+1]);A=(a['lat'],a['lon']);E=(e2['lat'],e2['lon']);X=(A[0]+(E[0]-A[0])*alvo,A[1]+(E[1]-A[1])*alvo)
            atual=d0['paradas'][-1]['local'].split(' (')[0];cand=sorted([c for c in C if c!=atual and hav(C[c][:2],A)>60 and hav(C[c][:2],E)>60],key=lambda c:hav(C[c][:2],X))
            if not cand:break
            antes=set(P.rules());c=cand[0];dest(P,i,c,label=f'3. equilibrar: dia {i+1} {atual} → {c}')
            t=P.T();step(f'3. dia {i+2} passou a sair de {c}',t['dias'][i+1]['paradas'][0]['local'].split(' (')[0]==c,t['dias'][i+1]['paradas'][0]['local'])
            n=novos(P,antes);step(f'3. sem erro novo depois de mover o dia {i+1}',not n,n)
            if i==0:step('3. hotel da cidade antiga não ficou no dia 1 (endereço)',not (t['dias'][0]['paradas'][-1].get('hosp') or {}).get('end'),(t['dias'][0]['paradas'][-1].get('hosp') or {}),grav='plano')
        t=P.T();k=kmdia(t)[:3];step('3. ida equilibrada (maior ≤ 1,35 × menor)',max(k)<=min(k)*1.35+1,k,grav='plano')
        # 4. atração no caminho (dia 2)
        t=P.T();d=t['dias'][1];a=d['paradas'][0]['geo'];e=d['paradas'][-1]['geo'];A=(a['lat'],a['lon']);E=(e['lat'],e['lon']);D=hav(A,E)
        cand=[c for c in C if hav(A,C[c][:2])>40 and hav(E,C[c][:2])>40 and hav(A,C[c][:2])+hav(C[c][:2],E)<D*1.12]
        step('4. existe cidade no caminho para a atração',bool(cand),(A,E))
        if cand:
            c=cand[0];antes=set(P.rules());n0=len(d['paradas'])
            P.plano(1);P.pg.locator('#app [data-act=addStop]').first.click();P.pg.wait_for_timeout(400);P.pg.locator('#sheet .chips button:has-text("Passeio")').first.click()
            ok=P.pick_place('#sLocal',c);P.ok(800);ab=P.sheet();step(f'4. atração no caminho ({c}): ✓ salvou',ok and not ab,P.toast())
            if ab:P.close()
            P.idle();t=P.T();step('4. parada entrou no dia 2',len(t['dias'][1]['paradas'])>=n0+1,[x['local'][:15] for x in t['dias'][1]['paradas']])
            n=novos(P,antes);step('4. sem erro novo',not n,n)
        # 5. atração de ida e volta saindo do hotel (dia 3 sai do pernoite do dia 2, vai à atração e volta)
        t=P.T();d=t['dias'][2];a=d['paradas'][0]['geo'];e=d['paradas'][-1]['geo'];A=(a['lat'],a['lon']);E=(e['lat'],e['lon'])
        cand=sorted([c for c in C if 30<hav(A,C[c][:2])<110 and hav(C[c][:2],E)>hav(A,E)+20],key=lambda c:hav(A,C[c][:2]))
        step('5. existe cidade para a atração de ida e volta',bool(cand),(A,E))
        if cand:
            c=cand[0];antes=set(P.rules())
            P.plano(2);P.pg.locator('#app [data-act=addStop]').first.click();P.pg.wait_for_timeout(400);P.pg.locator('#sheet .chips button:has-text("Passeio")').first.click()
            ok=P.pick_place('#sLocal',c);P.ok(800);ab=P.sheet();tw=P.toast();step(f'5. atração de ida e volta ({c}, {round(hav(A,C[c][:2]))} km do hotel, para trás): ✓ salvou',ok and not ab,tw)
            if ab:P.close()
            P.idle();t=P.T();ps=t['dias'][2]['paradas'];ix=[i for i,x in enumerate(ps) if x['local'].startswith(c)]
            step('5. atração é a 1ª parada do dia (sai do hotel, vai e volta)',ix==[1],[x['local'][:15] for x in ps])
            n=novos(P,antes);step('5. sem erro novo (nada de "fora do caminho")',not n,n)
        # 6. trocar de hotel na mesma cidade (rua com nome repetido em outros estados)
        t=P.T();c2=t['dias'][1]['paradas'][-1]['local'].split(' (')[0];antes=set(P.rules())
        dest(P,1,hotel='Pousada Nova',end=f'Rua Sete de Setembro, 200, {c2}',label=f'6. trocar de hotel em {c2}')
        t=P.T();e=t['dias'][1]['paradas'][-1];step('6. pernoite continua na mesma cidade',e['local'].split(' (')[0]==c2,e['local'])
        step('6. ponto do hotel perto da cidade (< 30 km)',near(e.get('geo'),c2,30) if c2 in C else True,e.get('geo'))
        n=novos(P,antes);step('6. sem erro novo',not n,n)
        # 7. escolher de novo a mesma cidade (com o estado) — o erro de 09/12
        t=P.T();e=t['dias'][1]['paradas'][-1];hs=copy.deepcopy(e.get('hosp'));antes=set(P.rules())
        dest(P,1,c2,label=f'7. escolher de novo {c2}')
        t=P.T();e=t['dias'][1]['paradas'][-1];step('7. hotel não foi mexido (mesma cidade)',(e.get('hosp') or {}).get('nome')==(hs or {}).get('nome') and (e.get('hosp') or {}).get('end')==(hs or {}).get('end'),(hs,e.get('hosp')))
        n=novos(P,antes);step('7. sem erro novo',not n,n)
        # 8. cidade digitada sem escolher da lista (mapa devolve homônimos de outros estados primeiro)
        antes=set(P.rules());dest(P,8,'Sonora',pick=False,label='8. dia 9 → "Sonora" digitado sem escolher')
        t=P.T();e=t['dias'][8]['paradas'][-1];step('8. caiu na Sonora do MS, não num homônimo de outro estado',near(e.get('geo'),'Sonora',40) or not e.get('geo'),e.get('geo'))
        n=novos(P,antes);step('8. sem erro novo',not n,n)
        # 9. endereço que o mapa não acha (só existe em outros estados) e coordenadas
        dest(P,9,end='Rua Inexistente da Silva, 999',label='9. endereço que não existe na cidade')
        t=P.T();e=t['dias'][9]['paradas'][-1];c9=e['local'].split(' (')[0];step('9. dia usa a cidade (ponto perto dela)',near(e.get('geo'),c9,40) if c9 in C else True,e.get('geo'))
        la,lo,_=C[c9] if c9 in C else (0,0,'');dest(P,9,end=f'{la+0.01:.5f}, {lo+0.01:.5f}',label='9. coordenadas coladas perto da cidade')
        P.plano(9);P.pg.locator('#app [data-act=dest][data-i="9"]').first.click();P.pg.wait_for_timeout(600)
        P.pg.evaluate("()=>{const e=document.getElementById('hEnd');const d=e&&e.closest('details');if(d)d.open=false;e.value='-3.10, -60.02';e.dispatchEvent(new Event('input',{bubbles:true}))}");P.pg.wait_for_timeout(3000)
        P.ok(600);vis=P.pg.evaluate("()=>{const e=document.getElementById('hEnd');if(!e)return false;const d=e.closest('details');const r=e.getBoundingClientRect();return (!d||d.open)&&r.height>0}")
        step('9. coordenadas longe (Manaus): trava E mostra o campo do endereço',P.sheet() and vis,P.toast());P.close();P.idle()
        # 10. dia de estrada a mais no meio da ida (dividir o dia 2)
        t=P.T();n0=len(t['dias']);antes=set(P.rules())
        P.plano(0);P.pg.locator('#app [data-act=dayMore][data-i="0"]').first.click();P.pg.wait_for_timeout(400);P.pg.locator('#sheet [data-act=dayIns]').click();P.pg.wait_for_timeout(400);P.ok(800);P.idle()
        t=P.T();step('10. dia a mais inserido',len(t['dias'])==n0+1,len(t['dias']))
        a=t['dias'][1]['paradas'][0]['geo'];e=t['dias'][2]['paradas'][-1]['geo'];A=(a['lat'],a['lon']);E=(e['lat'],e['lon'])
        cand=sorted([c for c in C if hav(A,C[c][:2])>80 and hav(E,C[c][:2])>80 and hav(A,C[c][:2])+hav(C[c][:2],E)<hav(A,E)*1.15],key=lambda c:abs(hav(A,C[c][:2])-hav(A,E)/2))
        step('10. existe cidade para o dia novo',bool(cand),(A,E))
        if cand:
            dest(P,1,cand[0],modo='seguir',label=f'10. dia novo vira estrada até {cand[0]}')
            t=P.T();step('10. dia seguinte sai do dia novo',t['dias'][2]['paradas'][0]['local'].split(' (')[0]==cand[0],t['dias'][2]['paradas'][0]['local'])
        n=novos(P,antes);step('10. sem erro novo',not n,n)
        # 11. mudar e desfazer
        t=P.T();o=t['dias'][0]['paradas'][-1];oc=o['local'].split(' (')[0];k0=kmdia(t)[:3]
        if oc in C:
            outro=sorted([c for c in C if 60<hav(C[c][:2],C[oc][:2])<150],key=lambda c:hav(C[c][:2],C[oc][:2]))[0]
            dest(P,0,outro,label=f'11. dia 1 {oc} → {outro}');dest(P,0,oc,label=f'11. dia 1 volta para {oc}')
            t=P.T();k1=kmdia(t)[:3];step('11. desfazer volta igual (km dos 3 dias ±3%)',all(abs(x-y)<=max(5,0.03*x) for x,y in zip(k0,k1)),(k0,k1))
        # 12. mapa fora do ar
        NET['down']=True;antes=set(P.rules());t=P.T();ce=t['dias'][9]['paradas'][-1]['local'].split(' (')[0]
        P.plano(9);P.pg.locator('#app [data-act=dest][data-i="9"]').first.click();P.pg.wait_for_timeout(500);P.pg.fill('#sLocal','Guarapuava');P.ok(1500)
        ab=P.sheet();step('12. sem mapa: ✓ salva mesmo assim (ou diz por quê, sem travar calado)',not ab or bool(P.toast()),P.toast())
        if ab:P.close()
        P.pg.wait_for_timeout(2000);NET['down']=False;P.pg.evaluate("()=>window.dispatchEvent(new Event('online'))");P.pg.wait_for_timeout(800);P.idle()
        t=P.T();e=t['dias'][9]['paradas'][-1];step('12. mapa de volta: dia 10 recalculado (tem lugar e km)',bool(e.get('geo')) and kmdia(t)[9]>0,(e['local'],e.get('geo'),kmdia(t)[9]))
        # 12b. cidade fora do caminho (dia 9 vai para Bonito, ~200 km de desvio)
        antes=set(P.rules());dest(P,8,'Bonito',label='12b. dia 9 → Bonito (fora do caminho)')
        t=P.T();step('12b. dia 10 passou a sair de Bonito',t['dias'][9]['paradas'][0]['local'].split(' (')[0]=='Bonito',t['dias'][9]['paradas'][0]['local'])
        n=novos(P,antes);step('12b. sem erro novo',not n,n)
        # 12c. último dia: dormir numa cidade antes de casa e depois voltar para casa
        t=P.T();ul=len(t['dias'])-1;antes=set(P.rules())
        dest(P,ul,'Xanxerê',modo='seguir',label='12c. último dia → Xanxerê (não volta para casa)')
        t=P.T();step('12c. último dia termina em Xanxerê',t['dias'][ul]['paradas'][-1]['local'].startswith('Xanxerê'),t['dias'][ul]['paradas'][-1]['local'])
        dest(P,ul,modo='casa',label='12c. último dia volta para casa')
        t=P.T();step('12c. último dia termina em casa de novo',t['dias'][ul]['paradas'][-1]['tipo']=='chegada',t['dias'][ul]['paradas'][-1])
        n=novos(P,antes);step('12c. sem erro novo',not n,n)
        # 12d. apagar o hotel (nome e endereço) de um pernoite
        antes=set(P.rules());dest(P,1,hotel='',end='',label='12d. apagar nome e endereço do hotel do dia 2')
        t=P.T();e=t['dias'][1]['paradas'][-1];c2=e['local'].split(' (')[0]
        step('12d. pernoite fica na cidade (ponto perto dela)',near(e.get('geo'),c2,30) if c2 in C else bool(e.get('geo')),e.get('geo'))
        n=novos(P,antes);step('12d. sem erro novo',not n,n)
        # 12e. atração fora do caminho: desvio moderado aceita; desvio enorme recusa mostrando o porquê
        t=P.T();d=t['dias'][1];a=d['paradas'][0]['geo'];e=d['paradas'][-1]['geo'];A=(a['lat'],a['lon']);E=(e['lat'],e['lon']);D=hav(A,E)
        cand=sorted([c for c in C if 40<hav(A,C[c][:2])+hav(C[c][:2],E)-D<160],key=lambda c:hav(A,C[c][:2])+hav(C[c][:2],E)-D)
        step('12e. existe cidade para desvio moderado',bool(cand),(A,E))
        if cand:
            c=cand[0];antes=set(P.rules())
            P.plano(1);P.pg.locator('#app [data-act=addStop]').first.click();P.pg.wait_for_timeout(400);P.pg.locator('#sheet .chips button:has-text("Passeio")').first.click()
            ok=P.pick_place('#sLocal',c);P.ok(800);ab=P.sheet();step(f'12e. atração com desvio de {round(hav(A,C[c][:2])+hav(C[c][:2],E)-D)} km ({c}): ✓ salvou',ok and not ab,P.toast())
            if ab:P.close()
            P.idle();n=novos(P,antes);step('12e. sem erro novo',not n,n)
        P.plano(1);P.pg.locator('#app [data-act=addStop]').first.click();P.pg.wait_for_timeout(400);P.pg.locator('#sheet .chips button:has-text("Passeio")').first.click()
        P.pick_place('#sLocal','Porto Alegre');P.pg.wait_for_timeout(1500);P.ok(800)
        vis=P.pg.evaluate("()=>{const g=document.getElementById('geoConf');return !!g&&g.innerText.trim().length>0&&g.getBoundingClientRect().height>0}")
        step('12e. atração absurda (Porto Alegre no dia 2): recusa E mostra o porquê na janela',P.sheet() and vis,P.toast());P.close();P.idle()
        # 13. partir: o plano trava
        P.pg.goto(APPURL+'#diario');P.pg.wait_for_timeout(700);P.pg.evaluate("()=>{const b=document.querySelector('[data-act=startTrip],[data-act=start]');b&&b.click()}");P.pg.wait_for_timeout(600)
        if P.pg.locator('#rHod').count():P.pg.fill('#rHod','50000');P.ok(800)
        P.idle();t=P.T();step('13. viagem iniciada (plano travado)',t.get('status')=='andamento' and bool(t.get('lock')),(t.get('status'),bool(t.get('lock'))))
        k1=kmdia(t);P.pg.goto(APPURL+'#plano');P.pg.wait_for_timeout(500)
        b2=P.pg.locator('#app [data-act=dest][data-i="2"]')
        if b2.count():
            b2.first.click();P.pg.wait_for_timeout(500)
            if P.sheet() and P.pg.locator('#sLocal').count():
                P.pick_place('#sLocal','Maringá');P.ok(800);P.close()
        P.idle();t=P.T();step('13. depois de partir, o plano não muda',kmdia(t)==k1,(k1,kmdia(t)))
        step('sem erro de JavaScript em todo o planejamento',not P.err,P.err[:5])
        b.close()
    rep={'mapa':'real' if REAL else ('contra' if CONTRA else 'simples'),'seg':round(time.time()-T0),'falhas':FAIL,'passos':LOG}
    os.makedirs(OUTD,exist_ok=True);json.dump(rep,open(os.path.join(OUTD,'planejador.json'),'w'),ensure_ascii=False,indent=1)
    L=[f"# Planejador — mapa {rep['mapa']} · {rep['seg']} s · {len([x for x in LOG if x['ok']])}/{len(LOG)} ok",'']+[f"- {'ok' if x['ok'] else ('**FALHOU**' if x['grav']=='erro' else 'aviso')} {x['passo']}"+('' if x['ok'] else f" — {x['det']}") for x in LOG]
    open(os.path.join(OUTD,'planejador.md'),'w').write('\n'.join(L));print(f"{len([x for x in LOG if x['ok']])}/{len(LOG)} ok · {len(FAIL)} falhas")
main()
