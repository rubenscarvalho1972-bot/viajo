// Regras do plano que nunca podem falhar. Roda dentro do app (precisa de window.__B, ver prep.py).
// Devolve [viagem, onde, regra, detalhe, gravidade]; gravidade: 'erro' (conta/tela errada) ou 'plano' (plano ruim que o app devia ter evitado).
() => {
  const B = window.__B, out = [], add = (...a) => out.push(a);
  const S = B.S(), hh = m => String(Math.floor(((m % 1440) + 1440) % 1440 / 60)).padStart(2, '0') + ':' + String(Math.round(((m % 60) + 60) % 60)).padStart(2, '0') + (m >= 1440 ? '+1' : '');
  const H = (a, b) => { const R = Math.PI / 180, x = Math.sin((b.lat - a.lat) * R / 2) ** 2 + Math.cos(a.lat * R) * Math.cos(b.lat * R) * Math.sin((b.lon - a.lon) * R / 2) ** 2; return 12742 * Math.asin(Math.sqrt(x)); };
  for (const t of S.trips || []) {
    if (t.exemplo) continue;
    const N = t.nome || '(sem nome)', plano = t.status === 'plano' && !t.lock;
    let sm, c;
    try { sm = B.simulate(t); } catch (e) { add(N, 'viagem', 'simulate quebrou', String(e), 'erro'); continue; }
    try { c = B.calc(t); } catch (e) { add(N, 'viagem', 'calc quebrou', String(e), 'erro'); continue; }
    const cr = B.crit(t), LA = B.hm(cr.almIni) ?? 690, LB = Math.max(B.hm(cr.almFim) ?? 750, LA), REST = +cr.descanso || 120;
    const IGN = t.sugIgn || [], ign = (pid, k) => IGN.some(x => x.split(':')[1] === pid && x.includes(k));
    // datas e dias
    if (t.inicio && t.fim) {
      const nd = Math.round((new Date(t.fim + 'T12:00') - new Date(t.inicio + 'T12:00')) / 864e5) + 1;
      if (nd !== t.dias.length) add(N, 'datas', 'número de dias ≠ datas', `${t.inicio} a ${t.fim} = ${nd} dias, plano tem ${t.dias.length}`, 'erro');
      if (t.dias[0] && t.dias[0].data !== t.inicio) add(N, 'datas', 'dia 1 fora do início', `${t.dias[0].data} × ${t.inicio}`, 'erro');
    }
    t.dias.forEach((d, di) => {
      const D = `dia ${di + 1}`, ps = d.paradas || [], end = B.dayEnd(d), s0 = ps[0];
      if (di && d.data && t.dias[di - 1].data && Math.round((new Date(d.data + 'T12:00') - new Date(t.dias[di - 1].data + 'T12:00')) / 864e5) !== 1) add(N, D, 'datas fora de sequência', `${t.dias[di - 1].data} → ${d.data}`, 'erro');
      // o dia começa onde o anterior terminou
      if (di && s0) { const pe = B.dayEnd(t.dias[di - 1]); if (pe && pe.tipo === 'hospedagem') { const same = (s0.local || '') === (pe.local || '') || (s0.geo && pe.geo && H(s0.geo, pe.geo) < 5); if (!same) add(N, D, 'saída ≠ pernoite da véspera', `sai de "${s0.local}", dormiu em "${pe.local}"`, 'erro'); } }
      if (!plano || !end || B.isDest(d)) return;
      const pend = sm.sug.filter(x => x.di === di).length, PS = pend ? ` · ${pend} sugest${pend > 1 ? 'ões pendentes' : 'ão pendente'} no dia` : '';
      // linha vermelha do app
      try { B.dayIssues(t, di).forEach(x => add(N, D, 'linha vermelha no dia', x, 'erro')); } catch (e) { add(N, D, 'dayIssues quebrou', String(e), 'erro'); }
      const dep0 = sm.dep[s0.id], arrE = sm.arr[end.id];
      if (dep0 == null || arrE == null) return;
      const drive = ps.reduce((a, p, i) => a + (i ? B.legMin(p.trecho) : 0), 0);
      // parada "perto de…" sem lugar no mapa
      ps.forEach((p, i) => { if (i && p !== end && B.isEst(p) && !p.geo) add(N, D, 'parada sem lugar no mapa', p.local, 'erro'); });
      // almoço: dia na estrada que atravessa a janela precisa de almoço perto dela
      if (dep0 <= LA - 30 && arrE >= LB + 60 && drive > 180) {
        const ref = ps.filter((p, i) => i && B.has(p, 'refeicao'));
        const ok = ref.some(p => { const a = sm.arr[p.id]; return a != null && a >= LA - 30 && a <= LB + 30; });
        const user = ref.some(p => B.typedH(p) || B.userTouched(p) || !B.isEst(p)) || ps.some(p => ign(p.id, 'refeicao'));
        if (!ok && !user) add(N, D, 'almoço fora da janela', ref.length ? ref.map(p => `${p.local} ${hh(sm.arr[p.id])}`).join(', ') + ` (janela ${cr.almIni}–${cr.almFim})` + PS : 'sem parada de almoço' + PS, 'plano');
      }
      // dois almoços no mesmo dia
      { const L = ps.filter((p, i) => i && B.has(p, 'refeicao')).map(p => [p, sm.arr[p.id]]).filter(([p, a]) => a != null && a >= LA - 90 && a <= 16 * 60); if (L.length > 1 && L.some(([p]) => B.isEst(p) && !B.userTouched(p))) add(N, D, 'dois almoços', L.map(([p, a]) => `${p.local} ${hh(a)}`).join(', '), 'plano'); }
      // descanso: nenhum trecho dirigindo bem mais que o combinado sem pausa
      let acc = 0, from = null; ps.forEach((p, i) => { if (!i) return; if (ps[i - 1].tipo !== 'passar') { acc = 0; from = ps[i - 1]; } acc += B.legMin(p.trecho); if (p.tipo === 'passar') return; const m = acc, te = (p.trecho || {}).terreno || 'estrada'; if (m > REST + 45 && !ign(p.id, 'descanso') && !ign(p.id, 'abastecimento')) add(N, D, 'muito tempo sem pausa', `${from.local} → ${p.local}: ${Math.round(m)} min (${te}; descanso a cada ${REST} min)` + PS, 'plano'); });
      // paradas coladas: duas sugeridas quase juntas
      ps.forEach((p, i) => { const q = ps[i + 1]; if (!i || !q || q === end || !B.isEst(p) || !B.isEst(q)) return; const g = sm.arr[q.id] - sm.dep[p.id]; if (g < 30) add(N, D, 'paradas coladas', `${p.local} sai ${hh(sm.dep[p.id])}, ${q.local} chega ${hh(sm.arr[q.id])}`, 'plano'); });
      // parada sugerida em cima da saída ou do destino
      ps.forEach((p, i) => { if (!i || p === end || !B.isEst(p)) return; if (sm.arr[p.id] - dep0 < 30) add(N, D, 'parada logo na saída', `${p.local} ${hh(sm.arr[p.id])}`, 'plano'); if (arrE - sm.dep[p.id] < 20) add(N, D, 'parada colada no destino', `${p.local}`, 'plano'); });
      // chegada tarde num dia que saiu cedo
      if (arrE > 23 * 60 && dep0 < 15 * 60) add(N, D, 'chegada muito tarde', `sai ${hh(dep0)}, chega ${hh(arrE)}`, 'plano');
      // horários em ordem
      let last = -1; ps.forEach(p => { const a = sm.arr[p.id]; if (a != null && a + 1 < last) add(N, D, 'horário volta no tempo', `${p.local} ${hh(a)}`, 'erro'); if (a != null) last = Math.max(last, sm.dep[p.id] ?? a); });
    });
    // combustível e totais
    const pendFuel = di => sm.sug.some(x => x.di <= di && (x.pur || []).includes('abastecimento'));
    c.items.filter(it => it.over && !pendFuel(it.di)).forEach(it => add(N, `dia ${it.di + 1}`, 'combustível não chega', `${it.p.local}: ${it.over.L} L desde o último abastecimento, tanque ${it.over.cap} L`, 'erro'));
    c.items.forEach(it => { if (!isFinite(it.tot) || it.tot < 0) add(N, `dia ${it.di + 1}`, 'custo inválido', `${it.p.local}: ${it.tot}`, 'erro'); });
    const soma = Object.values(c.pc).reduce((a, b) => a + b, 0); if (Math.abs(soma - c.totPlan) > 1) add(N, 'totais', 'soma das categorias ≠ total', `${soma.toFixed(0)} × ${c.totPlan.toFixed(0)}`, 'erro');
    // combustível de todo o km (decisão 2-A): viagem em planejamento paga todos os litros
    if (plano && t.fuelAll !== 0) { const L = c.items.reduce((a, it) => a + it.L, 0), pr = +t.preco || 0; if (pr > 0 && Math.abs(L * pr - c.pc.combustivel) > Math.max(5, 0.02 * L * pr)) add(N, 'totais', 'combustível previsto ≠ km do plano', `${Math.round(c.pc.combustivel)} × ${Math.round(L * pr)}`, 'erro'); }
    const kmS = t.dias.reduce((a, d) => a + d.paradas.reduce((x, p, i) => x + (i ? +p.trecho?.km || 0 : 0), 0), 0); if (Math.abs(kmS - c.cumKm) > 0.5) add(N, 'totais', 'km total ≠ soma dos trechos', `${kmS} × ${c.cumKm}`, 'erro');
  }
  return out;
};
