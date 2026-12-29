from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':1700});pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
    U='file:///home/claude/app/index.html'
    pg.goto(U);pg.wait_for_timeout(200);pg.click('[data-act=sample]');pg.wait_for_timeout(300)
    pg.evaluate("()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips[0];delete t.lock;t.status='plano';t.regs=[];t.fech={};localStorage.setItem('viajo.v1',JSON.stringify(S))}")
    pg.goto(U+'#roteiro');pg.reload();pg.wait_for_timeout(300)
    pg.click('#app [data-act=dest][data-i="2"]');pg.wait_for_timeout(300)
    pg.locator('#sheet').screenshot(path='/tmp/s_sheet3.png')
    b.close()
