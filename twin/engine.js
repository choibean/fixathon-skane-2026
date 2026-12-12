// Factory twin engine: machines, day load, optimizer, monthly bill per grid tariff and contract.
// Runs in the browser (window.Twin) and in node (module.exports) for checks.
(function (root) {
  const Q = 96, SHIFT0 = 24, SHIFT1 = 88, LUNCH0 = 48, LUNCH1 = 50;
  const WINTER = new Set([11, 12, 1, 2, 3]);
  const ENERGY_TAX = 0.006, MARGIN = 0.04, FIXED_PREMIUM = 0.10, ALWAYS_ON = 3;

  // cls: shiftable | storable | interruptible | fixed. type: shift (runs start..22:00) | block (needs n quarters)
  const MACHINES = [
    { id: 'imm1', name: 'Moulder 1', cls: 'shiftable', type: 'shift', kw: 14, su: 32, suq: 2, sb: 5, lunch: true, win: 4 },
    { id: 'imm2', name: 'Moulder 2', cls: 'shiftable', type: 'shift', kw: 14, su: 32, suq: 2, sb: 5, lunch: true, win: 4 },
    { id: 'imm3', name: 'Moulder 3', cls: 'shiftable', type: 'shift', kw: 14, su: 32, suq: 2, sb: 5, lunch: true, win: 4 },
    { id: 'imm4', name: 'Moulder 4', cls: 'shiftable', type: 'shift', kw: 14, su: 32, suq: 2, sb: 5, lunch: true, win: 4 },
    { id: 'imm5', name: 'Moulder 5', cls: 'shiftable', type: 'shift', kw: 18, su: 40, suq: 2, sb: 6, lunch: true, win: 4 },
    { id: 'imm6', name: 'Moulder 6', cls: 'shiftable', type: 'shift', kw: 18, su: 40, suq: 2, sb: 6, lunch: true, win: 4 },
    { id: 'comp1', name: 'Compressor 1', cls: 'storable', type: 'shift', kw: 18, su: 30, suq: 1, night: 6, win: 6 },
    { id: 'comp2', name: 'Compressor 2', cls: 'storable', type: 'shift', kw: 18, su: 30, suq: 1, night: 6, win: 6 },
    { id: 'chill', name: 'Process chiller', cls: 'storable', type: 'shift', kw: 25, su: 35, suq: 1, night: 5, win: 3 },
    { id: 'vent', name: 'Ventilation', cls: 'interruptible', type: 'shift', kw: 16, su: 16, suq: 1, night: 4, win: 4 },
    { id: 'light', name: 'Lights + office', cls: 'fixed', type: 'shift', kw: 8, su: 8, suq: 1, win: 0 },
    { id: 'dryer', name: 'Granule dryer', cls: 'storable', type: 'block', kw: 15, n: 40, lo: 0, hi: 95 },
    { id: 'hotw', name: 'Hot water', cls: 'storable', type: 'block', kw: 20, n: 16, lo: 0, hi: 95 },
    { id: 'grind', name: 'Granulator', cls: 'shiftable', type: 'block', kw: 12, n: 12, lo: SHIFT0, hi: SHIFT1 - 12 },
  ];
  const BY = Object.fromEntries(MACHINES.map(m => [m.id, m]));

  function baseline() {
    const s = {};
    for (const m of MACHINES) s[m.id] = m.type === 'shift' ? { start: SHIFT0, lunch: 0, on: !!m.night } : { start: SHIFT0 };
    return s;
  }

  // per-machine kW for one day (96 quarters). workday=false: only standby left on + always-on.
  function dayLoad(s, workday) {
    const L = {};
    for (const m of MACHINES) {
      const a = new Array(Q).fill(0), c = s[m.id];
      if (m.type === 'shift') {
        if (workday) {
          for (let q = c.start; q < SHIFT1; q++) {
            let kw = q < c.start + m.suq ? m.su : m.kw;
            if (m.lunch) {
              const back = LUNCH1 + c.lunch;
              if (q >= LUNCH0 && q < back) kw = m.sb;
              else if (q === back) kw = m.su * 0.8;
            }
            a[q] = kw;
          }
        }
        if (c.on && m.night) for (let q = 0; q < Q; q++) if (!a[q]) a[q] = m.night;
      } else if (workday) {
        for (let i = 0; i < m.n; i++) a[(c.start + i) % Q] = m.kw;
      }
      L[m.id] = a;
    }
    L.base = new Array(Q).fill(ALWAYS_ON);
    return L;
  }
  const total = L => { const t = new Array(Q).fill(0); for (const k in L) for (let q = 0; q < Q; q++) t[q] += L[k][q]; return t; };
  const hourly = t => Array.from({ length: 24 }, (_, h) => (t[4 * h] + t[4 * h + 1] + t[4 * h + 2] + t[4 * h + 3]) / 4);
  // waste = standby energy outside production hours
  function wasteDay(s, workday) {
    let kwh = 0;
    for (const m of MACHINES) if (m.night && s[m.id].on) {
      const run = workday ? SHIFT1 - s[m.id].start : 0;
      kwh += (Q - run) * m.night / 4;
    }
    return kwh;
  }

  // ---------- optimizer (greedy, explainable) ----------
  function optimize(avgPrice) {
    const s = baseline();
    for (const m of MACHINES) if (m.night) s[m.id].on = false;           // switch off standby
    const score = () => { const h = hourly(total(dayLoad(s, true))); return Math.max(...h); };
    const cost = (m, st) => { let c = 0; for (let i = 0; i < m.n; i++) c += avgPrice[(st + i) % Q]; return c; };
    // storable blocks: cheapest window outside 06-21
    for (const id of ['dryer', 'hotw']) {
      const m = BY[id]; let best = 0, bc = Infinity;
      for (let st = 0; st < Q; st++) {
        let clash = false;
        for (let i = 0; i < m.n; i++) { const q = (st + i) % Q; if (q >= SHIFT0 - 2 && q < 84) clash = true; }
        if (clash) continue;
        const c = cost(m, st); if (c < bc) { bc = c; best = st; }
      }
      s[id].start = best;
    }
    // shift machines: stagger starts within their window, biggest start-up first
    const order = MACHINES.filter(m => m.type === 'shift' && m.win).sort((a, b) => b.su - a.su);
    for (let pass = 0; pass < 2; pass++) for (const m of order) {
      let best = s[m.id].start, bs = Infinity;
      for (let st = SHIFT0 - m.win; st <= SHIFT0; st++) {
        s[m.id].start = st; const v = score() + 0.01 * (SHIFT0 - st);
        if (v < bs) { bs = v; best = st; }
      }
      s[m.id].start = best;
    }
    // lunch restarts: spread 0-3 quarters
    MACHINES.filter(m => m.lunch).forEach((m, i) => { s[m.id].lunch = i % 4; });
    // granulator: lowest-peak slot in shift
    { const m = BY.grind; let best = m.lo, bs = Infinity;
      for (let st = m.lo; st <= m.hi; st++) { s.grind.start = st; const v = score() + 0.001 * cost(m, st); if (v < bs) { bs = v; best = st; } }
      s.grind.start = best; }
    return s;
  }

  // ---------- tariffs (monthly) ----------
  function topDays(hrs, n, h0, h1) {
    const best = {};
    for (const x of hrs) if (x.wd < 5 && x.h >= h0 && x.h < h1) best[x.d] = Math.max(best[x.d] || 0, x.kw);
    const v = Object.values(best).sort((a, b) => b - a).slice(0, n);
    return v.length ? v.reduce((a, b) => a + b, 0) / v.length : 0;
  }
  const maxH = hrs => Math.max(...hrs.map(x => x.kw));
  // Schedule assumed the same all year, so annual/subscribed rules use this month's peaks.
  const TARIFFS = {
    kraftringen: { name: 'Kraftringen', note: 'Subscribed power 110 SEK/kW/mo + winter power fee 60 SEK/kW/mo (avg 3 worst weekday hours 07-21)',
      f: m => ({ fixed: 320, peak: 110 * maxH(m.hrs) + (WINTER.has(m.mo) ? 60 * topDays(m.hrs, 3, 7, 21) : 0), energy: 0.07 * m.kwh + 0.05 * m.spotSek }) },
    oresundskraft: { name: 'Öresundskraft', note: 'Subscription 963 SEK/kW/yr + winter add-on 270 + power fee 202 SEK/kW/yr over 5 winter months',
      f: m => ({ fixed: 7600 / 12, peak: 963 / 12 * maxH(m.hrs) + 270 / 12 * topDays(m.hrs, 1, 6, 22) + (WINTER.has(m.mo) ? 202 / 5 * maxH(m.hrs) : 0), energy: 0.042 * m.kwh + 0.05 * m.spotSek }) },
    eon: { name: 'E.ON (unconfirmed)', note: '120.80 SEK/kW on the month\'s worst hour (measurement rule unconfirmed)',
      f: m => ({ fixed: 721, peak: 120.8 * maxH(m.hrs), energy: 0.1348 * m.kwh + 0.051 * m.spotSek }) },
    kalmar: { name: 'Kalmar Energi', note: '76.5 SEK/kW/mo on avg 3 worst weekday hours 06-20, every month',
      f: m => ({ fixed: 16361 / 12, peak: 76.5 * topDays(m.hrs, 3, 6, 20), energy: 0.0279 * m.kwh + 0.0747 * m.spotSek }) },
    karlshamn: { name: 'Karlshamn Energi', note: 'Subscription 190 + power fee 594 SEK/kW/yr on winter weekday 06-22 peaks',
      f: m => ({ fixed: 14800 / 12, peak: 190 / 12 * maxH(m.hrs) + 594 / 12 * topDays(m.hrs, 1, 6, 22), energy: m.karlTransfer + 0.089 * m.spotSek }) },
    vaxjo: { name: 'Växjö Energi', note: 'Fuse fee 10 462 SEK/mo + 100 SEK/kW/mo in Nov-Mar only (avg 3 worst weekday hours 07-20)',
      f: m => ({ fixed: 10462, peak: WINTER.has(m.mo) ? 100 * topDays(m.hrs, 3, 7, 20) : 0, energy: 0.1848 * m.kwh }) },
  };
  const CONTRACTS = {
    spot: { name: '15-min spot', note: 'Each quarter-hour at its own price' },
    monthly: { name: 'Monthly variable', note: 'The month\'s average spot price for every kWh' },
    fixed: { name: 'Fixed price', note: 'Year average + 10 öre premium (assumption)' },
  };

  function monthDays(P, ym) { return Object.keys(P).filter(d => d.startsWith(ym)).sort(); }
  const wdOf = d => { const [y, m, dd] = d.split('-').map(Number); return (new Date(Date.UTC(y, m - 1, dd)).getUTCDay() + 6) % 7; };

  // bill for one month: returns parts + per-machine stats + hourly peak info
  function monthBill(P, ym, s, tariff, contract, yearMean) {
    const days = monthDays(P, ym), mo = +ym.slice(5, 7);
    const work = dayLoad(s, true), off = dayLoad(s, false), tw = total(work), to = total(off);
    let kwh = 0, spotSek = 0, karlTransfer = 0, waste = 0, allPrice = 0, n = 0;
    const hrs = [], per = {};
    for (const k in work) per[k] = { kwh: 0, spot: 0 };
    for (const d of days) {
      const wd = wdOf(d), isW = wd < 5, t = isW ? tw : to, L = isW ? work : off, p = P[d];
      for (let q = 0; q < Q; q++) {
        const e = t[q] / 4; kwh += e; spotSek += e * p[q]; allPrice += p[q]; n++;
        karlTransfer += e * (WINTER.has(mo) && isW && q >= 24 && q < 88 ? 0.108 : 0.062);
        for (const k in L) { const ek = L[k][q] / 4; per[k].kwh += ek; per[k].spot += ek * p[q]; }
      }
      hourly(t).forEach((kw, h) => hrs.push({ d, wd, h, kw }));
      waste += wasteDay(s, isW);
    }
    const monthMean = allPrice / n;
    const unit = contract === 'spot' ? null : contract === 'monthly' ? monthMean : yearMean + FIXED_PREMIUM;
    const energySupply = (unit === null ? spotSek : kwh * unit) + (MARGIN + ENERGY_TAX) * kwh;
    const g = TARIFFS[tariff].f({ mo, hrs, kwh, spotSek, karlTransfer });
    const wastePrice = (unit === null ? spotSek / kwh : unit) + MARGIN + ENERGY_TAX;
    const peakHr = hrs.reduce((a, b) => (b.kw > a.kw ? b : a));
    return { days: days.length, kwh, energy: energySupply, gridPeak: g.peak, gridOther: g.fixed + g.energy,
      total: energySupply + g.peak + g.fixed + g.energy, wasteKwh: waste, wasteSek: waste * wastePrice,
      peakKw: peakHr.kw, peakAt: peakHr, per, unit };
  }

  function yearMean(P, from, to) { let s = 0, n = 0; for (const d in P) if (d >= from && d <= to) for (const v of P[d]) { s += v; n++; } return s / n; }
  function avgProfile(P, ym) { const a = new Array(Q).fill(0); const ds = monthDays(P, ym).filter(d => wdOf(d) < 5); for (const d of ds) P[d].forEach((v, q) => a[q] += v / ds.length); return a; }

  const api = { Q, SHIFT0, SHIFT1, MACHINES, BY, TARIFFS, CONTRACTS, baseline, dayLoad, total, hourly, optimize, monthBill, yearMean, avgProfile, monthDays, wdOf };
  if (typeof module !== 'undefined') module.exports = api; else root.Twin = api;
})(typeof window !== 'undefined' ? window : globalThis);
