// Teste do Viajô num Android de verdade (emulador): abre o APK de teste, carrega viagens de vários tipos,
// passa por todas as telas e folhas com letra normal e grande, testa backup, fechar/reabrir o app e um fluxo completo.
// Saída: out/android/*.jpg|png (fotos) e out/android/relatorio.json (problemas encontrados).
import { _android as android } from 'playwright';
import fs from 'node:fs';

const PKG = 'br.com.carvalhosnaestrada.viajote';
const OUT = 'out/android';
fs.mkdirSync(OUT, { recursive: true });
const FIX = JSON.parse(fs.readFileSync('tests/emulador/fixtures.json', 'utf8'));
const COER = (s => s.slice(s.indexOf('() =>')))(fs.readFileSync('tests/emulador/coerencia.js', 'utf8'));
async function coerencia(onde) { const r = await page.evaluate(`(${COER})()`).catch(e => [['?', '', 'verificador de coerência deu erro', String(e)]]); for (const [v, d, t, x] of r) prob(`${onde} · ${v} · ${d}`, 'coerência: ' + t, x); log('coerência', onde, r.length, 'problemas'); }
const SCALES = (process.env.FONT_SCALES || '1.0,1.3').split(',').map(Number);
const ONLY = process.env.FIXTURES ? process.env.FIXTURES.split(',') : Object.keys(FIX);
const ROUTES = ['viagens', 'plano', 'roteiro', 'config', 'checklist', 'diario', 'resultado', 'acerto', 'perfil'];
const report = { device: {}, problemas: [], erros_js: [], passos: [] };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const log = (...a) => { console.log(...a); report.passos.push(a.join(' ')); };
const prob = (onde, tipo, det) => { report.problemas.push({ onde, tipo, det }); console.log('PROBLEMA', onde, tipo, det); };

const [device] = await android.devices();
const sh = async c => (await device.shell(c)).toString().trim();
report.device = { modelo: await sh('getprop ro.product.model'), android: await sh('getprop ro.build.version.release'), tela: await sh('wm size'), densidade: await sh('wm density') };
if (process.env.WM_SIZE) await sh('wm size ' + process.env.WM_SIZE);
if (process.env.WM_DENSITY) await sh('wm density ' + process.env.WM_DENSITY);
report.device.tela_teste = await sh('wm size'); report.device.densidade_teste = await sh('wm density');
log('aparelho', JSON.stringify(report.device));
// o emulador é lento: esconde os avisos "System UI isn't responding" para não cobrir as fotos
await sh('settings put global hide_error_dialogs 1').catch(() => {});
await sh('settings put global anr_show_background 0').catch(() => {});
await device.installApk(fs.readFileSync(process.env.APK || 'android/app/build/outputs/apk/debug/app-debug.apk'));
await sh(`pm grant ${PKG} android.permission.ACCESS_FINE_LOCATION`).catch(() => {});
// português do Brasil, como no celular do Rubens (datas dd/mm, hora 24 h)
await sh(`cmd locale set-app-locales ${PKG} --locales pt-BR`).catch(e => prob('aparelho', 'idioma do app', String(e)));
await sh('settings put system time_12_24 24').catch(() => {});
await sh(`pm grant ${PKG} android.permission.ACCESS_COARSE_LOCATION`).catch(() => {});

