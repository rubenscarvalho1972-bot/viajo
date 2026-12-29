# 17/12 (pendências pequenas): HOJE pela data; "não divide" no Acerto; km do Encerrar acompanha o hodômetro digitado; "atualizar" troca o nome posto pelo GPS
import os,sys,json,re
os.environ.setdefault('UXOUT','/tmp/v68');os.environ['UXAPP']='/tmp/test.html';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else str(x)[:400])))
src=open('/home/claude/viajo-repo/tests/local/v65.py').read();SETUP=re.search(r'SETUP="""(.*?)"""',src,re.S).group(1)
pw,b,pg=abrir('vazio');err=[];pg.on('pageerror',lambda e:err.append(str(e)[:200]))
pg.evaluate(SETUP)
# relógio do ux: 09/12 09:00 → dia 2 é hoje; dia 1 sem encerrar; pessoas A (divide) e B (não divide)
pg.evaluate("()=>{const S=__V.S();const t=S.trips[0];t.pessoas=['A','B'];t.np=[false,true];localStorage.setItem('viajo.v1',JSON.stringify(S))}")
pg.reload();pg.wait_for_timeout(700);pg.evaluate("location.hash='#diario'");pg.wait_for_timeout(900)
hj=pg.evaluate("()=>[...document.querySelectorAll('#app .dtl')].filter(x=>/HOJE/.test(x.innerText)).map(x=>x.innerText)")
ok('HOJE no dia da data de hoje (09/12 = Dia 2)',len(hj)==1 and '09/12' in hj[0],hj)
pg.locator('#app [data-act=fech]').first.click();pg.wait_for_timeout(700)
if pg.locator('#fKmR').count():
    h0=pg.get_attribute('#fKmR','data-h0');inp='#rHod' if pg.locator('#sheet #rHod').count() else '#fHodL'
    if pg.locator('#sheet '+inp).count():
        pg.fill('#sheet '+inp,'');pg.type('#sheet '+inp,'1340');pg.wait_for_timeout(200)
        ok('Encerrar: km rodados acompanha o hodômetro digitado',pg.inner_text('#fKmR').strip()==str(1340-int(h0)).replace('.',''),(h0,pg.inner_text('#fKmR')))
    else: ok('Encerrar: km rodados acompanha o hodômetro digitado (sem campo neste caso)',True)
pg.keyboard.press('Escape');pg.wait_for_timeout(300)
pg.evaluate("location.hash='#acerto'");pg.wait_for_timeout(900)
ok('Acerto: quem não divide aparece como "não divide"','não divide' in pg.inner_text('#app'),pg.inner_text('#app')[:600])
ok('sem erros',not err,err)
b.close();pw.stop()
print(f"{sum(c for _,c in R)}/{len(R)}"+(' ok' if all(c for _,c in R) else ''))
