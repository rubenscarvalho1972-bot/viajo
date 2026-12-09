# Pernoite: endereço com nome de rua repetido em outra cidade não pode cair longe e travar o ✓ (Rubens, 09/12, Dourados)
import sys,os,json,re
H='/home/claude/viajo-repo/tests/bateria';sys.path.insert(0,H);__file__=H+'/robo.py'
sys.argv=['robo.py','/home/claude/app/index.html','/home/claude/viajo-repo/tests/mapa/viagens.json','/tmp/v43','varredura','1']
src=open(__file__).read().replace('\nmain()\n','\n').replace('if __name__=="__main__":main()','');exec(compile(src,'robo','exec'))
_m=mock
def mock2(r):
    u=r.request.url
    if ('photon' in u or 'nominatim' in u) and 'melvin' in u.lower() and 'reverse' not in u:
        f=[feat('Rua Melvin Jones',-26.30,-48.85,'SC','street'),feat('Rua Melvin Jones',-22.225,-54.80,'MS','street')]
        if 'nominatim' in u:return r.fulfill(status=200,content_type='application/json',body=json.dumps([{'lat':str(x['geometry']['coordinates'][1]),'lon':str(x['geometry']['coordinates'][0]),'display_name':'Rua Melvin Jones','name':'Rua Melvin Jones','address':{'road':'Rua Melvin Jones','city':'X','state':x['properties']['state'],'country_code':'br'},'class':'highway','type':'residential'} for x in f]))
        return r.fulfill(status=200,content_type='application/json',body=json.dumps({'type':'FeatureCollection','features':f}))
    return _m(r)
mock=mock2
R=[];ok=lambda n,c,x='':(R.append(c),print(('ok   ' if c else 'FALHOU ')+n,'' if c else x))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    tid=[t for t in B0['trips'] if t['nome'].startswith('Pantanal')][0]['id']
    P=Pg(b,B0,tid);P.plano(0);P.pg.locator('#app [data-act=dest][data-i="0"]').first.click();P.pg.wait_for_timeout(600)
    P.pick_place('#sLocal','Dourados')
    P.pg.evaluate("()=>{const d=document.getElementById('hEnd').closest('details');if(d)d.open=true}")
    P.pg.fill('#hEnd','Rua Melvin Jones, 533 Dourados');P.pg.locator('#hEnd').dispatch_event('input');P.pg.wait_for_timeout(2500)
    ok('endereço cai na Rua Melvin Jones de Dourados (não na de SC)','longe' not in P.pg.inner_text('#hConf') and P.pg.inner_text('#hConf').strip()!='',P.pg.inner_text('#hConf'))
    P.ok(800);ok('salva sem bloquear',not P.sheet(),P.toast())
    e=P.T()['dias'][0]['paradas'][-1];ok('pernoite em Dourados',e['local'].startswith('Dourados'),e['local'])
    # coordenadas coladas longe ainda bloqueiam, e abrem o pernoite
    P.plano(0);P.pg.locator('#app [data-act=dest][data-i="0"]').first.click();P.pg.wait_for_timeout(600)
    P.pg.evaluate("()=>{const d=document.getElementById('hEnd').closest('details');if(d)d.open=false}")
    P.pg.evaluate("()=>{const e=document.getElementById('hEnd');e.value='-26.30, -48.85';e.dispatchEvent(new Event('input',{bubbles:true}))}");P.pg.wait_for_timeout(2500)
    P.pg.locator('#sheet [data-act=sheetOk]').click();P.pg.wait_for_timeout(500)
    ok('coordenadas longe bloqueiam e abrem o pernoite',P.sheet() and P.pg.evaluate("()=>document.getElementById('hEnd').closest('details')?.open!==false"),P.toast())
    b.close()
print(f'{sum(R)}/{len(R)} ok')
