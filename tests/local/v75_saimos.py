# 24/12 (Rubens, modelo 4): início do dia num toque
import os,sys,json;os.environ.setdefault('UXOUT','/tmp/v75');os.makedirs(os.environ['UXOUT'],exist_ok=True);os.environ['UXTRIP']='Pantanal';sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ux'));from ux import abrir,foto
pw,b,pg=abrir('viagens');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
ok=0;N=0
def chk(n,c,x=''):
    global ok,N;N+=1;ok+=bool(c);print(('ok  ' if c else 'FALHOU ')+n,'' if c else x)
def st():
    S=json.loads(pg.evaluate("localStorage.getItem('viajo.v1')"));return [x for x in S['trips'] if x['id']==S['cur']][0]
pg.goto(pg.url.split('#')[0]+'#diario');pg.wait_for_timeout(1200)
# 4: Saímos num toque (dia 2, depois de encerrar o dia 1)
pg.evaluate("""()=>{const S=JSON.parse(localStorage.getItem('viajo.v1'));const t=S.trips.find(x=>x.id===S.cur);t.status='andamento';t.dias.forEach((d,i)=>{const x=new Date(Date.UTC(2026,11,8+i));d.data=x.toISOString().slice(0,10)});t.inicio=t.dias[0].data;t.fim=t.dias[t.dias.length-1].data;const d0=t.dias[0];const P=d0.paradas;
t.regs=[{id:'s1',tipo:'saida',pid:P[0].id,ts:d0.data+'T07:30',hod:228400}];P.slice(1).forEach((p,i)=>{t.regs.push({id:'c'+i,tipo:'chegada',pid:p.id,ts:d0.data+'T'+String(9+i).padStart(2,'0')+':00',hod:i===P.length-2?228900:0});if(i<P.length-2)t.regs.push({id:'v'+i,tipo:'saida',pid:p.id,ts:d0.data+'T'+String(9+i).padStart(2,'0')+':30',hod:0})});t.fech={[d0.id]:d0.data+'T21:00'};localStorage.setItem('viajo.v1',JSON.stringify(S))}""")
pg.reload();pg.wait_for_timeout(1300);foto(pg,'saimos')
chk('botão Saímos com o hodômetro de ontem',pg.locator('#app [data-act=saimos]').count()==1 and '228.900' in pg.inner_text('#app'),pg.inner_text('#app')[:300])
n0=len(st()['regs']);pg.click('#app [data-act=saimos]');pg.wait_for_timeout(700);t=st();sv=[r for r in t['regs'] if r['tipo']=='saida']
chk('Saímos grava a saída com 228.900 num toque',len(t['regs'])==n0+1 and sv[-1]['hod']==228900 and pg.locator('#ov.show').count()==0,sv)
chk('barra Desfazer',pg.locator('#undoBar.show').count()==1 and 'Saída' in pg.inner_text('#undoBar'))
pg.click('#undoBar [data-act=undoChg]');pg.wait_for_timeout(600)
chk('Desfazer tira a saída',len(st()['regs'])==n0)
chk('"outra hora ou hodômetro" abre o formulário',pg.locator('#app a[data-act=regNext]').count()==1)
pg.click('#app a[data-act=regNext]');pg.wait_for_timeout(600);chk('formulário de saída aberto',pg.locator('#ov.show').count()==1 and pg.locator('#rHod').count()==1)
pg.keyboard.press('Escape');pg.wait_for_timeout(300)
chk('sem erros',not errs,errs)
print(f'{ok}/{N}');b.close();pw.stop()
