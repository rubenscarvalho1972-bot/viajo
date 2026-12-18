from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page()
    pg.goto('file:///tmp/test.html');pg.wait_for_timeout(800)
    pg.evaluate("""()=>{for(const [id,a] of [['c1',1],['d1',0],['xHod',2]]){const i=document.createElement('input');i.id=id;i.type='text';if(a==1)i.dataset.cents='1';i.setAttribute('inputmode',a==2?'numeric':'decimal');i.style.cssText='position:fixed;top:'+(a==1?10:a==2?110:60)+'px;left:10px;z-index:99999';document.body.appendChild(i)}}""")
    res=[]
    def typ(id,txt):
        pg.fill('#'+id,'');pg.focus('#'+id);pg.keyboard.type(txt);v1=pg.input_value('#'+id);pg.evaluate("document.activeElement.blur()");return v1,pg.input_value('#'+id)
    tests=[('c1','50','50','50,00'),('c1','50.5','50,5','50,50'),('c1','19,9','19,9','19,90'),('c1','12,345','12345','12.345,00'),('c1','1500','1500','1.500,00'),('c1','1.500','1500','1.500,00'),('c1','1.500,5','1500,5','1.500,50'),('d1','47.637','47,637','47,637'),('d1','1,2,3','1,23','1,23')]
    ok=0
    for id,t,e1,e2 in tests:
        r=typ(id,t);g=r==(e1,e2);ok+=g;print(t,r,'OK' if g else 'FALHA (esperado %s,%s)'%(e1,e2))
    pg.evaluate("document.activeElement.blur()");pg.evaluate("document.getElementById('c1').value=''");pg.focus('#c1');pg.keyboard.type('5000');w=pg.evaluate("document.getElementById('c1_hi')?.textContent");print('aviso:',w);ok+=bool(w and '50,00' in w);pg.evaluate('document.activeElement.blur()')
    pg.focus('#c1');print('refoco:',pg.input_value('#c1'));ok+=pg.input_value('#c1')=='5000'
    r=typ('xHod','228.455');print('hod',r);ok+=r==('228455','228455')
    pg.evaluate("document.activeElement.blur()");pg.evaluate("document.getElementById('c1').value='300,00'");pg.focus('#c1');pg.wait_for_timeout(200);pg.keyboard.type('350');pg.evaluate('document.activeElement.blur()');v=pg.input_value('#c1');print('editar 300->350',v);ok+=v=='350,00'
    print(f'{ok}/13');b.close()
