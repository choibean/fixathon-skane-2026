import { useEffect, useRef, useState } from 'react';
import { CalendarClock, CircleAlert, Download, FileSearch, FileUp, Gauge, Plus, ShieldCheck, Sparkles, Trash2, TrendingUp } from 'lucide-react';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { cn } from '@/lib/utils';
import { FullValue, type Extras } from '@/components/Extras';
import { keyTasks, type Action } from '@/components/AutomatePanel';
import SavingsSummary from '@/components/SavingsSummary';
import DataLevels from '@/components/DataLevels';

type Machine = { name: string; rated_kw: number | string; type: string; priority: number; critical: boolean; earliest_start?: string; usual_start?: string; latest_finish?: string; run_hours?: number | string; max_shift_minutes?: number | string };
type Bill = { tariff_id: string; contract: string; subscribed_kw?: number | null; peak_kw?: number | null; kwh?: number | null; power_fee_sek?: number | null; total_sek?: number | null; monthly_bill_sek?: number | null; period?: string[] };
type Read = { file: string; kind: 'meter' | 'bill' | 'machines' | 'unknown'; confidence: string; flags?: string[]; read_by?: string; csv?: string; summary?: Record<string, string | number>; bill?: Bill; machines?: Machine[]; unknown_columns?: string[]; columns?: Record<string, string> };
type Company = { slug: string; name: string; has_meter: boolean; has_results: boolean };
type Results = Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any

const TARIFFS: [string, string][] = [['kraftringen', 'Kraftringen'], ['oresundskraft', 'Öresundskraft'], ['eon', 'E.ON'], ['kalmar', 'Kalmar Energi'], ['karlshamn', 'Karlshamn Energi'], ['vaxjo', 'Växjö Energi']];
const TYPES: [string, string][] = [['batch', 'start-time batch'], ['pause', 'can pause'], ['store_heat', 'store: heat'], ['store_cold', 'store: cold'], ['store_air', 'store: air'], ['fixed', 'fixed']];
const SAMPLES = ['SAMPLE_matardata_harderi_KIT_LG18.csv', 'SAMPLE_faktura_harderi.pdf', 'SAMPLE_maskinlista_harderi.xlsx'];
const PRIO: Record<number, string> = { 1: 'critical', 2: 'important', 3: 'normal', 4: 'flexible', 5: 'move first' };
export const COLORS = ['#3b82f6', '#f59e0b', '#10b981', '#ef4444', '#8b5cf6', '#06b6d4', '#ec4899', '#84cc16', '#f97316', '#64748b'];
const kr = (v: unknown) => (typeof v === 'number' && Number.isFinite(v) ? `${Math.round(v).toLocaleString('sv-SE')} kr` : '—');
const kwf = (v: unknown) => (typeof v === 'number' && Number.isFinite(v) ? `${Math.round(v)} kW` : '—');

async function api<T>(path: string, body?: unknown): Promise<T> {
  const r = await fetch(`/api/${path}`, body === undefined ? undefined : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof j.detail === 'string' ? j.detail : `Request failed (${r.status})`);
  return j as T;
}
const toB64 = (buf: ArrayBuffer) => { let s = ''; const b = new Uint8Array(buf); for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode(...b.subarray(i, i + 0x8000)); return btoa(s); };

export function Stack({ title, series, names }: { title: string; series: Record<string, number[]>; names: Record<string, string> }) {
  const ids = Object.keys(series);
  const W = 560, H = 200, L = 34, B = 18, T = 8;
  const tot = Array.from({ length: 24 }, (_, h) => ids.reduce((s, id) => s + (series[id][h] ?? 0), 0));
  const max = Math.max(1, ...tot) * 1.1;
  const x = (h: number) => L + (h / 23) * (W - L - 6), y = (v: number) => T + (1 - v / max) * (H - T - B);
  const acc = Array(24).fill(0);
  return (
    <div><div className="text-xs font-medium text-muted-foreground">{title} · peak {Math.round(Math.max(...tot))} kW</div>
      <svg viewBox={`0 0 ${W} ${H}`} className="h-auto w-full">
        {ids.map((id, k) => {
          const lo = [...acc]; series[id].forEach((v, h) => { acc[h] += v; });
          const pts = [...acc.map((v, h) => `${x(h)},${y(v)}`), ...lo.map((v, h) => `${x(h)},${y(v)}`).reverse()].join(' ');
          return <polygon key={id} points={pts} fill={COLORS[k % COLORS.length]} fillOpacity={0.75}><title>{names[id] ?? id}</title></polygon>;
        })}
        {[0, 6, 12, 18, 23].map(h => <text key={h} x={x(h)} y={H - 4} fontSize={10} textAnchor="middle" className="fill-muted-foreground">{String(h).padStart(2, '0')}</text>)}
        <text x={2} y={y(max / 1.1) + 4} fontSize={10} className="fill-muted-foreground">{Math.round(max / 1.1)}</text>
      </svg>
    </div>);
}

