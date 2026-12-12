import { num, type Risk } from '@/api/client';
import { Legend } from '@/components/chart';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useInView } from '@/hooks/use-motion';
import { Tooltip, TooltipContent, TooltipTrigger } from '@/components/ui/tooltip';

export default function PeakRiskPanel({ baseline, smart }: { baseline: Risk; smart: Risk }) {
  const b = baseline?.p_new_monthly_peak ?? [], s = smart?.p_new_monthly_peak ?? [];
  const [ref, seen] = useInView<HTMLDivElement>();
  return (
    <Card className="h-full">
      <CardHeader className="gap-1">
        <CardTitle role="heading" aria-level={2} className="text-xl tracking-tight">Peak risk forecast</CardTitle>
        <CardDescription>Chance of setting a new monthly peak, by hour. 200 simulated scenarios.</CardDescription>
      </CardHeader>
      <CardContent className="mt-auto space-y-4">
        <div ref={ref} className="flex gap-0.5 sm:gap-1 [&:has(button:hover)>div:not(:has(button:hover))]:opacity-40">
          {Array.from({ length: 24 }, (_, i) => {
            const hour = String(i).padStart(2, '0');
            const text = `${hour}:00 · baseline ${num((b[i] ?? 0) * 100, 0)}%, optimized ${num((s[i] ?? 0) * 100, 0)}%`;
            return (
              <div key={i} className="min-w-0 flex-1 transition-opacity duration-200">
                <Tooltip>
                  <TooltipTrigger aria-label={text} className="flex h-32 w-full items-end gap-px rounded-sm transition-colors hover:bg-muted">
                    <i className="min-h-px flex-1 self-end rounded-t-xs bg-neutral transition-[height] duration-700 ease-out" style={{ height: `${seen ? Math.max(1, (b[i] ?? 0) * 128) : 0}px`, transitionDelay: `${i * 25}ms` }} />
                    <i className="min-h-px flex-1 self-end rounded-t-xs bg-primary transition-[height] duration-700 ease-out" style={{ height: `${seen ? Math.max(1, (s[i] ?? 0) * 128) : 0}px`, transitionDelay: `${i * 25 + 150}ms` }} />
                  </TooltipTrigger>
                  <TooltipContent>{text}</TooltipContent>
                </Tooltip>
                <span aria-hidden className="block h-4 pt-1 text-[10px] text-muted-foreground tabular-nums">{i % 4 === 0 && hour}</span>
              </div>
            );
          })}
        </div>
        <Legend items={[['Baseline', 'bg-neutral'], ['Optimized', 'bg-primary']]} />
        <p className="text-xs text-muted-foreground">Forecast is illustrative, not a guarantee of future demand.</p>
      </CardContent>
    </Card>
  );
}
