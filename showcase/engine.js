// Lean in-browser twin engine for the showcase. Reads the ONE template (engine/config/templates/plastics_factory.json via data.js).
// 15-min slots (96/day). Shiftable = heat-up start (startup kW), hold at 50% until shift start, then run.
// Storable = daily energy in charge slots. Interruptible = rated in window, curtailed slots allowed. Fixed = window/idle.
(function (root) {
  const Q = 96;
  const KR = { fixed: 110, power: 60 }; // Kraftringen 2026, SEK/kW/month (monthly max + weekday 07-21 power fee)

  function make(template) {
    const T = template, A = T.assets, SH0 = T.shift.start_slot, SH1 = T.shift.end_slot;
    const byId = Object.fromEntries(A.map(a => [a.id, a]));
    const nCharge = a => Math.round(a.storable.daily_energy_kwh / (a.rated_kw * 0.25));

    function baseline() {
      const p = {};
      for (const a of A) {
        if (a.flex_class === 'shiftable') p[a.id] = { start: SH0 };
        else if (a.flex_class === 'storable') { const lo = Math.max(a.storable.allowed_slots[0], SH0); p[a.id] = { charge: [...Array(nCharge(a))].map((_, i) => lo + i) }; }
        else if (a.flex_class === 'interruptible') p[a.id] = { curtail: [] };
        else p[a.id] = {};
      }
      return p;
    }

    function assetCurve(a, pa) {
      const c = new Array(Q).fill(0);
      if (a.flex_class === 'shiftable') {
        const s = pa.start;
        for (let q = s; q < SH1; q++) {
          if (q < s + a.startup_slots) c[q] = a.startup_kw;
          else if (q < SH0) c[q] = a.rated_kw * 0.5;           // holding temperature / pressure before production
          else c[q] = a.rated_kw * a.duty_cycle;
        }
      } else if (a.flex_class === 'storable') {
        for (const q of pa.charge) c[q] = a.rated_kw;
      } else if (a.flex_class === 'interruptible') {
        const [w0, w1] = a.interruptible.active_window;
        for (let q = w0; q < w1; q++) c[q] = q === w0 ? a.startup_kw : a.rated_kw;
        for (const q of pa.curtail || []) if (q >= w0 && q < w1) c[q] = a.interruptible.curtailed_kw;
      } else {
        const [w0, w1] = a.fixed.active_window;
        for (let q = 0; q < Q; q++) c[q] = q >= w0 && q < w1 ? a.rated_kw : a.fixed.idle_kw;
      }
      return c;
    }

    function evaluate(plan, price) {
      const curves = {}, total = new Array(Q).fill(0);
      for (const a of A) { curves[a.id] = assetCurve(a, plan[a.id]); curves[a.id].forEach((v, q) => total[q] += v); }
      const hourly = [...Array(24)].map((_, h) => (total[4*h] + total[4*h+1] + total[4*h+2] + total[4*h+3]) / 4);
      const peak = Math.max(...hourly), peakHour = hourly.indexOf(peak);
      const winPeak = Math.max(...hourly.slice(7, 21));
      const fees = KR.fixed * peak + KR.power * winPeak;
      const kwh = total.reduce((s, v) => s + v / 4, 0);
      const spot = price ? total.reduce((s, v, q) => s + v / 4 * price[q], 0) : 0;
      const atPeak = Object.fromEntries(A.map(a => [a.id, [0,1,2,3].reduce((s, i) => s + curves[a.id][4*peakHour+i], 0) / 4]));
      return { curves, total, hourly, peak, peakHour, winPeak, fees, kwh, spot, peak15: Math.max(...total), atPeak };
    }

    function violations(plan) {
      const v = [];
      for (const r of T.precedence || []) {
        const p = plan[r.predecessor_id], s = plan[r.successor_id];
        if (p && s && p.start !== undefined && s.start !== undefined && s.start < p.start + r.min_lead_slots)
          v.push(`${byId[r.successor_id].name} starts before ${byId[r.predecessor_id].name}`);
      }
      return v;
    }

    // rules: {assetId: {earliest, latest, pin}} (slots)
    function optimize(price, rules = {}, pins = {}) {
      const plan = baseline();
      const score = p => { const e = evaluate(p, price); return e.peak * 1000 + e.winPeak * 10 + e.peak15 * 0.1 + e.spot * 0.001; };
      // 1) storables: charge in the quietest, cheapest allowed slots
      for (const a of A.filter(a => a.flex_class === 'storable')) {
        const [lo, hi] = a.storable.allowed_slots; const n = nCharge(a);
        const others = evaluate({ ...plan, [a.id]: { charge: [] } }, price).total;
        const cand = [...Array(hi - lo + 1)].map((_, i) => lo + i).sort((x, y) => (others[x] - others[y]) || (price[x] - price[y]));
        plan[a.id] = { charge: cand.slice(0, n).sort((x, y) => x - y) };
      }
      // 2) shiftables: greedy start-time search, biggest start-up first, two passes
      const shift = A.filter(a => a.flex_class === 'shiftable').sort((x, y) => y.startup_kw * y.startup_slots - x.startup_kw * x.startup_slots);
      const prec = T.precedence || [];
      for (let pass = 0; pass < 2; pass++) for (const a of shift) {
        if (pins[a.id] !== undefined) { plan[a.id] = { start: pins[a.id] }; continue; }
        const r = rules[a.id] || {};
        let lo = Math.max(a.shiftable.earliest_start_slot, r.earliest ?? 0), hi = Math.min(a.shiftable.latest_start_slot, r.latest ?? 95);
        if (r.pin !== undefined) lo = hi = r.pin;
        let best = null;
        for (let s = lo; s <= hi; s++) {
          const trial = { ...plan, [a.id]: { start: s } };
          const bad = prec.some(p => (p.successor_id === a.id && trial[p.predecessor_id] && s < trial[p.predecessor_id].start + p.min_lead_slots)
                                   || (p.predecessor_id === a.id && trial[p.successor_id] && trial[p.successor_id].start < s + p.min_lead_slots && pass > 0));
          const sc = score(trial) + (bad ? 1e7 : 0) + (SH0 - s) * 0.01;
          if (!best || sc < best[0]) best = [sc, s];
        }
        plan[a.id] = { start: best[1] };
      }
      // 3) interruptibles: short step-down in the worst hour
      for (const a of A.filter(a => a.flex_class === 'interruptible')) {
        const e = evaluate(plan, price), h = e.hourly.indexOf(Math.max(...e.hourly.slice(6, 22)));
        const slots = [4*h, 4*h+1, 4*h+2, 4*h+3].filter(q => q >= a.interruptible.active_window[0] + 1 && q < a.interruptible.active_window[1]);
        const trial = { ...plan, [a.id]: { curtail: slots.slice(0, a.interruptible.max_pause_slots) } };
        if (evaluate(trial, price).peak < e.peak - 0.5) plan[a.id] = trial[a.id];  // only if it actually lowers the peak
      }
      return plan;
    }

    // plain-language rule parser (EN + SV). Returns {id, rule, text} or null.
    const ALIASES = [];
    for (const a of A) {
      const n = (a.id.match(/\d+$/) || [''])[0];
      const words = { imm: ['moulder', 'molder', 'injection moulder', 'formspruta', 'machine', 'maskin', 'imm'], comp: ['compressor', 'kompressor', 'comp'],
                      dryer: ['dryer', 'tork', 'granule dryer'], hotw: ['hot water', 'varmvatten', 'water heater'], grind: ['granulator', 'regrind', 'kvarn'],
                      chill: ['chiller', 'kylaggregat', 'kyl'], vent: ['ventilation', 'fläkt', 'vent'], light: ['lighting', 'lights', 'belysning'] }[a.id.replace(/\d+$/, '')] || [];
      for (const w of words) ALIASES.push([n ? `${w} ${n}` : w, a.id]);
    }
    ALIASES.sort((x, y) => y[0].length - x[0].length);
    function parseRule(text) {
      const t = text.toLowerCase().replace(/[.,!]/g, ' ');
      const hit = ALIASES.find(([w]) => t.includes(w)); if (!hit) return null;
      const m = t.match(/(\d{1,2})(?:[:.](\d{2}))?/g); if (!m) return null;
      const tm = m[m.length - 1].match(/(\d{1,2})(?:[:.](\d{2}))?/); const slot = Math.round((+tm[1] * 60 + +(tm[2] || 0)) / 15);
      const id = hit[1];
      let kind = /(not before|inte före|can.?t .*before|cannot .*before|after|efter|earliest|tidigast)/.test(t) ? 'earliest'
               : /(before|före|by|innan|latest|senast)/.test(t) ? 'latest' : 'pin';
      const rule = kind === 'earliest' ? { earliest: slot } : kind === 'latest' ? { latest: slot - 1 } : { pin: slot };
      const hh = String(Math.floor(slot / 4)).padStart(2, '0') + ':' + String(slot % 4 * 15).padStart(2, '0');
      return { id, rule, text: `${byId[id].name}: ${kind === 'earliest' ? 'not before' : kind === 'latest' ? 'start before' : 'start at'} ${hh}` };
    }

    function diff(base, plan) {
      const out = [];
      for (const a of A) {
        const b = base[a.id], p = plan[a.id];
        if (a.flex_class === 'shiftable' && b.start !== p.start) out.push({ id: a.id, name: a.name, cls: a.flex_class, from: b.start, to: p.start });
        if (a.flex_class === 'storable' && b.charge.join() !== p.charge.join()) out.push({ id: a.id, name: a.name, cls: a.flex_class, to: p.charge[0], slots: p.charge });
        if (a.flex_class === 'interruptible' && (p.curtail || []).length) out.push({ id: a.id, name: a.name, cls: a.flex_class, to: p.curtail[0], slots: p.curtail });
      }
      return out;
    }
    return { A, byId, SH0, SH1, baseline, evaluate, optimize, violations, parseRule, diff, KR };
  }
  const hhmm = q => String(Math.floor(q / 4)).padStart(2, '0') + ':' + String(q % 4 * 15).padStart(2, '0');
  const api = { make, hhmm, Q };
  if (typeof module !== 'undefined') module.exports = api; else root.TwinEngine = api;
})(this);
