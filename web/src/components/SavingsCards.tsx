import { Info } from 'lucide-react';
import { num, type Savings } from '@/api/client';
import { Stat } from '@/components/Stat';
import { Button } from '@/components/ui/button';
import { Popover, PopoverContent, PopoverTrigger } from '@/components/ui/popover';

function pick(obj: Record<string, number>, ...keys: string[]) {
  for (const k of keys) if (typeof obj?.[k] === 'number') return obj[k];
  return undefined;
}

export default function SavingsCards({ savings }: { savings: Savings }) {
  const today = savings.today ?? {}, month = savings.month ?? {}, annual = savings.annual ?? {};
  return (
    <section aria-label="Estimated impact" className="space-y-2">
      <div className="grid gap-4 md:grid-cols-3">
        <Stat label="Peak cut today" className="text-success" unit="kW" value={pick(today, 'peak_cut_kw')}
          note={`${num(pick(today, 'peak_15min_cut_kw'))} kW less at the 15-min peak`} />
        <Stat label="Saved Dec 1–11" className="text-success" unit="SEK" digits={0} delay={100} value={pick(month, 'total_sek', 'total_savings_sek', 'total_saved_sek')}
          note={`Peak fees ${num(pick(month, 'peak_fee_saved_sek', 'peak_fee_savings_sek', 'peak_savings_sek'), 0)} · Energy ${num(pick(month, 'spot_energy_saved_sek', 'spot_energy_savings_sek', 'energy_savings_sek'), 0)}`} />
        <Stat label="Annual projection" className="text-success" unit="SEK / yr" digits={0} delay={200} value={pick(annual, 'total_sek', 'total_saved_sek', 'total_savings_sek', 'annual_savings_sek')}
          note="Seasonal tariff assumptions apply"
          action={
            <Popover>
              <PopoverTrigger asChild><Button variant="ghost" size="icon-sm" aria-label="Show assumptions"><Info /></Button></PopoverTrigger>
              <PopoverContent align="end" className="max-h-80 w-80 space-y-2 overflow-auto rounded-xl text-sm">
                {Object.entries(savings.assumptions ?? {}).map(([k, v]) => (
                  <p key={k}><b className="font-semibold capitalize">{k.replaceAll('_', ' ')}:</b> {typeof v === 'object' ? JSON.stringify(v) : String(v)}</p>
                ))}
              </PopoverContent>
            </Popover>
          } />
      </div>
      <p className="text-xs text-muted-foreground">Estimates exclude VAT and energy tax. Actual bills depend on your tariff and operating data.</p>
    </section>
  );
}
