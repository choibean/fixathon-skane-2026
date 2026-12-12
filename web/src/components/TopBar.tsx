import { useLayoutEffect, useRef, useState } from 'react';
import { TabsList, TabsTrigger } from '@/components/ui/tabs';

const views = [['onboard', 'Get', ' started'], ['automate', 'Tomorrow\'s', ' plan'], ['results', 'Your', ' savings']];  // Real data hidden (evidence goes on a slide)  // Day-ahead, Disaggregation, Multi-day hidden for the demo (old template sites)
const trigger = 'rounded-md px-2 sm:px-4 data-[state=active]:bg-transparent group-data-[variant=default]/tabs-list:data-[state=active]:shadow-none dark:data-[state=active]:border-transparent dark:data-[state=active]:bg-transparent';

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
    <header className="sticky top-0 z-40 border-b border-border/70 bg-background/75 backdrop-blur-xl backdrop-saturate-150">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-x-6 gap-y-2 px-4 py-2 sm:px-8 md:grid md:h-16 md:grid-cols-[1fr_auto_1fr]">
        <span className="py-1 text-lg font-semibold tracking-tight">PeakShift</span>
        <nav aria-label="Workspace views" className="order-last w-full md:order-none md:w-auto">
          <TabsList ref={list} className="relative w-full group-data-[orientation=horizontal]/tabs:h-11 md:w-auto">
            <span aria-hidden className="absolute inset-y-1 rounded-md bg-card shadow-sm transition-[left,width] duration-300 ease-out dark:bg-accent" style={pill} />
            {views.map(([id, label, rest]) => (
              <TabsTrigger key={id} value={id} className={trigger}>
                {label}<span className="hidden sm:inline">{rest}</span>
              </TabsTrigger>
            ))}
          </TabsList>
        </nav>
      </div>
    </header>
  );
}
