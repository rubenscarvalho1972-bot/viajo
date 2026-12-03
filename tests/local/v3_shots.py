from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':1300});pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
    U='file:///home/claude/app/index.html'
    pg.goto(U);pg.wait_for_timeout(200);pg.click('[data-act=sample]');pg.wait_for_timeout(300)
    pg.evaluate("()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips[0];delete t.lock;t.status='plano';t.regs=[];t.fech={};localStorage.setItem('viajo.v1',JSON.stringify(S))}")
    pg.goto(U+'#diario');pg.reload();pg.wait_for_timeout(300);pg.screenshot(path='/tmp/s3_diario_plano.png')
    pg.click('[data-act=startTrip]');pg.wait_for_timeout(300);pg.locator('#sheet').screenshot(path='/tmp/s3_start.png')
    pg.fill('#rHod','48000');pg.click('[data-act=sheetOk]');pg.wait_for_timeout(400)
    pg.click('[data-act=reg][data-k=abastecer]');pg.wait_for_timeout(300);pg.locator('#sheet').screenshot(path='/tmp/s3_fuel.png')
    b.close()
