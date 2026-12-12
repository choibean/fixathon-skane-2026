import { Check } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { cn } from '@/lib/utils';

const LEVELS = [
  { name: 'Start', note: 'always · today\'s demo', items: ['Meter data, 15-min (power of attorney, or a CSV from the grid portal)', 'Electricity and grid invoices', 'Contracts: spot or fixed, subscribed kW', 'Machine list'],
    gets: 'Peak and timing plan, closed-hours waste, compressor estimate, savings checked on your invoice' },
  { name: 'Plus', note: 'recommended', items: ['Heating, gas or steam invoices', 'Compressor nameplate photo and controller log', 'Production volume (kg, batches, shots)', 'Shift plan and holidays'],
    gets: 'Exact compressor figures, kWh per kg, energy-mapping prep, no false alarms' },
  { name: 'Pro', note: 'with your IT or maintenance, 1–2 h once', items: ['Sub-meters', 'Machine logs (scheduled export, read-only)', 'Maintenance records'],
    gets: 'Use per machine, precise start lists ("press 3"), ranked retrofits' },
];

export default function DataLevels() {
  return (
    <Card><CardHeader><CardTitle>What we need from you</CardTitle>
      <p className="text-sm text-muted-foreground">Nothing to report daily: sign once, set an invoice email rule once, and tap a button only when we ask.</p></CardHeader>
      <CardContent className="grid gap-3 md:grid-cols-3">
        {LEVELS.map((l, i) => (
          <div key={l.name} className={cn('space-y-2 rounded-xl border p-4', i === 0 && 'border-primary/60 bg-primary/5')}>
            <div className="flex items-baseline justify-between"><span className="text-lg font-semibold">{l.name}</span><span className="text-xs text-muted-foreground">{l.note}</span></div>
            <ul className="space-y-1 text-sm">{l.items.map(it => <li key={it} className="flex gap-2"><Check className={cn('mt-0.5 size-4 shrink-0', i === 0 ? 'text-primary' : 'text-muted-foreground')} />{it}</li>)}</ul>
            <p className="border-t pt-2 text-xs text-muted-foreground"><b className="text-foreground">You get:</b> {l.gets}</p>
          </div>))}
      </CardContent></Card>);
}
