// Verificador de coerência do Viajô: roda dentro do app (no navegador ou no Android) e confere
// se as contas fazem sentido em todas as viagens salvas. Devolve [viagem, onde, tipo, detalhe].
// Usa uma conta independente (hora anterior + tempo do trecho) para não repetir o erro do próprio app.
() => {
  const out = [], add = (...a) => out.push(a);
  const S = JSON.parse(localStorage.getItem('viajo.v1') || '{"trips":[]}');
  const hm = s => { const m = /^(\d{1,2}):(\d{2})$/.exec(s || ''); return m ? +m[1] * 60 + +m[2] : null; };
  const hh = m => String(Math.floor(m / 60) % 24).padStart(2, '0') + ':' + String(Math.round(m % 60)).padStart(2, '0');
  const SPD = { estrada: 80, terra: 40, offroad: 25, trilha: 15 }, legMin = tr => (+tr?.min) || ((+tr?.km || 0) / (SPD[tr?.terreno || 'estrada'] || 60) * 60);
  const nm = p => (p.local || '').split(',')[0].trim().toLowerCase();
  const vago = s => !s || /a definir|^casa$/.test(s);
  for (const t of S.trips || []) {
    const N = t.nome || '(sem nome)';
    let sm = null, c = null;
    try { sm = simulate(t); } catch (e) { add(N, 'viagem', 'cálculo de horários deu erro', String(e)); }
    try { c = calc(t); } catch (e) { add(N, 'viagem', 'cálculo de custos deu erro', String(e)); }
    // horário mostrado na tela: o digitado, ou o calculado quando é automático ou vazio
    const shown = (p, i) => { if (!i) return hm(p.hora); const a = sm && sm.arr[p.id]; const typed = !!p.hora && (p.horaAuto === false || (!p.est && !p.horaAuto)); if (!typed && a != null) return Math.round(a / 15) * 15; return hm(p.hora); };
    const legs = {};
    (t.dias || []).forEach((d, di) => {
      const D = `dia ${di + 1}`;
      let prev = null, kmDia = 0;
      (d.paradas || []).forEach((p, i) => {
        const tr = p.trecho || {}, km = +tr.km || 0, min = i ? legMin(tr) : 0;
        if (i) {
          kmDia += km;
          if (!isFinite(km) || !isFinite(min)) add(N, D, 'trecho com número inválido', `${p.local}: ${tr.km} km / ${tr.min} min`);
          if (km > 1500) add(N, D, 'trecho absurdo', `${p.local}: ${km} km num trecho só`);
          if (km > 5 && min > 0) { const v = km / (min / 60); if (v > 130) add(N, D, 'velocidade impossível', `${p.local}: ${km} km em ${Math.round(min)} min (${Math.round(v)} km/h)`); }
          if (km > 0 && min <= 0) add(N, D, 'trecho com km e sem tempo', `${p.local}: ${km} km`);
          { const g0 = d.paradas[i - 1].geo, g1 = p.geo;
            if (g0 && g1 && km > 0) { const R = Math.PI / 180, x = Math.sin((g1.lat - g0.lat) * R / 2) ** 2 + Math.cos(g0.lat * R) * Math.cos(g1.lat * R) * Math.sin((g1.lon - g0.lon) * R / 2) ** 2, lr = 12742 * Math.asin(Math.sqrt(x));
              if (lr > 5 && km < lr * 0.85) add(N, D, 'trecho menor que a distância entre os pontos', `${d.paradas[i - 1].local} → ${p.local}: ${km} km no trecho, ${Math.round(lr)} km em linha reta`);
              else if (km > lr * 3 + 80 && !['offroad', 'trilha'].includes((p.trecho || {}).terreno)) add(N, D, 'trecho muito maior que a distância entre os pontos', `${d.paradas[i - 1].local} → ${p.local}: ${km} km no trecho, ${Math.round(lr)} km em linha reta`); } }
          const k = nm(d.paradas[i - 1]) + '→' + nm(p); if (km > 0 && !(p.trecho && p.trecho.conf) && !vago(nm(p)) && !vago(nm(d.paradas[i - 1])) && nm(d.paradas[i - 1]) !== nm(p)) (legs[k] = legs[k] || []).push({ km, D });
        }
        if (p.geo && (p.geo.lat > 6 || p.geo.lat < -34.5 || p.geo.lon > -28 || p.geo.lon < -74.5)) add(N, D, 'lugar fora do Brasil', `${p.local}: ${p.geo.label || (p.geo.lat + ',' + p.geo.lon)}`);
        const oculto = d.tipo === 'destino' && i === d.paradas.length - 1 && p.tipo === 'hospedagem'; // dia livre: o pernoite não mostra hora
        const h = oculto ? null : shown(p, i);
        if (prev && h != null && i) {
          if (h + 15 < prev.h + min) add(N, D, 'horário não fecha com o trecho', `${prev.nome} ${hh(prev.h)} + ${Math.round(min)} min de trecho = ${hh(prev.h + min)}, mas ${p.local || p.tipo} mostra ${hh(h)}`);
          else if (h < prev.h) add(N, D, 'horário volta no tempo', `${prev.nome} ${hh(prev.h)} → ${p.local || p.tipo} ${hh(h)}`);
        }
        if (h != null) prev = { h, nome: (p.local || p.tipo).split(',')[0] };
        else if (prev && i) prev = { h: prev.h + min, nome: prev.nome + ' (+trecho)' };
      });
      if (kmDia > 1400) add(N, D, 'dia longo demais', `${Math.round(kmDia)} km no dia`);
      if (di && d.data && t.dias[di - 1].data) { const a = new Date(t.dias[di - 1].data), b = new Date(d.data); if ((b - a) / 864e5 !== 1) add(N, D, 'datas fora de sequência', `${t.dias[di - 1].data} → ${d.data}`); }
    });
    // ida × volta: mesmo par de lugares nos dois sentidos com distâncias muito diferentes
    Object.keys(legs).forEach(k => { const [a, b] = k.split('→'), r = legs[b + '→' + a]; if (!r || a > b) return; const x = legs[k][0], y = r[0]; if (Math.abs(x.km - y.km) > Math.max(30, 0.2 * Math.min(x.km, y.km))) add(N, `${x.D} × ${y.D}`, 'ida e volta com distâncias diferentes', `${a} → ${b}: ${x.km} km na ida, ${y.km} km na volta`); });
    if (c) {
      const soma = Object.values(c.pc).reduce((a, b) => a + b, 0);
      if (!isFinite(c.totPlan) || !isFinite(c.cumKm)) add(N, 'totais', 'total inválido', `${c.totPlan} / ${c.cumKm}`);
      if (Math.abs(soma - c.totPlan) > 1) add(N, 'totais', 'soma das categorias ≠ total', `${soma.toFixed(2)} × ${c.totPlan.toFixed(2)}`);
      const somaItens = c.items.reduce((a, it) => a + it.tot, 0) + (+t.outros || 0) + (c.repoFuel || 0);
      if (Math.abs(somaItens - c.totPlan) > 1) add(N, 'totais', 'soma das paradas ≠ total', `${somaItens.toFixed(2)} × ${c.totPlan.toFixed(2)}`);
      const kmSoma = (t.dias || []).reduce((a, d) => a + d.paradas.reduce((x, p, i) => x + (i ? +p.trecho?.km || 0 : 0), 0), 0);
      if (Math.abs(kmSoma - c.cumKm) > 0.5) add(N, 'totais', 'km total ≠ soma dos trechos', `${kmSoma} × ${c.cumKm}`);
      c.items.filter(it => it.over).forEach(it => add(N, `dia ${it.di + 1}`, 'combustível não chega', `${it.p.local}: ${it.over.L} L desde o último abastecimento, tanque ${it.over.cap} L`));
      c.items.forEach(it => { if (it.tot < 0 || !isFinite(it.tot)) add(N, `dia ${it.di + 1}`, 'custo inválido', `${it.p.local}: ${it.tot}`); });
    }
  }
  return out;
}
