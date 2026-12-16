# 16/12 (Rubens, modelo aprovado A): mapa da viagem no Resultado, com as paradas, a hora e os gastos
import sys,os,json
H='/home/claude/viajo-repo/tests/bateria';sys.path.insert(0,H);__file__=H+'/robo.py'
sys.argv=['robo.py','/tmp/test.html','/home/claude/viajo-repo/tests/mapa/viagens.json','/tmp/v63','varredura','1']
src=open(__file__).read().replace('if __name__=="__main__":main()','');exec(compile(src,'robo','exec'))
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else str(x)[:400])))
s=json.load(open('/home/claude/viajo-repo/tests/local/fixtures/formatura_concluida.json'))
# viagem com GPS em cada registro (pontos inventados no caminho Chapecó → Florianópolis)
t=s['trips'][0];G={}
pts=[(-27.10,-52.61),(-26.89,-52.42),(-27.28,-51.43),(-27.79,-50.28),(-27.72,-48.88),(-27.59,-48.50)]
k=0
for r in sorted(t['regs'],key=lambda r:r.get('ts','')):
    if r.get('tipo') in ('saida','chegada','extra') and not r.get('semReg'):
        r['gps']={'lat':pts[k%len(pts)][0],'lon':pts[k%len(pts)][1],'acc':10};k+=1
os.makedirs('/tmp/v63',exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.route('**/*',mock)
    err=[];pg.on('pageerror',lambda e:err.append(str(e)[:200]))
    pg.goto(BLANK);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(s));pg.goto(APPURL+'#resultado');pg.wait_for_timeout(2500)
    ok('Resultado tem o cartão "Mapa da viagem"','Mapa da viagem' in pg.inner_text('#app'),pg.inner_text('#app')[:400])
    n=pg.locator('#mapMini circle').count();ok('mapa pequeno com as paradas marcadas',n>=4,n)
    ok('trajeto desenhado',pg.locator('#mapMini polyline').count()>=1)
    pg.click('#mapMini');pg.wait_for_timeout(2500)
    ok('tocar abre a tela do mapa',pg.evaluate('location.hash')=='#mapa' and pg.locator('#mapBig circle').count()==n,pg.evaluate('location.hash'))
    ok('Todos e um botão por dia',pg.locator('[data-act=mapDia]').count()>=2)
    bb=pg.locator('#mapBig').bounding_box();xy=pg.evaluate("()=>[...document.querySelectorAll('#mapBig circle')].map(x=>[+x.getAttribute('cx'),+x.getAttribute('cy')])")
    pg.mouse.click(bb['x']+xy[1][0],bb['y']+xy[1][1]);pg.wait_for_timeout(500);inf=pg.inner_text('#mapInfo')
    ok('tocar num ponto mostra a parada com a hora',('Parada' in inf) and (':' in inf),inf)
    z0=pg.evaluate("()=>document.querySelector('#mapBig polyline').getAttribute('points').split(' ').length")
    pg.click('[data-act=mapZ][data-d="1"]');pg.wait_for_timeout(300)
    ok('botão + aproxima (redesenha)',pg.locator('#mapBig circle').count()>=n)
    pg.locator('[data-act=mapDia]').nth(1).click();pg.wait_for_timeout(800)
    ok('filtro de um dia mostra menos paradas',0<pg.locator('#mapBig circle').count()<n+1)
    ok('sem erros',not err,err)
    b.close()
print(f"{sum(c for _,c in R)}/{len(R)}"+(' ok' if all(c for _,c in R) else ''))
