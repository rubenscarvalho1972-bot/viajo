# Gera as imagens do Manual (www/manual/*.jpg) a partir da viagem de exemplo "Rumo ao Sul".
# Uso: python3 scripts/manual_imagens.py <pasta do app com index.html>   (precisa de Playwright + Chrome)
# Refazer a cada APK: as telas mudam e o manual precisa acompanhar.
import sys, os, json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'www')
OUT = os.path.join(APP, 'manual'); os.makedirs(OUT, exist_ok=True)
U = 'file://' + APP + '/index.html'
PROBE = '--probe' in sys.argv
S = 2  # escala da captura
FNT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
HIDE = "#toast{display:none!important}"
FIND = """(q)=>{const T=(s,r)=>{const L=[...document.querySelectorAll(s)].filter(e=>r.test(e.textContent)&&e.offsetParent!==null);return L[L.length-1]};const e=eval(q);if(!e)return null;const r=e.getBoundingClientRect();const sc=document.querySelector('#ov.show #sheet');const o=sc?sc.getBoundingClientRect():{left:0,top:0};return [r.left-o.left,r.top-o.top+(sc?0:scrollY),r.width,r.height]}"""
FIX = """()=>{const s=document.querySelector('#sheet');if(document.querySelector('#ov.show')){s.style.maxHeight='none';s.style.height='auto';const f=s.querySelector('.fs');if(f){f.style.maxHeight='none';f.style.overflow='visible'}};const t=document.querySelector('#tabs');if(t)t.style.display='none'}"""

