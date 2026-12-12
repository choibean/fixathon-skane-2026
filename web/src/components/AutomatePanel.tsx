import { useEffect, useMemo, useState } from 'react';
import { Check as CheckIcon, ChevronRight, CircleAlert, MessageSquare, ShieldCheck, Snowflake, Sun, Zap } from 'lucide-react';
import { num } from '@/api/client';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Checkbox } from '@/components/ui/checkbox';
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group';
import { Picker } from '@/components/Field';
import { Figure } from '@/components/Stat';
import { Skeleton } from '@/components/ui/skeleton';
import { cn } from '@/lib/utils';
import { FullValue, Outlook, RecordButton, billedMask, useExtras } from '@/components/Extras';
import { COLORS, Stack } from '@/components/OnboardPanel';

// ---------------------------------------------------------------- types (subset of /api/automate)
type Load = { id: string; name: string; critical: boolean; control: string; group: string; mode: string; rules: string[] };
export type Action = { slot: number; time: string; asset_id: string; name: string; control: string; via: string; mode: string; text: string; action?: string; value?: number | string | null; unit?: string };
type KeyTask = { time: string; slot: number; text: string; ids: string[]; schedule: boolean };

/** Names "Injection Moulder 1", "Injection Moulder 2" -> "Injection Moulders 1, 2". */
function joinNames(names: string[]): string {
  if (names.length === 1) return names[0];
  const m = names.map(n => n.match(/^(.*?)\s+(\S+)$/));
  if (m.every(x => x && x[1] === m[0]![1])) return `${m[0]![1]}s ${m.map(x => x![2]).join(', ')}`;
  return names.slice(0, -1).join(', ') + ' and ' + names[names.length - 1];
}
const untilOf = (t: string) => t.match(/until (\d\d:\d\d)/)?.[1] ?? '00:00';

