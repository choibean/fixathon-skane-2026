import type {CSSProperties, ReactNode} from 'react';
import {AbsoluteFill, Easing, OffthreadVideo, staticFile} from 'remotion';
import {Plates, progress, useSeconds} from '../motion';

export function GlassStage({label, tone, children}: {
  label?: string; tone: 'ember' | 'violet' | 'mint'; children: ReactNode;
}) {
  const time = useSeconds();
  return <AbsoluteFill className={'film glass-film glass-' + tone}>
    <div className="glass-aurora" style={{
      transform: 'translate(' + 88 * Math.sin(time * .62) + 'px,' + 50 * Math.cos(time * .8) + 'px) rotate(' + 7 * Math.sin(time / 2) + 'deg)',
    }}/>
    <div className="glass-grid"/>
    {label && <Plates label={label}/>}
    {children}
  </AbsoluteFill>;
}

export function Optic({className = '', delay = 0}: {className?: string; delay?: number}) {
  const time = useSeconds();
  const arrival = progress(time, delay, 1.26, Easing.out(Easing.cubic));
  const style = {
    '--optic-arrival': arrival,
    '--optic-scale': .74 + arrival * .26,
    '--optic-turn': (-17 + arrival * 17 + 7 * Math.sin(time * .43)) + 'deg',
  } as CSSProperties;
  return <div className={'glass-optic ' + className} style={style}>
    <OffthreadVideo muted src={staticFile('liquid-glass-loop.mp4')} style={{width: '100%', height: '100%'}}/>
  </div>;
}

export function LightSweep({end, offset = 0}: {end: number; offset?: number}) {
  const time = useSeconds();
  const phase = progress(time, end - .56 + offset, .78, Easing.inOut(Easing.cubic));
  if (phase === 0 || phase === 1) return null;
  const edge = -530 + 2640 * phase;
  return <div className="glass-sweep" aria-hidden="true">
    <svg viewBox="0 0 1920 1080">
      <defs>
        <linearGradient id="glass-sweep-light">
          <stop stopColor="#b6adff" stopOpacity="0"/>
          <stop offset=".48" stopColor="#8cc7f7" stopOpacity=".14"/>
          <stop offset=".82" stopColor="#c5fff3" stopOpacity=".38"/>
          <stop offset=".97" stopColor="#eefff7" stopOpacity=".73"/>
          <stop offset="1" stopColor="#a1b9f1" stopOpacity="0"/>
        </linearGradient>
      </defs>
      <path d={'M' + (edge - 350) + ' 0 H' + edge + ' Q' + (edge + 90) + ' 340 ' + (edge + 145) +
        ' 540 T' + (edge + 310) + ' 1080 H' + (edge - 125) + ' Q' + (edge - 78) + ' 640 ' + (edge - 350) + ' 0Z'}
        fill="url(#glass-sweep-light)"/>
    </svg>
  </div>;
}

export function GlassGlint({at}: {at: number}) {
  const sweep = progress(useSeconds(), at, .65, Easing.inOut(Easing.cubic));
  if (sweep === 0 || sweep === 1) return null;
  return <div className="glass-glint" aria-hidden="true" style={{
    left: -38 + sweep * 165 + '%', opacity: .63 * Math.sin(sweep * Math.PI),
  }}/>;
}

export function LiquidTank() {
  const time = useSeconds();
  const fill = progress(time, .42, 1.48, Easing.out(Easing.cubic)) * .28;
  const level = 465 - 396 * fill;
  const amplitude = Math.min(1, fill * 9) * (4 + 19 * Math.exp(-Math.max(0, time - .7) * .68));
  const wave = Array.from({length: 87}, (_, index) => {
    const x = 68 + index * 6;
    const y = level + Math.sin(index / 10 - time * 3.3) * amplitude + Math.sin(index / 4.2 + time * 2.4) * amplitude * .3;
    return x + ' ' + y.toFixed(2);
  }).join(' L');
  return <svg viewBox="0 0 630 520" className="liquid-tank" aria-label="Liquid gauge rising to 28 percent">
    <defs>
      <linearGradient id="tank-shell" x2="1" y2="1">
        <stop stopColor="#baeeff" stopOpacity=".30"/>
        <stop offset=".3" stopColor="#8393fe" stopOpacity=".06"/>
        <stop offset=".67" stopColor="#e3c4ff" stopOpacity=".15"/>
        <stop offset="1" stopColor="#e7edff" stopOpacity=".33"/>
      </linearGradient>
      <linearGradient id="tank-glass-edge" x2=".8" y2="1">
        <stop stopColor="#f8fcff"/> <stop offset=".24" stopColor="#92acfd" stopOpacity=".35"/>
        <stop offset=".65" stopColor="#c5a5ff" stopOpacity=".3"/> <stop offset="1" stopColor="#d0edff"/>
      </linearGradient>
      <linearGradient id="tank-fluid" x1="0" x2=".22" y1="0" y2="1">
        <stop stopColor="#f3deff"/> <stop offset=".12" stopColor="#b4a1ff"/>
        <stop offset=".63" stopColor="#7d70ee"/> <stop offset="1" stopColor="#4a3ab2"/>
      </linearGradient>
      <clipPath id="tank-inner"><rect x="76" y="62" width="478" height="403" rx="43"/></clipPath>
      <clipPath id="liquid-fill"><path d={'M' + wave + ' V485 H68Z'}/></clipPath>
    </defs>
    <rect x="62" y="48" width="506" height="431" rx="57" fill="url(#tank-shell)" stroke="url(#tank-glass-edge)" strokeWidth="2"/>
    <rect x="76" y="62" width="478" height="403" rx="43" fill="#14142a" fillOpacity=".53" stroke="#d7ddff" strokeOpacity=".37"/>
    <g clipPath="url(#tank-inner)">
      {[0, 25, 50, 75, 100].map(value =>
        <path key={value} d={'M76 ' + (465 - 3.96 * value) + ' H554'} stroke="#d9e3ff" strokeOpacity=".29" strokeDasharray="2 7"/>)}
      <path d={'M' + wave + ' V485 H68Z'} fill="url(#tank-fluid)" opacity=".91"/>
      <g clipPath="url(#liquid-fill)">
        {Array.from({length: 36}, (_, index) => {
          const x = 96 + (index * 71) % 432 + 5 * Math.sin(time + index);
          const y = 461 - ((index * 29 + time * (16 + index % 8)) % 154);
          return <circle key={index} cx={x} cy={y} r={1.2 + index % 6 * .72} fill="none" stroke="#f4e3ff" strokeOpacity={.26 + index % 5 * .075}/>;
        })}
      </g>
      <path d={'M' + wave} fill="none" stroke="#fff1ff" strokeOpacity={fill * 3.2} strokeWidth="2"/>
      <path d="M92 124 Q92 80 136 80 H280" fill="none" stroke="#eaf7ff" strokeOpacity=".57" strokeWidth="3" strokeLinecap="round"/>
    </g>
    {[25, 50, 75].map(value =>
      <text x="588" y={471 - 3.96 * value} key={value} fill="#d8d0f0" fontSize="18" fontFamily="IBM Plex Mono">{value}</text>)}
  </svg>;
}
