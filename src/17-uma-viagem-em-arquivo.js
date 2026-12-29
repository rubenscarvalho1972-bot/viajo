/* ---------- uma viagem em arquivo .viajo: compartilhar e importar (o backup continua sendo tudo) ---------- */
function tripExport(t,start){const x=clone(t);/* a rota guardada tem o ponto exato de saída (a casa): o app recalcula */(x.dias||[]).forEach(d=>delete d.rota);(x.extras||[]).forEach(d=>delete d.rota);['regs','_sync','ck','sugIgn','refeicaoDe','lock','importada','exemplo','origemGeo'].forEach(k=>delete x[k]);x.status='plano';x.pessoas=x.pessoas.map((_,i)=>'Pessoa '+(i+1));delete x.np;
  const casa=(t.origem||'casa')==='casa';if(casa)delete x.origemTxt;
  x.dias.forEach((d,di)=>d.paradas.forEach((p,pi)=>{if(p.hosp){delete p.hosp.tel;delete p.hosp.cod;if(p.hosp.tipo==='amigos'){delete p.hosp.end;delete p.hosp.nome}}
    if(p.tipo==='chegada'||p.why==='casa'||(casa&&di===0&&pi===0)){delete p.addr;delete p.geo;p.local='Casa'}}));
  /* endereços particulares (casa e família) não saem em lugar nenhum: endereço, ponto no mapa e observações */
  const priv=new Set([S.casa,t.origemTxt&&!casa?null:t.origemTxt].filter(Boolean).map(z=>String(z).trim()));t.dias.forEach(d=>d.paradas.forEach(p=>{if(p.hosp&&p.hosp.tipo==='amigos'&&p.hosp.end)priv.add(String(p.hosp.end).trim())}));
  x.dias.forEach(d=>d.paradas.forEach(p=>{if(p.addr&&priv.has(String(p.addr).trim())){delete p.addr;delete p.geo}if(p.nota)priv.forEach(z=>{[z,z.split(',')[0].trim()].forEach(w=>{if(w&&w.length>=6&&p.nota.includes(w))p.nota=p.nota.split(w).join('destino')})})}));
  const f=x.dias.map(d=>dayEnd(d)).find(e=>e&&e.tipo!=='chegada');
  return {app:'Viajô',tipo:'viagem',versao:APPV,precos:today(),comeca:start||'casa',primeiro:f?short(f.local):'',viagem:x}}
const tripFileName=t=>(String(t.nome||'Viagem').replace(/[\\\/:*?"<>|]+/g,' ').trim()||'Viagem')+'.viajo';
function shareSheet(t){const c=calc(t),f=t.dias.map(d=>dayEnd(d)).find(e=>e&&e.tipo!=='chegada'),fc=f?short(f.local):'';const cid=[...new Set(t.dias.map(d=>dayEnd(d)).filter(e=>e&&e.tipo!=='chegada').map(e=>short(e.local)))].slice(0,3).join(', ');
  const li=(on,x)=>`<div class="row sm" style="gap:10px;min-height:30px;color:${on?'var(--ink)':'var(--mu)'}"><span style="display:flex;color:${on?'var(--a)':'var(--mu)'}">${on?ic('check',18):ic('x',16)}</span><span>${x}</span></div>`;
  openSheet('Compartilhar viagem',`<div class="card" style="padding:14px"><div style="font-size:20px;font-weight:700">${esc(t.nome)}</div><div class="sm mu">${t.dias.length} dias · ${nf(c.cumKm)} km${cid?' · '+esc(cid):''}</div></div><div class="sect">Vai junto</div><div>${li(1,'Roteiro, trechos e terrenos')}${li(1,'Paradas e pernoites, com endereço')}${li(1,'Custos previstos (preços de '+mesAno()+')')}</div><div class="sect">Fica com você</div><div>${li(0,'Participantes e acerto')}${li(0,'Telefones e códigos de reserva')}${li(0,'Endereço de casa e da família')}${li(0,'Diário de bordo')}</div>${fc?`<div class="sect">Quem receber começa</div>${chips('shStart',[['casa','Da casa dele'],['dest','Em '+fc]],'casa')}`:''}`,
  ()=>{const o=tripExport(t,chipVal('shStart')||'casa');shareFile(tripFileName(t),JSON.stringify(o),'application/octet-stream').then(r=>{if(r!=='cancel')toast(isNative()?'Viagem enviada':'Viagem baixada')}).catch(()=>toast('Não deu para gerar o arquivo'));return true},{ok:'Enviar',okIcon:'share',nofocus:true})}
const today=()=>{const d=new Date();return `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`};
const MES=['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez'];
const mesAno=d=>{d=d||today();const [y,m]=d.split('-');return MES[+m-1]+'/'+y};
function parseTripFile(txt){txt=String(txt||'').trim().replace(/^\uFEFF/,'');/* resposta de IA: tira ``` e texto antes/depois do JSON */if(!/^\{/.test(txt)||/```/.test(txt)){const i=txt.indexOf('{'),k=txt.lastIndexOf('}');if(i>=0&&k>i)txt=txt.slice(i,k+1)}let j;try{j=JSON.parse(txt)}catch(e){throw new Error('Este arquivo não é uma viagem do Viajô.')}
  if(j&&(Array.isArray(j.trips)||(j.dados&&Array.isArray(j.dados.trips))))throw new Error('Este arquivo é um backup completo. Para ele use Backup → Restaurar.');
  if(j&&!j.viagem&&Array.isArray(j.dias))j={app:'Viajô',tipo:'viagem',viagem:j};/* IA às vezes manda só a viagem */
  if(!j||(j.tipo&&j.tipo!=='viagem')||!j.viagem||!Array.isArray(j.viagem.dias)||!j.viagem.dias.length)throw new Error('Este arquivo não é uma viagem do Viajô.');
  if(isSimple(j.viagem)){try{j.viagem=fromSimple(j.viagem);j.simples=true;j.comeca=j.comeca||'casa';const f=j.viagem.dias.map(d=>dayEnd(d)).find(e=>e&&e.tipo!=='chegada');j.primeiro=j.primeiro||(f?short(f.local):'')}catch(e){throw new Error('A viagem tem um erro: '+e.message)}}
  else j.viagem=fixNative(j.viagem);return j}