/** Merge the engine's step list into a few operator tasks and set-once schedules. */
export function keyTasks(steps: Action[]): KeyTask[] {
  const out: KeyTask[] = [];
  const byAsset = new Map<string, Action[]>();
  steps.forEach(a => byAsset.set(a.asset_id, [...(byAsset.get(a.asset_id) ?? []), a]));
  // 1. starts, grouped by time
  const starts = steps.filter(a => a.action === 'start');
  [...new Set(starts.map(a => a.time))].forEach(t => {
    const g = starts.filter(a => a.time === t);
    const was = g.map(a => a.text.match(/today (\d\d:\d\d)/)?.[1]).filter(Boolean).sort() as string[];
    const range = was.length ? (was[0] === was[was.length - 1] ? was[0] : `${was[0]}–${was[was.length - 1]}`) : '';
    out.push({ time: t, slot: g[0].slot, ids: g.map(a => a.asset_id), schedule: false,
      text: `Start ${joinNames(g.map(a => a.name))}${g.length > 1 ? ' together' : ''}${range ? ` (instead of ${range})` : ''}` });
  });
  // 2. on/off loads (incl. advice-only machines): one line each
  const ivs: Action[] = [];
  byAsset.forEach(list => {
    const onoff = list.filter(a => a.action === 'on' || a.action === 'off');
    if (onoff.length) {
      const offs = onoff.filter(a => a.action === 'off' && untilOf(a.text) !== '00:00');
      const name = onoff[0].name;
      if (offs.length) out.push({ time: offs[0].time, slot: offs[0].slot, ids: [onoff[0].asset_id], schedule: false,
        text: `${name} off ${offs.map(a => `${a.time}–${untilOf(a.text)}`).join(' and ')} (back on at ${untilOf(offs[offs.length - 1].text)})` });
      else { const on = onoff.filter(a => a.action === 'on');
        if (on.length) out.push({ time: on[0].time, slot: on[0].slot, ids: [onoff[0].asset_id], schedule: false,
          text: `${name} on ${on.map(a => `${a.time}–${untilOf(a.text)}`).join(' and ')}, otherwise off` }); }
    }
    // 3. setpoint schedules (heat / cold stores)
    const sp = list.filter(a => a.action === 'setpoint');
    if (sp.length) {
      const v = sp.map(a => Number(a.value)); const cool = sp.some(a => /pre-cool/.test(a.text));
      const f = (x: number) => Math.abs(x) < 30 ? x.toFixed(1) : String(Math.round(x));
      const peak = cool ? Math.min(...v) : Math.max(...v); const low = cool ? Math.max(...v) : Math.min(...v);
      out.push({ time: sp[0].time, slot: sp[0].slot, ids: [sp[0].asset_id], schedule: true,
        text: `${sp[0].name}: ${cool ? 'pre-cool' : 'pre-heat'} to ${f(peak)} °C overnight, then coast to ${f(low)} °C (the operator sets it once in the building system)` });
    }
    ivs.push(...list.filter(a => a.action === 'reduce'));
  });
  // 4. all speed reductions as one schedule
  if (ivs.length) {
    const per = [...new Set(ivs.map(a => a.asset_id))].map(id => {
      const g = ivs.filter(a => a.asset_id === id);
      return `${g[0].name} ${g[0].value} % at ${g.map(a => a.time).join(', ')}`;
    });
    const mins = ivs[0].text.match(/for (\d+) min/)?.[1] ?? '30';
    out.push({ time: ivs[0].time, slot: ivs[0].slot, ids: [...new Set(ivs.map(a => a.asset_id))], schedule: true,
      text: `${per.join('; ')}, each for ${mins} min (the operator sets one schedule in the building system)` });
  }
  const ops = out.filter(t => !t.schedule).sort((a, b) => a.slot - b.slot).slice(0, 6);
  return [...ops, ...out.filter(t => t.schedule).sort((a, b) => a.slot - b.slot).slice(0, 2)];
}
type Check = { ok: boolean; kind: string; text: string; hard: boolean };
type Lever = { id: string; name: string; lever: string; kw_at_routine_peak_hour: number };
type Money = Record<string, unknown>;
export type Automate = {
  site: { id: string; name: string; loads: Load[]; rules: string[]; contact: string;
    meter?: { label?: string; r?: number; site?: string; backtest?: { gbm_caught: number; naive_caught: number; months: number } } | null };
  date: string; tariff: { id: string; name: string }; temp_c: number | null;
  loads_kw?: Record<string, { routine: number[]; plan: number[] }>;
  forecast: { p50_kw: number[]; p10_kw: number[]; p90_kw: number[]; p_new_peak: number[]; p_day: number; peak_hour: number; source: string };
  summary: { routine_peak_kw: number; routine_peak_hour: number; plan_peak_kw: number; plan_peak_hour: number; peak_cut_kw: number };
  routine_kw: number[]; plan_kw: number[]; levers: Lever[];
  approval: { status: string; note?: string; question: string | null; to: string | null; checks: Check[]; held_by_override: string[] };
  actions: Action[]; advice: Action[]; money: Money; mode: string;
};
type Pool = { available: boolean; status?: string; label?: string; n_sites?: number;
  pool?: { total: { sites: number; mw_cut: number; mw_flex: number; msek_saved: number; msek_fees: number } };
  skane_estimate?: { firms: number; mw: number; msek_per_year: number; label: string } };

