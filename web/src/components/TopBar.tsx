import { useLayoutEffect, useRef, useState } from 'react';
import { Zap } from 'lucide-react';
import { TabsList, TabsTrigger } from '@/components/ui/tabs';

// id, short label (narrow screens), full label
const views = [['onboard', 'Start', 'Get started'], ['automate', 'Plan', 'Tomorrow\'s plan'], ['real', 'Data', 'Real data'], ['optimizer', 'Optimizer', 'Day-ahead optimizer'], ['nilm', 'Loads', 'Disaggregation'], ['month', 'Month', 'Multi-day simulation']];
const trigger = 'flex-auto rounded-full px-1 text-[13px] sm:px-4 sm:text-sm data-[state=active]:bg-transparent group-data-[variant=default]/tabs-list:data-[state=active]:shadow-none dark:data-[state=active]:border-transparent dark:data-[state=active]:bg-transparent';

export default function TopBar({ tab }: { tab: string }) {
  const list = useRef<HTMLDivElement>(null);
  const [pill, setPill] = useState({ left: 0, width: 0 });
  // Slide one highlight between tabs, so it is clear where you moved from and to.
  useLayoutEffect(() => {
    const node = list.current;
    if (!node) return;
    const place = () => {
      const active = node.querySelector<HTMLElement>('[data-state=active]');
      if (active) setPill({ left: active.offsetLeft, width: active.offsetWidth });
    };
    place();
    const observer = new ResizeObserver(place);
    observer.observe(node);
    return () => observer.disconnect();
  }, [tab]);
  return (
    <header className="sticky top-0 z-40 border-b border-border/60 bg-background/75 backdrop-blur-xl backdrop-saturate-150">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-x-6 gap-y-2 px-4 py-2 sm:px-8 md:grid md:h-16 md:grid-cols-[1fr_auto_1fr]">
        <span className="flex items-center gap-2 py-1 text-lg font-semibold tracking-tight">
          <span aria-hidden className="grid size-7 place-items-center rounded-lg bg-primary text-primary-foreground"><Zap className="size-4" fill="currentColor" /></span>
          Peakwise
        </span>
        <nav aria-label="Workspace views" className="order-last w-full md:order-none md:w-auto">
          <TabsList ref={list} className="relative w-full rounded-full group-data-[orientation=horizontal]/tabs:h-11 md:w-auto">
            <span aria-hidden className="absolute inset-y-1 rounded-full bg-card shadow-sm transition-[left,width] duration-300 ease-out dark:bg-accent" style={pill} />
            {views.map(([id, short, label]) => (
              <TabsTrigger key={id} value={id} className={trigger}>
                <span className="xl:hidden">{short}</span><span className="hidden xl:inline">{label}</span>
              </TabsTrigger>
            ))}
          </TabsList>
        </nav>
        <nav aria-label="Savings and demos" className="flex items-center gap-3 text-sm font-medium text-primary md:justify-self-end">
          <a href="/savings" className="rounded-md px-2 py-1 hover:bg-accent">Savings</a>
          <details className="relative">
            <summary className="cursor-pointer">Demos</summary>
            <div className="absolute right-0 top-full z-50 mt-2 grid w-44 gap-1 rounded-xl border bg-popover p-1 text-popover-foreground shadow-card">
              <a href="/problem" className="rounded-lg px-3 py-2 transition-colors hover:bg-accent">The problem</a>
              <a href="/factory-demo" className="rounded-lg px-3 py-2 transition-colors hover:bg-accent">Factory startup</a>
              <a href="/air-leakage-demo" className="rounded-lg px-3 py-2 transition-colors hover:bg-accent">Air leakage</a>
            </div>
          </details>
        </nav>
      </div>
    </header>
  );
}
