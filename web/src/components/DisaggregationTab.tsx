import { useEffect, useState } from 'react';
import { TriangleAlert } from 'lucide-react';
import { api, type Asset, type Disaggregation } from '@/api/client';
import { DayChart, Legend } from '@/components/chart';
import { CountUp, Reveal } from '@/components/motion';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Switch } from '@/components/ui/switch';
import { useTween } from '@/hooks/use-motion';
import { cn } from '@/lib/utils';

type Props = { template: string; date: string; assets: Asset[]; defaults: string[] };

const color = (i: number) => `var(--series-${(i % 14) + 1})`;

export default function DisaggregationTab({ template, date, assets, defaults }: Props) {
  const [selected, setSelected] = useState<string[]>(defaults);
  const [uploaded, setUploaded] = useState<number[]>();
  const [result, setResult] = useState<Disaggregation>();
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  useEffect(() => { setSelected(defaults); }, [template]);
  useEffect(() => {
    let active = true;
    setLoading(true);
    api.disaggregate({ template_id: template, date, submetered_ids: uploaded ? [] : selected, ...(uploaded ? { meter_kw: uploaded } : {}) })
      .then(r => { if (active) { setResult(r); setError(''); } })
      .catch(e => { if (active) setError(String(e.message)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [template, date, selected, uploaded]);

  async function upload(input: HTMLInputElement) {
    const file = input.files?.[0];
    if (!file) return;
    const lines = (await file.text()).trim().split(/\r?\n/);
    const values = lines.map(line => Number(line.trim().split(',').at(-1))).filter(Number.isFinite);
    if (values.length !== 96 || values.some(v => v < 0)) {
      setError('CSV must contain 96 non-negative quarter-hour values in its last column.');
      input.value = '';
      return;
    }
    setError('');
    setUploaded(values);
  }

  const [active, setActive] = useState<string | null>(null);
  const point = (id: string) => ({ onPointerEnter: () => setActive(id), onPointerLeave: () => setActive(null), onFocus: () => setActive(id), onBlur: () => setActive(null) });

  const meter = result?.meter_kw ?? [];
  const max = Math.max(1, ...meter) * 1.15;
  // Cumulative load after each asset, so each area sits on the one before it.
  const stack = (result?.assets ?? []).reduce<number[][]>(
    (rows, a) => [...rows, rows[rows.length - 1].map((v, i) => v + (a.power_kw[i] ?? 0))],
    [Array<number>(96).fill(0)],
  );
  // Flattened so one tween moves every layer together when the estimate changes.
  const flat = useTween(stack.flat());
  const layer = (j: number) => flat.slice(j * 96, (j + 1) * 96);
  const meterShown = useTween(meter);
  const residualShown = useTween(result?.residual_kw ?? []);
  const focused = result?.assets.find(a => a.id === active);

  return (
    <div className="grid items-start gap-6 lg:grid-cols-[360px_minmax(0,1fr)]">
      <Reveal><Card>
        <CardHeader className="gap-1">
          <CardTitle role="heading" aria-level={2} className="text-xl tracking-tight">Submeters</CardTitle>
          <CardDescription>Known measurements are locked. Remaining loads are estimated from equipment profiles.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2 rounded-lg bg-muted/60 p-4">
            <Label htmlFor="csv">Upload site meter CSV</Label>
            <Input id="csv" type="file" accept=".csv,text/csv" className="cursor-pointer bg-card pt-2" onChange={e => void upload(e.target)} />
            {uploaded && (
              <div className="space-y-2 text-sm">
                <p>Uploaded meter: 96 values</p>
                <p className="text-muted-foreground">Submeter curves are unavailable for uploaded site data, so all asset loads are estimated.</p>
                <Button variant="outline" size="sm" onClick={() => setUploaded(undefined)}>Use simulated meter</Button>
              </div>
            )}
          </div>
          <ul className="divide-y">
            {assets.map(a => {
              const metered = !uploaded && selected.includes(a.id);
              return (
                <li key={a.id} {...point(a.id)}>
                  <Label htmlFor={`meter-${a.id}`} className="flex cursor-pointer items-center gap-4 rounded-md px-2 py-3 transition-colors hover:bg-accent">
                    <Switch id={`meter-${a.id}`} disabled={!!uploaded} checked={metered}
                      onCheckedChange={on => setSelected(on ? [...selected, a.id] : selected.filter(id => id !== a.id))} />
                    <span className="min-w-0 flex-1 space-y-1">
                      <span className="block truncate">{a.name}</span>
                      <span className="block text-xs font-normal text-muted-foreground capitalize">{a.flex_class}</span>
                    </span>
                    <Badge variant={metered ? 'default' : 'secondary'}>{metered ? 'Metered' : 'Estimated'}</Badge>
                  </Label>
                </li>
              );
            })}
          </ul>
        </CardContent>
      </Card></Reveal>
      <Reveal delay={120} className="lg:sticky lg:top-24"><Card>
        <CardHeader className="flex flex-wrap items-start justify-between gap-4">
          <div className="space-y-1">
            <CardTitle role="heading" aria-level={2} className="text-xl tracking-tight">Where energy goes</CardTitle>
            <CardDescription aria-live="polite">{loading ? 'Reconstructing…' : 'Simulated site meter and estimated asset loads, kW'}</CardDescription>
          </div>
          <dl className="flex gap-8 tabular-nums">
            <div><dt className="text-sm text-muted-foreground">MAE</dt><dd className="text-2xl font-semibold tracking-tight"><CountUp value={result?.mae_kw} /> <span className="text-base font-medium text-muted-foreground">kW</span></dd></div>
            <div><dt className="text-sm text-muted-foreground">R²</dt><dd className="text-2xl font-semibold tracking-tight"><CountUp value={result?.r2_score} digits={3} /></dd></div>
          </dl>
        </CardHeader>
        <CardContent className="space-y-4">
          {error && <Alert className="text-warning animate-in fade-in slide-in-from-top-1"><TriangleAlert /><AlertDescription className="text-warning">{error}</AlertDescription></Alert>}
          <DayChart label="Metered load and stacked reconstructed asset loads" max={max}
            series={[
              { label: 'Site meter', kw: meter, color: 'var(--foreground)' },
              ...(focused ? [{ label: focused.name, kw: focused.power_kw, color: color(result!.assets.indexOf(focused)) }] : []),
              { label: 'Residual', kw: result?.residual_kw ?? [], color: 'var(--destructive)' },
            ]}>
            {({ x, y, path }) => (
              <>
                {result?.assets.map((a, j) => (
                  <path key={a.id} fill={color(j)} className={cn('transition-opacity duration-300', !active ? 'opacity-60' : a.id === active ? 'opacity-100' : 'opacity-10')}
                    d={`${path(layer(j + 1))} ${layer(j).map((_, k) => `L${x(95 - k)},${y(layer(j)[95 - k] ?? 0)}`).join(' ')} Z`} />
                ))}
                <path d={path(meterShown)} fill="none" strokeWidth="2" className="stroke-foreground" />
                <path d={path(residualShown)} fill="none" strokeWidth="2" strokeDasharray="5 4" className="stroke-destructive" />
              </>
            )}
          </DayChart>
          <Legend items={[['Site meter', 'bg-foreground h-0.5'], ['Residual', 'bg-destructive h-0.5']]} />
          <ul className="flex flex-wrap gap-x-2 gap-y-1 text-xs text-muted-foreground">
            {result?.assets.map((a, i) => (
              <li key={a.id}>
                <button type="button" {...point(a.id)} className={cn('flex items-center gap-2 rounded-md px-2 py-1 transition-colors hover:bg-muted hover:text-foreground', active === a.id && 'bg-muted text-foreground')}>
                  <i aria-hidden className="size-2 rounded-xs" style={{ background: color(i) }} />{a.name}{a.submetered && ' · measured'}
                </button>
              </li>
            ))}
          </ul>
          <p className="text-xs text-muted-foreground">This is a constrained estimate, not a direct measurement of unmetered equipment.</p>
        </CardContent>
      </Card></Reveal>
    </div>
  );
}
