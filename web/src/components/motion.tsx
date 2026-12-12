import type { ReactNode } from 'react';
import { num } from '@/api/client';
import { useInView, useTween } from '@/hooks/use-motion';
import { cn } from '@/lib/utils';

/** Fades content up the first time it scrolls into view. */
export function Reveal({ children, delay = 0, className }: { children: ReactNode; delay?: number; className?: string }) {
  const [ref, seen] = useInView<HTMLDivElement>();
  return (
    <div ref={ref} style={{ transitionDelay: `${delay}ms` }} className={cn('min-w-0 transition-[opacity,translate] duration-700 ease-out', seen ? 'translate-y-0 opacity-100' : 'translate-y-4 opacity-0', className)}>
      {children}
    </div>
  );
}

/** Counts from zero on load, then from the old value to the new one, so changes are noticeable. */
export function CountUp({ value, digits = 1 }: { value?: number; digits?: number }) {
  const [shown] = useTween([value ?? 0], { from: [0] });
  return <>{value === undefined ? '—' : num(shown, digits)}</>;
}
