from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
    U='file:///home/claude/app/index.html'
    pg.goto(U);pg.wait_for_timeout(200);pg.click('[data-act=sample]');pg.wait_for_timeout(300)
    for h in ['viagens','plano','roteiro','diario','resultado','config']:
        pg.goto(U+'#'+h);pg.wait_for_timeout(300);pg.screenshot(path=f'/tmp/s_{h}.png',full_page=True)
    # planning trip (unlocked) with dest sheet
    pg.evaluate("()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips[0];delete t.lock;t.status='plano';t.regs=[];t.fech={};localStorage.setItem('viajo.v1',JSON.stringify(S))}")
    pg.goto(U+'#plano');pg.reload();pg.wait_for_timeout(300);pg.click('[data-act=day][data-i="1"]');pg.wait_for_timeout(200)
    pg.click('#app details summary >> text=Custos do dia');pg.screenshot(path='/tmp/s_plano_open.png',full_page=True)
    pg.click('#app [data-act=dest]');pg.wait_for_timeout(300);pg.evaluate("document.querySelector('#sheet').style.maxHeight='none'");pg.screenshot(path='/tmp/s_dest.png',full_page=True)
    print(errs)
    b.close()
