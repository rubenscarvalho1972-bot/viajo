# 16/12 (modelo aprovado, opção C): casa com lista do mapa e estado; sem escolher, o app pergunta qual quando o nome existe em mais de um estado
import os,sys,json
os.environ.setdefault('UXOUT','/tmp/v62');os.environ['UXAPP']='/tmp/test.html';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir,foto
R=[];ok=lambda n,c,x='':(R.append((n,bool(c))),print(('ok   ' if c else 'FALHOU ')+n,('' if c else str(x)[:400])))
SETUP="""c=>{const S=__V.S();S.trips=[];S.casa=c;delete S.casaGeo;delete S.geoAmb;S.car={modelo:'T',comb:'Gasolina',tanque:50,kml:{estrada:12,terra:9,offroad:6,trilha:5}};
 const t=__V.newTrip({nome:'BV',inicio:'2026-12-10',fim:'2026-12-11',pessoas:['A']});t.origem='casa';t.preco=6.5;
 t.dias[0].paradas=[{id:'s0',tipo:'saida',hora:'08:00',local:'',custo:0,nota:'',trecho:{km:0,min:0,terreno:'estrada'}},{id:'h1',tipo:'hospedagem',hora:'',local:'Lages (SC)',custo:0,nota:'',trecho:{km:0,min:0,terreno:'estrada',conf:true}}];
 t.dias[1].paradas=[{id:'s1',tipo:'saida',hora:'08:00',local:'',custo:0,nota:'',trecho:{km:0,min:0,terreno:'estrada'}},{id:'c1',tipo:'chegada',hora:'',local:'Lages (SC)',custo:0,nota:'',trecho:{km:0,min:0,terreno:'estrada'}}];
 S.trips.push(t);S.cur=t.id;__V.syncOrigins(t);localStorage.setItem('viajo.v1',JSON.stringify(S))}"""
st=lambda pg:pg.evaluate("()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));return {casa:S.casa,geo:S.casaGeo&&S.casaGeo.label,km:+S.trips[0].dias[0].paradas[1].trecho.km||0,amb:!!S.geoAmb}}")
def novo(pg,c):
    pg.evaluate(SETUP,c);pg.goto(pg.url.split('#')[0]+'#plano');pg.reload();pg.wait_for_timeout(4500)
pw,b,pg=abrir('vazio');err=[];pg.on('pageerror',lambda e:err.append(str(e)[:200]))
# 1) casa só "Chapecó": pergunta qual; escolher SC calcula
novo(pg,'Chapecó');tx=pg.inner_text('#app')
ok('pergunta "Qual Chapecó?" no dia 1','Qual "Chapecó"?' in tx and 'SC' in tx,tx[:600])
s1=st(pg);ok('não escolheu sozinho (sem ponto, 0 km)',not s1['geo'] and s1['km']==0,s1)
foto(pg,'1_pergunta')
pg.locator('[data-act=geoAmb]').first.click();pg.wait_for_timeout(500);foto(pg,'2_lista')
bt=pg.locator('[data-act=geoAmbPick]');ok('lista com os 4 estados',bt.count()==4 and 'Santa Catarina' in pg.inner_text('#sheet'),pg.inner_text('#sheet'))
bt.filter(has_text='Santa Catarina').first.click();pg.wait_for_timeout(4000)
s2=st(pg);ok('escolheu SC: casa "Chapecó - SC", ponto SC, dia 1 com ~311 km',s2['casa']=='Chapecó - SC' and s2['geo']=='Chapecó (SC)' and 250<s2['km']<400 and not s2['amb'],s2)
ok('pergunta some depois de escolher','Qual "Chapecó"?' not in pg.inner_text('#app'))
# 2) Perfil: digitar mostra a lista com o estado; tocar grava o ponto
novo(pg,'Chapecó - SC');s3=st(pg)
ok('"Chapecó - SC" (sem vírgula) cai em SC sem perguntar',s3['geo']=='Chapecó (SC)' and s3['km']>250 and not s3['amb'],s3)
pg.evaluate("()=>{const a=document.createElement('a');a.dataset.act='casa';a.href='#';document.body.appendChild(a);a.click()}");pg.wait_for_timeout(600)
ok('casa salva mostra "No mapa: Chapecó (SC)"','No mapa:' in pg.inner_text('#sheet') and 'Chapecó (SC)' in pg.inner_text('#sheet'),pg.inner_text('#sheet'))
pg.fill('#hCasa','');pg.type('#hCasa','Lages',delay=30);pg.wait_for_timeout(1800);foto(pg,'3_digitando')
sh=pg.inner_text('#sheet');ok('lista com UF e dica do estado',pg.locator('[data-act=pkPick]').count()>=2 and 'Santa Catarina' in sh and 'estado (UF)' in sh,sh)
pg.locator('[data-act=pkPick]').filter(has_text='Santa Catarina').first.click();pg.wait_for_timeout(400);foto(pg,'4_escolhido')
ok('campo vira "Lages - SC" e mostra No mapa',pg.input_value('#hCasa')=='Lages - SC' and 'No mapa:' in pg.inner_text('#sheet'),pg.input_value('#hCasa'))
pg.click('[data-act=sheetOk]');pg.wait_for_timeout(4000);s4=st(pg)
ok('salvou o ponto escolhido e refez o dia 1 (Lages → Lages ~0 km)',s4['casa']=='Lages - SC' and s4['geo']=='Lages (SC)' and s4['km']<5,s4)
# 3) Nova viagem: campo de casa também mostra a lista
pg.evaluate("()=>{const S=__V.S();S.casa='';delete S.casaGeo;localStorage.setItem('viajo.v1',JSON.stringify(S))}");pg.goto(pg.url.split('#')[0]+'#');pg.reload();pg.wait_for_timeout(1200)
pg.evaluate("()=>{const a=document.createElement('a');a.dataset.act='newTrip';a.href='#';document.body.appendChild(a);a.click()}");pg.wait_for_timeout(700)
if pg.locator('#nCasa').count():
    pg.type('#nCasa','Chapecó',delay=30);pg.wait_for_timeout(1800);foto(pg,'5_novaviagem')
    ok('Nova viagem: lista no campo de casa',pg.locator('[data-act=pkPick]').count()>=2,pg.inner_text('#sheet')[:400])
else: ok('Nova viagem: campo de casa aberto',False,pg.inner_text('body')[:300])
ok('sem erros',not err,err)
b.close();pw.stop()
print(f"{sum(c for _,c in R)}/{len(R)}"+(' ok' if all(c for _,c in R) else ''))
