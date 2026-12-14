# 0.9.48 (14/12, decisões depois da Formatura): nome do hotel no cartão, diferença do previsto no Diário,
# encerrar sem Cheguei (hora de agora e último hodômetro), qual refeição (plano e Cheguei), usar minha checklist,
# ritmo de viagem automático, resumo do que mudou com Desfazer
import sys,os,json,copy,re
H='/home/claude/viajo-repo/tests/bateria';sys.path.insert(0,H);__file__=H+'/robo.py'
sys.argv=['robo.py',os.environ.get('UXAPP','/home/claude/app/index.html'),'/home/claude/viajo-repo/tests/mapa/viagens.json','/tmp/v51','varredura','1']
src=open(__file__).read().replace('if __name__=="__main__":main()','');exec(compile(src,'robo','exec'))
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else x)))
CLK="{const T=new Date('%s').getTime(),f=Date.now,o=T-f();Date.now=()=>f()+o;const _D=Date;Date=class extends _D{constructor(...a){if(a.length)super(...a);else super(_D.now())}static now(){return _D.now()}}}"
def page(b,st,clock,h):
    pg=b.new_page(viewport={'width':390,'height':900});err=[];pg.on('pageerror',lambda e:err.append(str(e)[:200]));pg.route('**/*',mock)
    pg.add_init_script(CLK%clock);pg.goto(BLANK);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(st));pg.goto(APPURL+h);pg.wait_for_timeout(1500);return pg,err