let page = null;
async function launch1() {
  await sh(`am force-stop ${PKG}`);
  await sh(`monkey -p ${PKG} -c android.intent.category.LAUNCHER 1`);
  await sleep(2500);
  const wv = await device.webView({ pkg: PKG }, { timeout: 60000 });
  page = await wv.page();
  page.on('pageerror', e => report.erros_js.push(String(e)));
  page.on('console', m => { if (m.type() === 'error' && !/ERR_|Failed to load/.test(m.text())) report.erros_js.push(m.text()); });
  page.on('close', () => { page = null; });
  await page.waitForFunction(() => document.querySelector('#app') && document.querySelector('#app').innerHTML.length > 50, null, { timeout: 30000 });
  await sleep(500);
  return page;
}
async function launch() { // o emulador às vezes demora a entregar o WebView: tenta de novo antes de desistir
  for (let k = 1; k <= 3; k++) { try { return await launch1(); } catch (e) { log('abrir o app falhou, tentativa', k, String(e).slice(0, 120)); await sleep(5000); if (k === 3) throw e; } }
}
async function loadState(state) {
  if (!page) await launch();
  await page.evaluate(s => { localStorage.clear(); if (s) localStorage.setItem('viajo.v1', s); }, state);
  await page.reload(); await page.waitForFunction(() => document.querySelector('#app') && document.querySelector('#app').innerHTML.length > 50, null, { timeout: 30000 }); await sleep(600);
}
const go = async h => { if (!page) { await launch(); } await page.evaluate(x => { location.hash = x; }, h); await page.waitForFunction(x => (location.hash === '#' + x) && document.querySelector('#app .hd'), h, { timeout: 15000 }).catch(() => {}); await sleep(1300); };
let shot = 0;
async function snap(name) {
  await sh('am broadcast -a android.intent.action.CLOSE_SYSTEM_DIALOGS').catch(() => {}); await sleep(300);
  const n = String(++shot).padStart(4, '0') + '_' + name.replace(/[^\w.-]+/g, '_');
  try { await device.screenshot({ path: `${OUT}/${n}_tela.png` }); } catch (e) { prob(name, 'foto', String(e)); }
  try {
    const H = await page.evaluate(() => [document.scrollingElement.scrollHeight, innerHeight]);
    const sheet = await page.locator('#ov.show').count();
    if (sheet) { await page.screenshot({ path: `${OUT}/${n}_p1.jpg`, type: 'jpeg', quality: 55 }); const oh = await page.evaluate(() => [document.querySelector('#ov').scrollHeight, innerHeight]); for (let y = oh[1] * 0.85, k = 2; y < oh[0] && k <= 6; y += oh[1] * 0.85, k++) { await page.evaluate(v => document.querySelector('#ov').scrollTo(0, v), y); await sleep(250); await page.screenshot({ path: `${OUT}/${n}_p${k}.jpg`, type: 'jpeg', quality: 55 }); } await page.evaluate(() => document.querySelector('#ov').scrollTo(0, 0)); }
    else { for (let y = 0, k = 1; y < H[0] && k <= 8; y += H[1] * 0.8, k++) { await page.evaluate(v => scrollTo(0, v), y); await sleep(250); await page.screenshot({ path: `${OUT}/${n}_p${k}.jpg`, type: 'jpeg', quality: 55 }); } await page.evaluate(() => scrollTo(0, 0)); }
  } catch (e) {}
}
// verificações automáticas de layout dentro do WebView
async function check(onde) {
  const r = await page.evaluate(() => {
    const out = [], W = innerWidth, vis = e => { const s = getComputedStyle(e); return s.display !== 'none' && s.visibility !== 'hidden' && e.getClientRects().length; };
    const txt = e => (e.innerText || e.getAttribute('aria-label') || '').replace(/\s+/g, ' ').trim().slice(0, 50);
    const scope = document.querySelector('#ov.show') ? document.querySelector('#sheet') : document.querySelector('#app');
    if (!scope) return out;
    scope.querySelectorAll('*').forEach(e => {
      if (!vis(e)) return; const b = e.getBoundingClientRect(); if (!b.width) return;
      if (b.right > W + 1 && !e.closest('.days,.tw,.chips,svg,.pb')) out.push(['passa da tela', txt(e) || e.tagName]);
      const s = getComputedStyle(e);
      if ((s.overflow === 'hidden' || s.overflowY === 'hidden') && s.whiteSpace !== 'nowrap' && e.scrollHeight > e.clientHeight + 3 && e.clientHeight > 0) out.push(['texto cortado', txt(e)]);
      if (e.matches('.gauto')) { const tops = [...e.querySelectorAll(':scope > .f > .inp')].map(i => Math.round(i.getBoundingClientRect().top)); if (new Set(tops).size > 1 && tops.length > 1) { const r0 = e.getBoundingClientRect(); const rows = new Set([...e.children].map(c => Math.round(c.getBoundingClientRect().top))); if (rows.size === 1) out.push(['campos desalinhados', [...e.querySelectorAll('label')].map(l => l.textContent).join(' | ')]); } }
      if (e.matches('input.inp') && e.value && e.value.length <= 20 && e.scrollWidth > e.clientWidth + 1) out.push(['valor cortado no campo', (e.id || '') + ': ' + e.value]);
      if (e.matches('button,a.btn,[data-act]') && b.height < 32 && b.width > 0 && !e.closest('.days')) out.push(['alvo de toque pequeno (<32px)', txt(e)]);
    });
    // sobreposição entre irmãos (texto em cima de texto)
    scope.querySelectorAll('*').forEach(p => {
      const k = [...p.children].filter(c => vis(c) && getComputedStyle(c).position !== 'absolute' && getComputedStyle(c).position !== 'fixed' && getComputedStyle(c).position !== 'sticky' && !getComputedStyle(c).display.startsWith('inline'));
      for (let i = 0; i < k.length; i++) for (let j = i + 1; j < k.length; j++) {
        const a = k[i].getBoundingClientRect(), c = k[j].getBoundingClientRect();
        const ix = Math.min(a.right, c.right) - Math.max(a.left, c.left), iy = Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top);
        if (ix > 3 && iy > 3 && (k[i].innerText || '').trim() && (k[j].innerText || '').trim()) out.push(['sobreposição', txt(k[i]) + ' × ' + txt(k[j])]);
      }
    });
    { const m = (scope.innerText || '').match(/[^\n]{0,30}\b(NaN|undefined|Infinity|null)\b[^\n]{0,30}|\[object Object\]/); if (m) out.push(['texto com valor quebrado', m[0]]); }
    if (document.documentElement.scrollWidth > W + 1) out.push(['página mais larga que a tela', document.documentElement.scrollWidth + ' > ' + W]);
    return out;
  });
  const seen = new Set();
  for (const [t, d] of r) { const k = t + d; if (seen.has(k)) continue; seen.add(k); prob(onde, t, d); }
}
async function tryClick(sel, onde) {
  try { const l = page.locator(sel).first(); if (!(await l.count())) return false; await l.scrollIntoViewIfNeeded(); await l.click({ timeout: 4000 }); await sleep(600); return true; }
  catch (e) { prob(onde, 'não deu para tocar', sel + ' ' + String(e).slice(0, 120)); return false; }
}
async function closeSheet() { if (await page.locator('#ov.show').count()) { await tryClick('#sheet [data-act=close]', 'fechar folha'); await sleep(300); } }
const SHEETS = [
  ['plano', '#app [data-act=dest]'], ['plano', '#app [data-act=editStop]'], ['plano', '#app [data-act=leg]'], ['plano', '#app [data-act=legs]'], ['plano', '[data-act=dayCosts]'], ['plano', '[data-act=addStop]'],
  ['roteiro', '[data-act=start]'], ['viagens', '[data-act=newTrip]'], ['viagens', '[data-act=backup]'], ['plano', '[data-act=perfilCrit]'], ['roteiro', '[data-act=pendAll]'], ['config', '[data-act=casa]'], ['viagens', '[data-act=manual]'],
  ['diario', '[data-act=regNext]'], ['diario', '[data-act=reg][data-k=gasto]'], ['diario', '[data-act=reg][data-k=abastecer]'], ['diario', '[data-act=reg][data-k=pedagio]'], ['diario', '[data-act=reg][data-k=extra]'],
  ['diario', '[data-act=fech]'], ['diario', '[data-act=finish]'], ['diario', '[data-act=editReg]'], ['resultado', '[data-act=dayRep]'],
];

