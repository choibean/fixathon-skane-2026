import { useEffect, useState } from 'react';
import { CircleAlert } from 'lucide-react';
import { num } from '@/api/client';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { cn } from '@/lib/utils';
import { FullValue, useExtras } from '@/components/Extras';

type RealSite = { id: string; source: string; country: string; peak_kw: number; mean_kw: number; from: string; to: string; has_temperature: boolean; has_backtest: boolean };
type Sweep = Record<string, { caught: number; caught_day: number; alarm_days_per_month: number; false_alarms_per_month: number }>;
type ModelResult = { months: number; caught: number; alarm_days_per_month: number; false_alarms_per_month: number; daily_peak_mape_pct: number; daily_peak_mae_kw: number; threshold: number; sweep: Sweep;
  detail: { month: string; peak_day: string; peak_hour: number; peak_kw: number; by_threshold: Record<string, { caught: boolean }> }[] };
type Backtest = { naive: ModelResult; gbm: ModelResult; peak_kw: number; day_night_ratio: number };
type TariffBill = { before: { name: string; total_sek: number; subscribed_kw: number; rule: string }; after: Record<string, { saved_sek: number; peak_cut_kw: number; subscription_saved_sek: number }> };
type Bill = { period: string[]; peak_kw: number; tariffs: Record<string, TariffBill> };
type Summary = Record<string, { threshold: number; all: Record<string, { n_sites: number; median_daily_peak_mape_pct: number; headline: { caught_per_12: number; median_alarm_days_per_month: number; median_false_alarms_per_month: number } }>;
  day_shift: Record<string, { n_sites: number; median_daily_peak_mape_pct: number; headline: { caught_per_12: number; median_alarm_days_per_month: number } }> }>;

async function call<T>(path: string, post = false): Promise<T> {
  const r = await fetch('/api/' + path, post ? { method: 'POST' } : undefined);
  if (!r.ok) {
    let detail = `Server answered ${r.status}`;
    try { const e = await r.json(); if (typeof e.detail === 'string') detail = e.detail; } catch { /* keep */ }
    throw new Error(detail);
  }
  return r.json() as Promise<T>;
}
const kr = (v: number) => `${Math.round(v).toLocaleString('sv-SE')} kr`;
const SOURCE: Record<string, string> = { sintef: 'Norway (SINTEF)', kit: 'Germany (KIT 50 plants)', cossmic: 'Germany (CoSSMic)', mtu: 'Ireland (MTU)', csv: 'Customer data' };