function MachineTable({ rows, onChange }: { rows: Machine[]; onChange: (r: Machine[]) => void }) {
  const set = (i: number, k: keyof Machine, v: unknown) => onChange(rows.map((r, j) => (j === i ? { ...r, [k]: v, ...(k === 'priority' && v === 1 ? { critical: true } : {}) } : r)));
  const cell = 'h-8 w-full rounded border bg-background px-1.5 text-sm';
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[900px] text-sm">
        <thead><tr className="text-left text-xs text-muted-foreground">
          {['Machine', 'kW', 'Type', 'Priority', 'Never touch', 'Earliest start', 'Usual start', 'Latest finish', 'Run h', 'Max move (min)', ''].map(h => <th key={h} className="px-1 pb-1 font-medium">{h}</th>)}
        </tr></thead>
        <tbody>{rows.map((r, i) => (
          <tr key={i}>
            <td className="p-0.5"><input className={cell} value={r.name} onChange={e => set(i, 'name', e.target.value)} /></td>
            <td className="w-16 p-0.5"><input className={cell} value={r.rated_kw} onChange={e => set(i, 'rated_kw', e.target.value)} /></td>
            <td className="p-0.5"><select className={cell} value={r.type} onChange={e => set(i, 'type', e.target.value)}>{TYPES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select></td>
            <td className="p-0.5"><select className={cell} value={r.priority} onChange={e => set(i, 'priority', Number(e.target.value))}>{[1, 2, 3, 4, 5].map(p => <option key={p} value={p}>{p} · {PRIO[p]}</option>)}</select></td>
            <td className="p-0.5 text-center"><input type="checkbox" className="size-4" checked={r.critical} onChange={e => set(i, 'critical', e.target.checked)} /></td>
            {(['earliest_start', 'usual_start', 'latest_finish'] as const).map(k => <td key={k} className="w-20 p-0.5"><input className={cell} value={r[k] ?? ''} placeholder="HH:MM" onChange={e => set(i, k, e.target.value)} /></td>)}
            <td className="w-14 p-0.5"><input className={cell} value={r.run_hours ?? ''} onChange={e => set(i, 'run_hours', e.target.value)} /></td>
            <td className="w-16 p-0.5"><input className={cell} value={r.max_shift_minutes ?? ''} onChange={e => set(i, 'max_shift_minutes', e.target.value)} /></td>
            <td className="p-0.5"><button className="text-muted-foreground hover:text-destructive" onClick={() => onChange(rows.filter((_, j) => j !== i))} aria-label="Remove"><Trash2 className="size-4" /></button></td>
          </tr>))}
        </tbody>
      </table>
      <Button variant="ghost" size="sm" onClick={() => onChange([...rows, { name: '', rated_kw: '', type: 'batch', priority: 3, critical: false }])}><Plus />Add machine</Button>
    </div>);
}