async function post<T>(path: string, body?: unknown): Promise<T> {
  const r = await fetch('/api/' + path, body === undefined ? undefined : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  if (!r.ok) {
    let detail = `Server answered ${r.status}`;
    try { const e = await r.json(); if (typeof e.detail === 'string') detail = e.detail; } catch { /* keep status text */ }
    throw new Error(detail);
  }
  return r.json() as Promise<T>;
}

const TARIFFS = [{ id: 'kraftringen', name: 'Kraftringen' }, { id: 'oresundskraft', name: 'Öresundskraft' }, { id: 'kalmar', name: 'Kalmar Energi' }];
const DATES = Array.from({ length: 11 }, (_, i) => `2026-12-${String(i + 1).padStart(2, '0')}`);
const kr = (v: unknown) => (typeof v === 'number' && Number.isFinite(v) ? `${Math.round(v).toLocaleString('sv-SE')} kr` : '—');
const kw = (v: unknown, d = 0) => (typeof v === 'number' && Number.isFinite(v) ? `${num(v, d)} kW` : '—');
const hh = (h: number) => `${String(h).padStart(2, '0')}:00`;
const note = 'text-xs leading-5 text-muted-foreground';
const skip = 'h-7 px-2 text-xs text-primary';

// ---------------------------------------------------------------- small charts (24 hourly values)
function RiskBars({ p }: { p: number[] }) {
  return (
    <div>
      <div className="flex h-28 items-end gap-[3px]" role="img" aria-label="Probability of a new monthly peak per hour">
        {p.map((v, h) => (
          <div key={h} className="group relative flex h-full flex-1 items-end">
            <div title={`${hh(h)}: ${Math.round(v * 100)}%`}
              className={cn('w-full rounded-full transition-[height,filter] duration-500 group-hover:brightness-110', v >= 0.5 ? 'bg-destructive' : v >= 0.2 ? 'bg-orange' : 'bg-muted-foreground/25')}
              style={{ height: `${Math.max(2, v * 100)}%` }} />
          </div>
        ))}
      </div>
      <div className="mt-2 flex justify-between text-xs text-muted-foreground tabular-nums"><span>00</span><span>06</span><span>12</span><span>18</span><span>24</span></div>
    </div>
  );
}

function LoadLines({ routine, plan, billed }: { routine: number[]; plan: number[]; billed?: boolean[] }) {
  const W = 720, H = 240, L = 44, R = 8, T = 10, B = 22;
  const max = Math.max(...routine, ...plan) * 1.1 || 1;
  const x = (h: number) => L + (h / 23) * (W - L - R);
  const y = (v: number) => T + (1 - v / max) * (H - T - B);
  const path = (a: number[]) => a.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(' ');
  const rp = Math.max(...routine), pp = Math.max(...plan);
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="h-auto w-full" role="img" aria-label="Load today versus plan">
      {billed?.map((b, h) => b && <rect key={h} x={x(Math.max(0, h - 0.5))} width={x(Math.min(23, h + 0.5)) - x(Math.max(0, h - 0.5))} y={T} height={H - T - B} className="fill-orange/10" />)}
      {[0, 0.25, 0.5, 0.75, 1].map(f => (
        <g key={f}><line x1={L} x2={W - R} y1={y(max * f)} y2={y(max * f)} className="stroke-border" />
          <text x={L - 6} y={y(max * f) + 4} textAnchor="end" className="fill-muted-foreground text-[11px]">{Math.round(max * f)}</text></g>
      ))}
      {[0, 6, 12, 18, 23].map(h => <text key={h} x={x(h)} y={H - 4} textAnchor={h === 0 ? 'start' : h === 23 ? 'end' : 'middle'} className="fill-muted-foreground text-[11px]">{hh(h)}</text>)}
      <line x1={L} x2={W - R} y1={y(rp)} y2={y(rp)} strokeDasharray="4 4" className="stroke-muted-foreground" />
      <line x1={L} x2={W - R} y1={y(pp)} y2={y(pp)} strokeDasharray="4 4" className="stroke-primary" />
      <path d={path(routine)} fill="none" strokeWidth={2.5} className="stroke-muted-foreground/70" />
      <path d={path(plan)} fill="none" strokeWidth={3} className="stroke-primary" />
      <text x={W - R} y={y(rp) - 5} textAnchor="end" className="fill-muted-foreground text-[12px]">today's routine peak {Math.round(rp)} kW</text>
      <text x={L + 8} y={y(pp) + 15} textAnchor="start" className="fill-primary text-[12px] font-semibold">plan peak {Math.round(pp)} kW</text>
    </svg>
  );
}

/** The engine's action line, as a plain task for the operator. */
export function taskText(a: { text: string; mode: string }): string {
  let t = a.text.replace(/^Advice to operator: /, '');
  const i = t.indexOf(': ');
  if (i < 0) return t;
  const name = t.slice(0, i), rest = t.slice(i + 2);
  let m: RegExpMatchArray | null;
  if ((m = rest.match(/^start at (\d\d:\d\d) \(today (\d\d:\d\d)\)/))) return `Start ${name} (instead of ${m[2]})`;
  if ((m = rest.match(/^on at (.+?) until (\d\d:\d\d)(.*)$/))) return `Switch on ${name} (${m[1]}) and leave it on until ${m[2]}${m[3]}`;
  if ((m = rest.match(/^off until (\d\d:\d\d)(.*)$/))) return `Switch off ${name} until ${m[1]}${m[2]}`;
  if ((m = rest.match(/^VSD (\d+)% for (\d+) min/))) return `Set ${name} to ${m[1]}% for ${m[2]} min`;
  if ((m = rest.match(/^back to (\d+)%/))) return `Set ${name} back to ${m[1]}%`;
  if ((m = rest.match(/^setpoint ([\d.\-]+) (°C)(.*)$/))) { const v = Number(m[1]); return `Set ${name} to ${Math.abs(v) < 30 ? v.toFixed(1) : Math.round(v)} ${m[2]}${m[3]}`; }
  return `${name}: ${rest}`;
}

