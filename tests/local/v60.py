# 15/12 (modelo 3): Sugerir onde dormir — divide o caminho em dias, trocar, usar a divisão, desfazer
import sys,os,json,re
H='/home/claude/viajo-repo/tests/bateria';sys.path.insert(0,H);__file__=H+'/robo.py'
sys.argv=['robo.py','/home/claude/app/index.html','/home/claude/viajo-repo/tests/mapa/viagens.json','/tmp/v60','varredura','1']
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
    tid=[t for t in B0['trips'] if t['nome'].startswith('Formatura')][0]['id']
    P=Pg(b,B0,tid);P.plano(0);pg=P.pg
    pg.locator('#app [data-act=dayMore]').first.click();pg.wait_for_timeout(500)
    ok('no ⋯ do dia: "Sugerir onde dormir"','Sugerir onde dormir' in pg.inner_text('#sheet'))
    pg.click('#sheet [data-act=sdOpen]');pg.wait_for_timeout(500)
    pg.fill('#sdDest','Campo Grande');pg.fill('#sdIda','2');pg.fill('#sdVolta','2');pg.click('#sheet [data-act=sdCalc]');pg.wait_for_timeout(6000)
    st=pg.inner_text('#sheet');print(st[:700])
    ok('mostra a ida em 2 dias e a volta em 2',st.count('Dia ')>=4 and 'Campo Grande destino' in st and 'Casa' in st,st[:700])
    import re
    kms=[int(x.replace('.','')) for x in re.findall(r'([\d.]+) km neste dia',st)]
    ok('dias de km parecidos (diferença < 15%)',len(kms)>=4 and max(kms[:2])/max(1,min(kms[:2]))<1.15,kms)
    c1=pg.locator('#sdRes b').first.evaluate("e=>e.parentElement.textContent")
    pg.locator('#sheet [data-act=sdSwap]').first.click();pg.wait_for_timeout(4000)
    c2=pg.locator('#sdRes b').first.evaluate("e=>e.parentElement.textContent")
    ok('trocar mostra outra cidade',c1!=c2,(c1,c2))
    before=P.T();P.ok(1500)
    T=P.T();ends=[(d['paradas'][-1].get('local'),d.get('tipo'),d['paradas'][-1]['tipo']) for d in T['dias']]
    ok('dia 2 termina em Campo Grande e o último em Casa',ends[1][0].startswith('Campo Grande') and ends[-1][2]=='chegada',ends)
    ok('o dia 1 dorme na cidade sugerida',ends[0][2]=='hospedagem' and not ends[0][0].startswith('Campo Grande'),ends)
    ok('dias do meio livres em Campo Grande' if len(ends)>4 else 'sem dias livres (4 dias)',all(e[1]=='destino' for e in ends[2:-2]),ends)
    ok('barra com Desfazer','Desfazer' in pg.inner_text('#undoBar'))
    pg.click('#undoBar [data-act=undoChg]');pg.wait_for_timeout(800)
    ok('Desfazer volta o plano de antes',[d['paradas'][-1].get('local') for d in P.T()['dias']]==[d['paradas'][-1].get('local') for d in before['dias']])
    b.close()
print(f'{sum(R)}/{len(R)} ok')
