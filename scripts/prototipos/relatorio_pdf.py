import json,base64,datetime as dt,math,io
from PIL import Image
D=json.load(open('/tmp/ux/rep/dados.json'))
im=Image.open('/home/claude/app/marca/cne_claro.png');im=im.resize((420,round(420*im.size[1]/im.size[0])),Image.LANCZOS);b=io.BytesIO();im.save(b,'PNG');CNE=base64.b64encode(b.getvalue()).decode()
def brl(v,d=2):
    s=f"{abs(v):,.{d}f}".replace(',','X').replace('.',',').replace('X','.');return ('−' if v<0 else '')+'R$ '+s
def nf(v,d=0):return f"{v:,.{d}f}".replace(',','X').replace('.',',').replace('X','.')
def hm(m):m=int(round(m or 0));return f"{m//60}h{m%60:02d}"
def ddmm(s):y,m,d=s[:10].split('-');return f"{d}/{m}"
WD=['seg','ter','qua','qui','sex','sáb','dom']
def wd(s):return WD[dt.date.fromisoformat(s[:10]).weekday()]
def tsmin(ts,base):a=dt.datetime.fromisoformat(ts);b0=dt.datetime.fromisoformat(base+'T00:00');return (a-b0).total_seconds()/60
def clk(m):m=int(round(m))%1440;return f"{m//60:02d}:{m%60:02d}"
def dif(r,p,inv=False):
    d=r-p
    if abs(d)<0.5:return '<span class="mu">—</span>'
    cls='up' if d>0 else 'dn';return f'<span class="{cls}">{"+" if d>0 else "−"}{brl(abs(d),0)[3:]}</span>'
CAT=[('combustivel','Combustível'),('pedagio','Pedágios'),('hospedagem','Hospedagem'),('refeicao','Refeições'),('passeio','Passeios'),('outros','Outros')]
T=D['tot'];n=len(D['pessoas'])
MARK='''<svg viewBox="0 0 100 120" width="34" height="41"><path d="M28 30 L50 13 L72 30" fill="none" stroke="#F1F1F1" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/><circle cx="50" cy="75" r="33" fill="none" stroke="#F5B215" stroke-width="12"/><path d="M67 56 L55 80 L45 70 Z" fill="#F1F1F1"/><path d="M33 94 L45 70 L55 80 Z" fill="#8a8a8a"/><circle cx="50" cy="75" r="5" fill="#0E0E0E"/></svg>'''
# real km per day from hods
hods=[];last=None;dkm={}
for r in sorted(D['regs'],key=lambda r:r['ts']):
    if r.get('hod'):
        d=r.get('dia') or 0
        if last is not None:dkm[d]=dkm.get(d,0)+max(0,r['hod']-last)
        last=r['hod']
# acerto
paid=[0]*n
for r in D['regs']:
    if r['tipo']=='gasto' and r.get('valor'):paid[r.get('por') or 0]+=r['valor']
share=T['real']/n;bal=[paid[i]-share for i in range(n)]
cr=sorted([[i,b] for i,b in enumerate(bal) if b>0.005],key=lambda x:-x[1]);db=sorted([[i,-b] for i,b in enumerate(bal) if b<-0.005],key=lambda x:-x[1]);tr=[]
while cr and db:
    v=min(cr[0][1],db[0][1]);tr.append((db[0][0],cr[0][0],v));cr[0][1]-=v;db[0][1]-=v
    if cr[0][1]<0.005:cr.pop(0)
    if db[0][1]<0.005:db.pop(0)
