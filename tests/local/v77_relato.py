# 24/12 (Rubens, modelo 2): relato do dia por voz no Encerrar — completa as paradas registradas e cria as que faltaram
import os,sys,json;os.environ.setdefault('UXOUT','/tmp/v77');os.makedirs(os.environ['UXOUT'],exist_ok=True);os.environ['UXTRIP']='Pantanal';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir,foto
pw,b,pg=abrir('viagens');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
ok=0;N=0
def chk(n,c,x=''):
    global ok,N;N+=1;ok+=bool(c);print(('ok  ' if c else 'FALHOU ')+n,'' if c else x)
def st():
    S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));return [x for x in S['trips'] if x['id']==S['cur']][0]
pg.goto(pg.url.split('#')[0]+'#diario');pg.wait_for_timeout(1200)
pg.evaluate("""()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.id===S.cur);t.status='andamento';t.np=3;t.dias.forEach((d,i)=>{const x=new Date(Date.UTC(2026,11,9+i));d.data=x.toISOString().slice(0,10)});t.inicio=t.dias[0].data;t.fim=t.dias[t.dias.length-1].data;
const d0=t.dias[0],D=d0.data;t.regs=[{id:'s1',tipo:'saida',pid:d0.paradas[0].id,ts:D+'T07:30',hod:228400},{id:'x1',tipo:'extra',ts:D+'T10:40',ate:D+'T11:00',local:'Posto Graal',acts:['abastecimento'],hod:228560,dia:0},{id:'x2',tipo:'extra',ts:D+'T12:50',ate:D+'T13:40',local:'Restaurante Vale',acts:['refeicao'],dia:0}];localStorage.setItem('viajo.v1',JSON.stringify(S))}""")
pg.reload();pg.wait_for_timeout(1300)
P=st()['pessoas']
pg.locator('#app [data-act=fech]').first.scroll_into_view_if_needed();pg.wait_for_timeout(300);pg.locator('#app [data-act=fech]').first.click(timeout=10000)
pg.wait_for_timeout(700)
chk('Encerrar tem "Fechar o dia" com Falar',pg.locator('#sheet #fDia').count()==1 and 'Fechar o dia' in pg.inner_text('#sheet'))
p1=P[1] if len(P)>1 else P[0]
pg.fill('#fDia',f'abastecemos no Graal 280 reais 40 litros. Depois almoço no restaurante vale 90 reais {p1} pagou. Depois às 15:20 pedágio 8,90. Aí mercado bom compras 45 reais. Dia lindo, estrada boa')
pg.wait_for_timeout(900);foto(pg,'relato')
m=pg.inner_text('#fDiaMsg');print(m)
chk('completa o Posto Graal (abastecimento 280, 40 L)','completa' in m and 'Posto Graal' in m and '280' in m,m)
chk('completa o Restaurante Vale com quem pagou','Restaurante Vale' in m and (p1 in m or len(P)<2),m)
chk('cria o pedágio das 15:20 e o mercado','+ nova' in m and '15:20' in m and 'Mercado Bom' in m,m)
pg.click('#sheet [data-act=diaLancar]');pg.wait_for_timeout(700)
t=st();G=[r for r in t['regs'] if r['tipo']=='gasto']
chk('gasolina 280 / 40 L na parada do Graal',any(g['cat']=='combustivel' and g['valor']==280 and g.get('litros')==40 and g['em']=='r:x1' and g.get('hod')==228560 for g in G),G)
chk('almoço 90 no Vale, pago por '+p1,any(g['cat']=='refeicao' and g['valor']==90 and g['em']=='r:x2' and g['por']==(1 if len(P)>1 else 0) for g in G),G)
ex=[r for r in t['regs'] if r['tipo']=='extra' and r.get('relato')]
chk('paradas novas: pedágio às 15:20 e Mercado Bom',len(ex)==2 and any(r['ts'].endswith('15:20') for r in ex) and any(r['local']=='Mercado Bom' for r in ex),ex)
chk('pedágio 8,90 e compras 45 lançados',any(g['cat']=='pedagio' and abs(g['valor']-8.9)<1e-6 for g in G) and any(g['valor']==45 for g in G),G)
chk('29/12: no Relato do dia só o que não virou gasto','Dia lindo' in pg.input_value('#rRel') and '280' not in pg.input_value('#rRel'),pg.input_value('#rRel'))
chk('registro de frases',any(f.get('botao')=='diaLancar' for f in json.loads(pg.evaluate("localStorage.getItem('viajo.v1')")).get('falaLog',[])))
pg.fill('#fDia','almoço no restaurante vale 90 reais');pg.wait_for_timeout(900)
chk('repetir não duplica (o Vale já tem o almoço)','Lançar' not in pg.inner_text('#fDiaMsg'),pg.inner_text('#fDiaMsg'))
pg.fill('#fDia','bla bla');pg.wait_for_timeout(900)
chk('frase sem nada útil: dica',"Não achei" in pg.inner_text('#fDiaMsg'))
# usuário novo (S2): horas, quantidades, nome parcial, encerrar sem Lançar
pg.fill('#fDia','às 16h pedágio 7,50. lá pelas cinco passamos em 3 pedágios de 8,90');pg.wait_for_timeout(900);m=pg.inner_text('#fDiaMsg')
chk('"às 16h pedágio 7,50" = 16:00 e R$ 7,50','16:00' in m and '7,50' in m and '23,50' not in m,m)
chk('"3 pedágios de 8,90" = R$ 26,70 às 17:00','26,70' in m and '17:00' in m,m)
pg.fill('#fDia','almoço no vale 90 reais');pg.wait_for_timeout(900)
chk('nome parcial ("vale") não duplica','Lançar' not in pg.inner_text('#fDiaMsg'),pg.inner_text('#fDiaMsg'))
pg.fill('#fDia','meio-dia almoço 95');pg.wait_for_timeout(900);m=pg.inner_text('#fDiaMsg')
chk('"meio-dia" vira hora, não nome','Meio' not in m and '12:00' in m,m)
pg.fill('#fDia','lanche 33 reais');pg.wait_for_timeout(600)
pg.click('#sheet [data-act=sheetOk]');pg.wait_for_timeout(900)
t=st();chk('Encerrar sem Lançar: o relato entra mesmo assim',any(g['tipo']=='gasto' and g['valor']==33 for g in t['regs']),[g for g in t['regs'] if g['tipo']=='gasto'][-2:])
chk('sem erros',not errs,errs)
print(f'{ok}/{N}');b.close();pw.stop()
