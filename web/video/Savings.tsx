import {ArrowDownRight, ArrowUpRight, Check, Zap} from 'lucide-react';
import {AbsoluteFill, Easing} from 'remotion';
import {Atmosphere, Count, Enter, Plates, progress, Reveal, useSeconds} from './motion';

const annualSavings = [231, 99, 66, 71, 37];

export function SavingsComparison() {
  const time = useSeconds();
  const breakdown = time >= 4.35;
  return <AbsoluteFill className="film dark savings-scene">
    <Atmosphere/>
    <Plates label="Savings"/>
    <div className="savings-copy">
      <Reveal delay={.12}><h1>Lower bills.</h1></Reveal>
      <Reveal delay={.32}><h1 className="lime">More operating<br/>profit.</h1></Reveal>
      <Enter delay={.68}><p>Annual savings from the start list<br/>in five factory backtests.</p></Enter>
    </div>
    <div className="savings-chart">
      <Enter delay={.32} className="savings-chart-title">
        <span>ESTIMATED SAVINGS</span><span>SEK / YEAR · BEFORE FEES</span>
      </Enter>
      <div className="savings-columns">
        <div className="savings-gridlines">
          {[250, 200, 150, 100, 50, 0].map(tick => <div key={tick}><span>{tick === 0 ? '0' : tick + 'k'}</span></div>)}
        </div>
        {annualSavings.map((value, index) => {
          const delay = .64 + index * .12;
          const height = value / 250 * 430 * progress(time, delay, 1.15);
          const label = progress(time, delay + .15, .55);
          return <div key={index} className={'savings-column ' + (index === 0 ? 'savings-leader' : '')}>
            <div className="savings-bar" style={{height}}>
              <span className="savings-bar-number" style={{opacity: label}}>
                <Count value={value} delay={delay} duration={1.15}/>k
              </span>
            </div>
            <span className="savings-plant" style={{opacity: label}}>PLANT {'ABCDE'[index]}</span>
          </div>;
        })}
      </div>
      {breakdown
        ? <Enter delay={4.35} className="savings-chart-foot savings-breakdown">
          <strong>PLANT A</strong>
          <span><b><Count value={141} delay={4.47}/>k</b> lower peak charges</span>
          <span><b><Count value={90} delay={4.58}/>k</b> from cheaper hours</span>
        </Enter>
        : <Enter delay={1.85} className="savings-chart-foot"><Check size={23}/> Savings modeled from measured load profiles</Enter>}
    </div>
  </AbsoluteFill>;
}

export function SavingsSplit() {
  const time = useSeconds();
  const amount = progress(time, .86, 1.05);
  const split = progress(time, 1.92, 1.08, Easing.inOut(Easing.cubic));
  const net = Math.round(231_000 - 46_200 * split);
  const feeHighlight = progress(time, 2.44, .68);
  return <AbsoluteFill className="film paper split-scene">
    <Plates label="Savings" light/>
    <div className="split-copy">
      <Reveal delay={.16}><h1>Keep <em><Count value={80} delay={.24}/>%</em></h1></Reveal>
      <Reveal delay={.36}><h1>of every<br/>verified saving.</h1></Reveal>
      <Enter delay={.86}><p>Zero upfront cost.<br/>No savings, no fee.</p></Enter>
    </div>
    <Enter delay={.22} className="split-panel">
      <div className="split-title"><span>PLANT A · START-LIST BACKTEST</span><ArrowUpRight size={26}/></div>
      <div className="split-amount">
        {Math.round(net * amount).toLocaleString('en-GB')} <small>SEK / YEAR</small>
      </div>
      <div className="split-caption">
        <span style={{opacity: 1 - feeHighlight}}>Modeled savings before fees</span>
        <span style={{opacity: feeHighlight}}>Modeled savings the factory keeps</span>
      </div>
      <div className="split-track">
        <div className="split-factory" style={{width: amount * (1 - .2 * split) * 100 + '%'}}/>
        <div className="split-fee" style={{width: .2 * split * 100 + '%', opacity: feeHighlight}}/>
      </div>
      <div className="split-rows">
        <div><span>Gross annual savings</span><strong>231,000 SEK</strong></div>
        <div style={{opacity: feeHighlight}}><span><ArrowDownRight size={20}/> Peakwise share · 20%</span><strong>−46,200 SEK</strong></div>
      </div>
    </Enter>
  </AbsoluteFill>;
}

export function Closing() {
  const time = useSeconds();
  const draw = progress(time, .15, 2.2, Easing.inOut(Easing.cubic));
  return <AbsoluteFill className="film dark closing">
    <Atmosphere/>
    <svg className="closing-traces" viewBox="0 0 1920 1080">
      <defs>
        <linearGradient id="closing-gradient">
          <stop stopColor="#577e6c" stopOpacity="0"/>
          <stop offset=".46" stopColor="#83d7a1"/>
          <stop offset=".76" stopColor="#c9f693"/>
          <stop offset="1" stopColor="#57c888" stopOpacity="0"/>
        </linearGradient>
        <clipPath id="closing-reveal"><rect width={1920 * draw} height="1080"/></clipPath>
      </defs>
      <g clipPath="url(#closing-reveal)">
        {Array.from({length: 17}, (_, index) => {
          const sway = 25 * Math.sin(time * .62 + index * .22);
          const y = 735 + index * 12;
          return <path key={index} fill="none" stroke="url(#closing-gradient)" strokeWidth={index === 8 ? 2 : 1}
            opacity={.13 + .24 * (1 - Math.abs(index - 8) / 8)}
            d={'M-80 ' + (y + 90) + ' C440 ' + (y + 130) + ' 510 ' + (y - 118 + sway) + ' 920 ' + (y + 18) +
              ' S1510 ' + (y - 235 - sway) + ' 2020 ' + (y - 45)}/>;
        })}
      </g>
    </svg>
    <div className="closing-content">
      <Enter className="closing-mark" delay={.16}><Zap fill="currentColor" size={66}/></Enter>
      <Reveal delay={.4}><h1>Peakwise</h1></Reveal>
      <Enter delay={.85}><p>Lower peaks. Less waste.</p></Enter>
      <Enter delay={1.5}><div className="closing-cta">Start with a 12-month replay <ArrowUpRight size={23}/></div></Enter>
    </div>
    <span className="closing-event">FIXATHON SKÅNE 2026</span>
  </AbsoluteFill>;
}
