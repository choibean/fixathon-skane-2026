import { RotateCw } from 'lucide-react';
import type { Meta, Params } from '@/api/client';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { cn } from '@/lib/utils';

type Props = { meta: Meta; params: Params; busy: boolean; onChange: (p: Partial<Params>) => void; onOptimize: () => void };

function Picker({ id, label, value, options, onChange }: { id: string; label: string; value: string; options: { id: string; name: string }[]; onChange: (v: string) => void }) {
  return (
    <div className="min-w-0 space-y-2">
      <Label htmlFor={id} className="text-muted-foreground">{label}</Label>
      <Select value={value} onValueChange={onChange}>
        <SelectTrigger id={id} className="w-full"><SelectValue /></SelectTrigger>
        <SelectContent>{options.map(o => <SelectItem key={o.id} value={o.id}>{o.name}</SelectItem>)}</SelectContent>
      </Select>
    </div>
  );
}

export default function ScenarioBar({ meta, params, busy, onChange, onOptimize }: Props) {
  return (
    <Card aria-label="Scenario" role="group" className="py-4">
      <CardContent className="grid items-end gap-4 px-4 sm:grid-cols-2 lg:grid-cols-[2.2fr_1.2fr_1fr_1fr_auto]">
        <Picker id="facility" label="Facility" value={params.template_id} options={meta.templates} onChange={id => {
          const template = meta.templates.find(t => t.id === id);
          onChange({ template_id: id, subscribed_kw: template?.default_subscribed_kw ?? params.subscribed_kw, overrides: {} });
        }} />
        <Picker id="tariff" label="Grid tariff" value={params.tariff_id} options={meta.tariffs} onChange={id => onChange({ tariff_id: id })} />
        <Picker id="date" label="Date" value={params.date} options={meta.dates.map(d => ({ id: d, name: d }))} onChange={date => onChange({ date })} />
        <div className="space-y-2">
          <Label htmlFor="subscribed" className="text-muted-foreground">Subscribed power</Label>
          <div className="relative">
            <Input id="subscribed" type="number" min="0" className="pr-10 tabular-nums" value={params.subscribed_kw} onChange={e => onChange({ subscribed_kw: Number(e.target.value) })} />
            <span aria-hidden className="pointer-events-none absolute inset-y-0 right-3 grid place-items-center text-sm text-muted-foreground">kW</span>
          </div>
        </div>
        <Button disabled={busy} onClick={onOptimize} className="sm:col-span-2 lg:col-span-1">
          <RotateCw className={cn(busy && 'animate-spin')} /> {busy ? 'Calculating…' : 'Re-optimize'}
        </Button>
      </CardContent>
    </Card>
  );
}