pct=(T['real']-T['plan'])/T['plan']*100
H=[]
H.append(f'''<div class="hero"><div class="brand">{MARK}<div><div class="vj">VIAJÔ</div><div class="sub">Relatório da viagem</div></div></div>
<div class="tt">{D["nome"]}</div><div class="sub">{wd(D["inicio"])} {ddmm(D["inicio"])} a {wd(D["fim"])} {ddmm(D["fim"])}/{D["fim"][:4]} · {len(D["days"])} dias · {n} participantes: {", ".join(D["pessoas"])}</div></div>''')
st='up' if T['real']>T['lim'] else ('warn' if T['real']>T['plan'] else 'dn')
H.append(f'''<h2>Resumo</h2><div class="kpis"><div class="k big"><div class="l">Gasto real</div><div class="v">{brl(T["real"],0)}</div><div class="s">previsto {brl(T["plan"],0)} · <b class="{st}">{pct:+.0f}%</b></div><div class="s">margem de {D["margem"] if D["margem"] is not None else 10}% · limite {brl(T["lim"],0)} · {"acima" if T["real"]>T["lim"] else "dentro"} da margem</div></div>
<div class="k"><div class="l">Km rodados</div><div class="v">{nf(T["kmR"])}</div><div class="s">previsto {nf(T["km"])} · {(T["kmR"]/T["km"]-1)*100:+.0f}%</div></div>
<div class="k"><div class="l">Ao volante</div><div class="v">{hm(T["minR"])}</div><div class="s">previsto {hm(T["min"])} · {"+" if T["minR"]>=T["min"] else "−"}{hm(abs(T["minR"]-T["min"]))}</div></div>
<div class="k"><div class="l">Consumo</div><div class="v">{nf(T["consR"],1)} km/l</div><div class="s">previsto {nf(T["cons"],1)} · {nf(T["litR"],1)} L abastecidos</div></div>
<div class="k"><div class="l">Por pessoa</div><div class="v">{brl(share,0)}</div><div class="s">{n} participantes</div></div></div>''')
# por categoria
mx=max([max(D['pc'].get(k,0),D['rc'].get(k,0)) for k,_ in CAT]+[1])
rows=''.join(f'<tr><td>{l}</td><td class="r">{brl(D["pc"].get(k,0),0)}</td><td class="r">{brl(D["rc"].get(k,0),0)}</td><td class="r">{dif(D["rc"].get(k,0),D["pc"].get(k,0))}</td><td class="bar"><div class="b p" style="width:{D["pc"].get(k,0)/mx*100:.0f}%"></div><div class="b rr" style="width:{D["rc"].get(k,0)/mx*100:.0f}%"></div></td></tr>' for k,l in CAT if D['pc'].get(k,0) or D['rc'].get(k,0))
H.append(f'<h2>Por categoria</h2><table><tr><th>Categoria</th><th class="r">Previsto</th><th class="r">Gasto</th><th class="r">Dif.</th><th><span class="lg p"></span>previsto <span class="lg rr"></span>real</th></tr>{rows}<tr class="tot"><td>Total</td><td class="r">{brl(T["plan"],0)}</td><td class="r">{brl(T["real"],0)}</td><td class="r">{dif(T["real"],T["plan"])}</td><td></td></tr></table>')
# dia a dia + gráfico
rows='';cp=0;cr_=0;P=[(0,0,0)]
for i,d in enumerate(D['days']):
    cp+=d['plan'];cr_+=d['real'];P.append((i+1,cp,cr_))
    dest=d['e'] if d['o']!=d['e'] else f'dia livre em {d["e"]}'
    rows+=f'<tr><td><b>Dia {i+1}</b> {wd(d["data"])} {ddmm(d["data"])}</td><td>{d["o"]+' → '+d["e"] if d["o"]!=d["e"] else 'dia livre em '+d["e"]}</td><td class="r">{nf(d["km"]) if d["km"] else "—"}</td><td class="r">{nf(dkm.get(i,0)) if dkm.get(i) else "—"}</td><td class="r">{brl(d["plan"],0)}</td><td class="r">{brl(d["real"],0)}</td><td class="r">{dif(d["real"],d["plan"])}</td></tr>'