export default function RealDataPanel() {
  const [sites, setSites] = useState<RealSite[]>();
  const [summary, setSummary] = useState<Summary>({});
  const [sel, setSel] = useState<string>();
  const [bt, setBt] = useState<Backtest>();
  const [bill, setBill] = useState<Bill>();
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const extras = useExtras(sel ?? '', 'kraftringen', '2026-12-09', false);

  useEffect(() => {
    call<{ sites: RealSite[]; backtest_summary: Summary }>('real-sites').then(r => {
      // KIT 50 plants first (the dataset the niche sites run on), other open sets after.
      const list = r.sites.filter(s => s.has_backtest).sort((a, b) => Number(!a.id.startsWith('kit:')) - Number(!b.id.startsWith('kit:')));
      setSites(list); setSummary(r.backtest_summary);
      const first = list.find(s => s.id === 'kit:2016_LG18') ?? list.find(s => s.id.startsWith('kit:')) ?? list[0];
      if (first) setSel(first.id);
    }).catch(e => setError(e.message));
  }, []);
  useEffect(() => {
    if (!sel) return;
    let alive = true; setBusy(true); setError(''); setBt(undefined); setBill(undefined);
    Promise.all([call<Backtest>(`real-sites/${encodeURIComponent(sel)}/backtest`, true), call<Bill>(`real-sites/${encodeURIComponent(sel)}/bill`, true).catch(() => undefined)])
      .then(([b, c]) => { if (alive) { setBt(b); setBill(c); } })
      .catch(e => { if (alive) setError(e.message); })
      .finally(() => { if (alive) setBusy(false); });
    return () => { alive = false; };
  }, [sel]);

  if (error && !sites) return <Alert variant="destructive"><CircleAlert /><AlertTitle>Real data not available on this machine</AlertTitle><AlertDescription>{error}</AlertDescription></Alert>;
  if (!sites) return <Skeleton className="h-64 rounded-xl" />;
  if (!sites.length) return <Card><CardContent className="py-10 text-center text-muted-foreground">No cached backtest yet. Run <code>python -m engine.automation.run_backtest sintef</code>.</CardContent></Card>;

  const g = bt?.gbm, n = bt?.naive;
  return (
    <div className="space-y-6">
      <p className="text-sm text-muted-foreground">Real open data from German SMEs (KIT 50 plants, CC BY 4.0; other open sets listed below for comparison), billed with Swedish 2026 grid tariffs. Not Swedish customers. Forecast made at 17:00 the evening before, using only data known then.</p>

      {Object.entries(summary).sort(([a], [b]) => Number(a !== 'kit') - Number(b !== 'kit')).map(([src, s]) => s.all?.gbm && (
        <Card key={src} className="py-4"><CardContent className="flex flex-wrap items-center gap-6 text-sm">
          <b>{SOURCE[src] ?? src}: median across {s.all.gbm.n_sites} sites</b>
          <span>AI model: caught <b>{num(s.all.gbm.headline.caught_per_12, 1)} of 12</b> monthly peaks · naive rule {num(s.all.naive.headline.caught_per_12, 1)} of 12</span>
          {s.day_shift?.gbm?.n_sites ? <span>day-shift sites ({s.day_shift.gbm.n_sites}): {num(s.day_shift.gbm.headline.caught_per_12, 1)} vs {num(s.day_shift.naive.headline.caught_per_12, 1)} of 12</span> : null}
          <span>daily-peak error {num(s.all.gbm.median_daily_peak_mape_pct, 0)} % vs {num(s.all.naive.median_daily_peak_mape_pct, 0)} %</span>
          <span className="text-muted-foreground">alarm days/month {num(s.all.gbm.headline.median_alarm_days_per_month, 1)}</span>
        </CardContent></Card>
      ))}

      <div className="grid gap-6 lg:grid-cols-[280px_1fr]">
        <Card className="max-h-[560px] overflow-auto py-2"><CardContent className="px-2">
          <ul className="space-y-1 text-sm">{sites.map(s => (
            <li key={s.id}><button onClick={() => setSel(s.id)} className={cn('w-full rounded-md px-2 py-1.5 text-left hover:bg-muted', sel === s.id && 'bg-muted font-semibold')}>
              {s.id.split(':')[1]} <span className="text-muted-foreground">· {s.country} · peak {num(s.peak_kw, 0)} kW</span></button></li>))}</ul>
        </CardContent></Card>

        <div className="space-y-6">
          {busy && <Skeleton className="h-48 rounded-xl" />}
          {error && sites && <Alert variant="destructive"><CircleAlert /><AlertTitle>{error}</AlertTitle></Alert>}
          {g && n && (
            <Card><CardHeader><CardTitle>Would we have caught this company's monthly peaks?</CardTitle></CardHeader><CardContent className="space-y-4">
              <div className="flex flex-wrap items-baseline gap-6">
                <div><div className="text-4xl font-semibold tabular-nums">{g.caught} of {g.months}</div><div className="text-sm text-muted-foreground">AI model (gradient boosting, p10–p90)</div></div>
                <div><div className="text-2xl font-semibold tabular-nums text-muted-foreground">{n.caught} of {n.months}</div><div className="text-sm text-muted-foreground">naive rule (last 4 same weekdays)</div></div>
                <div className="text-sm">Alarm days/month: {num(g.alarm_days_per_month, 1)} (false {num(g.false_alarms_per_month, 1)})<br />Daily-peak error: {num(g.daily_peak_mape_pct, 0)} % vs {num(n.daily_peak_mape_pct, 0)} %</div>
              </div>
              <div className="flex flex-wrap gap-1">{g.detail.map(d => {
                const hit = d.by_threshold[String(g.threshold)]?.caught;
                return <Badge key={d.month} variant={hit ? 'default' : 'outline'} title={`${d.peak_day} ${d.peak_hour}:00, ${d.peak_kw} kW`}>{d.month} {hit ? '✓' : '✗'}</Badge>;
              })}</div>
              <p className="text-[11px] text-muted-foreground">Caught = the hour that set the month's peak was flagged (±1 h) at 17:00 the evening before (P(new peak) ≥ {Math.round(g.threshold * 100)} %). Missed peaks are shown.</p>
            </CardContent></Card>
          )}
          {sel && <FullValue extras={extras} title="Everything we could offer (incl. estimates) · Kraftringen, 10 % movable" />}
          {bill && (
            <Card><CardHeader><CardTitle>Annual peak fees under six Swedish grid companies</CardTitle></CardHeader><CardContent>
              <table className="w-full text-sm tabular-nums">
                <thead className="text-left text-muted-foreground"><tr><th className="py-1">Grid company</th><th>Peak fees/yr</th><th>Saved, 10 % movable</th><th>Saved, 20 % movable</th><th>kW cut</th></tr></thead>
                <tbody>{Object.entries(bill.tariffs).map(([id, t]) => (
                  <tr key={id} className="border-t" title={t.before.rule}><td className="py-1.5">{t.before.name}</td><td>{kr(t.before.total_sek)}</td>
                    <td className="font-semibold">{kr(t.after['0.1'].saved_sek)}</td><td>{kr(t.after['0.2'].saved_sek)}</td><td>{num(t.after['0.1'].peak_cut_kw, 0)}–{num(t.after['0.2'].peak_cut_kw, 0)}</td></tr>))}</tbody>
              </table>
              <p className="mt-2 text-[11px] text-muted-foreground">{bill.period[0].slice(0, 10)} – {bill.period[1].slice(0, 10)}. Peak-related grid fees only (excl. VAT); subscription follows the peaks. "Movable" = share of each day's peak that can move to other hours of the same day. E.ON rule unconfirmed.</p>
            </CardContent></Card>
          )}
        </div>
      </div>
    </div>
  );
}
