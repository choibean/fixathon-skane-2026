import { useCallback, useEffect, useRef, useState } from 'react';

const reducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/** True once the element has been scrolled into view. */
export function useInView<T extends Element>() {
  const [seen, setSeen] = useState(false);
  const ref = useCallback((node: T | null) => {
    if (!node) return;
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) { setSeen(true); observer.disconnect(); }
    }, { rootMargin: '0px 0px -48px 0px' });
    observer.observe(node);
    return () => observer.disconnect();
  }, []);
  return [ref, seen] as const;
}

/** Eases a list of numbers towards `target`, starting from `from` the first time. */
export function useTween(target: number[], { from, run = true, delay = 0, duration = 800 }: { from?: number[]; run?: boolean; delay?: number; duration?: number } = {}) {
  const [value, setValue] = useState(() => from ?? target);
  const current = useRef(value);
  const key = target.join();
  useEffect(() => {
    if (!run) return;
    const start = current.current;
    const set = (next: number[]) => { current.current = next; setValue(next); };
    if (reducedMotion()) { set(target); return; }
    let frame = 0;
    const began = performance.now() + delay;
    const tick = (now: number) => {
      const progress = Math.min(1, Math.max(0, (now - began) / duration));
      const eased = 1 - (1 - progress) ** 3;
      set(target.map((v, i) => (start[i] ?? 0) + (v - (start[i] ?? 0)) * eased));
      if (progress < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [key, run]);
  // New data can be longer than the value from the last frame, so always match the target's length.
  return target.map((_, i) => value[i] ?? 0);
}
