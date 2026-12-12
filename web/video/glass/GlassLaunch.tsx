import {ArrowUpRight, Factory, Gauge, Zap} from 'lucide-react';
import type {ReactNode} from 'react';
import {AbsoluteFill, Audio, Easing, Sequence, staticFile} from 'remotion';
import {Count, Enter, fps, progress, Reveal, useSeconds} from '../motion';
import {demoTiming, ProductDemo} from '../ProductDemo';
import {GlassGlint, GlassStage, LightSweep, LiquidTank, Optic} from './Optics';
import './glass.css';

const {startupAt, leakageAt, savingsAt, startupDuration, leakageDuration} = demoTiming;
const euAt = 43.5;
const ceilingAt = 50;
const endAt = 55;
const length = 59;

function DecimalCount({value, delay}: {value: number; delay: number}) {
  return <>{(value * progress(useSeconds(), delay, 1.1)).toFixed(1)}</>;
}

function ProblemIntro() {
  return <GlassStage label="The problem" tone="ember">
    <Optic className="opening-optic" delay={.1}/>
    <div className="opening-halo" aria-hidden="true"/>
    <div className="glass-intro-copy">
      <Reveal delay={.08}><h1>The shift ends.</h1></Reveal>
      <Reveal delay={.36}><h1 className="glass-iridescent">The meter</h1></Reveal>
      <Reveal delay={.58}><h1 className="glass-iridescent">keeps running.</h1></Reveal>
      <Enter delay={1.04}><p>Peakwise finds what drives<br/>industrial electricity bills.</p></Enter>
    </div>
    <LightSweep end={5.5}/>
  </GlassStage>;
}

function IdleProof() {
  const time = useSeconds();
  const arrival = progress(time, .23, .95, Easing.out(Easing.back(1.05)));
  return <GlassStage label="The problem" tone="violet">
    <div className="idle-copy">
      <Enter className="glass-kicker" delay={.12}>ELECTRICITY USED WHILE CLOSED</Enter>
      <Reveal className="idle-number" delay={.28}><Count value={28} delay={.42} duration={1.48}/><small>%</small></Reveal>
      <Enter delay={.67}><p>Median across 33 day-shift factories<br/>with measured electricity data.</p></Enter>
    </div>
    <div className="idle-tank-assembly" style={{
      opacity: progress(time, .12, .65),
      transform: 'translateX(' + (1 - arrival) * 170 + 'px) rotate(' + (1 - arrival) * -13 + 'deg)',
    }}>
      <LiquidTank/>
    </div>
    <LightSweep end={5.5}/>
  </GlassStage>;
}

const startupTrace = 'M0 191 L45 189 83 180 119 188 165 174 205 180 250 163 275 163 310 36 340 142 368 167 419 157 455 167 510 155 555 166 601 155 645 160';
const leakageTrace = 'M0 181 H64 Q87 181 87 157 V84 Q87 64 105 64 H150 Q170 64 170 83 V159 Q170 181 189 181 H264 Q287 181 287 157 V84 Q287 64 305 64 H350 Q370 64 370 83 V159 Q370 181 389 181 H464 Q487 181 487 157 V84 Q487 64 505 64 H550 Q570 64 570 83 V159 Q570 181 589 181 H645';

function SignalPanel({kind}: {kind: 'startup' | 'idle'}) {
  const time = useSeconds();
  const isStartup = kind === 'startup';
  const delay = isStartup ? .36 : .6;
  const draw = progress(time, delay + .18, 1.28, Easing.inOut(Easing.cubic));
  const trace = isStartup ? startupTrace : leakageTrace;
  return <Enter className={'glass-pane signal-pane ' + kind} delay={delay}>
    <div className="signal-pane-label">{isStartup ? 'FACTORY STARTUP' : 'COMPRESSED AIR'}{isStartup ? <Factory/> : <Gauge/>}</div>
    <svg viewBox="0 0 645 226" aria-hidden="true">
      <defs>
        <clipPath id={'glass-signal-' + kind}><rect width={645 * draw} height="226"/></clipPath>
        <linearGradient id={'glass-signal-fill-' + kind} x2="0" y2="1">
          <stop stopColor="currentColor" stopOpacity=".5"/><stop offset="1" stopColor="currentColor" stopOpacity=".014"/>
        </linearGradient>
      </defs>
      {[45, 98, 151, 204].map(y => <line key={y} x2="645" y1={y} y2={y} stroke="#b7c8e3" strokeOpacity=".24" strokeDasharray="2 7"/>)}
      <g clipPath={'url(#glass-signal-' + kind + ')'}>
        <path d={trace + ' V217 H0Z'} fill={'url(#glass-signal-fill-' + kind + ')'}/>
        <path d={trace} fill="none" stroke="currentColor" strokeLinejoin="round" strokeWidth="13" opacity=".19"/>
        <path d={trace} fill="none" stroke="currentColor" strokeLinejoin="round" strokeWidth="4"/>
      </g>
    </svg>
    <strong>{isStartup ? 'Machines start together.' : 'Compressors cycle after hours.'}</strong>
  </Enter>;
}

