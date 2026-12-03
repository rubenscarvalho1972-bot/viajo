from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page()
    U='file:///home/claude/app/index.html';pg.goto(U);pg.wait_for_timeout(200)
    pg.click('[data-act=sample]');pg.wait_for_timeout(300)
    pg.evaluate("""()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const b=S.trips[0];const mk=(n,st,i)=>Object.assign(JSON.parse(JSON.stringify(b)),{id:n,nome:n,status:st,inicio:i,fim:i,exemplo:false});
    S.trips=[mk('P-ago','plano','2027-08-01'),mk('C-2025','concluida','2025-05-01'),mk('P-jul','plano','2027-07-13'),mk('A','andamento','2026-11-20'),mk('C-2026','concluida','2026-02-01')];localStorage.setItem('viajo.v1',JSON.stringify(S))}""")
    pg.goto(U+'#viagens');pg.reload();pg.wait_for_timeout(500)
    o=pg.evaluate("()=>[...document.querySelectorAll('#app .ttl')].map(e=>e.textContent)")
    ok=o==['A','P-jul','P-ago','C-2026','C-2025']
    print('1/1 ok' if ok else 'FALHOU: ordem das viagens -> '+str(o))
    b.close()