for (const scale of SCALES) {
  await sh(`settings put system font_scale ${scale}`);
  log('letra do sistema', scale);
  await sleep(1500); await launch(); // mudar a letra recria a tela do app
  for (const name of ONLY) {
    const st = FIX[name];
    await loadState(st);
    if (scale === SCALES[0]) { await go('plano'); await coerencia(name); }
    for (const r of ROUTES) {
      await go(r);
      await check(`${name} · ${r} · letra ${scale}`);
      await snap(`${name}_${r}_L${scale}`);
      if (r === 'plano') { // abre os custos do dia e passa pelos dias
        if (await tryClick('#app details[data-costs] summary', 'custos')) { await check(`${name} · plano custos · letra ${scale}`); await snap(`${name}_plano_custos_L${scale}`); }
        const nd = await page.locator('[data-act=day]').count();
        for (const i of [...new Set([1, 3, 4, nd - 1])].filter(i => i > 0 && i < nd)) {
          await tryClick(`[data-act=day][data-i="${i}"]`, 'dia'); await check(`${name} · plano dia ${i + 1} · letra ${scale}`); await snap(`${name}_plano_dia${i + 1}_L${scale}`);
        }
      }
    }
    for (const [r, sel] of SHEETS) {
      await go(r);
      if (sel.includes('dayCosts')) await tryClick('#app details[data-costs] summary', 'abrir custos');
      if (await page.locator(sel).count()) {
        if (await tryClick(sel, `${name} · ${r}`)) {
          if (await page.locator('#ov.show').count()) { if (sel.includes('manual')) await page.evaluate(() => document.querySelectorAll('#sheet details').forEach(d => d.open = true)); await check(`${name} · folha ${sel} · letra ${scale}`); await snap(`${name}_folha_${sel}_L${scale}`); await closeSheet(); }
        }
      }
    }
  }
}