H.append(f'<h2 class="pb">Dia a dia</h2><table><tr><th>Dia</th><th>Trajeto</th><th class="r">Km prev.</th><th class="r">Km real</th><th class="r">Previsto</th><th class="r">Gasto</th><th class="r">Dif.</th></tr>{rows}<tr class="tot"><td colspan="2">Total</td><td class="r">{nf(T["km"])}</td><td class="r">{nf(T["kmR"])}</td><td class="r">{brl(T["plan"],0)}</td><td class="r">{brl(T["real"],0)}</td><td class="r">{dif(T["real"],T["plan"])}</td></tr></table>')
W,Hh=640,180;mxv=max(cp,cr_,T['lim'])*1.08;X=lambda i:40+i*(W-60)/len(D['days']);Y=lambda v:Hh-20-v/mxv*(Hh-40)
pl=' '.join(f'{X(i):.0f},{Y(a):.0f}' for i,a,_ in P);rl=' '.join(f'{X(i):.0f},{Y(b):.0f}' for i,_,b in P)
lab=''.join(f'<text x="{X(i+1):.0f}" y="{Hh-4}" class="ax" text-anchor="middle">Dia {i+1}</text>' for i in range(len(D['days'])))
CHART=(f'''<div class="keep"><h2>Gasto acumulado</h2><svg viewBox="0 0 {W} {Hh}" class="ch"><line x1="40" x2="{W-20}" y1="{Y(T["lim"]):.0f}" y2="{Y(T["lim"]):.0f}" class="lim"/><text x="{W-20}" y="{Y(T["lim"])-4:.0f}" class="ax" text-anchor="end">limite {brl(T["lim"],0)}</text><line x1="40" x2="{W-20}" y1="{Hh-20}" y2="{Hh-20}" class="base"/><polyline points="{pl}" class="pp"/><polyline points="{rl}" class="rp"/>{lab}<text x="40" y="12" class="ax"><tspan class="lgp">━</tspan> previsto  <tspan class="lgr">━</tspan> real</text></svg></div>''');H.insert(3,CHART)
# detalhe por dia
H.append('<h2>Detalhe de cada dia</h2>')
for i,d in enumerate(D['days']):
    rws=''.join(f'<tr><td>{l}</td><td class="r">{brl(d["cc"].get(k,0),0)}</td><td class="r">{brl(d["rc"].get(k,0),0) if d["rc"].get(k) else "—"}</td><td class="r">{dif(d["rc"].get(k,0),d["cc"].get(k,0)) if d["rc"].get(k) or d["cc"].get(k) else ""}</td></tr>' for k,l in CAT if d['cc'].get(k,0) or d['rc'].get(k,0))
    e=d['stops'][-1];che=f'{clk(tsmin(e["ch"],d["data"]))} (prev. {clk(e["prev"])})' if e.get('ch') else '—'
    rel=D['relatos'].get(d['id'],'')
    H.append(f'''<div class="dd"><div class="ddh"><b>Dia {i+1} · {wd(d["data"])} {ddmm(d["data"])}</b><span>{d["o"]+' → '+d["e"] if d["o"]!=d["e"] else 'dia livre em '+d["e"]}</span></div>
<div class="mini"><span>Km: <b>{nf(dkm.get(i,0)) if dkm.get(i) else "—"}</b> (prev. {nf(d["km"])})</span><span>Chegada: <b>{che}</b></span><span>Total: <b>{brl(d["real"],0)}</b> (prev. {brl(d["plan"],0)})</span></div>
{f'<table class="sm"><tr><th>Categoria</th><th class="r">Previsto</th><th class="r">Gasto</th><th class="r">Dif.</th></tr>{rws}</table>' if rws else '<div class="mu sm">Sem gastos previstos nem lançados.</div>'}
{f'<div class="rel">“{rel}”</div>' if rel else ''}</div>''')
# trechos
rows=''
for i,d in enumerate(D['days']):
    for a,b2 in zip(d['stops'],d['stops'][1:]):
        if not b2.get('kmP'):continue
        dm=(b2['minR']-b2['minP']) if b2.get('minR') is not None else None
        rows+=f'<tr><td>Dia {i+1}</td><td>{a["local"]} → {b2["local"]}</td><td class="r">{nf(b2["kmP"])}</td><td class="r">{nf(b2["kmR"]) if b2.get("kmR") else "—"}</td><td class="r">{hm(b2["minP"])}</td><td class="r">{hm(b2["minR"]) if b2.get("minR") is not None else "—"}</td><td class="r">{("" if dm is None else '<span class=mu>—</span>' if abs(dm)<1 else ("<span class=up>+" if dm>0 else "<span class=dn>−")+hm(abs(dm))+"</span>")}</td></tr>'
