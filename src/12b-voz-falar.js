function wnum(N,i){/* → {n,len} ou null */let tot=0,grp=0,last=Infinity,j=i,used=0;while(j<N.length){const w=N[j];if(w==='mil'){grp=(grp||1)*1000;tot+=grp;grp=0;last=1000;j++;used=j;if(N[j]==='e'&&FW1[N[j+1]]!=null){j++}continue}const v=FW1[w];if(v==null)break;const mag=v>=100?100:v>=20?10:1;if(used&&!(mag<last||last===1000))break;if((w==='um'||w==='uma')&&!used&&!/^(mil|reais|real|litros?|centavos?)$/.test(N[j+1]||''))break;grp+=v;last=mag;j++;used=j;if(N[j]==='e'&&(FW1[N[j+1]]!=null)){const v2=FW1[N[j+1]],m2=v2>=100?100:v2>=20?10:1;if(m2<mag){j++;continue}}if(N[j]==='mil')continue;break}
  if(!used)return null;return {n:tot+grp,len:used-i}}
function fnum(w){w=String(w).replace(/^r\$/,'');if(!/^\d/.test(w))return null;let s=w.replace(/[^\d.,]/g,'');if(!s)return null;if(/^\d{1,3}(\.\d{3})+(,\d+)?$/.test(s))s=s.replace(/\./g,'').replace(',','.');else if(/,/.test(s))s=s.replace(/\./g,'').replace(',','.');const n=parseFloat(s);return isFinite(n)?n:null}
const FPLACE=/^(restaurante|lanchonete|churrascaria|padaria|posto|pousada|hotel|parque|museu|conveniencia|mercado|supermercado|farmacia|cafeteria|pizzaria|hamburgueria|loja)$/;
/* ctx: {pessoas, cands:[{id,nome}]} → {onde,ondeNome,hod,hora,acts,v:{k:{valor,litros,cheio,ref,por,soma}},por,nao:[…],ent:[…]} */
function parseFala(txt,ctx){ctx=ctx||{};const R={acts:[],v:{},nao:[],ent:[]};
  let raw=String(txt||'').replace(/(\d)\s*,\s*(\d)/g,'$1,$2').replace(/(\d+)\s+v[ií]rgula\s+(\d+)/gi,'$1,$2').replace(/r\$\s*/gi,'r$').replace(/(\d)\s*(l|lts?|litros?)\b/gi,'$1 litros').replace(/[;!?()"]/g,' ').replace(/,(\s)/g,' , ').replace(/\.(\s|$)/g,' , ');
  const W=raw.split(/\s+/).filter(Boolean),N=W.map(w=>fnorm(w).replace(/[.]+$/,''));let cur=null,lastVal=null,lastNum=null,lastWasHod=false,un=[],lead=[],leadOn=true,seenKey=false,neg=false,corr=false;
  const flushUn=()=>{if(un.length){R.nao.push(un.join(' '));un=[]}};const P=(ctx.pessoas||[]).map((n,i)=>({i,n:fnorm(n).split(/\s+/)[0]}));const isP=w=>P.find(x=>x.n&&x.n===w);
  const setV=(k,f,x)=>{R.v[k]=R.v[k]||{};R.v[k][f]=x};const addAct=k=>{if(!R.acts.includes(k))R.acts.push(k)};const PE=[];/* quem pagou: {i,p,dir} */
  const stopLead=()=>{leadOn=false};
  const putVal=(k,n,i)=>{const o=R.v[k]||{};if(corr||o.valor==null){setV(k,'valor',n)}else if(k==='pedagio'&&!corr){setV(k,'soma',(o.soma||[o.valor]).concat(n));setV(k,'valor',+(o.valor+n).toFixed(2))}else setV(k,'valor',n);corr=false;lastVal={k,i}};
  for(let i=0;i<N.length;i++){const w=N[i],wr=W[i].replace(/[.]+$/,'');if(!w)continue;
    if(w===','){if(un.length)flushUn();if(lead.length)stopLead();continue}
    /* hora: "às 10:30" */if(/^\d{1,2}[:h]\d{2}$/.test(w)){R.hora=w.replace('h',':').padStart(5,'0');continue}
    /* correção: "não foi 95", "na verdade 95", "aliás 95", "corrige 95" */if((w==='nao'&&N[i+1]==='foi')||(w==='na'&&N[i+1]==='verdade')||w==='alias'||/^corrig/.test(w)){corr=true;if(N[i+1]==='foi'||N[i+1]==='verdade')i++;seenKey=true;stopLead();continue}
    if(w==='nao'||w==='sem'){neg=true;continue}
    /* quem pagou */
    if(/^(pagou|pago|paga|pagaram|pagando)$/.test(w)||(w==='quem'&&/^pag/.test(N[i+1]||''))){if(w==='quem')i++;let j=i+1;while(N[j]&&/^(o|a|foi|quem)$/.test(N[j]))j++;const after=isP(N[j]),before=isP(N[i-1])||(N[i-2]&&/^(o|a)$/.test(N[i-1])?null:null);
      if(after){PE.push({i,p:after.i,dir:-1});i=j}else if(isP(N[i-1])){PE.push({i,p:isP(N[i-1]).i,dir:1})}else if(N[j]&&!FSTOP.has(N[j])&&!/^\d/.test(N[j])&&!FCAT.some(([re])=>re.test(N[j]))&&!FHOD.test(N[j])){R.nao.push(W[j]+' (não está na viagem)');i=j}else if(lead.length&&!isP(N[i-1])&&leadOn&&lead.length<=2&&!seenKey){R.nao.push(lead.join(' ')+' (não está na viagem)');lead=[]}
      seenKey=true;stopLead();flushUn();continue}
    if(w==='eu'&&/^pag/.test(N[i+1]||'')){PE.push({i,p:0,dir:1});i++;seenKey=true;stopLead();continue}
    if(w==='paguei'){PE.push({i,p:0,dir:1});seenKey=true;stopLead();continue}
    if(isP(w)&&/^pag/.test(N[i+1]||'')){continue}
    if(isP(w)&&(N[i-1]==='a'||N[i-1]==='o')&&/^pag/.test(N[i+1]||''))continue;
    /* tanque */if(/^(completei|completou|completamos|enchi|enchemos|cheio)$/.test(w)||(w==='tanque'&&N[i+1]==='cheio')){setV('abastecimento','cheio',!neg);addAct('abastecimento');if(w==='tanque')i++;neg=false;seenKey=true;stopLead();cur='abastecimento';flushUn();continue}
    if(/^(parcial|meio)$/.test(w)){setV('abastecimento','cheio',false);continue}
    if(FHOD.test(w)){lastWasHod=true;seenKey=true;stopLead();flushUn();continue}
    /* nome de lugar no começo: "restaurante do Zé", "posto Ipiranga" */if(leadOn&&!seenKey&&!lead.length&&FPLACE.test(w)&&N[i+1]&&!/^\d/.test(N[i+1])&&!FCAT.some(([re])=>re.test(N[i+1]))&&!FHOD.test(N[i+1])){lead.push(W[i]);continue}
    if(leadOn&&lead.length&&!seenKey&&/^(do|da|de|dos|das)$/.test(w)&&N[i+1]&&!FCAT.some(([re])=>re.test(N[i+1]))){lead.push(W[i]);continue}
    let cat=null;if(!(w==='outro'||w==='outra')||!N[i+1]||!FCAT.some(([re,k])=>re.test(N[i+1])&&k!=='outro'))for(const [re,k] of FCAT)if(re.test(w)){cat=k;break}
    if(w==='outro'||w==='outra'){if(!cat)continue}
    if(cat){neg=false;const [k,ref]=cat.split(':');cur=k;addAct(k);if(ref)setV(k,'ref',ref);seenKey=true;stopLead();lastWasHod=false;flushUn();
      /* "85 reais de almoço": número logo antes (até 3 palavras) */if(lastNum&&lastNum.free&&i-lastNum.i<=3&&k!=='descanso'&&R.v[k]?.valor==null){putVal(k,lastNum.n,i);lastNum.free=false}continue}
    let n=fnum(wr),len=1;if(n==null){const x=wnum(N,i);if(x){n=x.n;len=x.len}}
    if(n!=null){seenKey=true;stopLead();flushUn();i+=len-1;const nx=N[i+1]||'';
      if(/^litros?$/.test(nx)){setV('abastecimento','litros',n);addAct('abastecimento');cur='abastecimento';i++;lastNum=null;continue}
      if(/^centavos?$/.test(nx)){if(lastVal&&R.v[lastVal.k]){setV(lastVal.k,'valor',+(Math.floor(R.v[lastVal.k].valor)+n/100).toFixed(2))}else if(lastNum&&lastNum.free){lastNum.n=+(Math.floor(lastNum.n)+n/100).toFixed(2);lastNum.i=i+1}i++;continue}
      if(lastWasHod||(n>=10000&&Number.isInteger(n)&&!/^r\$/.test(wr))){R.hod=Math.round(n);lastWasHod=false;continue}
      /* "98 e 50" = R$ 98,50 */if(N[i-len]==='e'&&lastVal&&lastVal.i>=i-len-3&&n<100&&Number.isInteger(R.v[lastVal.k].valor)&&!/^(reais|real)$/.test(N[i-len-1]||'')){setV(lastVal.k,'valor',+(R.v[lastVal.k].valor+n/100).toFixed(2));lastVal.i=i;continue}
      if(nx==='reais'||nx==='real')i++;
      if(cur&&R.v[cur]?.valor===n&&!corr){continue}if(cur&&cur!=='descanso'&&(corr||R.v[cur]?.valor==null||(cur==='pedagio'&&N.slice(Math.max(0,i-4),i).some(x=>/^pedagio/.test(x))))){putVal(cur,n,i);lastNum=null}else lastNum={n,free:true,i};
      continue}
    if(/^(quebrados?|trocados?|poucos?|uns|umas)$/.test(w))continue;
    if(FSTOP.has(w)||/^(ir|marcando|tomar|tomei|comi|comer|botei|coloquei|pus|mais|ou|tanque|manha|lavei|lavar|comprei|comprar|passei|peguei|pegar|carro|agua|gelo|pao|refri|refrigerante|cerveja|lanchinho|coisa|coisas)$/.test(w)){if(/^(botei|coloquei|pus|lavei|lavar|comprei|comprar|marcando|tomei|tomar|peguei)$/.test(w)){stopLead();seenKey=true;if(/^(lavei|lavar)$/.test(w)){cur='outro';addAct('outro')}if(/^(comprei|comprar)$/.test(w)){cur='compras';addAct('compras')}}if(leadOn&&lead.length&&!/^(e|ou)$/.test(w))stopLead();if(un.length)un.push(W[i]);continue}
    if(leadOn&&!seenKey){lead.push(W[i]);continue}
    un.push(W[i])}
  flushUn();if(lastNum&&lastNum.free)R.nao.push(nf(lastNum.n,2)+' (de quê?)');
  R.nao=R.nao.map(x=>x.replace(/^(e|de|do|da|no|na|o|a|com)\s+/i,'').trim()).filter(x=>x&&!FSTOP.has(fnorm(x)));
  /* quem pagou: um nome vale para tudo; vários nomes, cada um para a coisa mais perto */
  if(PE.length===1)R.por=PE[0].p;else if(PE.length>1){const pos={};N.forEach((w,i)=>{for(const [re,k] of FCAT)if(re.test(w)){const kk=k.split(':')[0];(pos[kk]=pos[kk]||[]).push(i)}});R.acts.forEach(k=>{let best=null;(pos[k]||[]).forEach(ci=>PE.forEach(e=>{const d=Math.abs(e.i-ci)+((e.dir===1&&ci<e.i)||(e.dir===-1&&ci>e.i)?3:0);if(!best||d<best.d)best={d,p:e.p}}));if(best)setV(k,'por',best.p)});const ps=new Set(R.acts.map(k=>R.v[k]?.por).filter(x=>x!=null));if(ps.size===1)R.por=[...ps][0]}
  /* começo da frase sem palavra-chave = o lugar */const ln=lead.join(' ').replace(/^(no|na|em|ao|o|a)\s+/i,'').replace(/[.,]+$/,'').trim();
  if(ln){const c=(ctx.cands||[]).find(x=>{const a=fnorm(x.nome),b=fnorm(ln);return a&&b&&(a.includes(b)||b.includes(a.replace(/^(posto|restaurante|hotel)\s+/,'')))});if(c){R.onde=c.id;R.ondeNome=c.nome}else{R.onde='outro';R.ondeNome=ln.replace(/(^|\s)\S/g,m=>m.toUpperCase()).replace(/ (Do|Da|De|Dos|Das) /g,m=>m.toLowerCase())}}
  const E=[];if(R.ondeNome)E.push('<b>'+esc(R.ondeNome)+'</b>');if(R.hora)E.push('às <b>'+R.hora+'</b>');if(R.hod)E.push('hodômetro <b>'+nf(R.hod)+'</b>');
  const multi=R.acts.some(k=>R.v[k]?.por!=null)&&R.por==null;
  R.acts.forEach(k=>{const v=R.v[k]||{},nm=k==='refeicao'?(v.ref==='lanche'?'Lanche':v.ref==='almoco'?'Almoço':'Refeição'):PACTN[k];let s='<b>'+nm+'</b>';if(v.litros)s+=' '+String(+(+v.litros).toFixed(3)).replace('.',',')+' L';if(v.valor)s+=' <b>'+brl(v.valor)+'</b>'+(v.soma?' ('+v.soma.map(x=>nf(x,2)).join(' + ')+')':'');if(k==='abastecimento')s+=v.cheio===false?' · não completou':v.cheio?' · tanque cheio':' · tanque cheio? (se não, diga "não completei")';if(multi&&v.por!=null&&ctx.pessoas)s+=' · pagou '+esc(ctx.pessoas[v.por]||'');E.push(s)});
  if(R.por!=null&&ctx.pessoas)E.push('pagou <b>'+esc(ctx.pessoas[R.por]||'')+'</b>');R.ent=E;return R}
/* põe o que entendeu nos campos: só mexe no que a frase mudou (não desfaz a correção à mão) e desfaz o que a frase deixou de dizer */
function falaApply(){const t=T(),box=$('#pFalaMsg'),txt=val('pFala');if(!box)return;
  const cands=[...document.querySelectorAll('#sheet .chips[data-name=pOnde] button')].filter(b=>b.dataset.v!=='outro').map(b=>({id:b.dataset.v,nome:b.textContent}));
  const R=parseFala(txt,{pessoas:t.pessoas,cands});const prev=ui.falaSet||{},now={};
  const chipSet=(name,v,on)=>{const b=document.querySelector(`#sheet .chips[data-name=${name}] button[data-v="${v}"]`);if(b&&b.classList.contains('on')!==on)b.click()};
  const want=(key,v)=>{now[key]=v};
  if(R.onde&&$('#pOndeBox'))want('onde',R.onde+'|'+(R.ondeNome||''));if(R.hod&&$('#rHod'))want('rHod',String(R.hod));if(R.hora&&$('#rTs'))want('hora',R.hora);
  R.acts.forEach(k=>{const pre=prev['act:'+k]==null&&document.querySelector(`#sheet .chips[data-name=pAct] button[data-v="${k}"].on`);want('act:'+k,prev['act:'+k]==='pre'||pre?'pre':1);const v=R.v[k]||{};if(k==='abastecimento'){if(v.litros)want('pLit',String(+(+v.litros).toFixed(3)).replace('.',','));if(v.cheio!=null)want('cheio',v.cheio?1:0)}if(k==='refeicao'&&v.ref)want('ref',v.ref);if(v.valor!=null)want('pV_'+k,nf(v.valor,2).replace(/\./g,''))});
  if(R.por!=null)want('por',String(R.por));
  /* aplica o que mudou */
  for(const [key,v] of Object.entries(now)){if(prev[key]===v)continue;
    if(key==='onde'){const [id,nm]=v.split('|');ui.pOndeAuto=false;chipSet('pOnde',id,true);if(id==='outro'&&nm){const e=$('#rLocal');if(e){e.value=nm;e.dispatchEvent(new Event('input',{bubbles:true}))}}}
    else if(key==='hora'){const e=$('#rTs');if(e){e.value=String(e.value||nowL()).slice(0,11)+v;e.dispatchEvent(new Event('input',{bubbles:true}))}}
    else if(key.startsWith('act:')){$('#pActW')?.classList.remove('hid');chipSet('pAct',key.slice(4),true)}
    else if(key==='cheio')chipSet('pCheio','1',!!v);else if(key==='ref')chipSet('pRef',v,true);else if(key==='por'){chipSet('pPay',v,true);$('#pPayW')?.classList.remove('hid')}
    else{const e=$('#'+key);if(e){e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}}}
  /* desfaz o que a frase dizia antes e não diz mais (se ninguém mexeu) */
  for(const [key,v] of Object.entries(prev)){if(key in now)continue;
    if(key.startsWith('act:')){if(v!=='pre')chipSet('pAct',key.slice(4),false)}else if(key==='onde'){}else if(key==='cheio'||key==='ref'||key==='por'||key==='hora'){}else{const e=$('#'+key);if(e&&e.value===v){e.value='';e.dispatchEvent(new Event('input',{bubbles:true}))}}}
  ui.falaSet=now;ui.falaPorBy=null;
  const by={};R.acts.forEach(k=>{if(R.v[k]?.por!=null)by[k]=R.v[k].por});if(Object.keys(by).length&&R.por==null){ui.falaPorBy=by;const l=$('#pPayLbl');if(l)l.textContent='como na frase';$('#pPayW')?.classList.remove('hid')}
  if(ui.pMode==='cheg'){const sv=R.acts.some(k=>R.v[k]?.valor!=null);if(sv!==!!ui.pShowVals){ui.pShowVals=sv;paradaSync()}}
  box.innerHTML=!txt.trim()?'':(R.ent.length?`<div class="gmsg okk" style="margin-top:6px">Entendi: ${R.ent.join(' · ')}</div>`:'')+(R.nao.length?`<div class="xs fNao" style="color:var(--or);margin-top:4px">Não entendi: "${esc(R.nao.join('", "'))}"</div>`:'')+`<div id="pFalaFalta">${txt.trim()?falaFalta():''}</div>`}
/* o que ainda falta nesta tela, para dizer na próxima fala */
function falaFalta(){const F=[],on=chipVals('pAct');if(ui.pMode==='cheg'&&$('#rHod')&&!val('rHod')&&on.includes('abastecimento')&&!/livre/i.test($('#shT')?.textContent||''))F.push('hodômetro');if(ui.pMode==='cheg'&&chipVal('pOnde')==='outro'&&!val('rLocal')&&!(on.length===1&&on[0]==='pedagio'))F.push('nome do lugar');
  const showV=ui.pMode!=='cheg'||ui.pShowVals||(on.length===1&&on[0]==='pedagio');if(showV)on.filter(k=>k!=='descanso').forEach(k=>{if(!val('pV_'+k))F.push('valor '+(k==='refeicao'?'da refeição':k==='abastecimento'?'do abastecimento':'de '+PACTN[k].toLowerCase()));if(k==='abastecimento'&&!val('pLit'))F.push('litros')});
  if(!on.length&&ui.pMode==='cheg'&&chipVal('pOnde')==='outro')F.push('o que vão fazer');return F.length?`<div class="xs fFalta" style="color:var(--a);margin-top:4px">Falta: ${esc(F.join(', '))}. Toque em Falar de novo e diga só isso.</div>`:''}
/* 23/12 (Rubens): registro das falas, só neste celular, para corrigir o que o app não entendeu — vai no backup e pode ser enviado à parte */
function falaLog(o){try{S.falaLog=(S.falaLog||[]).concat([{ts:nowL(),v:APPV,...o}]).slice(-300);save()}catch(e){}}
function falaSnap(){const txt=x=>{const e=$(x);return e?e.textContent.trim():''};const vals={};document.querySelectorAll('#sheet input[id^=pV_],#sheet #pLit,#sheet #rHod,#sheet #rLocal').forEach(e=>{if(e.value)vals[e.id]=e.value});
  return {modo:ui.pMode||'',titulo:txt('#shT'),ouvido:(ui.falaHeard||[]).slice(),texto:val('pFala'),entendi:txt('#pFalaMsg .okk'),naoEntendi:[...document.querySelectorAll('#pFalaMsg .fNao')].map(e=>e.textContent.trim()).join(' | '),onde:txt('#pOndeLbl'),marcado:chipVals('pAct'),pagou:txt('#pPayLbl'),campos:vals,pergunta:ui.pMode==='pend'&&ui.pendQ?ui.pendQ.q:''}}
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('#sheet [data-act=sheetOk],#sheet [data-act=paradaSaiSem],#sheet [data-act=pendSem]');if(!b||!$('#pFala'))return;if(!val('pFala')&&!(ui.falaHeard||[]).length)return;const snap={...falaSnap(),botao:b.dataset.act==='sheetOk'?b.textContent.trim():b.dataset.act},box=$('#pFala');/* só registra se salvou de verdade (a tela fechou ou mudou) */setTimeout(()=>{if(!document.body.contains(box)||!$('#ov.show'))falaLog(snap)},350)},true);
function falaBox(id,ph){ui.falaHeard=[];falaOn=null;falaBusy=false;falaSeq++;return `<button type="button" class="btn" style="width:100%;min-height:60px;font-size:21px" data-act="falar" data-t="${id}">${ic('mic',22)}Falar</button><div class="xs mu" style="text-align:center;margin:4px 0">toque, fale e espere · ou escreva abaixo</div><textarea class="inp" id="${id}" style="height:64px;font-size:17px" placeholder="${ph||'Ex.: abasteci 40 litros 280 reais, almoço 85,90, pagou Ari'}"></textarea><div id="${id}Msg"></div>`}
/* microfone: plugin de voz do Android (APK) ou o do navegador */
let falaOn=null,falaSeq=0,falaBusy=false,falaTgt=null;
/* 23/12 (Rubens, "Isso"): tocar, falar e aceitar sozinho na pausa; não trava (volta sozinho); botão vermelho "Ouvindo… pode falar"; vibra ao começar e ao terminar; o texto aparece enquanto fala */
function falaVib(ms){try{navigator.vibrate&&navigator.vibrate(ms)}catch(e){}}
function falaErr(m){m=String(m||'');return /\b9\b|permiss/i.test(m)?'Sem permissão para o microfone. Libere em Configurações › Apps › Viajô.':/\b8\b|busy/i.test(m)?'O microfone estava ocupado. Toque e fale de novo.':/\b[67]\b|no match|speech timeout|didn.t (understand|match)/i.test(m)?'Não ouvi nada. Toque e fale de novo.':/\b[12]\b|network|not available|unavailable|offline/i.test(m)?'Sem internet e sem o português offline no celular. Escreva no campo, ou baixe o português offline nas configurações de voz do Google.':'Não entendi a fala. Tente de novo ou escreva.'}
async function falar(btn,targetId){const out=$('#'+targetId);if(!out)return;const SR=window.Capacitor?.Plugins?.SpeechRecognition,W=window.SpeechRecognition||window.webkitSpeechRecognition;
  /* 01/01 (usuário novo S8): tocar noutro Falar enquanto um ouve — desliga o que ouvia e já começa o novo */
  if(falaOn){const same=falaTgt===targetId;try{falaOn()}catch(e){}if(same)return;for(let i=0;i<20&&falaBusy;i++)await new Promise(r=>setTimeout(r,100))}if(falaBusy)return;falaBusy=true;falaTgt=targetId;
  const lab=`${ic('mic',22)}${btn.dataset.lab||'Falar'}`,live=$('#'+targetId+'Live')||(()=>{const d=document.createElement('div');d.id=targetId+'Live';d.className='sm';d.style.cssText='text-align:center;color:var(--a);margin:4px 0';btn.insertAdjacentElement('afterend',d);return d})();
  const seq=++falaSeq;let finished=false,heard='',wd=null,subs=[],t0=0,sawStart=false,stopping=false;
  const mine=()=>seq===falaSeq&&document.body.contains(btn);
  const cleanup=()=>{clearTimeout(wd);subs.forEach(h=>{try{h.remove&&h.remove()}catch(e){}});subs=[]};
  const setOn=()=>{btn.innerHTML=ic('mic',22)+'Ouvindo… pode falar';btn.style.background='var(--rd,#d33)';btn.style.borderColor='var(--rd,#d33)';live.textContent='';falaVib(40)};
  const done=(txt,err)=>{if(finished)return;finished=true;cleanup();falaBusy=false;if(!mine())return;falaOn=null;btn.innerHTML=lab;btn.style.background='';btn.style.borderColor='';live.textContent='';falaVib([30,60,30]);
    if(txt){ui.falaHeard=(ui.falaHeard||[]).concat([txt]);out.value=(out.value.trim()?out.value.trim()+' ':'')+txt;out.dispatchEvent(new Event('input',{bubbles:true}))}else{ui.falaHeard=(ui.falaHeard||[]).concat([err?'(erro: '+String(err).slice(0,120)+')':'(nada)']);toast(err||'Não ouvi nada. Toque e fale de novo.')}};
  /* pede para parar e espera o resultado final um pouco (é melhor que o parcial) */const finish=()=>{if(stopping||finished)return;stopping=true;try{SR&&SR.stop&&SR.stop()}catch(e){}clearTimeout(wd);wd=setTimeout(()=>done(heard),1500)};
  const arm=ms=>{clearTimeout(wd);wd=setTimeout(()=>{if(SR)finish();else done(heard)},ms)};
  if(SR&&window.Capacitor?.isNativePlatform?.()){try{falaOn=()=>{};/* trava enquanto prepara */const av=await SR.available();if(!av||!av.available){falaOn=null;falaBusy=false;toast('O reconhecimento de voz não está disponível neste celular. Escreva no campo.');return}let pm=await SR.checkPermissions().catch(()=>null);if(!pm||pm.speechRecognition!=='granted')pm=await SR.requestPermissions();if(pm&&pm.speechRecognition&&pm.speechRecognition!=='granted'){falaOn=null;falaBusy=false;toast('Sem permissão para o microfone. Libere em Configurações › Apps › Viajô.');return}
      if(!mine()){falaOn=null;falaBusy=false;return}
      try{subs.push(await SR.addListener('partialResults',d=>{if(finished||!mine())return;const m=(d&&d.matches&&d.matches[0])||'';if(m){heard=m;live.textContent='“'+m+'”';if(!stopping)arm(3500)}}))}catch(e){}
      try{subs.push(await SR.addListener('listeningState',d=>{if(finished||!mine())return;if(d&&d.status==='started')sawStart=true;/* o 'stopped' de uma escuta anterior não encerra esta */if(d&&d.status==='stopped'&&(sawStart||Date.now()-t0>1500))setTimeout(()=>done(heard),300)}))}catch(e){}
      falaOn=()=>finish();setOn();t0=Date.now();arm(12000);
      const r=await SR.start({language:'pt-BR',maxResults:3,partialResults:true,popup:false});const ms=(r&&r.matches)||[];
      if(ms.length){if(!finished)heard=ms[0];if(ms.length>1)ui.falaHeard=(ui.falaHeard||[]).concat(['(alternativas: '+ms.slice(1).join(' ‖ ')+')']);if(!finished)done(heard);else if(mine()&&!out.value.includes(ms[0])&&!heard){out.value=(out.value.trim()?out.value.trim()+' ':'')+ms[0];out.dispatchEvent(new Event('input',{bubbles:true}))}}}
    catch(e){done(heard,heard?'':falaErr(e&&e.message||e))}return}
  if(W){try{const r=new W();r.lang='pt-BR';r.interimResults=true;r.maxAlternatives=1;r.onresult=e=>{let t='';for(const x of e.results)t+=x[0].transcript;heard=t;live.textContent='“'+t+'”';arm(3500)};r.onerror=e=>{if(e.error==='not-allowed')done('','Sem permissão para o microfone.');else if(e.error==='no-speech')done('','Não ouvi nada. Toque e fale de novo.')};r.onend=()=>done(heard);falaOn=()=>{try{r.stop()}catch(e){}};setOn();arm(12000);r.start()}catch(e){done('','Não deu para usar o microfone aqui. Escreva no campo.')}return}
  falaBusy=false;toast('Este aparelho não tem reconhecimento de voz aqui. Escreva no campo.')}
