# Trocar o destino do dia: aviso "No mapa" / "Não está no mapa" e o dia todo refeito sozinho
import sys,json;sys.path.insert(0,'/home/claude/viajo-repo/tests/local/edicao')
from h import *
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
G=json.load(open('/home/claude/viajo-repo/tests/local/v37_gringo.json'))['dados'];G['cur']='p4gq36i3'
def openDest(pg):pg.locator('#app [data-act=dest]').first.click();pg.wait_for_timeout(600)
def waitToast(pg,keys,n=200):
    for _ in range(n):
        t=pg.inner_text('#toast')
        if any(k in t for k in keys):return t
        pg.wait_for_timeout(200)
    return pg.inner_text('#toast')
with sync_playwright() as p:
    h=H(p,[]);pg=h.pg;T=lambda i=0:h.trip()['dias'][i]['paradas']
    h.load(G);pg.evaluate("()=>{window.__T=[];new MutationObserver(()=>{const t=document.getElementById('toast').innerText;if(t&&window.__T[window.__T.length-1]!==t)window.__T.push(t)}).observe(document.getElementById('toast'),{childList:true,subtree:true,characterData:true})}");openDest(pg)
    ok('janela de destino mostra que a cidade está no mapa','No mapa' in pg.inner_text('#dGeoSt'),pg.inner_text('#dGeoSt'))
    ok('endereço do pernoite tem rótulo próprio','Endereço (opcional)' in pg.inner_html('#sheet'))
    pg.fill('#sLocal','Lages');pg.wait_for_timeout(1500)
    ok('digitou sem escolher: pede para tocar numa sugestão','sugestões' in pg.inner_text('#dGeoSt'),pg.inner_text('#dGeoSt'))
    pg.locator('#sheet [data-act=geoPick]').first.click();pg.wait_for_timeout(300)
    ok('escolheu: No mapa: Lages','No mapa' in pg.inner_text('#dGeoSt') and 'Lages' in pg.inner_text('#dGeoSt'),pg.inner_text('#dGeoSt'))
    pg.locator('#sheet [data-act=sheetOk]').click();pg.wait_for_timeout(500)
    for _ in range(6):
        if not pg.locator('#ov.show').count():break
        if pg.locator('#dCascBox button[data-v=leva]').count() and not pg.locator('#dCascBox button.on').count():pg.locator('#dCascBox button[data-v=leva]').click()
        pg.locator('#sheet [data-act=sheetOk]').click();pg.wait_for_timeout(500)
    tt=waitToast(pg,['refeito','Não consegui','Não achei']);h.idle(60000)
    TT=pg.evaluate('()=>window.__T||[]');ok('ao salvar, o dia é refeito sozinho',any('Dia 1 refeito para' in x for x in TT),TT)
    ps=T();ok('dia termina em Lages e nada passa de Lages',ps[-1]['local'].startswith('Lages') and all(q['geo']['lon']<-50.2 for q in ps[:-1] if q.get('geo')),[(q['local'][:20],q.get('geo') and round(q['geo']['lon'],2)) for q in ps])
    ok('trechos do dia calculados',not any((q.get('trecho') or {}).get('conf') for q in ps),[(q['local'][:15],q['trecho']) for q in ps])
    ok('dia 2 sai de Lages',T(1)[0]['local'].startswith('Lages'),T(1)[0]['local'])
    ok('sem problema no verificador',not [x for x in h.coer() if x[0]=='Formatura'],h.coer())
    # cidade que não existe
    h.load(G);openDest(pg);pg.fill('#sLocal','Xyzópolis');pg.wait_for_timeout(3500)
    ok('cidade inexistente: Não está no mapa','Não está no mapa' in pg.inner_text('#dGeoSt'),pg.inner_text('#dGeoSt'))
    pg.locator('#sheet [data-act=sheetOk]').click();pg.wait_for_timeout(500)
    for _ in range(6):
        if not pg.locator('#ov.show').count():break
        if pg.locator('#dCascBox button[data-v=leva]').count() and not pg.locator('#dCascBox button.on').count():pg.locator('#dCascBox button[data-v=leva]').click()
        pg.locator('#sheet [data-act=sheetOk]').click();pg.wait_for_timeout(500)
    tt=waitToast(pg,['refeito','Não consegui','Não achei']);h.idle(60000);pg.wait_for_timeout(500)
    ok('aviso diz qual lugar não foi achado','Não achei' in tt,tt)
    ok('cartão do destino: sem lugar no mapa','sem lugar no mapa' in pg.inner_text('#app'))
    ok('sem erros de JS',not h.err,h.err)
    h.b.close()
for n,c,x in R:print(('ok ' if c else 'FALHOU'),n,'' if c else str(x)[:400])
print(f"{sum(c for _,c,_ in R)}/{len(R)} ok")
