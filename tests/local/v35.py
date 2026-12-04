# lista padrão nova (0.9.31) e troca automática da lista antiga que nunca foi editada
import json
from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
U='file:///home/claude/app/index.html'
OLD=[['Documentos',['CNH','Documento do carro (CRLV)','RG ou documento com foto','Cartões e algum dinheiro','Reservas de hospedagem','Seguro e assistência 24 h (telefone anotado)']],['Carro',['Revisão em dia','Pneus calibrados e estepe','Óleo e água do radiador','Triângulo, macaco e chave de roda','Luzes e palhetas','Tag de pedágio']],['Bagagem',['Roupas','Remédios de uso contínuo','Kit de primeiros socorros','Carregadores e cabos','Higiene pessoal','Óculos de sol e protetor','Água e lanches para a estrada']]]
mk=lambda G:[{'id':f'g{k}','nome':n,'itens':[{'id':f'i{k}_{j}','t':t} for j,t in enumerate(it)]} for k,(n,it) in enumerate(G)]
base={'v':1,'trips':[],'car':{'modelo':'X','comb':'Flex','tanque':50,'kml':{'estrada':12,'terra':9,'offroad':7,'trilha':5}}}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':900});e=[];pg.on('pageerror',lambda x:e.append(str(x)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    def run(m):
        x=dict(base);x['ckModel']=m;pg.goto(U);pg.evaluate("v=>localStorage.setItem('viajo.v1',v)",json.dumps(x));pg.goto(U+'#minhack');pg.reload();pg.wait_for_timeout(500)
        pg.fill('#ckNewG','Z');pg.click('[data-act=ckAddG]');pg.wait_for_timeout(300)  # força salvar
        x=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));x['ckModel']=[g for g in x['ckModel'] if g['nome']!='Z'];return x
    s=run(mk(OLD));G=[g['nome'] for g in s.get('ckModel') or []]
    ok('lista antiga sem edição vira a nova',G[:2]==['Documentos','Documentos – Offline'] and len(G)==12,G)
    ok('nova lista com 114 itens',sum(len(g['itens']) for g in s['ckModel'])==114)
    ok('nomes do carro padronizados','Carro – Revisão' in G and 'Carro – Equipamentos' in G,G)
    ed=json.loads(json.dumps(OLD));ed[0][1].append('Passaporte do Rubens')
    s=run(mk(ed));ok('lista editada não é trocada',s['ckModel'][0]['itens'][-1]['t']=='Passaporte do Rubens' and len(s['ckModel'])==3)
    s=run(None);ok('sem lista guardada usa a nova',len(s.get('ckModel') or [])==12,len(s.get('ckModel') or []))
    # botão "Usar a lista padrão do Viajô" com uma lista antiga diferente (ex.: de versão anterior)
    ed2=json.loads(json.dumps(OLD));ed2[2][1][0]='Roupas para todos os dias'
    x=dict(base);x['ckModel']=mk(ed2);pg.goto(U);pg.evaluate("v=>localStorage.setItem('viajo.v1',v)",json.dumps(x));pg.goto(U+'#minhack');pg.reload();pg.wait_for_timeout(500)
    ok('lista diferente da padrão não é trocada sozinha',pg.locator('#ckList > [data-dk=grp]').count()==3)
    ok('apagar usa lixeira, não "–"',pg.locator('[data-act=ckDelI] svg').count()>0 and 'var(--rd)' in pg.locator('[data-act=ckDelI]').first.get_attribute('style'))
    pg.click('[data-act=ckReset]');pg.wait_for_timeout(300);ok('pede confirmação','perde' in pg.inner_text('#sheet'))
    pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(400)
    m=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))['ckModel']
    ok('volta para a lista padrão nova',len(m)==12 and m[1]['nome']=='Documentos – Offline' and pg.locator('#ckList > [data-dk=grp]').count()==12)
    ok('sem erros de JS',not e,e)
    b.close()
for n,c,x in R:print(('ok  ' if c else 'FALHOU ')+n+('' if c else '  '+str(x)[:300]))
print(f"{sum(c for _,c,_ in R)}/{len(R)} ok")