// ---------------------------------------------------------------- panel
// Operator's WhatsApp number: typed once in the browser, kept in localStorage only (never in the repo or sent to our server).
const PHONE_KEY = 'pw_operator_phone';
export const operatorPhone = () => (localStorage.getItem(PHONE_KEY) ?? '').replace(/[^0-9]/g, '');
function OperatorPhoneInput() {
  const [v, setV] = useState(() => localStorage.getItem(PHONE_KEY) ?? '');
  return <input className="h-8 w-44 rounded-md border bg-background px-2 text-sm" placeholder="Operator mobile, +46…" value={v}
    onChange={e => { setV(e.target.value); localStorage.setItem(PHONE_KEY, e.target.value); }} title="Saved in this browser only" />;
}

export function operatorMessage(r: Automate): string {
  const kt = keyTasks([...r.actions, ...r.advice].sort((a, b) => a.slot - b.slot));
  return [`Peakwise · ${r.site.name} · tasks for tomorrow (${r.date})`,
    `Peak ${Math.round(r.summary.routine_peak_kw)} → ${Math.round(r.summary.plan_peak_kw)} kW`, '',
    ...kt.map(t => `${t.schedule ? 'Once' : t.time}  ${t.text}`), '',
    'Reply DONE when finished, or SKIP + task to skip one. Nothing is switched remotely.'].join('\n');
}
async function textOperator(text: string): Promise<string> {
  const to = operatorPhone();
  if (!to) return 'Add the operator mobile to text the plan.';
  const r = await fetch('/api/notify/text', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ to: '+' + to.replace(/^\+/, ''), text }) });
  const j = await r.json().catch(() => ({}));
  return r.ok ? `Texted to +${to} (iMessage)` : `Not sent: ${j.detail ?? r.status}`;
}

