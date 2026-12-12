import {Zap} from 'lucide-react';
import type {CSSProperties, ReactNode} from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';

export const fps = 30;

export function useSeconds() {
  const frame = useCurrentFrame();
  return frame / useVideoConfig().fps;
}

export function progress(time: number, start = 0, duration = .6, easing = Easing.out(Easing.cubic)) {
  return interpolate(time, [start, start + duration], [0, 1], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing,
  });
}

export function Reveal({children, delay = 0, className = ''}: {
  children: ReactNode; delay?: number; className?: string;
}) {
  const time = useSeconds();
  const amount = progress(time, delay, .65);
  return <div className={'reveal ' + className}>
    <div style={{opacity: amount, transform: 'translateY(' + (1 - amount) * 92 + '%)'}}>
      {children}
    </div>
  </div>;
}

export function Enter({children, delay = 0, className, style}: {
  children: ReactNode; delay?: number; className?: string; style?: CSSProperties;
}) {
  const time = useSeconds();
  const amount = progress(time, delay, .68);
  return <div className={className} style={{
    ...style, opacity: amount, transform: 'translateY(' + (1 - amount) * 32 + 'px)',
  }}>{children}</div>;
}

export function Count({value, delay = 0, duration = 1.15}: {
  value: number; delay?: number; duration?: number;
}) {
  const displayed = Math.round(value * progress(useSeconds(), delay, duration));
  return <>{displayed.toLocaleString('en-GB')}</>;
}

export function Wordmark() {
  return <span className="wordmark"><Zap aria-hidden="true" fill="currentColor"/> Peakwise</span>;
}

export function Plates({label, light = false}: {label: string; light?: boolean}) {
  return <div className={'plates' + (light ? ' plates-light' : '')}>
    <Wordmark/>
    <span className="plate-label"><i/>{label}</span>
  </div>;
}

export function Atmosphere({variant = 'mint'}: {variant?: 'mint' | 'amber'}) {
  const time = useSeconds();
  return <AbsoluteFill className={'atmosphere ' + variant}>
    <div className="atmosphere-light" style={{
      transform: 'translate(' + 70 * Math.sin(time / 4) + 'px,' + 40 * Math.sin(time / 3) + 'px)',
    }}/>
    <div className="atmosphere-grid"/>
  </AbsoluteFill>;
}

export function Wipe({duration}: {duration: number}) {
  const time = useSeconds();
  const amount = progress(time, duration - .48, .48, Easing.inOut(Easing.cubic));
  if (amount === 0) return null;
  return <AbsoluteFill style={{
    background: '#edf2e8',
    clipPath: 'inset(0 0 0 ' + (1 - amount) * 100 + '%)',
    zIndex: 5,
  }}/>;
}
