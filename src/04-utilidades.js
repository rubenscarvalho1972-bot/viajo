/* ---------- utilidades ---------- */
const $=s=>document.querySelector(s);
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const uid=()=>Math.random().toString(36).slice(2,10);
const brl=v=>(+v||0).toLocaleString('pt-BR',{style:'currency',currency:'BRL'});
const brl0=v=>'R$\u00a0'+Math.round(+v||0).toLocaleString('pt-BR');
const nf=(v,d=0)=>(+v||0).toLocaleString('pt-BR',{minimumFractionDigits:d,maximumFractionDigits:d});
const pn=s=>{if(typeof s==='number')return s;s=String(s||'').trim().replace(/\s/g,'');if(s.includes(','))s=s.replace(/\./g,'').replace(',','.');else if(/^\d{1,3}(\.\d{3})+$/.test(s))s=s.replace(/\./g,'');const n=parseFloat(s);return isNaN(n)?0:n};
const pnD=s=>{if(typeof s==='number')return s;s=String(s||'').trim().replace(/\s/g,'');if(!s.includes(',')&&/^\d+\.\d+$/.test(s))return parseFloat(s);return pn(s)};
const fmin=m=>{if(m==null||isNaN(m))return '—';const neg=m<0;m=Math.abs(Math.round(m));const h=Math.floor(m/60),mm=m%60;return (neg?'−':'')+(h?h+'h'+String(mm).padStart(2,'0'):mm+' min')};
const pmin=s=>{s=String(s||'').trim();if(!s)return 0;const m=s.match(/^(\d+)\s*[:h]\s*(\d{0,2})/);if(m)return (+m[1])*60+(+m[2]||0);return Math.round(pn(s)*60)};
const pad=n=>String(n).padStart(2,'0');
const fdtS=v=>{const d=new Date(+v||0);return +v?`${pad(d.getDate())}/${pad(d.getMonth()+1)} ${pad(d.getHours())}:${pad(d.getMinutes())}`:'?'};
/* garante a estrutura mínima de uma viagem (backup antigo, cortado ou editado à mão) */
function normTrip(t){if(!t.id)t.id=Math.random().toString(36).slice(2,10);if(typeof t.nome!=='string')t.nome=String(t.nome||'Viagem');if(!Array.isArray(t.dias))t.dias=[];t.dias=t.dias.filter(d=>d&&typeof d==='object');t.dias.forEach(d=>{if(!Array.isArray(d.paradas))d.paradas=[];d.paradas=d.paradas.filter(p=>p&&typeof p==='object');d.paradas.forEach(p=>{if(p.trecho&&p.trecho.terreno==='trilha')p.trecho.terreno='offroad'})});if(t.extras!=null&&!Array.isArray(t.extras))delete t.extras;(t.extras||[]).forEach(d=>{if(!Array.isArray(d.paradas))d.paradas=[]});if(!Array.isArray(t.regs))t.regs=[];t.regs=t.regs.filter(x=>x&&typeof x==='object');if(!Array.isArray(t.pessoas)||!t.pessoas.length)t.pessoas=['Pessoa 1'];if(!Array.isArray(t.moedas))t.moedas=[];return t}
const nowL=()=>{const d=new Date();return `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`};
const ms=s=>s?new Date(s).getTime():NaN;
const hhmm=s=>s?s.slice(11,16):'';
const ddmm=d=>{if(!d)return '';const [,m,dd]=d.split('-');return `${dd}/${m}`};
const WD=['dom','seg','ter','qua','qui','sex','sáb'];
const wd=d=>WD[new Date(d+'T12:00').getDay()];
/* trecho fora de estrada (o mapa não calcula) */
const isOff=tr=>['offroad','trilha'].includes(tr?.terreno||'estrada');
const clone=o=>JSON.parse(JSON.stringify(o));
const pct=(r,p)=>p?((r-p)/p*100):0;
const pctTxt=(r,p)=>{if(!p)return '—';const v=pct(r,p);return (v>0?'+':v<0?'−':'')+nf(Math.abs(v),Math.abs(v)<1&&Math.abs(v)>=0.05?1:0)+'%'};
const cls=(r,p,m)=>r>p*1.005?(m!=null&&r>p*(1+(+m||0)/100)?'up':'warn'):'mu';

