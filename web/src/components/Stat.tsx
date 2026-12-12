import type { ReactNode } from 'react';
import { CountUp, Reveal } from '@/components/motion';
import { Card, CardContent } from '@/components/ui/card';
import { cn } from '@/lib/utils';

export function Stat({ label, value, digits, unit, note, action, delay, className }: { label: string; value?: number; digits?: number; unit?: string; note?: string; action?: ReactNode; delay?: number; className?: string }) {
  return (
    <Reveal delay={delay} className="grid">
      <Card className="gap-0 transition-[translate,box-shadow,border-color] duration-300 hover:-translate-y-1 hover:border-primary/40 hover:shadow-lg">
        <CardContent className="space-y-2">
          <div className="flex min-h-8 items-center justify-between gap-2">
            <span className="text-sm font-medium text-muted-foreground">{label}</span>
            {action}
          </div>
          <p className={cn('text-4xl font-semibold tracking-tight tabular-nums', className)}>
            <CountUp value={value} digits={digits} /> {unit && <span className="text-base font-medium text-muted-foreground">{unit}</span>}
          </p>
          {note && <p className="text-sm text-muted-foreground">{note}</p>}
        </CardContent>
      </Card>
    </Reveal>
  );
}

/** A compact figure inside a card: label, number, one line of context. */
export function Figure({ label, value, sub, strong }: { label: string; value: ReactNode; sub?: ReactNode; strong?: boolean }) {
  return (
    <div className={cn('min-w-0 space-y-1 rounded-xl p-4', strong ? 'bg-primary/10' : 'bg-background dark:bg-muted')}>
      <p className="text-xs font-medium text-muted-foreground">{label}</p>
      <p className="text-2xl font-semibold tracking-tight tabular-nums">{value}</p>
      {sub && <p className="text-xs leading-5 text-muted-foreground">{sub}</p>}
    </div>
  );
}
