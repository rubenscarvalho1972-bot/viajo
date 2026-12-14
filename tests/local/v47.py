# Relatório em PDF, Powered by Carvalhos na Estrada, horários previstos calculados (10/12)
import sys,os,json,re,subprocess
H='/home/claude/viajo-repo/tests/bateria';sys.path.insert(0,H);__file__=H+'/robo.py'
sys.argv=['robo.py','/home/claude/app/index.html','/home/claude/viajo-repo/tests/mapa/viagens.json','/tmp/v47','varredura','1']
src=open(__file__).read().replace('if __name__=="__main__":main()','');exec(compile(src,'robo','exec'))
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else x)))
FIX='/home/claude/viajo-repo/tests/local/fixtures/formatura_concluida.json'
s=json.load(open(FIX))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844},accept_downloads=True);pg.route('**/*',mock)
    err=[];pg.on('pageerror',lambda e:err.append(str(e)[:200]))
    pg.goto(BLANK);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(s));pg.goto(APPURL+'#resultado');pg.wait_for_timeout(2000)
    ok('botão Relatório em PDF visível no Resultado',pg.locator('[data-act=pdfRel]').first.is_visible())
    with pg.expect_download(timeout=30000) as d:pg.locator('[data-act=pdfRel]').first.click()
    d.value.save_as('/tmp/v47/r.pdf');tx=subprocess.run(['pdftotext','-layout','/tmp/v47/r.pdf','-'],capture_output=True,text=True).stdout
    np_=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo','/tmp/v47/r.pdf'],capture_output=True,text=True).stdout).group(1))
    ok('PDF gerado com várias páginas',np_>=4,np_)
    for k in ['VIAJÔ','Formatura','Resumo','Por categoria','Gasto acumulado','Dia a dia','Detalhe de cada dia','Por trecho','Horários nas paradas','Paradas não planejadas','Acerto','Quem paga a quem','Registros do Diário','Powered by Carvalhos na Estrada','youtube.com/@carvalhosnaestrada',f'pág. 1/{np_}']:
        ok('PDF tem "'+k+'"',k in tx)
    ok('PDF: página Ritmo de viagem com km/h por trecho','Ritmo de viagem' in tx and 'Mais rápido' in tx and 'km/h' in tx)
    ok('PDF: total real e previsto','R$ 2.003' in tx and 'R$ 1.681' in tx)
    ok('PDF: horários do dia 1 (Gringo, Curitibanos, pernoite) com previsto e real',all(x in tx for x in ['21:12','21:20','00:45','00:35','04:30','04:40']))
    imgs=subprocess.run(['pdfimages','-list','/tmp/v47/r.pdf'],capture_output=True,text=True).stdout
    ok('PDF: logo do canal em todas as páginas',imgs.count('jpeg')>=np_,imgs[-300:])
    ok('tela: horários nas paradas mostra o dia 1 inteiro','Restaurante do Gringo' in pg.evaluate("()=>{document.querySelectorAll('#app details').forEach(d=>d.open=true);return document.getElementById('app').innerText}"))
    pg.goto(APPURL+'#viagens');pg.wait_for_timeout(1200)
    a=pg.locator('a[href*="youtube.com/@carvalhosnaestrada"]')
    ok('Viagens: Powered by com link do canal',a.count()>=1 and 'Powered by' in pg.inner_text('#app'))
    ok('Viagens: logo do canal carregou',pg.evaluate("()=>{const i=document.querySelector('img[src*=\"cne_app\"]');return !!i&&i.complete&&i.naturalWidth>100}"))
    pg.goto(APPURL+'#acerto');pg.wait_for_timeout(1200)
    ok('WhatsApp: linha Powered by + link','Powered by Carvalhos na Estrada' in pg.inner_text('#app'))
    ok('sem erro de JavaScript',not err,err)
    b.close()
n=sum(1 for _,c in R if c);print(f'{n}/{len(R)} ok')