H.append(f'<h2 class="pb">Por trecho</h2><table><tr><th>Dia</th><th>Trecho</th><th class="r">Km prev.</th><th class="r">Km real</th><th class="r">Tempo prev.</th><th class="r">Tempo real</th><th class="r">Dif.</th></tr>{rows}</table>')
# horários
rows=''
for i,d in enumerate(D['days']):
    for s in d['stops']:
        real=s.get('ch') or s.get('sa')
        if s['prev'] is None or not real:continue
        rm=tsmin(real,d['data']);dl=rm-s['prev']
        tag='no horário' if abs(dl)<5 else (('+' if dl>0 else '−')+(f'{int(abs(dl))} min' if abs(dl)<60 else hm(abs(dl))))
        cls='mu' if abs(dl)<5 else ('up' if dl>0 else 'dn')
        nm=s['tipo']+(' + '+' + '.join(s['tam']) if s['tam'] else '')
        rows+=f'<tr><td>Dia {i+1}</td><td>{nm}<div class="mu xs">{s["local"]}</div></td><td class="r">{clk(s["prev"])}</td><td class="r">{clk(rm)}</td><td class="r {cls}">{tag}</td></tr>'
H.append(f'<h2>Horários nas paradas</h2><table><tr><th>Dia</th><th>Parada</th><th class="r">Previsto</th><th class="r">Real</th><th class="r"></th></tr>{rows}</table>')
if D['extras']:
    H.append('<h2>Paradas não planejadas</h2><table><tr><th>Quando</th><th>Local</th><th>Motivo</th></tr>'+''.join(f'<tr><td>{wd(x["ts"])} {ddmm(x["ts"])} {x["ts"][11:16]}</td><td>{x["local"] or "—"}</td><td>{x["motivo"] or ""}</td></tr>' for x in D['extras'])+'</table>')
# acerto
rows=''.join(f'<tr><td>{D["pessoas"][i]}</td><td class="r">{brl(paid[i])}</td><td class="r">{brl(share)}</td><td class="r {"dn" if bal[i]>0 else "up" if bal[i]<0 else ""}">{"recebe "+brl(bal[i]) if bal[i]>0.005 else "paga "+brl(-bal[i]) if bal[i]<-0.005 else "—"}</td></tr>' for i in range(n))
trs=''.join(f'<tr><td>{D["pessoas"][a]} → {D["pessoas"][b2]}</td><td class="r"><b>{brl(v)}</b></td></tr>' for a,b2,v in tr)
H.append(f'<h2 class="pb">Acerto</h2><div class="mu sm" style="margin-bottom:6px">Divisão igual: {brl(T["real"])} ÷ {n} = <b>{brl(share)}</b> por pessoa.</div><table><tr><th>Participante</th><th class="r">Pagou</th><th class="r">Parte</th><th class="r">Saldo</th></tr>{rows}</table><h3>Quem paga a quem</h3><table class="sm">{trs}</table>')
# registros
CN=dict(CAT);TP={'saida':'Saída','chegada':'Chegada','gasto':'Gasto','extra':'Parada extra'}
stopname={}
for d in D['days']:
    pass
rows=''
for r in sorted(D['regs'],key=lambda r:r['ts']):
    det=CN.get(r.get('cat'),'') if r['tipo']=='gasto' else (r.get('local') or '')
    if r['tipo'] in('saida','chegada'):det=next((s['local'] for d in D['days'] for s in d['stops'] if (s.get('ch')==r['ts'] and r['tipo']=='chegada') or (s.get('sa')==r['ts'] and r['tipo']=='saida')),'')
    extra=' · '.join(x for x in [r.get('nota') or '',f"{nf(r['litros'],1)} L" if r.get('litros') else '',f"pago por {D['pessoas'][r.get('por') or 0]}" if r['tipo']=='gasto' and r.get('valor') else ''] if x)
    rows+=f'<tr><td>{ddmm(r["ts"])} {r["ts"][11:16]}</td><td>Dia {(r.get("dia") or 0)+1}</td><td>{TP.get(r["tipo"],r["tipo"])}</td><td>{det}<div class="mu xs">{extra}</div></td><td class="r">{nf(r["hod"]) if r.get("hod") else ""}</td><td class="r">{brl(r["valor"]) if r.get("valor") else ""}</td></tr>'