function ProblemSignals() {
  return <GlassStage label="The problem" tone="ember">
    <div className="signal-heading">
      <Reveal delay={.08}><h1>Two places to start.</h1></Reveal>
    </div>
    <div className="glass-signals">
      <SignalPanel kind="startup"/>
      <SignalPanel kind="idle"/>
    </div>
    <LightSweep end={4.5}/>
  </GlassStage>;
}

function SiteSavings() {
  const time = useSeconds();
  const fill = progress(time, .76, 1.33, Easing.out(Easing.cubic));
  return <GlassStage label="Savings" tone="mint">
    <div className="site-heading">
      <Reveal delay={.08}><h1>What one site could save.</h1></Reveal>
      <Enter delay={.35}><p>Measured load at a heat-treatment site, billed under a Swedish tariff.</p></Enter>
    </div>
    <div className="site-cards">
      <Enter delay={.35} className="glass-pane site-annual">
        <span className="glass-kicker">FULL-PACKAGE ESTIMATE</span>
        <Reveal delay={.54} className="site-amount"><small>≈</small><Count value={229_000} delay={.71} duration={1.5}/></Reveal>
        <span className="site-unit">SEK / YEAR BEFORE FEES</span>
        <GlassGlint at={1.8}/>
      </Enter>
      <Enter delay={.53} className="glass-pane site-share">
        <svg viewBox="0 0 265 265" aria-hidden="true">
          <defs>
            <linearGradient id="site-arc"><stop stopColor="#cbaeff"/><stop offset="1" stopColor="#bcffe7"/></linearGradient>
          </defs>
          <circle cx="132.5" cy="132.5" r="115" fill="none" stroke="#b5ecda" strokeOpacity=".18" strokeWidth="9"/>
          <circle cx="132.5" cy="132.5" r="115" pathLength="100" fill="none" stroke="url(#site-arc)" strokeWidth="10" strokeLinecap="round"
            strokeDasharray={9 * fill + ' 100'} transform="rotate(-90 132.5 132.5)"/>
        </svg>
        <div className="site-share-number"><span>≈</span><Count value={9} delay={.76} duration={1.33}/><small>%</small></div>
        <span className="site-unit">OF ANNUAL ENERGY SPEND</span>
        <GlassGlint at={2.03}/>
      </Enter>
    </div>
    <LightSweep end={euAt - savingsAt}/>
  </GlassStage>;
}

function MetricPane({delay, className = '', children, unit, label}: {
  delay: number; className?: string; children: ReactNode; unit: string; label: string;
}) {
  const time = useSeconds();
  const rise = progress(time, delay + .13, 1.26);
  return <Enter delay={delay} className={'glass-pane market-pane ' + className}>
    <div className="market-value">
      <Reveal delay={delay + .14}>{children}</Reveal>
      <span className="market-unit">{unit}</span>
    </div>
    <div className="market-fiber"><span style={{transform: 'scaleX(' + rise + ')'}}/></div>
    <p>{label}</p>
    <GlassGlint at={delay + 1.13}/>
  </Enter>;
}

