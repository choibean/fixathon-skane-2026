import { useCallback, useState, type ReactNode } from 'react';
import { num, time } from '@/api/client';
import { cn } from '@/lib/utils';

const HEIGHT = 288, LEFT = 40, RIGHT = 12, TOP = 8, BOTTOM = 28;

export type Scale = { x: (slot: number) => number; y: (kw: number) => number; path: (kw: number[]) => string; top: number; plotHeight: number; slotWidth: number };
export type Series = { label: string; kw: number[]; color: string };

/**
 * SVG frame for a 96-slot day. Draws in real pixels so labels stay readable on narrow screens.
 * Pointing at it, or focusing it and using the arrow keys, reads out `series` at that time.
 */
export function DayChart({ label, max, series, children }: { label: string; max: number; series: Series[]; children: (scale: Scale) => ReactNode }) {
  const [width, setWidth] = useState(800);
  const [slot, setSlot] = useState<number | null>(null);
  const measure = useCallback((node: HTMLDivElement | null) => {
    if (!node) return;
    const observer = new ResizeObserver(([entry]) => setWidth(Math.max(280, entry.contentRect.width)));
    observer.observe(node);
    return () => observer.disconnect();
  }, []);
  const plotWidth = width - LEFT - RIGHT, plotHeight = HEIGHT - TOP - BOTTOM;
  const x = (s: number) => LEFT + (s / 96) * plotWidth;
  const y = (kw: number) => TOP + (1 - kw / max) * plotHeight;
  const path = (kw: number[]) => kw.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(' ');
  const hours = width < 480 ? [0, 6, 12, 18, 24] : [0, 4, 8, 12, 16, 20, 24];
  const clamp = (s: number) => Math.max(0, Math.min(95, s));
  return (
    <div ref={measure} className="relative w-full min-w-0 overflow-hidden">
      <svg width={width} height={HEIGHT} role="img" tabIndex={0} aria-label={`${label}. Arrow keys read values by time.`}
        className="block touch-pan-y rounded-md text-[11px] tabular-nums"
        onPointerMove={e => setSlot(clamp(Math.round(((e.clientX - e.currentTarget.getBoundingClientRect().left - LEFT) / plotWidth) * 96)))}
        onPointerLeave={() => setSlot(null)}
        onBlur={() => setSlot(null)}
        onKeyDown={e => {
          const step = e.key === 'ArrowLeft' ? -1 : e.key === 'ArrowRight' ? 1 : 0;
          if (step) { e.preventDefault(); setSlot(s => clamp((s ?? 48) + step)); }
          if (e.key === 'Escape') setSlot(null);
        }}>
        {[0, 0.25, 0.5, 0.75, 1].map(f => (
          <g key={f}>
            <line x1={LEFT} x2={width - RIGHT} y1={y(max * f)} y2={y(max * f)} className="stroke-border" />
            <text x={LEFT - 8} y={y(max * f) + 4} textAnchor="end" className="fill-muted-foreground">{num(max * f, 0)}</text>
          </g>
        ))}
        {children({ x, y, path, top: TOP, plotHeight, slotWidth: plotWidth / 96 })}
        {hours.map(h => (
          <text key={h} x={LEFT + (h / 24) * plotWidth} y={HEIGHT - 8} textAnchor={h === 24 ? 'end' : 'middle'} className="fill-muted-foreground">
            {String(h).padStart(2, '0')}:00
          </text>
        ))}
        {slot !== null && (
          <g className="pointer-events-none">
            <line x1={x(slot)} x2={x(slot)} y1={TOP} y2={TOP + plotHeight} className="stroke-foreground/40" />
            {series.map(s => <circle key={s.label} cx={x(slot)} cy={y(s.kw[slot] ?? 0)} r="4" fill={s.color} strokeWidth="2" className="stroke-card" />)}
          </g>
        )}
      </svg>
      <div aria-live="polite">
        {slot !== null && (
          <div className="pointer-events-none absolute top-2 w-40 space-y-1 rounded-md border bg-popover/95 p-2 text-xs shadow-md backdrop-blur animate-in fade-in zoom-in-95"
            style={{ left: x(slot) + (slot > 48 ? -172 : 12) }}>
            <p className="font-semibold tabular-nums">{time(slot)}</p>
            {series.map(s => (
              <p key={s.label} className="flex items-center gap-2 tabular-nums">
                <i aria-hidden className="size-2 rounded-xs" style={{ background: s.color }} />
                <span className="flex-1 text-muted-foreground">{s.label}</span>{num(s.kw[slot])} kW
              </p>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

/** With `onHighlight`, pointing at or focusing an entry reports it so the caller can emphasise it. */
export function Legend({ items, onHighlight }: { items: [label: string, swatch: string][]; onHighlight?: (label: string | null) => void }) {
  return (
    <ul className="flex flex-wrap gap-x-2 gap-y-1 text-xs text-muted-foreground">
      {items.map(([label, swatch]) => {
        const content = <><i aria-hidden className={cn('h-2 w-4 rounded-xs', swatch)} />{label}</>;
        return (
          <li key={label}>
            {onHighlight ? (
              <button type="button" className="flex items-center gap-2 rounded-md px-2 py-1 transition-colors hover:bg-muted hover:text-foreground"
                onPointerEnter={() => onHighlight(label)} onPointerLeave={() => onHighlight(null)} onFocus={() => onHighlight(label)} onBlur={() => onHighlight(null)}>
                {content}
              </button>
            ) : <span className="flex items-center gap-2 px-2 py-1">{content}</span>}
          </li>
        );
      })}
    </ul>
  );
}