H.append(f'<h2 class="pb">Registros do Diário</h2><table class="sm"><tr><th>Quando</th><th>Dia</th><th>Registro</th><th>Detalhe</th><th class="r">Hodômetro</th><th class="r">Valor</th></tr>{rows}</table>')
CSS='''@font-face{font-family:Inter;src:url(Inter.ttf)}@font-face{font-family:Oswald;src:url(Oswald.ttf)}
@page{size:A4;margin:14mm 14mm 32mm 14mm}*{box-sizing:border-box}
body{font-family:Inter;color:#181818;font-size:10.5pt;margin:0}
.hero{background:#0E0E0E;color:#F1F1F1;border-radius:10px;padding:16px 18px;margin-bottom:6px}
.brand{display:flex;gap:10px;align-items:center}.vj{font:500 20pt Oswald;letter-spacing:.04em;color:#F5B215;line-height:1}.sub{color:#b5b5b5;font-size:9.5pt}
.tt{font:500 24pt Oswald;margin:10px 0 2px}
h2{font:500 14pt Oswald;margin:16px 0 6px;padding-bottom:3px;border-bottom:2px solid #F5B215}h3{font:500 11.5pt Oswald;margin:10px 0 4px}
.pb{break-before:page}.keep{break-inside:avoid}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.k{background:#f4f4f2;border-radius:8px;padding:8px 10px}.k.big{grid-column:1/-1}
.k .l{font-size:8.5pt;color:#666}.k .v{font:500 17pt Oswald}.k.big .v{font-size:26pt}.k .s{font-size:8.5pt;color:#555}
table{width:100%;border-collapse:collapse;font-size:9.5pt}th{text-align:left;font-weight:600;color:#666;font-size:8.5pt;border-bottom:1px solid #ccc;padding:4px}td{padding:4px;border-bottom:1px solid #eee;vertical-align:top}
table.sm{font-size:8.8pt}.r{text-align:right;white-space:nowrap}tr.tot td{font-weight:700;border-top:1.5px solid #999;border-bottom:none}
tr{break-inside:avoid}
.up{color:#c0392b;font-weight:600}.dn{color:#1e7a46;font-weight:600}.warn{color:#b7791f}.mu{color:#888}.xs{font-size:8pt}.sm{font-size:9pt}
.bar{width:28%}.b{height:5px;border-radius:3px;margin:2px 0}.b.p{background:#bdbdbd}.b.rr{background:#F5B215}.lg{display:inline-block;width:10px;height:4px;border-radius:2px;margin:0 3px 1px 6px}.lg.p{background:#bdbdbd}.lg.rr{background:#F5B215}
.ch{width:100%;height:auto}.ch .pp{fill:none;stroke:#9a9a9a;stroke-width:2;stroke-dasharray:5 3}.ch .rp{fill:none;stroke:#F5B215;stroke-width:3}.ch .lim{stroke:#c0392b;stroke-width:1;stroke-dasharray:2 3}.ch .base{stroke:#ccc}.ax{font-size:9px;fill:#777;font-family:Inter}.lgp{fill:#9a9a9a}.lgr{fill:#F5B215}
.dd{border:1px solid #e4e4e0;border-radius:8px;padding:8px 10px;margin:8px 0;break-inside:avoid}.ddh{display:flex;justify-content:space-between;gap:8px}.ddh span{color:#555}.mini{display:flex;gap:14px;flex-wrap:wrap;font-size:9pt;color:#444;margin:4px 0}
.rel{font-style:italic;color:#444;border-left:3px solid #F5B215;padding-left:8px;margin-top:6px;font-size:9pt}'''
html=f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(H)}</body></html>'
open('/tmp/pdfrep/rel.html','w').write(html)
FOOT=f'''<div style="width:100%;font-family:Arial;font-size:8px;color:#555;padding:0 14mm;display:flex;align-items:center;justify-content:space-between;-webkit-print-color-adjust:exact">
<div style="line-height:1.5">Gerado pelo <b>Viajô</b> · {D["nome"]}<br>Powered by <b>Carvalhos na Estrada</b> · youtube.com/@carvalhosnaestrada</div>
<img src="data:image/png;base64,{CNE}" style="height:22mm"><div>pág. <span class="pageNumber"></span>/<span class="totalPages"></span></div></div>'''
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b2=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b2.new_page()
    pg.goto('file:///tmp/pdfrep/rel.html');pg.wait_for_timeout(800)
    pg.pdf(path='/tmp/pdfrep/Viajo_Relatorio_Formatura_exemplo.pdf',format='A4',print_background=True,display_header_footer=True,header_template='<div></div>',footer_template=FOOT,margin={'top':'14mm','bottom':'32mm','left':'14mm','right':'14mm'})
    b2.close()
print('ok')
