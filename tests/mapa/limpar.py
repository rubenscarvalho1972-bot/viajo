# Gera a cópia das viagens para o teste com mapa real SEM endereços pessoais:
# casa e endereços com rua viram o centro da cidade (coordenada arredondada a ~1 km).
import json,re,sys
src,dst=sys.argv[1],sys.argv[2]
J=json.load(open(src));B=J.get('dados',J)
RUA=re.compile(r'^\s*(rua|r\.|av\.?|avenida|travessa|alameda|rodovia|estrada)\b',re.I)
def cidade(txt):
    # "Rua X, 12, Centro, Chapecó - SC" -> "Chapecó - SC";  "Rua X · Chapecó (SC)" -> "Chapecó (SC)"
    if '·' in txt:return txt.split('·')[-1].strip()
    parts=[p.strip() for p in txt.split(',') if p.strip()];return parts[-1] if parts else txt
def geo(g):
    if isinstance(g,dict) and 'lat' in g:
        g['lat']=round(float(g['lat']),2);g['lon']=round(float(g['lon']),2)
        if isinstance(g.get('label'),str) and RUA.search(g['label']):g['label']=cidade(g['label'])
def walk(o):
    if isinstance(o,dict):
        for k,v in list(o.items()):
            if isinstance(v,str) and RUA.search(v) and k in('addr','casa','local','label','end','endereco','txt','origemTxt'):o[k]=cidade(v)
            elif k in('geo','casaGeo') or (k.endswith('Geo') and isinstance(v,dict)):geo(v)
            else:walk(v)
    elif isinstance(o,list):
        for x in o:walk(x)
walk(B);B.pop('lastPayer',None)
RX=re.compile(r'(?:Rua|R\.|Av\.?|Avenida|Travessa|Alameda) [^·,"]{1,60}(?:, *\d+\w?)?(?:, *[^,·"]+)?[,·] *')
def notas(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,str):o[k]=RX.sub('',v)
            else:notas(v)
    elif isinstance(o,list):[notas(x) for x in o]
notas(B)
s=json.dumps({'dados':B},ensure_ascii=False)
left=re.findall(r'(?:Rua|Avenida|Av\.) [A-Z][^"]{0,40}',s)
if left:print('SOBROU ENDEREÇO:',left[:5]);sys.exit(1)
open(dst,'w').write(s);print('ok',[(t['nome'],len(t['dias'])) for t in B['trips']])