function EuropeanSavings() {
  return <GlassStage label="Savings · EU scenario" tone="mint">
    <div className="market-heading">
      <Reveal delay={.06}><h1>Three industries. EU-wide.</h1></Reveal>
      <Enter delay={.25}><p>Injection moulding, heat treatment and industrial laundries</p></Enter>
    </div>
    <div className="market-panes">
      <MetricPane delay={.31} unit="TWh / YEAR" label="Electricity saved" className="mint-pane">
        <DecimalCount value={.8} delay={.45}/>–<DecimalCount value={1.9} delay={.57}/>
      </MetricPane>
      <MetricPane delay={.51} unit="MW" label="Combined cuts to site peaks" className="lilac-pane">
        <Count value={380} delay={.65}/>–<Count value={960} delay={.78}/>
      </MetricPane>
      <MetricPane delay={.71} unit="€M / YEAR" label="Gross customer savings" className="blue-pane">
        <Count value={118} delay={.86}/>–<Count value={310} delay={.99}/>
      </MetricPane>
    </div>
    <Enter delay={1.12} className="scenario-note">Full-package estimates at full adoption and follow-through. Site counts are unverified.</Enter>
    <LightSweep end={ceilingAt - euAt}/>
  </GlassStage>;
}

function UpperLimit() {
  return <GlassStage label="Savings · Upper limit" tone="violet">
    <Optic className="ceiling-optic" delay={.18}/>
    <div className="ceiling-heading">
      <Reveal delay={.04}><h1>The EU SME ceiling.</h1></Reveal>
      <Enter delay={.28}><p>If every small and mid-sized EU manufacturer adopted the plan.</p></Enter>
    </div>
    <div className="ceiling-figures">
      <Enter delay={.47} className="glass-pane ceiling-pane">
        <span className="glass-kicker">ANNUAL ELECTRICITY SAVED</span>
        <Reveal delay={.6}><strong><small>≈</small><Count value={28} delay={.74}/><em>TWh</em></strong></Reveal>
        <GlassGlint at={1.52}/>
      </Enter>
      <Enter delay={.64} className="glass-pane ceiling-pane">
        <span className="glass-kicker">COMBINED CUTS TO SITE PEAKS</span>
        <Reveal delay={.8}><strong><small>≈</small><DecimalCount value={7.2} delay={.9}/><em>GW</em></strong></Reveal>
        <GlassGlint at={1.74}/>
      </Enter>
    </div>
    <Enter delay={1.12} className="scenario-note">Unverified upper-bound estimates, assuming full follow-through.</Enter>
    <LightSweep end={endAt - ceilingAt}/>
  </GlassStage>;
}

function GlassClosing() {
  return <GlassStage tone="mint">
    <Optic className="closing-optic"/>
    <div className="glass-closing">
      <Enter delay={.1} className="glass-logo"><Zap fill="currentColor" size={65}/></Enter>
      <Reveal delay={.28}><h1>Peakwise</h1></Reveal>
      <Enter delay={.54}><p>Lower peaks. Less waste.</p></Enter>
      <Enter delay={.88}><div className="glass-cta">Start with a 12-month replay <ArrowUpRight size={25}/></div></Enter>
      <Enter delay={1.18} className="glass-fee">Peakwise takes 30% of measured savings.</Enter>
    </div>
  </GlassStage>;
}

export function GlassLaunch() {
  return <AbsoluteFill style={{background: '#101023'}}>
    <Sequence name="Problem · The meter keeps running" durationInFrames={5.5 * fps}><ProblemIntro/></Sequence>
    <Sequence name="Problem · After-hours electricity" from={5.5 * fps} durationInFrames={5.5 * fps}><IdleProof/></Sequence>
    <Sequence name="Problem · Startup and standby" from={11 * fps} durationInFrames={(startupAt - 11) * fps}><ProblemSignals/></Sequence>
    <Sequence name="Factory startup" from={startupAt * fps} durationInFrames={startupDuration * fps}><ProductDemo kind="startup" glass/></Sequence>
    <Sequence name="Air leakage" from={leakageAt * fps} durationInFrames={leakageDuration * fps}><ProductDemo kind="leakage" glass/></Sequence>
    <Sequence name="Savings · One site" from={savingsAt * fps} durationInFrames={(euAt - savingsAt) * fps}><SiteSavings/></Sequence>
    <Sequence name="Savings · Three EU industries" from={euAt * fps} durationInFrames={(ceilingAt - euAt) * fps}><EuropeanSavings/></Sequence>
    <Sequence name="Savings · EU SME ceiling" from={ceilingAt * fps} durationInFrames={(endAt - ceilingAt) * fps}><UpperLimit/></Sequence>
    <Sequence name="Peakwise · End card" from={endAt * fps} durationInFrames={(length - endAt) * fps}><GlassClosing/></Sequence>
    <Audio src={staticFile('peakwise-glass-score.m4a')}/>
  </AbsoluteFill>;
}
