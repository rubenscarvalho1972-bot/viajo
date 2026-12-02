from playwright.sync_api import sync_playwright
import json
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
bk=json.load(open('/home/claude/viajo-backup-expedicao-pantanal-2027-v095.json'))
U='file:///home/claude/app/index.html'
MOCK="""window.Capacitor={isNativePlatform:()=>true,getPlatform:()=>'android',nativePromise:(pl,m,o)=>{if(pl==='Filesystem')return Promise.resolve({uri:'file:///cache/x.json'});if(pl==='Share'){const mode=localStorage.getItem('shareMode');if(mode==='hang')return new Promise(()=>{});if(mode==='cancel'||mode==='cancelSim')return Promise.reject(new Error('Share canceled'));if(mode==='erro')return Promise.reject(new Error('boom'));return Promise.resolve({})}return Promise.reject(new Error('x'))}};"""
banner=lambda pg:'backup' in pg.inner_text('#app').lower().split('planejando')[0]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for mode in ['ok','hang','cancel','cancelSim','erro']:
        ctx=b.new_context(viewport={'width':390,'height':844});ctx.add_init_script(MOCK);pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
        pg.goto(U);pg.evaluate("x=>{localStorage.setItem('viajo.v1',x)}",json.dumps(bk['dados']));pg.evaluate(f"localStorage.setItem('shareMode','{mode}')");pg.reload();pg.wait_for_timeout(300)
        ok(f'[{mode}] aviso aparece sem backup',banner(pg))
        pg.click('#app [data-act=bkSave]');pg.wait_for_timeout(500)
        if mode in('cancel','cancelSim','erro'):
            ok(f'[{mode}] pergunta "O arquivo foi salvo?"','O arquivo foi salvo?' in pg.inner_text('#sheet') and pg.is_visible('#ov.show'))
            ok(f'[{mode}] enquanto não responde, aviso continua',banner(pg))
            if mode=='cancelSim':pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(300);ok('[cancelSim] Sim: aviso some',not banner(pg))
            else:pg.click('#sheet [data-act=close]');pg.wait_for_timeout(300);ok(f'[{mode}] Não: aviso continua',banner(pg))
        else:ok(f'[{mode}] aviso some na hora',not banner(pg))
        pg.reload();pg.wait_for_timeout(300)  # app fechado pelo Android e aberto de novo
        if mode in('ok','hang','cancelSim'):ok(f'[{mode}] aviso não volta ao reabrir o app',not banner(pg))
        else:ok(f'[{mode}] aviso continua ao reabrir',banner(pg))
        ok(f'[{mode}] sem erros',not errs,errs);ctx.close()
    # restaurar backup conta como backup feito
    ctx=b.new_context(viewport={'width':390,'height':844});pg=ctx.new_page();pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto(U);pg.wait_for_timeout(300);pg.evaluate("t=>{const r=parseBackup?null:null}",None)
    pg.click('[data-act=backup] >> nth=0');pg.wait_for_timeout(300)
    pg.locator('#sheet summary').first.click();pg.fill('#bkIn',json.dumps(bk));pg.click('[data-act=bkPaste]');pg.wait_for_timeout(300);pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(400)
    pg.goto(U+'#viagens');pg.wait_for_timeout(300);ok('restaurar backup não mostra "ainda não fez backup"',not banner(pg),pg.inner_text('#app')[:200])
    # mais de 7 dias volta a avisar
    pg.evaluate("()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));S.lastBk='2026-11-01T10:00';localStorage.setItem('viajo.v1',JSON.stringify(S))}");pg.reload();pg.wait_for_timeout(300)
    ok('backup antigo (mais de 7 dias) avisa com a idade','Último backup há' in pg.inner_text('#app'))
    b.close()
f=[x for x in R if not x[1]];print(f'{len(R)-len(f)}/{len(R)} ok')
for x in f:print('FALHOU',x[0],'->',str(x[2])[:300])
