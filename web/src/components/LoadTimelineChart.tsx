import { num, type Result } from '@/api/client';
import { DayChart, Legend } from '@/components/chart';
import { CountUp } from '@/components/motion';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useInView, useTween } from '@/hooks/use-motion';
import { cn } from '@/lib/utils';

type Props = { result: Result; subscribed: number; floor: number; tariff: string };

const hourly = (a: number[]) => Array.from({ length: 24 }, (_, i) => a.slice(i * 4, i * 4 + 4).reduce((u, v) => u + v, 0) / 4);

export default function LoadTimelineChart({ result, subscribed, floor, tariff }: Props) {
  const baseline = result.baseline.total_kw, smart = result.smart.total_kw, risk = result.risk?.smart;
  const p10 = risk?.p10 ?? [], p90 = risk?.p90 ?? [];
  const max = Math.max(1, subscribed, ...baseline, ...smart, ...p90) * 1.12;
  const windowStart = tariff === 'kraftringen' ? 7 : 6;
  const windowEnd = tariff === 'kalmar' ? 20 : tariff === 'oresundskraft' ? 22 : 21;
  const [ref, seen] = useInView<HTMLDivElement>();
  // The optimized line starts on top of the baseline and then moves away, showing what changed.
  const moving = useTween(smart, { from: baseline, run: seen, delay: 1000, duration: 1200 });
  return (
    <Card>
      <CardHeader className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-1">
          <CardTitle role="heading" aria-level={2} className="text-xl tracking-tight">Load through the day</CardTitle>
          <CardDescription>kW in 15-minute steps · real SE4 price and imbalance data, simulated facility. Point at the chart to read a time.</CardDescription>
        </div>
        <div className="sm:text-right">
          <p className="text-sm text-muted-foreground">Peak hourly load</p>
          <p className="text-2xl font-semibold tracking-tight tabular-nums">
            <span className="text-muted-foreground">{num(Math.max(...hourly(baseline)))} →</span> <CountUp value={Math.max(...hourly(smart))} /> <span className="text-base font-medium text-muted-foreground">kW</span>
          </p>
        </div>
      </CardHeader>
      <CardContent ref={ref} className="space-y-4">
        <Legend items={[['Baseline', 'bg-neutral h-0.5'], ['Optimized', 'bg-primary'], ['Grid stress', 'bg-orange/30'], ['Peak tariff window', 'bg-muted'], ['Subscription', 'bg-orange h-0.5']]} />
        <DayChart label="Baseline and optimized load through the day" max={max}
          series={[{ label: 'Baseline', kw: baseline, color: 'var(--neutral)' }, { label: 'Optimized', kw: smart, color: 'var(--primary)' }]}>
          {({ x, y, path, top, plotHeight, slotWidth }) => {
            const fan = p10.length === 24 && p90.length === 24
              ? [...p90.map((v, i) => `${i ? 'L' : 'M'}${x(i * 4 + 1.5)},${y(v)}`), ...p10.map((_, j) => `L${x((23 - j) * 4 + 1.5)},${y(p10[23 - j])}`), 'Z'].join(' ')
              : '';
            return (
              <g className={cn(seen ? 'animate-wipe' : 'opacity-0')}>
                <rect x={x(windowStart * 4)} y={top} width={x(windowEnd * 4) - x(windowStart * 4)} height={plotHeight} className="fill-muted/50" />
                {/* One path, so neighbouring slots do not stack their opacity into stripes. */}
                <path d={result.stress_flags.map((v, i) => (v ? `M${x(i)},${top}h${slotWidth}v${plotHeight}h${-slotWidth}z` : '')).join('')} className="fill-orange/15" />
                <path d={fan} className="fill-primary/15" />
                <line x1={x(0)} x2={x(96)} y1={y(subscribed)} y2={y(subscribed)} strokeDasharray="6 4" strokeWidth="1.5" className="stroke-orange" />
                {floor > 0 && <line x1={x(0)} x2={x(96)} y1={y(floor)} y2={y(floor)} strokeDasharray="2 5" className="stroke-teal" />}
                <path d={path(baseline)} fill="none" strokeWidth="2" strokeDasharray="5 4" className="stroke-neutral" />
                <path d={path(moving)} fill="none" strokeWidth="2.5" strokeLinejoin="round" className="stroke-primary" />
              </g>
            );
          }}
        </DayChart>
        <p className="text-xs text-muted-foreground">Shaded columns mark stressed grid intervals. The blue band shows modeled p10–p90 uncertainty. Source: ENTSO-E via Rebase Grid API.</p>
      </CardContent>
    </Card>
  );
}