try {
// ---- backup no Android de verdade (folha de compartilhar do sistema) ----
await sh('settings put system font_scale 1.0'); await sleep(1500); await launch();
await loadState(FIX.pantanal);
await go('viagens');
const banner = async () => /backup/i.test((await page.locator('#app').innerText()).split(/planejando/i)[0]);
if (!(await banner())) prob('backup', 'aviso de backup não aparece sem backup', '');
await tryClick('#app [data-act=bkSave]', 'backup');
await sleep(2500);
await device.screenshot({ path: `${OUT}/9001_backup_folha_android.png` });
await sh('input keyevent 4'); await sleep(1500); // volta sem escolher (cancelar)
await device.screenshot({ path: `${OUT}/9002_backup_cancelado.png` });
log('depois de cancelar, aviso de backup:', await banner());
if (!/O arquivo foi salvo\?/.test(await page.locator('#sheet').innerText().catch(() => ''))) prob('backup', 'depois de cancelar, não pergunta se o arquivo foi salvo', '');
await tryClick('#sheet [data-act=close]', 'backup não'); await sleep(500);
if (!(await banner())) prob('backup', 'respondeu Não e o aviso sumiu', '');
await tryClick('#app [data-act=bkSave]', 'backup 2'); await sleep(7000);
await sh(`am force-stop ${PKG}`); // Android fecha o app enquanto o compartilhamento está aberto
await launch(); await go('viagens');
if (await banner()) prob('backup', 'aviso volta depois de salvar e o app ser fechado pelo Android', '');
await device.screenshot({ path: `${OUT}/9003_backup_reaberto.png` });
// risco de perda: o Android mata o app 1 s depois de uma alteração
await page.evaluate(() => { const S = JSON.parse(localStorage.getItem('viajo.v1')); S.trips[0].nome = 'Alterada agora'; localStorage.setItem('viajo.v1', JSON.stringify(S)); });
await sleep(1000); await sh(`am force-stop ${PKG}`); await launch();
const nm = await page.evaluate(() => { const x = localStorage.getItem('viajo.v1'); return x ? JSON.parse(x).trips[0]?.nome : null; });
if (nm !== 'Alterada agora') prob('ciclo de vida', 'alteração perdida quando o app é fechado 1 s depois', String(nm));
log('nome depois de fechar 1 s após alterar:', nm);
await sleep(7000);
// dados continuam depois de fechar e reabrir
const n1 = await page.evaluate(() => (JSON.parse(localStorage.getItem('viajo.v1') || '{"trips":[]}')).trips.length);
await sh(`am force-stop ${PKG}`); await launch();
const n2 = await page.evaluate(() => (JSON.parse(localStorage.getItem('viajo.v1') || '{"trips":[]}')).trips.length);
if (n1 !== n2) prob('ciclo de vida', 'viagens sumiram ao reabrir', n1 + ' → ' + n2);

// ---- botão voltar do Android com uma janela aberta ----
try {
  await loadState(FIX.exemplo_andamento); await go('diario');
  const kb = async () => { await page.evaluate(() => document.activeElement && document.activeElement.blur()); await sleep(800); };
  await tryClick('#app [data-act=reg][data-k=gasto]', 'voltar'); await sleep(700); await kb();
  await sh('input keyevent 4'); await sleep(1500);
  if (!page) { prob('voltar', 'o app fechou ao voltar com uma janela aberta', ''); await launch(); }
  else { const aberta = await page.locator('#ov.show').count(), h = await page.evaluate(() => location.hash); log('voltar com janela vazia: janela aberta', aberta, 'tela', h); if (aberta) prob('voltar', 'a janela continua aberta depois do voltar', h); if (h !== '#diario') prob('voltar', 'o voltar trocou a tela de baixo', h); }
  await go('diario'); await tryClick('#app [data-act=reg][data-k=gasto]', 'voltar 2'); await sleep(700); await page.fill('#rValorG', '45'); await kb();
  await sh('input keyevent 4'); await sleep(1200);
  if (!(await page.locator('#ov.show').count())) prob('voltar', 'descartou o gasto digitado sem avisar', '');
  await kb(); await sh('input keyevent 4'); await sleep(1200); // o app dá 4 s para o segundo voltar
  await snap('voltar_aviso_dados');
  if (await page.locator('#ov.show').count()) { prob('voltar', 'o segundo voltar não fechou a janela', ''); await tryClick('#sheet [data-act=close]', 'voltar fechar'); }
  await go('plano'); await sleep(500); await sh('input keyevent 4'); await sleep(1500);
  if (page) log('voltar sem janela, do plano foi para', await page.evaluate(() => location.hash));
} catch (e) { prob('voltar', 'teste parou', String(e).slice(0, 200)); }
if (page && await page.locator('#ov.show').count().catch(() => 0)) await closeSheet();
await go('viagens');

// ---- fluxo completo de um usuário novo, com internet (busca de lugar e rota reais) ----
try {
  await loadState(null);
  await tryClick('[data-act=newTrip]', 'fluxo');
  await page.fill('#nNome', 'Teste Android'); await page.fill('#nPes', '2'); await sleep(300);
  await page.fill('#nPN0', 'Rubens'); await page.fill('#nPN1', 'Ana');
  if (await page.locator('#cCasa,#nCasa').count()) await page.fill('#cCasa,#nCasa', 'Rua das Acácias, 100, Centro, Chapecó - SC');
  if (await page.locator('#nPreco').count()) await page.fill('#nPreco', '6,29');
  await snap('fluxo_nova_viagem_preenchida');
  await tryClick('#sheet [data-act=sheetOk]', 'fluxo criar'); await sleep(1200);
  await check('fluxo · plano novo'); await snap('fluxo_plano_novo');
  await tryClick('#app [data-act=destMode],#app [data-act=dest]', 'fluxo destino');
  await page.fill('#sLocal', 'Foz do Iguaçu'); await sleep(3500);
  await snap('fluxo_busca_destino');
  await tryClick('#geoList button', 'fluxo escolher lugar'); await sleep(4000);
  await snap('fluxo_destino_escolhido');
  await tryClick('#sheet [data-act=sheetOk]', 'fluxo salvar destino'); await sleep(2500);
  await check('fluxo · plano com destino'); await snap('fluxo_plano_com_destino');
  await tryClick('[data-act=sugAll]', 'fluxo aceitar sugestões'); await sleep(5000);
  await check('fluxo · plano com paradas'); await snap('fluxo_plano_com_paradas');
  await go('roteiro'); await tryClick('[data-act=start]', 'fluxo iniciar'); await page.fill('#rHod', '50000');
  await tryClick('#sheet [data-act=sheetOk]', 'fluxo iniciar ok'); await sleep(1500);
  await snap('fluxo_pede_backup'); await closeSheet();
  await go('diario'); await check('fluxo · diário'); await snap('fluxo_diario');
  await tryClick('[data-act=regNext]', 'fluxo chegada'); await page.fill('#rHod', '50120').catch(() => {}); await tryClick('#sheet [data-act=sheetOk]', 'fluxo chegada ok'); await sleep(800);
  await go('resultado'); await check('fluxo · resultado'); await snap('fluxo_resultado');
} catch (e) { prob('fluxo completo', 'parou no meio', String(e).slice(0, 300)); }

} catch (e) { prob('roteiro', 'parou', String(e).slice(0, 300)); }
report.erros_js = [...new Set(report.erros_js)];
fs.writeFileSync(`${OUT}/relatorio.json`, JSON.stringify(report, null, 1));
console.log('PROBLEMAS:', report.problemas.length, 'ERROS JS:', report.erros_js.length);
await device.close();
