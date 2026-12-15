# 15/12: PDF e planilha do relatório de abastecimentos (fixture Formatura concluída)
import sys,os,json,re,subprocess
H='/home/claude/viajo-repo/tests/bateria';sys.path.insert(0,H);__file__=H+'/robo.py'
sys.argv=['robo.py','/home/claude/app/index.html','/home/claude/viajo-repo/tests/mapa/viagens.json','/tmp/v61','varredura','1']
src=open(__file__).read().replace('if __name__=="__main__":main()','');exec(compile(src,'robo','exec'))
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else str(x)[:500])))
s=json.load(open('/home/claude/viajo-repo/tests/local/fixtures/formatura_concluida.json'))
os.makedirs('/tmp/v61',exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844},accept_downloads=True);pg.route('**/*',mock)
    err=[];pg.on('pageerror',lambda e:err.append(str(e)[:200]))
    pg.goto(BLANK);pg.evaluate("x=>localStorage.setItem('viajo.v1',x)",json.dumps(s));pg.goto(APPURL+'#resultado');pg.wait_for_timeout(2000)
    tx=pg.inner_text('#app');i=tx.lower().find('abastecimentos')
    ok('Resultado: card Abastecimentos',i>=0 and 'Consumo médio' in tx[i:i+3000],tx[i:i+400])
    pg.locator('#app .tb').first.screenshot(path='/tmp/v61/card.png')
    with pg.expect_download(timeout=30000) as d:pg.locator('[data-act=pdfRel]').first.click()
    d.value.save_as('/tmp/v61/r.pdf');pt=subprocess.run(['pdftotext','-layout','/tmp/v61/r.pdf','-'],capture_output=True,text=True).stdout
    j=pt.find('Abastecimentos')
    ok('PDF: seção Abastecimentos antes dos registros',j>=0 and j<pt.find('Registros do Diário'),pt[:300])
    ok('PDF: hodômetro, litros e total',re.search(r'\d{2,3}\.\d{3}',pt[j:j+2500]) and 'Total' in pt[j:j+2500],pt[j:j+800])
    print(pt[j:j+1500])
    ok('sem erros',not err,err)
    b.close()
print(f"{sum(c for _,c in R)}/{len(R)}"+(' ok' if all(c for _,c in R) else ''))