def mark(path, boxes, out, top, bot):
    im = Image.open(path).convert('RGB')
    bot = min(bot * S, im.height); im = im.crop((0, top * S, im.width, bot))
    M = 92; o = Image.new('RGB', (im.width + M, im.height), (14, 14, 14)); o.paste(im, (0, 0)); d = ImageDraw.Draw(o)
    pts = []
    for (x, y, w, h) in boxes:
        pts.append([(y - top + h / 2) * S, min(im.width - 6, (x + w) * S + 8)])
    last = -99
    for p in pts:  # números não se encostam
        p.append(max(p[0], last + 64)); last = p[2]
    mx = im.width + M / 2; r = 25; Y = (245, 180, 25)
    for n, (cy, ex, my) in enumerate(pts, 1):
        d.line((ex, cy, im.width + 8, cy), fill=Y, width=4)
        d.line((im.width + 8, cy, mx - r, my), fill=Y, width=4)
        d.ellipse((ex - 7, cy - 7, ex + 7, cy + 7), fill=Y)
        d.ellipse((mx - r, my - r, mx + r, my + r), fill=Y)
        tw = d.textlength(str(n), font=FNT); d.text((mx - tw / 2, my - 17), str(n), fill=(14, 14, 14), font=FNT)
    o = o.resize((o.width * 2 // 3, o.height * 2 // 3), Image.LANCZOS)
    o.save(out, quality=72, optimize=True, progressive=True)

def shot(pg, name, marks, top, bot, sheet=False):
    pg.add_style_tag(content=HIDE); pg.evaluate(FIX); pg.wait_for_timeout(250)
    raw = f'/tmp/_man_{name}.png'
    if sheet:
        pg.set_viewport_size({'width': 390, 'height': max(844, int(pg.evaluate("document.querySelector('#sheet').scrollHeight")) + 80)}); pg.wait_for_timeout(250)
        pg.locator('#sheet').screenshot(path=raw)
    else:
        pg.evaluate("window.scrollTo(0,0)"); pg.screenshot(path=raw, full_page=True)
    bx = [pg.evaluate(FIND, q) for q in marks]
    if PROBE: print(name, [None if b is None else [round(v) for v in b] for b in bx])
    if None in bx: raise SystemExit(f'{name}: marcador não encontrado: {marks[bx.index(None)]}')
    mark(raw, bx, os.path.join(OUT, name + '.jpg'), top, bot)
    pg.set_viewport_size({'width': 390, 'height': 844})

def state(pg):
    return json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"))
def put(pg, s, h=''):
    pg.evaluate("x=>localStorage.setItem('viajo.v1',x)", json.dumps(s)); pg.goto(U + ('#' + h if h else '')); pg.reload(); pg.wait_for_timeout(500)
def go(pg, h):
    pg.goto(U + '#' + h); pg.wait_for_timeout(500)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=S)
    pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto(U); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(400)
    pg.evaluate("()=>sample()"); pg.wait_for_timeout(600)
    AND = state(pg)  # exemplo em andamento
    PLAN = json.loads(json.dumps(AND)); t = PLAN['trips'][0]; t.pop('lock', None); t['status'] = 'plano'; t['regs'] = []; t['exemplo'] = False

    # 1 Como funciona: tela inicial
    put(pg, AND, 'viagens')
    shot(pg, 'm1_inicio', ["document.querySelector('[data-act=newTrip]')", "T('[data-act=open]',/Rumo/)||T('.card',/Rumo ao Sul/)", "T('a,button,[data-act]',/Abrir diário/)", "document.querySelector('a[href=\"#perfil\"]')||T('a,button,[data-act]',/^\\s*Perfil\\s*$/)"], 0, 466)
    # 2 Planejar o dia: Plano em planejamento
    put(pg, PLAN, 'plano')
    shot(pg, 'm2_plano', ["T('.hbtn,button,a',/^\\s*Roteiro/)", "document.querySelector('[data-act=falta]')", "document.querySelector('.days')", "document.querySelector('.daycard [data-act=dest]')", "document.querySelector('.daycard [data-act=toSug]')", "document.querySelectorAll('.daycard .stop')[1]", "document.querySelectorAll('.daycard .leg')[1]"], 0, 900)
    # 3 Pernoite e custos da noite
    pg.evaluate("()=>[...document.querySelectorAll('.daycard .stop')].pop().click()"); pg.wait_for_timeout(600)
    shot(pg, 'm3_pernoite', ["T('#hospDet summary',/Hotel/)", "T('#sheet button,#sheet .chip',/^\\s*Hotel\\s*$/).parentElement", "T('label,button',/Café da manhã incluso/)", "T('label,button',/Na saída de amanhã|Ao chegar/)", "document.querySelector('#hValor')", "document.querySelector('#hJan')", "document.querySelector('#hTot')"], 444, 992, sheet=True)
    # 4 Na estrada: Diário
    pg.goto(U); put(pg, AND, 'diario')
    shot(pg, 'm4_diario', ["document.querySelector('[data-act=parada],[data-act=paradaSai]')", "document.querySelector('#app [data-act=reg][data-k=gasto]')", "document.querySelector('details.dmore summary')", "document.querySelector('[data-act=fech]')", "document.querySelector('details.dday summary')"], 0, 920)
    # 5 Resultado
    go(pg, 'resultado')
    shot(pg, 'm5_resultado', ["T('button,a,[data-act]',/Acerto/)", "T('.card',/Gasto real/)", "T('div',/^\\s*Km\\s*548/).parentElement", "T('.card',/DIA A DIA|Dia a dia/i)", "T('details summary,summary',/gráfico/i)"], 0, 860)
    # 5b Acerto
    go(pg, 'acerto')
    shot(pg, 'm5_acerto', ["T('.card',/participantes/)", "T('.card',/→|Carla/)", "document.querySelector('[data-act=copyWa]')"], 0, 900)
    # 6 Compartilhar
    put(pg, PLAN, 'config')
    pg.evaluate("()=>document.querySelector('[data-act=shareTrip]').click()"); pg.wait_for_timeout(500)
    shot(pg, 'm6_compartilhar', ["T('.sect,h2,div',/^\\s*Vai junto/i)", "T('.sect,h2,div',/^\\s*Fica com você/i)", "T('.sect,h2,div',/^\\s*Quem receber/i)", "T('#sheet button',/Enviar/)"], 0, 700, sheet=True)
    # 7 Backup
    go(pg, 'viagens'); pg.evaluate("()=>document.querySelector('[data-act=backup]').click()"); pg.wait_for_timeout(500)
    shot(pg, 'm7_backup', ["T('#sheet [data-act=bkSave]',/./)", "T('#sheet [data-act=bkPick]',/./)", "T('#sheet summary',/copiar e colar/)"], 0, 650, sheet=True)
    b.close()
for f in sorted(os.listdir(OUT)): print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, 'KB')