export default function AutomatePanel() {
  // The plan runs on the companies uploaded in Get started (all data comes from the upload).
  const [companies, setCompanies] = useState<{ id: string; label: string; tariff: string }[]>();
  const [site, setSite] = useState<string>(() => new URLSearchParams(window.location.search).get('site') ?? '');
  useEffect(() => {
    fetch('/api/onboard/companies').then(r => r.json()).then(({ companies: cs }: { companies: { slug: string; name: string; has_meter: boolean; has_results: boolean; analysed_at?: number; tariff_id?: string }[] }) => {
      const list = cs.filter(c => c.has_meter && c.has_results).sort((a, b) => (b.analysed_at ?? 0) - (a.analysed_at ?? 0))
        .map(c => ({ id: `onboard:${c.slug}`, label: c.name, tariff: c.tariff_id ?? 'kraftringen' }));
      setCompanies(list);
      const pick = list.find(c => c.id === new URLSearchParams(window.location.search).get('site')) ?? list[0];
      if (pick) { setTariff(TARIFFS.some(t => t.id === pick.tariff) ? pick.tariff : 'kraftringen'); setSite(pick.id); }
    }).catch(() => setCompanies([]));
  }, []);
  const [tariff, setTariff] = useState('kraftringen');
  const [date, setDate] = useState('2026-12-09');
  const [cold, setCold] = useState(false);
  const [held, setHeld] = useState<Record<string, 'hold'>>({});
  const [result, setResult] = useState<Automate>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [pool, setPool] = useState<Pool>();
  const [done, setDone] = useState<Record<string, boolean>>({});
  const extras = useExtras(site, tariff, date, cold);
  const billed = billedMask(extras?.billed_hours);

  const [textNote, setTextNote] = useState('');
  async function run(overrides = held): Promise<Automate | undefined> {
    setBusy(true); setError('');
    try {
      const r = await post<Automate>('automate', { site_id: site, tariff_id: tariff, date, cold_morning: cold, overrides });
      setResult(r); return r;
    } catch (e) { setError(e instanceof Error ? e.message : String(e)); }
    finally { setBusy(false); }
  }
  async function planAndText() {
    const r = await run();
    if (r && r.approval.status === 'auto_approved' && operatorPhone()) { setTextNote('Texting the operator…'); setTextNote(await textOperator(operatorMessage(r))); }
  }
  useEffect(() => { if (!site) return; setHeld({}); setDone({}); setResult(undefined); void run({}); /* eslint-disable-next-line react-hooks/exhaustive-deps */ }, [site, tariff, date, cold]);
  useEffect(() => {
    let alive = true;
    const tick = async () => {
      try { const p = await post<Pool>('pool'); if (alive) { setPool(p); if (!p.available && p.status === 'calculating') setTimeout(tick, 3000); } }
      catch { if (alive) setPool({ available: false, label: 'estimate' }); }
    };
    void tick();
    return () => { alive = false; };
  }, []);

  const highRisk = useMemo(() => (result ? result.forecast.p_new_peak.map((p, h) => [p, h] as const).filter(([p]) => p >= 0.5).map(([, h]) => h) : []), [result]);
  const untouched = result?.site.loads.filter(l => l.mode === 'never touched') ?? [];
  const m = result?.money ?? {};
  const approved = result?.approval.status === 'auto_approved';

  function hold(id: string | string[]) { const next = { ...held }; [id].flat().forEach(i => { next[i] = 'hold'; }); setHeld(next); void run(next); }

  if (companies && !companies.length) return (
    <Card><CardContent className="space-y-3 py-10 text-center">
      <p className="text-lg font-semibold">Upload your data in Get started first</p>
      <p className="text-sm text-muted-foreground">Tomorrow's plan runs on your own meter export and machine list.</p>
      <Button onClick={() => { window.location.hash = 'onboard'; }}>Go to Get started</Button>
    </CardContent></Card>
  );

  return (
    <div className="space-y-6">
      <Card className="py-4"><CardContent className="space-y-4">
        <div className="grid items-end gap-4 sm:grid-cols-2 lg:grid-cols-[2fr_1.2fr_1fr_auto_auto]">
          <Picker label="Site" value={site} options={(companies ?? []).map(c => ({ id: c.id, name: c.label }))} onChange={v => {
            const c = companies?.find(x => x.id === v);
            if (c && TARIFFS.some(t => t.id === c.tariff)) setTariff(c.tariff);
            setSite(v);
          }} />
          <Picker label="Grid company" value={tariff} options={TARIFFS} onChange={setTariff} />
          <Picker label="Tomorrow" value={date} options={DATES.map(d => ({ id: d, name: d }))} onChange={setDate} />
          <ToggleGroup type="single" variant="outline" aria-label="Weather" className="h-10 w-full rounded-full bg-muted p-1 lg:w-auto"
            value={cold ? 'cold' : 'normal'} onValueChange={v => { if (v) setCold(v === 'cold'); }}>
            {[['normal', 'Normal day', Sun], ['cold', 'Cold morning', Snowflake]].map(([id, text, Icon]) => (
              <ToggleGroupItem key={id as string} value={id as string} className="h-8 flex-1 rounded-full border-0! whitespace-nowrap data-[state=on]:bg-card data-[state=on]:shadow-sm">
                <Icon />{text as string}
              </ToggleGroupItem>))}
          </ToggleGroup>
          <Button onClick={() => void planAndText()} disabled={busy}><Zap />{busy ? 'Planning…' : 'Plan tomorrow'}</Button>
        </div>
        <p className={cn(note, 'border-t pt-3')}>{result?.site.meter?.label ? <>Load: {result.site.meter.label}</> : 'Real meter of an anonymous factory; machine split modelled'} · real SE4 prices · <b className="font-semibold text-foreground">the operator carries out the tasks</b>; nothing is switched remotely</p>
      </CardContent></Card>

      <Outlook extras={extras} />
      {error && <Alert variant="destructive"><CircleAlert /><AlertTitle>Could not plan this day</AlertTitle><AlertDescription>{error}</AlertDescription></Alert>}
      {!result && busy && <div className="space-y-4"><Skeleton className="h-40 rounded-xl" /><Skeleton className="h-72 rounded-xl" /></div>}

      {result && (
        <div className={cn('space-y-6 transition-opacity', busy && 'opacity-60')}>
          <div className="grid gap-6 lg:grid-cols-[1fr_1.5fr]">
            {/* (a) forecast */}
            <Card><CardHeader><CardTitle>1 · Tomorrow's peak risk</CardTitle></CardHeader><CardContent className="space-y-4">
              <RiskBars p={result.forecast.p_new_peak} />
              <p className="text-sm leading-6">
                {highRisk.length ? <>High risk of a new monthly peak at <b>{highRisk.map(hh).join(', ')}</b>.</> : 'No hour above 50 % risk.'}{' '}
                Day risk {Math.round(result.forecast.p_day * 100)} %{result.temp_c != null && <> · forecast {result.temp_c} °C</>}.
              </p>
              <p className={note}>Scenario forecast on today's routine (real meter day, machine split modelled). On a customer's full meter history: gradient-boosting model, see "Real data".</p>
            </CardContent></Card>
            {/* (b) load */}
            <Card><CardHeader className="flex flex-wrap items-center justify-between gap-2"><CardTitle>2 · Today's routine vs tonight's plan</CardTitle>
              <Badge variant="info" className="px-3 py-1 text-sm font-semibold">−{num(result.summary.peak_cut_kw, 0)} kW at the peak</Badge></CardHeader>
              <CardContent className="space-y-2"><LoadLines routine={result.routine_kw} plan={result.plan_kw} billed={billed} />
                {billed && <p className="text-xs leading-5 text-warning">Shaded: hours that count for the power fee under {result.tariff.name}. Unshaded hours are free to use.</p>}
                <p className={note}>Grey: what the site does today (peak {hh(result.summary.routine_peak_hour)}). Blue: the plan, same work done, energy unchanged.</p>
              </CardContent></Card>
          </div>

          {/* (c) approval */}
          {result.loads_kw && (() => {
            const lk = result.loads_kw; const names = Object.fromEntries(result.site.loads.map(l => [l.id, l.name]));
            const pick = (k: 'routine' | 'plan') => Object.fromEntries(Object.entries(lk).map(([id, v]) => [id, v[k]]));
            return (
              <Card><CardHeader><CardTitle>Machine schedule · today's routine vs tomorrow's plan</CardTitle></CardHeader><CardContent className="space-y-3">
                <div className="grid gap-4 lg:grid-cols-2">
                  <Stack title="Today's routine, by machine" series={pick('routine')} names={names} />
                  <Stack title="Tomorrow's plan, by machine" series={pick('plan')} names={names} />
                </div>
                <div className="flex flex-wrap gap-3 text-xs">{Object.keys(lk).map((id, k) => <span key={id} className="flex items-center gap-1"><span className="inline-block size-3 rounded-sm" style={{ background: COLORS[k % COLORS.length] }} />{names[id] ?? id}</span>)}</div>
              </CardContent></Card>
            );
          })()}
          <Card><CardHeader><CardTitle>3 · Checked against the owner's rules</CardTitle></CardHeader><CardContent className="space-y-4">
            <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
              <Badge variant={approved ? 'success' : 'danger'} className="px-3 py-1 text-sm whitespace-normal"><ShieldCheck />
                {approved ? 'Every task is inside the owner\'s rules' : 'No plan for tomorrow: the site runs as today'}</Badge>
              <span className={note}>Rules set once by the owner at setup · tasks that would break a rule are left out</span>
            </div>
            {Object.keys(held).length > 0 && <p className="text-sm text-muted-foreground">Skipped by the operator: {Object.keys(held).map(id => result.site.loads.find(l => l.id === id)?.name ?? id).join(', ')} kept as today, plan re-made around it. <Button variant="link" className="h-auto p-0" onClick={() => { setHeld({}); void run({}); }}>Undo</Button></p>}
            {result.approval.note && <p className="flex gap-2 text-sm text-warning"><MessageSquare className="mt-0.5 size-4 shrink-0" />{result.approval.note.replace(/^Auto-approved: (\d+) changes? dropped/, (_, n) => `Left out of the plan: ${n} task${n === '1' ? '' : 's'} that would break the owner's rules`)}</p>}
            <ul className="grid gap-x-6 gap-y-2 text-sm md:grid-cols-2">
              {result.approval.checks.filter(c => c.ok).map((c, i) => (
                <li key={i} className="flex gap-2"><CheckIcon aria-label="Passed" className="mt-0.5 size-4 shrink-0 text-success" />{c.text}</li>))}
            </ul>
          </CardContent></Card>

          {/* (d) operator tasks */}
          <Card><CardHeader><CardTitle>4 · Tomorrow's tasks for the operator <span className="text-sm font-normal tracking-normal text-muted-foreground">(sent by SMS/Teams at 17:00)</span></CardTitle></CardHeader><CardContent className="space-y-4">
            {!approved ? <p className="text-sm text-muted-foreground">No tasks: no plan inside the owner's rules was found, so the site runs as today.</p> : (() => {
              const steps = [...result.actions, ...result.advice].sort((a, b) => a.slot - b.slot);
              const kt = keyTasks(steps);
              const nOps = kt.filter(t => !t.schedule).length, nSch = kt.length - nOps;
              const time = 'w-12 shrink-0 text-sm font-semibold tabular-nums text-muted-foreground';
              return (<>
                <p className="text-sm font-medium">Tomorrow's key tasks <span className="font-normal text-muted-foreground">· {nOps} task{nOps === 1 ? '' : 's'} for the operator · {nSch} schedule{nSch === 1 ? '' : 's'} set once</span></p>
                {(() => {
                  const peakTxt = `Peak ${Math.round(result.summary.routine_peak_kw)} → ${Math.round(result.summary.plan_peak_kw)} kW`;
                  const msg = [`Peakwise · ${result.site.name} · tasks for tomorrow (${result.date})`, peakTxt, '',
                    ...kt.map(t => `${t.schedule ? 'Once' : t.time}  ${t.text}`), '',
                    'Reply DONE when finished, or SKIP + task to skip one. Nothing is switched remotely.'].join('\n');
                  return (
                    <div className="flex flex-wrap items-center gap-2">
                      <OperatorPhoneInput />
                      <Button size="sm" variant="secondary" onClick={async () => { setTextNote('Texting the operator…'); setTextNote(await textOperator(msg)); }}>Text operator now</Button>
                      <Button size="sm" asChild><a href={`https://wa.me/${operatorPhone()}?text=${encodeURIComponent(msg)}`} target="_blank" rel="noreferrer">Send to operator on WhatsApp</a></Button>
                      <Button size="sm" variant="outline" asChild><a href={`mailto:?subject=${encodeURIComponent(`Tomorrow's tasks · ${result.site.name}`)}&body=${encodeURIComponent(msg)}`}>Send by email</a></Button>
                      <span className="text-xs text-muted-foreground">{textNote || "Plan tomorrow texts the operator automatically (iMessage from this Mac). WhatsApp opens their chat with the message filled in."}</span>
                    </div>
                  );
                })()}
                <ul className="divide-y rounded-xl border">
                  {kt.map((t, i) => {
                    const key = `k-${i}-${t.text}`;
                    return (
                      <li key={key} className="flex items-center gap-2 pr-2 transition-colors first:rounded-t-xl last:rounded-b-xl hover:bg-muted/40">
                        <label className="flex flex-1 cursor-pointer items-start gap-3 py-3 pl-3 text-sm leading-5 sm:pl-4">
                          <Checkbox checked={!!done[key]} onCheckedChange={on => setDone(d => ({ ...d, [key]: on === true }))} />
                          <span className={time}>{t.schedule ? 'once' : t.time}</span>
                          <span className={cn('transition-colors', done[key] && 'text-muted-foreground line-through')}>{t.text}</span>
                        </label>
                        {t.ids.some(id => !held[id]) && steps.some(a => t.ids.includes(a.asset_id) && a.mode !== 'advice') && <Button variant="ghost" size="sm" className={skip} onClick={() => hold(t.ids)}>Skip<span className="sr-only"> this task</span></Button>}
                      </li>);
                  })}
                </ul>
                <details className="group text-sm">
                  <summary className="flex w-fit list-none items-center gap-1 rounded-full py-1 font-medium text-primary [&::-webkit-details-marker]:hidden">
                    <ChevronRight className="size-4 transition-transform group-open:rotate-90" />Show all {steps.length} steps
                  </summary>
                  <ul className="mt-2 divide-y">
                    {steps.map((a, i) => (
                      <li key={`${a.time}-${a.asset_id}-${i}`} className="flex items-center gap-3 py-1">
                        <span className={time}>{a.time}</span>
                        <span className="flex-1 py-1 leading-5">{taskText(a)}</span>
                        {a.mode !== 'advice' && !held[a.asset_id] && <Button variant="ghost" size="sm" className={skip} onClick={() => hold(a.asset_id)}>Skip<span className="sr-only"> this task</span></Button>}
                      </li>))}
                  </ul>
                </details>
              </>);
            })()}
            <div className="flex flex-wrap items-center gap-2 text-sm">
              <span className="text-muted-foreground">Never touch (critical, no tasks):</span>
              {untouched.map(l => <Badge key={l.id} variant="secondary">{l.name}</Badge>)}
            </div>
            <p className="rounded-xl bg-background p-4 text-sm leading-6 dark:bg-muted"><b className="font-semibold">Follow-up (next morning):</b> measured from the meter: which tasks were followed and the kr saved. Unfollowed tasks are shown, and the plan learns.</p>
          </CardContent></Card>

          {/* (e) results */}
          {(() => {
            // Full package (everything included from day one): the value stack total; the peak plan is one part of it.
            const v = extras?.value as { available?: boolean; totals?: { low: number; mid: number; high: number } } | undefined;
            const full = v?.available && v.totals ? v.totals : undefined;
            const fee = typeof m.fee_share === 'number' ? m.fee_share : 0.3;
            return (
          <Card><CardHeader><CardTitle>5 · Saved per year · full package{!approved && <span className="ml-2 text-sm font-normal tracking-normal text-muted-foreground">(if approved)</span>}</CardTitle></CardHeader><CardContent className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
              <Figure strong label="Saved per year (full package)" value={kr(full ? full.mid : m.kr_saved_yr)}
                sub={full ? `range ${kr(full.low)} – ${kr(full.high)} · all lines below` : `peak fees ${kr(m.peak_kr_saved_yr)} · energy ${kr(m.energy_kr_saved_yr)}`} />
              <Figure label="Tomorrow's plan alone" value={kr(m.kr_saved_yr)} sub={`peak cut ${kw(m.kw_cut)} · peak fees ${kr(m.peak_kr_saved_yr)} · energy ${kr(m.energy_kr_saved_yr)}`} />
              <Figure label={`Our fee (${Math.round(100 * fee)} % of savings)`} value={kr(full ? fee * full.mid : m.our_fee_sek)} sub={`you keep ${kr(full ? (1 - fee) * full.mid : m.customer_keeps_sek)}`} />
              <Figure label="Flex offered to E.ON" value={kw(m.flex_kw_offered)} sub={`≈ ${kr(m.flex_value_sek_per_winter)} per winter (estimate)`} />
            </div>
            {(() => {
              const b = (m.annual_breakdown ?? {}) as Record<string, number>;
              if (typeof b.subscription_saved_sek !== 'number') return null;
              return (
                <div className="grid gap-2 rounded-xl border p-4 text-sm sm:grid-cols-3">
                  <div><span className="text-muted-foreground">Subscription (abonnerad effekt): </span><b>{kr(b.subscription_saved_sek)}</b>/yr</div>
                  <div><span className="text-muted-foreground">Power fee: </span><b>{kr(b.power_fee_saved_sek)}</b>/yr</div>
                  <div><span className="text-muted-foreground">Cheaper hours (energy, estimate): </span><b>{kr(m.energy_kr_saved_yr ?? b.energy_saved_sek)}</b>/yr</div>
                  {b.subscription_saved_sek > 0 && <div className="sm:col-span-3 font-medium text-primary">Your subscribed power can be lowered by {num(m.kw_cut as number, 0)} kW: one call to the grid company.</div>}
                </div>
              );
            })()}
            <p className={note}>Saved today: {kr(m.today_kr_saved)}. Counterfactual = the same day with the site's old routine. Annual figures assume similar days; estimate. Assumes the operator follows the plan; at 50 % follow-through, about half.</p>
          </CardContent></Card>
            );
          })()}
        </div>
      )}

      <FullValue extras={extras} title="Full package, included from day one" />
      <RecordButton extras={extras} site={site} />

      {/* pooled */}
      <Card><CardHeader><CardTitle>Pooled across the portfolio</CardTitle></CardHeader><CardContent className="space-y-3">
        {pool?.available && pool.pool ? (<>
          <div className="grid gap-3 sm:grid-cols-3">
            <Figure label={`${pool.pool.total.sites} sites, MW freed at peak`} value={`${num(pool.pool.total.mw_cut, 2)} MW`} sub={`${num(pool.pool.total.mw_flex, 2)} MW flex`} />
            <Figure label="Saved per year" value={`${num(pool.pool.total.msek_saved, 2)} MSEK`} sub={`our fees ${num(pool.pool.total.msek_fees, 2)} MSEK`} />
            {pool.skane_estimate && <Figure strong label={`Skåne, ~${pool.skane_estimate.firms} manufacturers (estimate)`} value={`${num(pool.skane_estimate.mw, 1)} MW`} sub={`${num(pool.skane_estimate.msek_per_year, 0)} MSEK/yr saved`} />}
          </div>
          <p className={note}>{pool.label}</p>
        </>) : <p className="text-sm text-muted-foreground">{pool?.status === 'calculating' ? 'Calculating the pool…' : 'Skåne at scale: ≈9–18 MW from ~800 manufacturers (estimate).'}</p>}
      </CardContent></Card>
    </div>
  );
}
