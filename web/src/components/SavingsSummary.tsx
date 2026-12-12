import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { cn } from '@/lib/utils';

type Results = Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
type Line = { key: string; label: string; low: number; mid: number; high: number; tag: string; basis?: string };

const kr = (v: unknown) => (typeof v === 'number' && Number.isFinite(v) ? `${Math.round(v).toLocaleString('sv-SE')} kr` : '—');
const k = (v: number) => `${Math.round(v / 1000).toLocaleString('sv-SE')}k`;
const TAG: Record<string, string> = { measured: 'bg-emerald-500', 'half measured': 'bg-teal-500', estimate: 'bg-amber-500' };

function Bars({ lines }: { lines: Line[] }) {
  const max = Math.max(1, ...lines.map(l => l.high));
  return (
    <div className="space-y-2.5">
      {lines.map((l, i) => (
        <div key={l.key ?? l.label} className="grid grid-cols-[minmax(0,13rem)_1fr_6.5rem] items-center gap-3 text-sm" title={l.basis}>
          <span className="truncate">{l.label}</span>
          <div className="relative h-6 rounded-md bg-muted">
            <div className={cn('absolute inset-y-0 left-0 rounded-md opacity-30', TAG[l.tag] ?? 'bg-primary')} style={{ width: `${(100 * l.high) / max}%` }} />
            <div className={cn('absolute inset-y-0 left-0 rounded-md transition-[width] duration-1000 ease-out', TAG[l.tag] ?? 'bg-primary')}
              style={{ width: `${(100 * l.mid) / max}%`, transitionDelay: `${i * 80}ms` }} />
          </div>
          <span className="text-right font-semibold tabular-nums">{kr(l.mid)}</span>
        </div>
      ))}
      <div className="flex flex-wrap gap-4 pt-1 text-xs text-muted-foreground">
        <span className="flex items-center gap-1"><i className="inline-block size-2.5 rounded-sm bg-emerald-500" />measured from your meter and tariff</span>
        <span className="flex items-center gap-1"><i className="inline-block size-2.5 rounded-sm bg-teal-500" />half measured</span>
        <span className="flex items-center gap-1"><i className="inline-block size-2.5 rounded-sm bg-amber-500" />estimate</span>
        <span>light bar = high case</span>
      </div>
    </div>);
}

function BillBars({ before, after }: { before: number; after: number }) {
  const max = Math.max(before, after, 1);
  const row = (label: string, v: number, cls: string) => (
    <div className="grid grid-cols-[7rem_1fr_7rem] items-center gap-3 text-sm">
      <span className="text-muted-foreground">{label}</span>
      <div className="h-8 rounded-md bg-muted"><div className={cn('h-8 rounded-md', cls)} style={{ width: `${(100 * v) / max}%` }} /></div>
      <span className="text-right font-semibold tabular-nums">{kr(v)}</span>
    </div>);
  return <div className="space-y-2">{row('Today', before, 'bg-neutral-400')}{row('With the plan', after, 'bg-primary')}</div>;
}

function Band({ f }: { f: Results }) {
  const p10: number[] = f.p10, p50: number[] = f.p50, p90: number[] = f.p90;
  const ref: number = f.reference_kw;
  const W = 560, H = 190, L = 36, B = 18, T = 10;
  const max = Math.max(ref, ...p90) * 1.08, min = 0;
  const x = (h: number) => L + (h / 23) * (W - L - 8);
  const y = (v: number) => T + (1 - (v - min) / (max - min)) * (H - T - B);
  const band = [...p90.map((v, h) => `${x(h)},${y(v)}`), ...p10.map((v, h) => `${x(h)},${y(v)}`).reverse()].join(' ');
  const risky = (f.p_new_peak as number[]).map((p, h) => (p >= 0.1 ? h : -1)).filter(h => h >= 0);
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="h-auto w-full">
      {risky.map(h => <rect key={h} x={x(h) - (W - L) / 48} y={T} width={(W - L) / 24} height={H - T - B} className="fill-destructive/10" />)}
      <polygon points={band} className="fill-primary/20" />
      <polyline points={p50.map((v, h) => `${x(h)},${y(v)}`).join(' ')} fill="none" strokeWidth={2.5} className="stroke-primary" />
      <line x1={L} x2={W - 8} y1={y(ref)} y2={y(ref)} strokeDasharray="5 4" strokeWidth={1.5} className="stroke-destructive" />
      <text x={W - 10} y={y(ref) - 5} fontSize={11} textAnchor="end" className="fill-destructive">peak to beat {Math.round(ref)} kW</text>
      {[0, 6, 12, 18, 23].map(h => <text key={h} x={x(h)} y={H - 4} fontSize={10} textAnchor="middle" className="fill-muted-foreground">{String(h).padStart(2, '0')}</text>)}
      <text x={2} y={y(max / 1.08) + 4} fontSize={10} className="fill-muted-foreground">{Math.round(max / 1.08)}</text>
    </svg>);
}

