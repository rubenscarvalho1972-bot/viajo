from playwright.sync_api import sync_playwright
import json
R=[]
def ok(n,c,i=''):R.append((n,bool(c),i))
old=open('/mnt/user-data/uploads/aa78ab2a-attachment.txt').read().strip()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':844},accept_downloads=True);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
    U='file:///home/claude/app/index.html';W=lambda ms=250:pg.wait_for_timeout(ms)
    pg.goto(U);W()
    # restaurar backup antigo (código colado, formato antigo) pela tela vazia
    pg.click('#app .empty [data-act=backup]');W()
    pg.click('#sheet details summary');pg.fill('#bkIn',old[:3000]);pg.click('[data-act=bkPaste]');W()
    ok('código cortado é recusado com aviso','cortado' in pg.inner_text('#toast'),pg.inner_text('#toast'))
    pg.fill('#bkIn',old);pg.click('[data-act=bkPaste]');W();pg.click('[data-act=sheetOk]');W(400)
    s=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));ok('backup antigo (código) restaura',s['trips'][0]['nome']=='Pantanal 2027')
    # salvar em arquivo
    pg.click('[data-act=backup]');W()
    with pg.expect_download() as dl:pg.click('#sheet [data-act=bkSave]')
    f=dl.value;path=f.path();txt=open(path,encoding='utf-8').read();j=json.loads(txt)
    ok('arquivo de backup .json com cabeçalho',f.suggested_filename.startswith('viajo-backup-') and f.suggested_filename.endswith('.json') and j['app']=='Viajô' and j['versao']=='0.9.23' and j['viagens']==1,f.suggested_filename)
    ok('backup sem cache de rotas','rcache' not in j['dados'])
    pg.click('[data-act=close]');W()
    # apagar tudo e restaurar pelo arquivo
    pg.evaluate("localStorage.clear()");pg.reload();W(300)
    pg.click('#app .empty [data-act=backup]');W()
    pg.set_input_files('#bkFile',path);W(400)
    ok('escolher arquivo pede confirmação','Restaurar' in pg.inner_text('#sheet'))
    pg.click('[data-act=sheetOk]');W(400)
    s=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));ok('restaurar pelo arquivo',s['trips'][0]['nome']=='Pantanal 2027' and s['casa'].startswith('Rua das Acácias'))
    ok('aviso com resumo',('Backup restaurado' in pg.inner_text('#toast')))
    # arquivo errado
    open('/tmp/lixo.txt','w').write('{"oi":1}')
    pg.click('[data-act=backup]');W();pg.set_input_files('#bkFile','/tmp/lixo.txt');W(300)
    ok('arquivo que não é backup é recusado','não é um backup' in pg.inner_text('#toast'),pg.inner_text('#toast'))
    pg.click('[data-act=close]');W()
    # csv agora visível
    pg.goto(U+'#resultado');W();ok('CSV visível',pg.locator('[data-act=xls][data-f=csv]').count()==3)
    ok('sem erros',not errs,errs)
    b.close()
fails=[r for r in R if not r[1]]
print(f'{len(R)-len(fails)}/{len(R)} ok')
for f in fails:print('FALHOU:',f[0],'->',str(f[2])[:300])
