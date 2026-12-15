# 15/12 (modelo 2): com o endereço do pernoite achado, km/tempo/Navegar e a saída de amanhã vão até o pernoite; sem endereço, centro da cidade com aviso
import sys,os,json,re
H='/home/claude/viajo-repo/tests/bateria';sys.path.insert(0,H);__file__=H+'/robo.py'
sys.argv=['robo.py','/home/claude/app/index.html','/home/claude/viajo-repo/tests/mapa/viagens.json','/tmp/v59','varredura','1']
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
    P.pick_place('#sLocal','Dourados');P.pg.wait_for_timeout(1500)
    P.pg.evaluate("()=>{const d=document.getElementById('hEnd').closest('details');if(d)d.open=true}")
    km0=P.pg.input_value('#sKm')
    ok('sem endereço: aviso de que vai ao centro da cidade','centro de Dourados' in P.pg.inner_text('#hConf'),P.pg.inner_text('#hConf'))
    P.pg.fill('#hEnd','Rua Melvin Jones, 533 Dourados');P.pg.locator('#hEnd').dispatch_event('input');P.pg.wait_for_timeout(3500)
    ok('com endereço: "km e Navegar até aqui"','km e Navegar até aqui' in P.pg.inner_text('#hConf'),P.pg.inner_text('#hConf'))
    km1=P.pg.input_value('#sKm')
    P.ok(800);ok('salva',not P.sheet(),P.toast())
    T=P.T();e=T['dias'][0]['paradas'][-1];n=T['dias'][1]['paradas'][0]
    ok('o ponto do dia é o pernoite (Rua Melvin Jones, MS) e a cidade fica guardada',abs(e['geo']['lat']+22.225)<0.01 and e.get('hgeo') and (e.get('cgeo') or {}).get('label','').startswith('Dourados'),(e.get('geo'),e.get('cgeo')))
    ok('a saída de amanhã começa no pernoite',abs(n['geo']['lat']-e['geo']['lat'])<1e-6 and n.get('addr')==e.get('addr'),(n.get('geo'),n.get('addr')))
    print('km cidade × pernoite:',km0,km1)
    # tirar o endereço volta para a cidade
    P.plano(0);P.pg.locator('#app [data-act=dest][data-i="0"]').first.click();P.pg.wait_for_timeout(900)
    P.pg.evaluate("()=>{const d=document.getElementById('hEnd').closest('details');if(d)d.open=true}")
    P.pg.fill('#hEnd','');P.pg.locator('#hEnd').dispatch_event('input');P.pg.wait_for_timeout(1500);P.ok(800)
    e=P.T()['dias'][0]['paradas'][-1];ok('sem endereço, o ponto volta para a cidade',not e.get('hgeo') and abs(e['geo']['lat']-e['cgeo']['lat'])<1e-6,(e.get('geo'),e.get('cgeo')))
    b.close()
print(f'{sum(R)}/{len(R)} ok')
