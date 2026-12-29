/* ---------- componentes ---------- */
const hd=(title,sub='',back='',right='')=>`<header class="hd">${back?`<button class="ib o" data-act="back" data-to="${back}" aria-label="Voltar">${ic('back',24)}</button>`:(route()==='viagens'?logo():'')}<div class="grow"><h1>${title}</h1>${sub?`<div class="sub">${sub}</div>`:''}</div>${right}</header>`;
const mini=(l,v,prev='',d='',dc='mu')=>`<div class="card kpi"><div class="xs mu">${l}</div><div class="big">${v}</div>${prev?`<div class="xs mu">prev. ${prev}</div>`:''}${d?`<div class="d ${dc}">${d}</div>`:''}</div>`;
const hbtn=(href,icon,label)=>`<a href="#${href}" class="hb">${ic(icon,22)}<span>${label}</span></a>`;
const noTrip=()=>`<div class="empty"><div class="mu">Escolha ou crie uma viagem primeiro.</div><a class="btn" href="#viagens" style="max-width:280px">Ir para Minhas viagens</a></div>`;
function chips(name,opts,val){return `<div class="chips" data-name="${name}" role="group">${opts.map(o=>`<button type="button" data-v="${esc(o[0])}" class="${String(o[0])===String(val)?'on':''}" aria-pressed="${String(o[0])===String(val)}">${esc(o[1])}</button>`).join('')}</div>`}
const chipVals=n=>[...document.querySelectorAll(`#sheet .chips[data-name="${n}"] button.on`)].map(b=>b.dataset.v);
const EXTRA=[['abastecimento','Abastecer'],['descanso','Descanso'],['refeicao','Refeição']];const EXN=Object.fromEntries(EXTRA);
const has=(p,k)=>p.tipo===k||(p.tambem||[]).includes(k);
const stopTitle=p=>[(TIPO[p.tipo]||TIPO.passeio)[1],...(p.tambem||[]).filter(k=>k!==p.tipo).map(k=>EXN[k])].join(' + ');
const chipVal=n=>$(`#sheet .chips[data-name="${n}"] button.on, #app .chips[data-name="${n}"] button.on`)?.dataset.v;
/* 15/12 (Rubens): centavos automáticos em TODOS os campos de dinheiro (186 → 1,86), no Plano como no Diário */
const CENTS=['rValorG','rValor','cOut','mAlm','mCafe','mJan','mLan','nPreco','cPreco','rHosp','rPl','sCusto'];const fld=(id,l,v,type='text',extra='')=>`<div class="f"><label for="${id}">${l}</label><input class="inp" id="${id}" type="${type}" value="${esc(CENTS.includes(id)&&v!==''&&v!=null&&pnD(String(v))>0?nf(pnD(String(v)),2):v)}" ${CENTS.includes(id)?'inputmode="decimal" data-cents="1"'+(/placeholder=/.test(extra||'')?'':' placeholder="0,00"'):type==='text'&&id!=='kMod'&&!/inputmode=/.test(extra||'')&&/valor|km|preco|litros|lit$|pl$|hod|taxa|custo|ped|out|tanque|kml|gall/i.test(id)?(/hod/i.test(id)?'inputmode="numeric"':'inputmode="decimal"'):''} ${extra}></div>`;
const val=id=>document.getElementById(id)?.value??'';
const addrOf=p=>p?(p.addr||p.local||''):'';
const mapsUrl=(a,b)=>`https://www.google.com/maps/dir/?api=1&origin=${encodeURIComponent(a)}&destination=${encodeURIComponent(b)}&travelmode=driving`;
const isCoordName=v=>!!parseCoords(v);
const mapsLoc=p=>p?(p.geo&&(isCoordName(p.local)||!p.addr)?p.geo.lat.toFixed(5)+','+p.geo.lon.toFixed(5):addrOf(p)):'';
/* rota do dia no Google Maps: origem, paradas com local definido (estimadas ficam fora) e destino */
function dayMapsUrl(d){const ps=d.paradas,end=dayEnd(d);if(!ps[0]?.local||!end)return '';const mid=ps.slice(1).filter(p=>p!==end&&!isEst(p)&&p.local&&p.local!==ps[0].local&&p.local!==end.local).map(mapsLoc).filter(Boolean);
  return mapsUrl(mapsLoc(ps[0]),mapsLoc(end))+(mid.length?'&waypoints='+encodeURIComponent(mid.join('|')):'')}

