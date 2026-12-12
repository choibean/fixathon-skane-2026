import { useEffect, useState } from 'react';
import { Download } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { cn } from '@/lib/utils';

type Guarded = { available: boolean; [k: string]: unknown };
type ValueLine = { key: string; label: string; low: number; mid: number; high: number; tag: string; basis: string };
export type Extras = {
  value: Guarded; outlook: Guarded; billed_hours: Guarded; record_available: boolean;
  ladder: { levels: { level: number; label: string }[]; site_level: number };
};

const kr = (v: unknown) => (typeof v === 'number' && Number.isFinite(v) ? `${Math.round(v).toLocaleString('sv-SE')} kr` : '—');

export function useExtras(site: string, tariff: string, date: string, cold: boolean) {
  const [extras, setExtras] = useState<Extras>();
  useEffect(() => {
    let alive = true;
    const q = new URLSearchParams({ site_id: site, tariff_id: tariff, date, cold_morning: String(cold) });
    fetch('/api/extras?' + q).then(r => (r.ok ? r.json() : undefined)).then(j => { if (alive) setExtras(j); }).catch(() => { if (alive) setExtras(undefined); });
    return () => { alive = false; };
  }, [site, tariff, date, cold]);
  return extras;
}

/** 24 booleans: is this hour billed (counts for the peak fee)? Accepts a mask, a list of hours, or {billed:[...]} */
export function billedMask(b?: Guarded): boolean[] | undefined {
  if (!b?.available) return undefined;
  const raw = (Array.isArray(b.hours) ? b.hours : Array.isArray(b.billed_hours) ? b.billed_hours : b.mask) as unknown;
  if (!Array.isArray(raw)) return undefined;
  if (raw.length === 24 && raw.every(x => typeof x === 'boolean' || x === 0 || x === 1)) return raw.map(Boolean);
  if (raw.every(x => typeof x === 'number')) { const s = new Set(raw as number[]); return Array.from({ length: 24 }, (_, h) => s.has(h)); }
  return undefined;
}

export function Ladder({ extras }: { extras?: Extras }) {
  if (!extras) return null;
  return (
    <div className="flex flex-wrap items-center gap-2 text-xs">
      <span className="text-muted-foreground">How far a site goes:</span>
      {extras.ladder.levels.map(l => (
        <span key={l.level} className={cn('rounded-full border px-2.5 py-1', l.level === extras.ladder.site_level ? 'border-primary bg-primary text-primary-foreground' : 'text-muted-foreground')}>
          {l.level} · {l.label}
        </span>
      ))}
    </div>
  );
}

export function Outlook({ extras }: { extras?: Extras }) {
  const o = extras?.outlook;
  const days = (o?.available ? (o.days ?? o.outlook) : undefined) as Record<string, unknown>[] | undefined;
  if (!Array.isArray(days) || !days.length) return null;
  return (
    <Card className="py-4"><CardContent className="space-y-2">
      <div className="text-sm font-semibold">7-day outlook <span className="font-normal text-muted-foreground">· weather (SMHI, cached{o?.location ? `, ${String(o.location)}` : ''}) and peak risk</span></div>
      <div className="grid grid-cols-2 gap-2 sm:grid-cols-4 lg:grid-cols-7">
        {days.slice(0, 7).map((d, i) => {
          const risk = String(d.risk ?? d.risk_level ?? '');
          const high = /high|hög/i.test(risk) || (typeof d.risk === 'number' && d.risk >= 0.5);
          const t = d.min_temp_c ?? d.temp_min_c ?? d.temp_c ?? d.t_min;
          return (
            <div key={i} className={cn('rounded-lg border p-2 text-xs', high && 'border-destructive/60 bg-destructive/10')}>
              <div className="font-semibold">{String(d.weekday ?? '').slice(0, 3)} {String(d.date ?? d.day ?? '').slice(5) || `Day ${i + 1}`}</div>
              {typeof t === 'number' && <div className="tabular-nums">{Math.round(t)} °C</div>}
              <div className={cn(high ? 'text-destructive' : 'text-muted-foreground')}>{typeof d.risk === 'number' ? `${Math.round(d.risk * 100)} %` : risk || '—'}</div>
              {d.advice ? <div className="mt-1 text-muted-foreground">{String(d.advice)}</div> : null}
            </div>
          );
        })}
      </div>
      {(() => { const live = (o?.live ?? o?.live_lund) as { headline?: string | null } | null | undefined;
        return live?.headline ? <p className="text-xs"><b>Live SMHI, {String(o?.location ?? 'Lund')}:</b> {live.headline}</p> : null; })()}
      <p className="text-[11px] text-muted-foreground">{String(o?.source ?? '')}</p>
    </CardContent></Card>
  );
}

export function FullValue({ extras, title = 'Full value for this site' }: { extras?: Extras; title?: string }) {
  const v = extras?.value;
  if (!v?.available || !Array.isArray(v.lines)) return null;
  const lines = (v.lines as ValueLine[]).filter(l => l.high > 0);
  const totals = v.totals as { low: number; mid: number; high: number } | undefined;
  return (
    <Card><CardHeader><CardTitle>{title}</CardTitle></CardHeader><CardContent className="space-y-3">
      <ul className="divide-y text-sm">
        {lines.map(l => (
          <li key={l.key} className="flex flex-wrap items-baseline gap-x-3 py-1.5" title={l.basis}>
            <span className="min-w-56 flex-1">{l.label}</span>
            <Badge variant={/measured/.test(l.tag) && !/half|estimate/.test(l.tag) ? 'default' : 'outline'} className="text-[10px]">{l.tag}</Badge>
            <span className="w-28 text-right font-semibold tabular-nums">{kr(l.mid)}</span>
            <span className="w-44 text-right text-xs text-muted-foreground tabular-nums">{l.low !== l.high ? `${kr(l.low)} – ${kr(l.high)}` : ''}</span>
          </li>
        ))}
      </ul>
      {totals && (
        <div className="flex flex-wrap items-baseline gap-x-6 gap-y-1 border-t pt-3 text-sm">
          <span>Total <b className="text-lg">{kr(totals.mid)}</b>/yr <span className="text-muted-foreground">({kr(totals.low)} – {kr(totals.high)})</span></span>
          <span>Our fee 30 %: <b>{kr(v.our_fee)}</b></span>
          {(() => { const p = v.saving_pct_of_spend as { mid?: number } | number | undefined; const mid = typeof p === 'number' ? p : p?.mid;
            return typeof mid === 'number' ? <span>≈ {Math.round(mid)} % of the energy bill ({kr(v.energy_spend_estimate)}/yr, estimate)</span> : null; })()}
        </div>
      )}
      <p className="text-[11px] text-muted-foreground">{String(v.source ?? '')} Lines overlap removed; hover a line for its basis. "measured" = from meter data, "estimate" = our assumption.</p>
    </CardContent></Card>
  );
}

export function RecordButton({ extras, site }: { extras?: Extras; site: string }) {
  if (!extras?.record_available) return null;
  return (
    <div className="flex flex-wrap items-center gap-3">
      <Button variant="outline" asChild><a href={`/api/record.csv?site_id=${encodeURIComponent(site)}`} download><Download />Download energy record (CSV)</a></Button>
      <span className="text-xs text-muted-foreground">Consumption per month and load group, peaks, actions and savings. Supports the energy audit under the proposed rule (prop. 2026/27:20, not yet passed); a certified auditor signs.</span>
    </div>
  );
}
