import { useEffect, useState } from 'react';
import { GripVertical, RotateCcw, Sparkles, TriangleAlert } from 'lucide-react';
import { time, type Schedule } from '@/api/client';
import { Legend } from '@/components/chart';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useInView } from '@/hooks/use-motion';
import { cn } from '@/lib/utils';

type Props = { baseline: Schedule; schedule: Schedule; overrides: Record<string, number>; violations: string[]; busy: boolean; onDrag: (id: string, slot: number) => void; onReset: () => void; onOptimize: () => void };
type Drag = { id: string; start: number; x: number; width: number; delta: number };

const colors: Record<string, string> = { shiftable: 'bg-primary text-primary-foreground', storable: 'bg-teal', interruptible: 'bg-orange', fixed: 'bg-neutral/60' };
const clamp = (slot: number) => Math.max(0, Math.min(95, slot));
const row = 'grid grid-cols-[120px_minmax(0,1fr)] items-center gap-4 sm:grid-cols-[192px_minmax(0,1fr)]';

export default function MachineGanttDrag({ baseline, schedule, overrides, violations, busy, onDrag, onReset, onOptimize }: Props) {
  const [drag, setDrag] = useState<Drag | null>(null);
  const [highlight, setHighlight] = useState<string | null>(null);
  const [ref, seen] = useInView<HTMLDivElement>();
  // Intro: 0 = baseline positions, 1 = sliding to the plan (staggered), 2 = settled (no delays).
  const [phase, setPhase] = useState(0);
  useEffect(() => {
    if (!seen) return;
    const timers = [setTimeout(() => setPhase(1), 500), setTimeout(() => setPhase(2), 2400)];
    return () => timers.forEach(clearTimeout);
  }, [seen]);
  const was = new Map(baseline.assets.map(a => [a.id, a.start_slot ?? a.power_kw.findIndex(v => v > 0)]));
  const move = (id: string, from: number, to: number) => { if (!busy && clamp(to) !== from) onDrag(id, clamp(to)); };
  return (
    <Card>
      <CardHeader className="flex flex-wrap items-start justify-between gap-4">
        <div className="min-w-64 flex-1 space-y-1">
          <CardTitle role="heading" aria-level={2} className="text-xl tracking-tight">Machine schedule</CardTitle>
          <CardDescription>Drag a shiftable machine, or focus it and use the arrow keys, to move its start in 15-minute steps. Point at a row to see where it started.</CardDescription>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button variant="ghost" size="sm" onClick={onReset}><RotateCcw className="transition-transform duration-300 group-hover/button:-rotate-90" /> Reset</Button>
          <Button variant="secondary" size="sm" disabled={busy} onClick={onOptimize}><Sparkles className="transition-transform duration-300 group-hover/button:scale-125 group-hover/button:rotate-12" /> Re-optimize around overrides</Button>
        </div>
      </CardHeader>
      <CardContent ref={ref} className="space-y-4">
        {violations.length > 0 && (
          <Alert className="text-warning">
            <TriangleAlert />
            <AlertTitle>Schedule needs attention</AlertTitle>
            <AlertDescription className="text-warning">{violations.map((v, i) => <p key={i}>{typeof v === 'string' ? v : JSON.stringify(v)}</p>)}</AlertDescription>
          </Alert>
        )}
        <div>
          <div className={cn(row, 'pb-2 text-xs text-muted-foreground')}>
            <span>Machine</span>
            <div className="flex justify-between tabular-nums">
              {[0, 4, 8, 12, 16, 20, 24].map((h, i) => <span key={h} className={cn(i % 2 && 'hidden sm:inline')}>{String(h).padStart(2, '0')}<span className="hidden sm:inline">:00</span></span>)}
            </div>
          </div>
          {schedule.assets.map((a, index) => {
            const first = a.start_slot ?? a.power_kw.findIndex(v => v > 0);
            const last = a.power_kw.reduce((acc, v, i) => (v > 0 ? i : acc), first);
            const movable = a.flex_class === 'shiftable' && first >= 0;
            const dragging = drag?.id === a.id;
            const shown = dragging ? clamp(first + Math.round(drag.delta)) : first;
            const before = was.get(a.id) ?? first;
            const at = phase === 0 && movable ? before : shown;
            const percent = (slot: number) => `${(slot / 96) * 100}%`;
            const length = percent(Math.max(1, last - first + 1));
            const style = { left: percent(at), width: length, transitionDelay: phase === 1 ? `${index * 50}ms` : '0ms' };
            const bar = cn('absolute top-2 flex h-8 origin-left items-center gap-1 overflow-hidden rounded-sm px-1 text-xs font-semibold whitespace-nowrap tabular-nums ease-out',
              'transition-[left,width,scale,translate,filter,box-shadow]', dragging ? 'duration-0' : 'duration-700', !movable && phase === 0 && 'scale-x-0', colors[a.flex_class] ?? colors.fixed);
            return (
              <div key={a.id} className={cn(row, 'group/row border-t transition-[background-color,opacity] duration-300 hover:bg-accent/60', highlight && highlight !== a.flex_class && 'opacity-25')}>
                <div className="min-w-0 py-2">
                  <p className="text-sm leading-tight font-medium break-words">{a.name}</p>
                  <p className="truncate text-xs text-muted-foreground capitalize">{a.flex_class}{overrides[a.id] !== undefined && ' · pinned'}
                    {movable && before !== first && <span className="normal-case opacity-0 transition-opacity group-focus-within/row:opacity-100 group-hover/row:opacity-100"> · was {time(before)}</span>}
                  </p>
                </div>
                <div className="relative h-12 bg-[repeating-linear-gradient(90deg,transparent_0,transparent_calc(100%/6-1px),var(--border)_calc(100%/6-1px),var(--border)_calc(100%/6))]">
                  {movable && before !== first && (
                    <span aria-hidden style={{ left: percent(before), width: length }}
                      className="pointer-events-none absolute top-1 h-10 rounded-sm border border-dashed border-foreground/50 opacity-0 transition-opacity duration-300 group-focus-within/row:opacity-100 group-hover/row:opacity-100" />
                  )}
                  {movable ? (
                    <button type="button" style={style} aria-disabled={busy}
                      aria-label={`${a.name}, starts ${time(first)}. Arrow keys move it by 15 minutes.`}
                      className={cn(bar, 'touch-none shadow-sm hover:-translate-y-0.5 hover:shadow-md hover:brightness-110', dragging ? '-translate-y-1 cursor-grabbing shadow-lg' : 'cursor-grab')}
                      onKeyDown={e => {
                        const step = e.key === 'ArrowLeft' ? -1 : e.key === 'ArrowRight' ? 1 : 0;
                        if (step) { e.preventDefault(); move(a.id, first, first + step); }
                      }}
                      onPointerDown={e => {
                        if (busy) return;
                        e.currentTarget.setPointerCapture(e.pointerId);
                        setDrag({ id: a.id, start: first, x: e.clientX, width: e.currentTarget.parentElement!.getBoundingClientRect().width, delta: 0 });
                      }}
                      onPointerMove={e => { if (dragging) setDrag({ ...drag, delta: ((e.clientX - drag.x) / drag.width) * 96 }); }}
                      onPointerUp={e => {
                        if (!dragging) return;
                        setDrag(null);
                        move(a.id, drag.start, Math.round(drag.start + ((e.clientX - drag.x) / drag.width) * 96));
                      }}
                      onPointerCancel={() => setDrag(null)}>
                      <GripVertical aria-hidden className="size-3 shrink-0" />{time(at)}
                    </button>
                  ) : first >= 0 && <div title={a.name} style={style} className={bar} />}
                </div>
              </div>
            );
          })}
        </div>
        <Legend items={Object.entries(colors).map(([k, v]) => [k[0].toUpperCase() + k.slice(1), v])} onHighlight={label => setHighlight(label?.toLowerCase() ?? null)} />
      </CardContent>
    </Card>
  );
}