function BillForm({ bill, onChange }: { bill: Bill; onChange: (b: Bill) => void }) {
  const f = 'h-9 rounded-md border bg-background px-2 text-sm';
  const n = (k: keyof Bill, label: string) => (
    <label className="grid gap-1 text-xs"><span className="text-muted-foreground">{label}</span>
      <input className={cn(f, 'w-32')} value={(bill[k] as number | null | undefined) ?? ''} onChange={e => onChange({ ...bill, [k]: e.target.value === '' ? null : e.target.value })} /></label>);
  return (
    <div className="flex flex-wrap items-end gap-3">
      <label className="grid gap-1 text-xs"><span className="text-muted-foreground">Grid company</span>
        <select className={f} value={bill.tariff_id} onChange={e => onChange({ ...bill, tariff_id: e.target.value })}>{TARIFFS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select></label>
      {n('subscribed_kw', 'Subscribed kW (abonnerad effekt)')}
      {n('peak_kw', 'Peak kW on the bill')}
      <label className="grid gap-1 text-xs"><span className="text-muted-foreground">Contract</span>
        <select className={f} value={bill.contract} onChange={e => onChange({ ...bill, contract: e.target.value })}><option value="spot">spot</option><option value="fixed">fixed price</option></select></label>
      {n('total_sek', 'Bill total kr (optional)')}
    </div>);
}


const STEPS = [
  { icon: FileSearch, name: 'Read', how: 'Reads your meter export, bill and machine list in any layout (Swedish or English).' },
  { icon: TrendingUp, name: 'Predict', how: 'Machine learning forecast of tomorrow, hour by hour (low / likely / high), from 12 inputs incl. SMHI temperature and this month’s peak.' },
  { icon: CalendarClock, name: 'Plan', how: 'An optimiser finds the cheapest schedule for the whole site at SE4 15-min prices, power fee and subscription.' },
  { icon: ShieldCheck, name: 'Check', how: 'Every change is checked against your rules: must-run machines, finish times, pause limits. Changes that break a rule are dropped.' },
  { icon: Gauge, name: 'Measure', how: 'Tested on your own history: would we have caught your peaks? Savings are measured on the meter; we charge 30 % of them.' },
];

function AiSteps({ active, res, reads, machines }: { active: number; res?: Results; reads: Read[]; machines: Machine[] }) {
  const tb = res?.annual_bill?.tariffs?.[res?.tariff_id];
  const plan = res?.plan;
  const out: (string | undefined)[] = res ? [
    `${res.meter?.days ?? '—'} days of meter data${reads.some(r => r.kind === 'bill') || res.bill ? ' · bill' : ''}${machines.length ? ` · ${machines.length} machines` : ''}`,
    res.forecast ? `Tomorrow's peak about ${kwf(res.forecast.peak_kw_p50)} at ${String(res.forecast.peak_hour).padStart(2, '0')}:00 · ${Math.round(100 * res.forecast.p_day)} % risk of a new monthly peak` : 'Needs more meter history',
    plan ? `Peak ${kwf(plan.summary.routine_peak_kw)} → ${kwf(plan.summary.plan_peak_kw)}` : 'Add machines to get a plan',
    plan ? `${plan.untouched?.length ?? 0} must-run machines untouched · all changes inside your rules` : undefined,
    [res.backtest ? `Caught ${res.backtest.gbm.caught} of ${res.backtest.gbm.months} monthly peaks (simple rule ${res.backtest.naive.caught})` : '', tb ? `saves about ${kr(tb.after['0.1'].saved_sek)}/yr in peak fees` : ''].filter(Boolean).join(' · ') || undefined,
  ] : [];
  return (
    <Card><CardHeader><CardTitle className="flex items-center gap-2"><Sparkles className="size-5 text-primary" />How our engine analyses your site</CardTitle></CardHeader><CardContent>
      <ol className="grid gap-3 md:grid-cols-5">{STEPS.map((st, i) => {
        const done = active > i, now = active === i;
        return (
          <li key={st.name} className={cn('rounded-lg border p-3 text-xs transition-all duration-500', done && 'border-primary/50 bg-primary/5', now && 'border-primary ring-2 ring-primary/40', !done && !now && 'opacity-50')}>
            <div className="mb-1 flex items-center gap-2 text-sm font-semibold"><st.icon className={cn('size-4', now && 'animate-pulse text-primary', done && 'text-primary')} />{i + 1}. {st.name}{done && <span className="ml-auto text-primary">✓</span>}</div>
            <p className="text-muted-foreground">{st.how}</p>
            {done && out[i] && <p className="mt-2 font-medium tabular-nums">{out[i]}</p>}
          </li>);
      })}</ol>
    </CardContent></Card>);
}

export default function OnboardPanel() {
  const [company, setCompany] = useState('');
  const [companies, setCompanies] = useState<Company[]>([]);
  const [examples, setExamples] = useState<Machine[]>([]);
  const [reads, setReads] = useState<Read[]>([]);
  const [ok, setOk] = useState<Record<string, boolean>>({});
  const [meterCsv, setMeterCsv] = useState<string>();
  const [bill, setBill] = useState<Bill>({ tariff_id: 'kraftringen', contract: 'spot' });
  const [pdf, setPdf] = useState<string>();
  const [machines, setMachines] = useState<Machine[]>([]);
  const [busy, setBusy] = useState('');
  const [error, setError] = useState('');
  const [res, setRes] = useState<Results>();
  const [slug, setSlug] = useState('');
  const [step, setStep] = useState(-1);
  const fileRef = useRef<HTMLInputElement>(null);

  useEffect(() => { api<{ companies: Company[]; examples: Machine[] }>('onboard/companies').then(j => { setCompanies(j.companies); setExamples(j.examples); }).catch(() => undefined); }, []);

  async function readFiles(files: { name: string; buf: ArrayBuffer }[]) {
    setBusy('Reading your files…'); setError('');
    try {
      const j = await api<{ files: Read[] }>('onboard/read', { files: files.map(f => ({ name: f.name, data_b64: toB64(f.buf) })) });
      setReads(r => [...r.filter(x => !j.files.some(y => y.file === x.file)), ...j.files]);
      for (const r of j.files) {
        if (r.kind === 'meter' && r.csv) setMeterCsv(r.csv);
        if (r.kind === 'bill' && r.bill) setBill(b => ({ ...b, ...r.bill }));
        if (r.kind === 'machines' && r.machines) setMachines(r.machines);
        if (r.file.toLowerCase().endsWith('.pdf')) setPdf(toB64(files.find(f => f.name === r.file)!.buf));
      }
    } catch (e) { setError(e instanceof Error ? e.message : 'Could not read the files'); } finally { setBusy(''); }
  }
  async function onPick(list: FileList | null) { if (list?.length) await readFiles(await Promise.all([...list].map(async f => ({ name: f.name, buf: await f.arrayBuffer() })))); }
  async function samples() {
    setCompany(c => c || 'Exempel Härderi AB (SAMPLE)');
    await readFiles(await Promise.all(SAMPLES.map(async n => ({ name: n, buf: await (await fetch(`/samples/${n}`)).arrayBuffer() }))));
  }
  async function open(s: string) {
    if (!s) return;
    setBusy('Opening…'); setError('');
    try {
      const j = await api<Results>(`onboard/company/${s}`);
      setSlug(s); setCompany(j.company?.name ?? s); if (j.bill) setBill(j.bill); setMachines(j.machines ?? []); setRes(j.results ?? undefined);
      setReads([]); setMeterCsv(undefined);
    } catch (e) { setError(e instanceof Error ? e.message : 'Could not open'); } finally { setBusy(''); }
  }
  async function analyse() {
    setBusy('Analysing: read, predict, plan, check, measure (about 10 s)…'); setError(''); setRes(undefined); setStep(0);
    const tick = window.setInterval(() => setStep(s => Math.min(s + 1, 4)), 1800);
    try {
      const saved = await api<{ slug: string }>('onboard/save', { company, meter_csv: meterCsv ?? null, bill, machines: machines.length ? machines : null, bill_pdf_b64: pdf ?? null });
      setSlug(saved.slug);
      setRes(await api<Results>(`onboard/analyse/${saved.slug}`, {}));
      api<{ companies: Company[] }>('onboard/companies').then(j => setCompanies(j.companies)).catch(() => undefined);
      setStep(5);
    } catch (e) { setError(e instanceof Error ? e.message : 'Analysis failed'); setStep(-1); } finally { window.clearInterval(tick); setBusy(''); }
  }

  const meterRead = reads.find(r => r.kind === 'meter');
  const pending = reads.filter(r => r.kind !== 'unknown' && !ok[r.file]);
  const canAnalyse = !!company.trim() && (!!meterCsv || companies.some(c => c.slug === slug && c.has_meter)) && pending.length === 0;
  const plan = res?.plan;
  const kt = plan ? keyTasks(plan.actions as Action[]) : [];
  const tb = res?.annual_bill?.tariffs?.[res?.tariff_id];

  return (
    <div className="space-y-6">
      {!res && <DataLevels />}
      <Card><CardContent className="space-y-4 pt-6">
        <div className="flex flex-wrap items-end gap-3">
          <label className="grid gap-1 text-sm"><span className="text-muted-foreground">Company</span>
            <input className="h-9 w-72 rounded-md border bg-background px-2" value={company} placeholder="Company name" onChange={e => setCompany(e.target.value)} /></label>
          <label className="grid gap-1 text-sm"><span className="text-muted-foreground">Open existing company</span>
            <select className="h-9 rounded-md border bg-background px-2" value="" onChange={e => void open(e.target.value)}>
              <option value="">{companies.length ? 'Choose…' : 'none saved yet'}</option>
              {companies.map(c => <option key={c.slug} value={c.slug}>{c.name}</option>)}
            </select></label>
          <Button onClick={() => fileRef.current?.click()} disabled={!!busy}><FileUp />Upload your files</Button>
          <Button variant="outline" onClick={() => void samples()} disabled={!!busy}><Sparkles />Try with sample files</Button>
        </div>
        <div onDragOver={e => e.preventDefault()} onDrop={e => { e.preventDefault(); void onPick(e.dataTransfer.files); }} onClick={() => fileRef.current?.click()}
          className="flex cursor-pointer flex-col items-center gap-2 rounded-xl border-2 border-dashed p-8 text-center hover:bg-muted/40">
          <FileUp className="size-7 text-muted-foreground" />
          <div className="font-medium">Drop your files here: meter export, energy bill, machine list</div>
          <div className="text-xs text-muted-foreground">CSV or Excel from the grid company's portal · the bill as PDF · machines in any column layout. We read it all; you check it.</div>
          <input ref={fileRef} type="file" multiple accept=".csv,.txt,.xlsx,.pdf" className="hidden" onChange={e => void onPick(e.target.files)} />
        </div>
        <div className="flex flex-wrap gap-4 text-xs">
          <a className="text-primary hover:underline" href="/api/onboard/template/meter.csv"><Download className="mr-1 inline size-3" />meter template</a>
          <a className="text-primary hover:underline" href="/api/onboard/template/machines.csv"><Download className="mr-1 inline size-3" />machine list template</a>
          <span className="text-muted-foreground">Stored per company on our server only (data/customer/), never shared.</span>
        </div>
      </CardContent></Card>

      {busy && <p className="text-sm text-muted-foreground">{busy}</p>}
      {error && <Alert variant="destructive"><CircleAlert /><AlertTitle>Something needs a look</AlertTitle><AlertDescription>{error}</AlertDescription></Alert>}

      {reads.length > 0 && (
        <Card><CardHeader><CardTitle>What we read</CardTitle></CardHeader><CardContent className="space-y-5">
          {reads.map(r => (
            <div key={r.file} className={cn('space-y-2 rounded-lg border p-3', ok[r.file] && 'border-primary/50')}>
              <div className="flex flex-wrap items-center gap-2 text-sm">
                <b>{r.file}</b>
                <Badge variant="outline">{r.kind === 'meter' ? 'meter data' : r.kind === 'bill' ? 'energy bill' : r.kind === 'machines' ? 'machine list' : 'not recognised'}</Badge>
                <Badge variant={r.confidence === 'high' ? 'default' : 'outline'}>confidence {r.confidence}</Badge>
                <span className="text-xs text-muted-foreground">Read by: {r.read_by}</span>
                {r.kind !== 'unknown' && <label className="ml-auto flex items-center gap-2"><input type="checkbox" className="size-4" checked={!!ok[r.file]} onChange={e => setOk(o => ({ ...o, [r.file]: e.target.checked }))} /><span className="font-medium">Looks right</span></label>}
              </div>
              {r.flags?.map((f, i) => <p key={i} className="text-xs text-amber-700 dark:text-amber-400">⚠ Check this: {f}</p>)}
              {r.kind === 'meter' && r.summary && <p className="text-sm">Meter {String(r.summary.site_id)} · {String(r.summary.from).slice(0, 10)} to {String(r.summary.to).slice(0, 10)} ({r.summary.days} days) · peak <b>{r.summary.peak_kw} kW</b> · {Number(r.summary.kwh).toLocaleString('sv-SE')} kWh</p>}
              {r.kind === 'bill' && <><BillForm bill={bill} onChange={setBill} /><p className="text-xs text-muted-foreground">{r.bill?.period ? `Period ${r.bill.period.join(' to ')} · ` : ''}{r.bill?.kwh ? `${r.bill.kwh.toLocaleString('sv-SE')} kWh · ` : ''}{r.bill?.power_fee_sek ? `power fee ${kr(r.bill.power_fee_sek)}` : ''} The PDF is stored with your company.</p></>}
              {r.kind === 'machines' && <>
                {r.columns && <p className="text-xs text-muted-foreground">Columns used: {Object.entries(r.columns).map(([h, f]) => `${h} → ${f}`).join(' · ')}{r.unknown_columns?.length ? ` · ignored: ${r.unknown_columns.join(', ')}` : ''}</p>}
                <MachineTable rows={machines} onChange={setMachines} /></>}
            </div>))}
        </CardContent></Card>
      )}

      <Card><CardHeader><CardTitle>Or enter it by hand</CardTitle></CardHeader><CardContent className="space-y-4">
        {!reads.some(r => r.kind === 'bill') && <div className="space-y-2"><div className="text-sm font-medium">Energy bill</div><BillForm bill={bill} onChange={setBill} /></div>}
        {!reads.some(r => r.kind === 'machines') && <div className="space-y-2">
          <div className="flex items-center gap-3 text-sm font-medium">Machines and what you prioritise
            {!machines.length && <Button size="sm" variant="outline" onClick={() => setMachines(examples)}>Start from 5 example rows</Button>}</div>
          <p className="text-xs text-muted-foreground">Priority: 1 production-critical (never touch) · 2 important, move a little · 3 normal · 4 flexible · 5 move or pause first.</p>
          {machines.length > 0 && <MachineTable rows={machines} onChange={setMachines} />}
        </div>}
        <div className="flex flex-wrap items-center gap-3">
          <Button size="lg" onClick={() => void analyse()} disabled={!canAnalyse || !!busy}><Sparkles />{busy.startsWith('Analysing') ? 'Analysing…' : 'Analyse'}</Button>
          {!canAnalyse && <span className="text-xs text-muted-foreground">{!company.trim() ? 'Add a company name. ' : ''}{!meterRead && !meterCsv ? 'Add a meter export. ' : ''}{pending.length ? `Tick "Looks right" on ${pending.length} file${pending.length > 1 ? 's' : ''}.` : ''}</span>}
        </div>
      </CardContent></Card>

      {(step >= 0 || res) && <AiSteps active={res ? 5 : step} res={res} reads={reads} machines={machines} />}

      {res && (
        <div className="space-y-6">
          <SavingsSummary res={res} />
          <div className="flex flex-wrap items-center gap-3 rounded-xl border border-primary/40 bg-primary/5 p-4">
            <span className="text-sm">Your data is analysed. Next: tomorrow's plan for your operator, built from your meter and machine list.</span>
            <Button className="ml-auto" onClick={() => { history.replaceState(null, '', `?site=onboard:${slug}#automate`); window.dispatchEvent(new HashChangeEvent('hashchange')); window.scrollTo(0, 0); }}>Open tomorrow's plan →</Button>
          </div>
          <h2 className="pt-4 text-xl font-semibold text-muted-foreground">Details</h2>
          {Object.keys(res.errors ?? {}).length > 0 && <p className="text-xs text-amber-700 dark:text-amber-400">Not available: {Object.entries(res.errors).map(([k, v]) => `${k} (${String(v).slice(0, 80)})`).join(' · ')}</p>}
          <div className="grid gap-4 md:grid-cols-3">
            <Card><CardHeader><CardTitle>Your meter</CardTitle></CardHeader><CardContent className="text-sm">
              {res.meter.days} days · peak <b>{kwf(res.meter.peak_kw)}</b> · {Number(res.meter.kwh).toLocaleString('sv-SE')} kWh
              {res.forecast && <p className="mt-2">Tomorrow: peak about <b>{kwf(res.forecast.peak_kw_p50)}</b> at {String(res.forecast.peak_hour).padStart(2, '0')}:00 · risk of a new monthly peak <b>{Math.round(100 * res.forecast.p_day)} %</b>{(res.forecast.p_new_peak as number[]).some(p => p >= 0.1) ? ` (hours ${(res.forecast.p_new_peak as number[]).map((p, h) => (p >= 0.1 ? String(h).padStart(2, '0') : '')).filter(Boolean).join(', ')})` : ''}</p>}
            </CardContent></Card>
            <Card><CardHeader><CardTitle>Would we have caught your peaks?</CardTitle></CardHeader><CardContent className="text-sm">
              {res.backtest ? <><span className="text-3xl font-semibold">{res.backtest.gbm.caught ?? '—'} of {res.backtest.gbm.months ?? '—'}</span> monthly peaks<p className="text-xs text-muted-foreground">AI model, forecast at 17:00 the day before · simple rule: {res.backtest.naive.caught} of {res.backtest.naive.months}</p></> : 'Needs more data'}
            </CardContent></Card>
            <Card><CardHeader><CardTitle>Your year's peak fees</CardTitle></CardHeader><CardContent className="space-y-1 text-sm">
              {tb ? <>
                <div>{tb.before.name}: <b>{kr(tb.before.total_sek)}</b>/yr <span className="text-xs text-muted-foreground">(subscription {kr(tb.before.subscription_sek)} + power fee {kr(tb.before.power_sek)})</span></div>
                <div>With the plan (10 % of each peak moved): <b>{kr(tb.after['0.1'].total_sek)}</b> · saves <b className="text-primary">{kr(tb.after['0.1'].saved_sek)}</b></div>
                <div className="text-xs text-muted-foreground">20 % moved: saves {kr(tb.after['0.2']?.saved_sek)} · our fee 30 % of measured savings: {kr(0.3 * tb.after['0.1'].saved_sek)}</div>
                {res.annual_bill.extrapolated_from_days && <div className="text-xs text-amber-700 dark:text-amber-400">Estimate: the year is extrapolated from your {res.annual_bill.extrapolated_from_days} days.</div>}
              </> : '—'}
            </CardContent></Card>
          </div>

          {res.priorities && <Card><CardHeader><CardTitle>Your priorities</CardTitle></CardHeader><CardContent>
            <div className="grid gap-2 sm:grid-cols-5">{(res.priorities as { priority: number; label: string; machines: string[]; kw: number; can_free_kw: number }[]).map(g => (
              <div key={g.priority} className={cn('rounded-lg border p-2 text-xs', g.priority === 1 && 'border-destructive/50')}>
                <div className="font-semibold">{g.priority} · {g.label}</div><div>{g.machines.join(', ')}</div>
                <div className="mt-1 tabular-nums">{g.kw} kW · can free {g.can_free_kw} kW</div></div>))}</div>
          </CardContent></Card>}

          {plan ? <Card><CardHeader><CardTitle>Tomorrow's key tasks for your operator <span className="text-sm font-normal text-muted-foreground">({plan.date} prices · peak {kwf(plan.summary.routine_peak_kw)} → {kwf(plan.summary.plan_peak_kw)})</span></CardTitle></CardHeader><CardContent className="space-y-3">
            <p className="text-xs text-muted-foreground">{kt.filter(t => !t.schedule).length} tasks for the operator · {kt.filter(t => t.schedule).length} schedules set once{plan.moved_first?.length ? ` · moved first: ${plan.moved_first.slice(0, 3).map((m: { name: string; priority: number }) => `${m.name} (priority ${m.priority})`).join(', ')}` : ''}</p>
            <ul className="space-y-1 text-sm">{kt.map((t, i) => <li key={i} className="flex gap-3"><span className="w-12 font-mono text-muted-foreground">{t.schedule ? 'once' : t.time}</span>{t.text}</li>)}</ul>
            {plan.untouched?.length > 0 && <div className="flex flex-wrap gap-2 text-sm"><span className="text-muted-foreground">Never touch:</span>{plan.untouched.map((n: string) => <Badge key={n} variant="outline">{n}</Badge>)}</div>}
            <div className="grid gap-4 md:grid-cols-2">
              <Stack title="Today's routine, by machine" series={plan.stack.routine} names={plan.stack.names} />
              <Stack title="Tomorrow's plan, by machine" series={plan.stack.plan} names={plan.stack.names} />
            </div>
            <div className="flex flex-wrap gap-3 text-xs">{Object.entries(plan.stack.names as Record<string, string>).map(([id, n], k) => <span key={id} className="flex items-center gap-1"><span className="inline-block size-3 rounded-sm" style={{ background: COLORS[k % COLORS.length] }} />{n} (p{plan.stack.priority[id]})</span>)}</div>
          </CardContent></Card> : <Card><CardContent className="pt-6 text-sm text-muted-foreground">{res.plan_note ?? 'Add your machines to get the task list and see the machine stack.'}</CardContent></Card>}

          {res.value && <FullValue extras={{ value: { available: true, ...res.value } } as unknown as Extras} title="Everything we could offer (incl. estimates)" />}
          <Button onClick={() => { history.replaceState(null, '', `?site=onboard:${slug}#automate`); window.dispatchEvent(new HashChangeEvent('hashchange')); window.scrollTo(0, 0); }}>Open tomorrow's plan →</Button>
          <Button variant="outline" asChild><a href={`/api/onboard/record/${slug}.csv`} download><Download />Download energy record (CSV)</a></Button>
        </div>
      )}
    </div>);
}