def S_(pg):return json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))
def trip(pg,tid):return [x for x in S_(pg)['trips'] if x['id']==tid][0]
OKB='#sheet [data-act=sheetOk]'
def base():
    st=copy.deepcopy(B0);t=[x for x in st['trips'] if x['nome'].startswith('Formatura')][0];st['cur']=t['id'];return st,t
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);ERR=[]
    # 1. nome do hotel/casa no cartão do pernoite
    st,t=base();hp=[q for q in t['dias'][0]['paradas'] if q['tipo']=='hospedagem'][0];hp.setdefault('hosp',{})['nome']='Casa da Mãe';hp['hosp']['tipo']='amigos'
    pg,err=page(b,st,'2026-12-01T10:00:00-03:00','#plano');tx=pg.locator('#app').inner_text()
    ok('cartão do pernoite com o nome da casa','Casa da Mãe' in tx and re.search(r'Florianópolis[^\n]*·\s*Casa da Mãe',tx),tx[:600]);ERR+=err;pg.close()
    # 2. refeição: escolher Lanche no plano muda o previsto
    st,t=base();rf=[q for q in t['dias'][0]['paradas'] if q['tipo']=='refeicao'][0];rf['custoAuto']=True;rf['custo']=0
    pg,err=page(b,st,'2026-12-01T10:00:00-03:00','#plano')
    card=pg.locator(f'[data-act=editStop][data-id="{rf["id"]}"]').first;t0=card.inner_text()
    card.click();pg.wait_for_timeout(500);ok('ficha da refeição: "Qual refeição"',pg.locator('#sheet .chips[data-name=sRef]').count()==1)
    pg.locator('#sheet .chips[data-name=sRef] button[data-v=lanche]').click();pg.locator(OKB).first.click();pg.wait_for_timeout(900)
    tt=trip(pg,t['id']);q=[x for d in tt['dias'] for x in d['paradas'] if x['id']==rf['id']][0];t1=pg.locator(f'[data-act=editStop][data-id="{rf["id"]}"]').first.inner_text()
    ok('refeição salva como lanche',q.get('ref')=='lanche',q);ok('cartão mostra "lanche"','lanche' in t1.lower(),(t0,t1));ERR+=err;pg.close()
    # 3. Diário: diferença do previsto discreta; encerrar o dia sem Cheguei usa a hora de agora e o último hodômetro
    st,t=base();D=t['dias'];ps=D[0]['paradas'];t['status']='andamento';t['lock']={'ts':'2026-12-10T18:00','car':st.get('car',{}),'prm':{'preco':7,'galoes':0,'n':len(t['pessoas']),'margem':10}}
    ps[1]['hora']='22:45';ps[1]['tipo']='refeicao'
    t['regs']=[{'id':'a1','ts':'2026-12-10T18:10','tipo':'saida','pid':ps[0]['id'],'hod':1000,'start':True,'dia':0},{'id':'a2','ts':'2026-12-10T21:25','tipo':'chegada','pid':ps[1]['id'],'hod':1131},{'id':'a3','ts':'2026-12-10T21:28','tipo':'saida','pid':ps[1]['id'],'hod':1131},{'id':'g1','ts':'2026-12-10T23:50','tipo':'gasto','cat':'combustivel','valor':300,'litros':45,'hod':1300,'moeda':'BRL','por':0,'dia':0}]
    pg,err=page(b,st,'2026-12-11T00:20:00-03:00','#diario')
    d1=pg.locator('details.dday').nth(0)
    if not pg.evaluate("document.querySelector('details.dday').open"):d1.locator('summary').click();pg.wait_for_timeout(300)
    bx=d1.locator('.gbk').nth(1).inner_text();ok('Diário: "chegou 1h20 antes" ao lado de "ficou 3 min"','ficou 3 min' in bx and 'chegou 1h20 antes' in bx,bx)
    pg.locator('[data-act=fech]').first.click();pg.wait_for_timeout(600)
    ok('encerrar sem Cheguei: hora = agora (00:20), não a prevista',pg.input_value('#fTs').endswith('00:20'),pg.input_value('#fTs'))
    ok('encerrar sem Cheguei: hodômetro do último registro (1300)',pg.input_value('#fHod').replace('.','')=='1300',pg.input_value('#fHod'))
    ok('encerrar sem Cheguei: mostra "Último registro: 23:50"','Último registro: 23:50' in pg.locator('#sheet').inner_text());ERR+=err;pg.close()
    # 4. Cheguei na refeição: trocar jantar por lanche
    st2=copy.deepcopy(st);t2=[x for x in st2['trips'] if x['id']==t['id']][0];t2['regs']=t2['regs'][:1];p2=t2['dias'][0]['paradas'][1];p2['custoAuto']=True
    pg,err=page(b,st2,'2026-12-10T21:25:00-03:00','#diario')
    pg.evaluate("p=>{const b=document.createElement('button');b.dataset.act='regNext';b.dataset.k='chegada';b.dataset.pid=p;b.id='xx';document.getElementById('app').appendChild(b)}",p2['id']);pg.click('#xx');pg.wait_for_timeout(600)
    ok('Cheguei na refeição: "Qual refeição" com Almoço / Janta marcado',pg.locator('#sheet .chips[data-name=rRef] button.on').inner_text().strip()=='Almoço / Janta')
    pg.locator('#sheet .chips[data-name=rRef] button[data-v=lanche]').click();pg.locator('#rHod').fill('1131');pg.locator(OKB).first.click();pg.wait_for_timeout(800)
    q=[x for d in trip(pg,t['id'])['dias'] for x in d['paradas'] if x['id']==p2['id']][0];ok('Cheguei: plano travado não muda a refeição prevista (decisão 14/12)',q.get('ref')!='lanche',q);ERR+=err;pg.close()
    # 5. usar minha checklist (mantém o que estava marcado)
    st,t=base();st['ckModel']=[{'id':'m1','nome':'Minha','itens':[{'id':'i1','t':'Remédios'},{'id':'i2','t':'Drone'}]}]
    t['ck']={'grupos':[{'id':'g1','nome':'Velha','itens':[{'id':'x1','t':'Remédios','ok':True},{'id':'x2','t':'Barraca','ok':False}]}]}
    pg,err=page(b,st,'2026-12-01T10:00:00-03:00','#checklist')
    pg.locator('[data-act=ckUseModel]').click();pg.wait_for_timeout(400);pg.locator(OKB).first.click();pg.wait_for_timeout(600)
    ck=trip(pg,t['id'])['ck'];its={i['t']:i for g in ck['grupos'] for i in g['itens']}
    gn=[g['nome'] for g in ck['grupos']];ok('usar minha checklist: lista trocada e o grupo só da viagem fica',gn==['Minha','Velha'] and 'Drone' in its,gn);ok('usar minha checklist: "Remédios" continua marcado',its.get('Remédios',{}).get('ok') is True);ERR+=err;pg.close()
    # 6. ritmo automático: viagem concluída 15% mais rápida que o mapa
    st,t=base();t2=copy.deepcopy(t);t2['id']='done1';t2['nome']='Concluída';t2['status']='concluida';ps=t2['dias'][0]['paradas'];rg=[];tm=18*60
    import datetime as dt
    def ts(m):return (dt.datetime(2026,12,10)+dt.timedelta(minutes=m)).strftime('%Y-%m-%dT%H:%M')
    for i in range(1,len(ps)):
        m=+(ps[i].get('trecho') or {}).get('min',0)
        if m<15:continue
        rg.append({'id':'s%d'%i,'ts':ts(tm),'tipo':'saida','pid':ps[i-1]['id']});tm+=round(m*0.85);rg.append({'id':'c%d'%i,'ts':ts(tm),'tipo':'chegada','pid':ps[i]['id']});tm+=5
    t2['regs']=rg;st['trips'].append(t2)
    pg,err=page(b,st,'2026-12-01T10:00:00-03:00','#perfil');tx=pg.locator('#app').inner_text()
    ok('Perfil: "Seu ritmo: 15% mais rápido que o mapa"','Seu ritmo: 15% mais rápido que o mapa' in tx,re.findall(r'Seu ritmo[^\n]*',tx) or tx[-500:])
    hz=lambda:pg.evaluate("(()=>{const t=S.trips.find(x=>x.id===S.cur);return simulate(t).arr[t.dias[0].paradas[t.dias[0].paradas.length-1].id]})()") if pg.evaluate("typeof simulate")=='function' else None
    pg.goto(APPURL+'#plano');pg.wait_for_timeout(1200);a1=pg.locator('#app').inner_text()
    pg.goto(APPURL+'#perfil');pg.wait_for_timeout(800);pg.locator('.chips[data-name=pRit] button[data-v="0"]').click();pg.locator('[data-act=savePerfil]').click();pg.wait_for_timeout(600)
    ok('Perfil: desligar o ritmo fica salvo',S_(pg).get('ritmoOff') is True)
    pg.goto(APPURL+'#plano');pg.wait_for_timeout(1200);a2=pg.locator('#app').inner_text()
    ok('ritmo muda os horários previstos do plano (ligado × desligado)',a1!=a2);ERR+=err;pg.close()
    # 7. resumo do que mudou + Desfazer
    st,t=base();ps=t['dias'][0]['paradas'];q=ps[1]
    pg,err=page(b,st,'2026-12-01T10:00:00-03:00','#plano');km0=(q.get('trecho') or {}).get('km')
    pg.locator(f'[data-act=editStop][data-id="{q["id"]}"]').first.click();pg.wait_for_timeout(500)
    if pg.locator('#sKm').count():
        pg.evaluate("()=>{const e=document.getElementById('sKm');e.value='%s';e.dispatchEvent(new Event('input',{bubbles:true}))}"%(int(km0 or 100)+120))
    pg.locator(OKB).first.click();pg.wait_for_timeout(2500)
    ub=pg.locator('#undoBar.show');ok('resumo aparece com "Dia 1:" e Desfazer',ub.count()==1 and 'Dia 1' in ub.inner_text() and 'Desfazer' in ub.inner_text(),pg.locator('#undoBar').inner_text() if pg.locator('#undoBar').count() else 'sem barra')
    if ub.count():ub.locator('button').click();pg.wait_for_timeout(800)
    q2=[x for d in trip(pg,t['id'])['dias'] for x in d['paradas'] if x['id']==q['id']][0]
    ok('Desfazer volta o km do trecho',(q2.get('trecho') or {}).get('km')==km0,(km0,q2.get('trecho')));ERR+=err;pg.close()
    ok('sem erro JS',not ERR,ERR);b.close()
print('\n%d/%d'%(sum(1 for _,c in R if c),len(R)))
