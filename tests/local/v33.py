# checklist: não se aplica (item e grupo), conta, linha no cartão da tela inicial, Nova viagem copiando, desmarcar tudo
import json, datetime, copy
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
U='file:///home/claude/app/index.html'
s=json.load(open('/home/claude/viajo-repo/tests/local/v33_estado.json'))
hoje=datetime.date.today()
def em(dias):
    x=copy.deepcopy(s);t=x['trips'][0];ini=hoje+datetime.timedelta(days=dias)
    t['inicio']=ini.isoformat();t['fim']=(ini+datetime.timedelta(days=2)).isoformat()
    for k,d in enumerate(t['dias']):d['data']=(ini+datetime.timedelta(days=k)).isoformat()
    return x
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':900});e=[];pg.on('pageerror',lambda x:e.append(str(x)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    W=lambda ms=350:pg.wait_for_timeout(ms);st=lambda:json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))
    def load(x,h):
        pg.goto(U);pg.evaluate("v=>localStorage.setItem('viajo.v1',v)",json.dumps(x));pg.goto(U+'#'+h);pg.reload();W(500)
    load(em(5),'viagens')
    ok('cartão mostra a checklist perto da saída','Checklist · 12 de 18' in pg.inner_text('#app') and 'sai em 5 dias' in pg.inner_text('#app'),pg.inner_text('#app')[:300])
    pg.click('[data-act=ckGo]');W()
    ok('linha do cartão abre a checklist',pg.evaluate("location.hash")=='#checklist' and '12 de 18' in pg.inner_text('#app'))
    ok('não se aplica fica no fim do grupo','Não se aplica (1)' in pg.inner_text('#app'))
    ok('grupo inteiro aparece fechado',pg.inner_text('#app').count('não se aplica nesta viagem')==2)
    ok('sem azul na checklist','var(--bl)' not in pg.inner_html('#app'))
    pg.locator('.cki [data-act=ckNa]').first.click();W()
    t=st()['trips'][0];n=sum(1 for g in t['ck']['grupos'] for i in g['itens'] if i.get('na'))
    ok('– tira o item da conta','de 17' in pg.inner_text('#app') and n==9,n)
    pg.evaluate("()=>[...document.querySelectorAll('[data-act=ckNaG]')].find(x=>x.textContent.includes('Voltar')).click()");W()
    ok('Voltar traz o grupo de volta','de 21' in pg.inner_text('#app'),pg.inner_text('#app')[:200])
    pg.click('[data-act=ckClear]');W();pg.click('#sheet [data-act=sheetOk]');W()
    t=st()['trips'][0];oks=sum(1 for g in t['ck']['grupos'] for i in g['itens'] if i.get('ok'));nas=sum(1 for g in t['ck']['grupos'] for i in g['itens'] if i.get('na'))
    ok('desmarcar tudo mantém o não se aplica',oks==0 and nas==5,(oks,nas))
    load(em(30),'viagens');ok('um mês antes já mostra','sai em 30 dias' in pg.inner_text('#app'))
    load(em(31),'viagens')
    ok('mais de um mês antes o cartão não mostra a checklist','Checklist ·' not in pg.inner_text('#app'))
    # Nova viagem igual à anterior
    load(em(5),'viagens');pg.click('[data-act=newTrip]');W()
    opts=pg.evaluate("()=>[...document.querySelectorAll('#nCk option')].map(o=>o.textContent)")
    ok('Nova viagem oferece copiar a checklist','Igual à de Rumo ao Sul' in opts,opts)
    pg.select_option('#nCk',label='Igual à de Rumo ao Sul');pg.fill('#nNome','Teste copia');pg.click('#sheet [data-act=sheetOk]');W(600)
    x=st();nt=[t for t in x['trips'] if t['nome']=='Teste copia'][0]
    G=nt.get('ck',{}).get('grupos',[]);
    ok('cópia traz os grupos e o não se aplica, sem ✓',len(G)==5 and sum(1 for g in G for i in g['itens'] if i.get('na'))==8 and not any(i.get('ok') for g in G for i in g['itens']))
    ok('sem erros de JS',not e,e)
    b.close()
for n,c,x in R:print(('ok  ' if c else 'FALHOU ')+n+('' if c else '  '+str(x)[:300]))
print(f"{sum(c for _,c,_ in R)}/{len(R)} ok")
