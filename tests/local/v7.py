from playwright.sync_api import sync_playwright
R=[];ok=lambda n,c,x='':R.append((n,bool(c),x))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto('file:///tmp/test.html');pg.wait_for_timeout(400)
    r=pg.evaluate("""()=>{const V=window.__V,S=V.S();
      const t={id:'x',nome:'T',inicio:'2027-07-13',fim:'2027-07-13',pessoas:['A','B'],preco:6,margem:10,refeicao:{cafe:20,almoco:50,jantar:60,lanche:10,cafeAc:0,jantarAc:0},regs:[],dias:[{id:'d1',data:'2027-07-13',paradas:[
        {id:'s',tipo:'saida',local:'Casa',hora:'07:00',trecho:{}},
        {id:'a',tipo:'refeicao',local:'X',hora:'12:00',custo:100,trecho:{km:300,min:240,terreno:'estrada'}},
        {id:'m',tipo:'refeicao',local:'Y',hora:'15:00',custo:75,trecho:{km:100,min:60,terreno:'estrada'}},
        {id:'h',tipo:'hospedagem',local:'Z',hora:'18:00',hosp:{tipo:'hotel',valor:200,cafe:true},trecho:{km:100,min:60,terreno:'estrada'}}]}],v2:1};
      S.trips=[t];S.cur='x';V.migrate3(t);
      const ref=()=>V.calc(t).days[0].cc.refeicao;
      const a2=ref(),autoA=!!t.dias[0].paradas[1].custoAuto,autoM=!!t.dias[0].paradas[2].custoAuto;
      t.pessoas=['A'];const a1=ref();
      V.lockPlan(t);t.pessoas=['A','B','C'];const lk=ref();
      return {a2,a1,lk,autoA,autoM}}""")
    ok('almoço de 2 pessoas vira automático',r['autoA'],r)
    ok('valor digitado diferente (75) fica fixo',not r['autoM'],r)
    ok('mudar para 1 pessoa reduz almoço (50) e jantar (60)',abs((r['a2']-r['a1'])-110)<0.01,r)
    ok('plano travado não muda com participantes',abs(r['lk']-r['a1'])<0.01,r)
    ok('sem erros',not errs,errs);b.close()
f=[x for x in R if not x[1]];print(f'{len(R)-len(f)}/{len(R)} ok')
for x in f:print('FALHOU',x)