export default function SavingsSummary({ res }: { res: Results }) {
  const v = res.value;
  const lines: Line[] = (v?.lines ?? []).filter((l: Line) => l.mid > 0).sort((a: Line, b: Line) => b.mid - a.mid);
  const tot = v?.totals?.totals ?? v?.totals;
  const tb = res.annual_bill?.tariffs?.[res.tariff_id];
  const fee = v?.our_fee ?? (tot ? 0.3 * tot.mid : undefined);
  const pct = v?.saving_pct_of_spend?.mid;
  const peakLines = lines.filter(l => l.tag === 'measured').reduce((s, l) => s + l.mid, 0);
  if (!tot) return null;
  return (
    <div className="space-y-4">
      <Card className="overflow-hidden border-primary/40 bg-gradient-to-br from-primary/15 via-card to-card">
        <CardContent className="grid gap-6 pt-6 md:grid-cols-[1.4fr_1fr]">
          <div>
            <div className="text-sm font-medium text-muted-foreground">{res.company}: what you could save per year</div>
            <div className="mt-1 text-5xl font-semibold tracking-tight text-primary tabular-nums md:text-6xl">{kr(tot.mid)}</div>
            <div className="mt-2 text-sm text-muted-foreground">range {k(tot.low)}–{k(tot.high)} kr{typeof pct === 'number' ? ` · about ${Math.round(pct)} % of your energy spend` : ''}</div>
            <div className="mt-3 flex flex-wrap gap-2">
              <Badge className="bg-emerald-600 text-white hover:bg-emerald-600">{kr(peakLines)} measured from your own meter</Badge>
              <Badge variant="outline">nothing to install</Badge>
              <Badge variant="outline">no saving, no fee</Badge>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3 self-center">
            <div className="rounded-xl border bg-card/60 p-4"><div className="text-xs text-muted-foreground">You keep (70 %)</div><div className="text-2xl font-semibold tabular-nums">{kr(tot.mid - (fee ?? 0))}</div></div>
            <div className="rounded-xl border bg-card/60 p-4"><div className="text-xs text-muted-foreground">Our fee (30 %)</div><div className="text-2xl font-semibold tabular-nums">{kr(fee)}</div></div>
            {res.plan && <div className="col-span-2 rounded-xl border bg-card/60 p-4"><div className="text-xs text-muted-foreground">Tomorrow's machine peak</div><div className="text-2xl font-semibold tabular-nums">{Math.round(res.plan.summary.routine_peak_kw)} → <span className="text-primary">{Math.round(res.plan.summary.plan_peak_kw)} kW</span></div></div>}
          </div>
        </CardContent>
      </Card>

      <div className="grid gap-4 lg:grid-cols-[1.3fr_1fr]">
        <Card><CardHeader><CardTitle>Where the savings come from</CardTitle></CardHeader><CardContent><Bars lines={lines} /></CardContent></Card>
        <div className="space-y-4">
          {tb && <Card><CardHeader><CardTitle>Your peak fees per year</CardTitle></CardHeader><CardContent className="space-y-2">
            <BillBars before={tb.before.total_sek} after={tb.before.total_sek - tb.after['0.1'].saved_sek} />
            <p className="text-xs text-muted-foreground">{tb.before.name}: subscription + power fee on your real year, before and with 10 % of each peak moved.</p>
          </CardContent></Card>}
          {res.forecast?.p50 && <Card><CardHeader><CardTitle>Tomorrow's forecast</CardTitle></CardHeader><CardContent className="space-y-1">
            <Band f={res.forecast} />
            <p className="text-xs text-muted-foreground">Line: likely load · band: low to high (p10–p90) · red hours: risk of a new monthly peak ({Math.round(100 * res.forecast.p_day)} % for the day).</p>
          </CardContent></Card>}
        </div>
      </div>
    </div>);
}
