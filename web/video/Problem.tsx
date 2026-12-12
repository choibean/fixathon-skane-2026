import {AbsoluteFill, Easing} from 'remotion';
import {Atmosphere, Count, Enter, Plates, progress, Reveal, useSeconds, Wipe} from './motion';

const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const shares = [30, 33, 46, 27, 33];
const signal = 'M0 335 28 331 58 339 88 322 116 329 145 315 174 320 205 302 233 311 266 291 290 304 322 285 355 297 383 276 410 288 437 267 462 274 484 249 510 254 544 231 572 249 595 208 616 223 644 45 665 226 689 259 712 242 741 276 770 268 801 285 830 268 858 292 890 284 920 306 950 288 985 308 1014 302';

export function ProblemOpening({duration}: {duration: number}) {
  const time = useSeconds();
  const draw = progress(time, .3, 2.45, Easing.inOut(Easing.cubic));
  const lock = progress(time, 1.82, .65);
  const ripple = (time * .76) % 1;
  return <AbsoluteFill className="film dark opening">
    <Atmosphere variant="amber"/>
    <Plates label="The problem"/>
    <div className="opening-copy">
      <Reveal delay={.06}><h1>One spike.</h1></Reveal>
      <Reveal delay={.28}><h1 className="peach">A month of charges.</h1></Reveal>
      <Enter delay={.72}><p>The highest 15 minutes of demand<br/>can set the month’s peak charge.</p></Enter>
    </div>
    <div className="signal-chart">
      <div className="signal-meta"><span>FACTORY POWER DEMAND</span><span>ILLUSTRATIVE</span></div>
      <svg viewBox="0 0 1014 400" aria-label="Illustrative spike in electricity demand">
        <defs>
          <linearGradient id="spikeFill" x2="0" y2="1">
            <stop stopColor="#f58b52" stopOpacity=".44"/>
            <stop offset="1" stopColor="#f58b52" stopOpacity="0"/>
          </linearGradient>
          <linearGradient id="spikeStroke">
            <stop stopColor="#486759"/>
            <stop offset=".41" stopColor="#c78359"/>
            <stop offset=".65" stopColor="#ffd5a1"/>
            <stop offset="1" stopColor="#bf7c55"/>
          </linearGradient>
          <clipPath id="trace-window"><rect width={1014 * draw} height="400"/></clipPath>
        </defs>
        {[65, 137, 209, 281, 353].map(y => <line key={y} x2="1014" y1={y} y2={y} stroke="#d3e6c8" opacity=".14"/>)}
        {[0, 169, 338, 507, 676, 845, 1014].map(x => <line key={x} x1={x} x2={x} y1="20" y2="353" stroke="#d3e6c8" opacity=".12"/>)}
        <g clipPath="url(#trace-window)">
          <path d={signal + ' V353 H0 Z'} fill="url(#spikeFill)"/>
          <path d={signal} fill="none" stroke="#ff8d4e" strokeWidth="13" opacity=".14" strokeLinejoin="round"/>
          <path d={signal} fill="none" stroke="url(#spikeStroke)" strokeWidth="4" strokeLinejoin="round"/>
        </g>
        <g opacity={lock}>
          <rect x="638.7" y="12" width="10.6" height="341" fill="#ffd6a8" opacity=".14"/>
          <path d="M638.7 12 V353 M649.3 12 V353" fill="none" stroke="#ffb481" strokeDasharray="4 7" opacity=".46"/>
          <circle cx="644" cy="45" r={9 + 25 * ripple} fill="none" stroke="#ffc28e" opacity={(1 - ripple) * .62}/>
          <circle cx="644" cy="45" r="6" fill="#ffe5c7"/>
          <path d="M651 45 H729 L756 22 H793" fill="none" stroke="#ffb481" opacity=".65"/>
          <text x="805" y="28" fill="#ffcc9c" fontFamily="IBM Plex Mono" fontSize="18">15 MIN PEAK</text>
        </g>
        <g className="signal-axis">
          <text x="0" y="392">00:00</text><text x="169" y="392" textAnchor="middle">04:00</text>
          <text x="338" y="392" textAnchor="middle">08:00</text><text x="507" y="392" textAnchor="middle">12:00</text>
          <text x="676" y="392" textAnchor="middle">16:00</text><text x="845" y="392" textAnchor="middle">20:00</text>
          <text x="1014" y="392" textAnchor="end">24:00</text>
        </g>
      </svg>
    </div>
    <Wipe duration={duration}/>
  </AbsoluteFill>;
}

export function ThreeHours() {
  const time = useSeconds();
  const total = progress(time, 1.4, .75);
  return <AbsoluteFill className="film paper calendar-scene">
    <Plates label="The problem" light/>
    <div className="calendar-copy">
      <Reveal delay={.06}><h1><em><Count value={3} delay={1.4} duration={.8}/> hours</em></h1></Reveal>
      <Reveal delay={.26}><h1>shape a year’s<br/>power bill.</h1></Reveal>
      <Enter delay={.65}><p>One 15-minute peak per month.</p></Enter>
    </div>
    <div className="calendar-panel">
      <Enter delay={.12} className="calendar-panel-title"><span>THE PEAKS THAT COUNT</span><span>12 MONTHS</span></Enter>
      <div className="calendar-grid">
        {months.map((month, index) => {
          const arrival = .33 + index * .105;
          const punch = progress(time, arrival + .25, .48);
          const x = 35 + (index * 17) % 50;
          return <Enter className="calendar-month" delay={arrival} key={month}>
            <div className="month-label"><span>{month}</span><small>15 MIN</small></div>
            <svg viewBox="0 0 120 38">
              <line x2="120" y1="33" y2="33" stroke="#cfdad0"/>
              <path d={'M0 31 L14 28 25 31 ' + (x - 9) + ' 30 ' + x + ' ' + (30 - 25 * punch) + ' ' + (x + 7) + ' 28 105 27 120 30'}
                fill="none" stroke="#498468" strokeWidth="1.75" strokeLinejoin="round"/>
              <circle cx={x} cy={30 - 25 * punch} r={3 * punch} fill="#b4653a"/>
            </svg>
          </Enter>;
        })}
      </div>
      <div className="calendar-total">
        <span>12 monthly peaks <b>×</b> 15 minutes</span>
        <strong style={{opacity: total, transform: 'translateX(' + (1 - total) * 26 + 'px)'}}>3 hours</strong>
      </div>
    </div>
  </AbsoluteFill>;
}

export function PeakShare({duration}: {duration: number}) {
  const time = useSeconds();
  return <AbsoluteFill className="film dark share-scene">
    <Atmosphere variant="amber"/>
    <Plates label="The problem"/>
    <div className="share-copy">
      <Enter className="eyebrow" delay={.12}>ANNUAL PEAK CHARGES</Enter>
      <Reveal className="share-number" delay={.22}>
        <Count value={27} delay={.24}/>–<Count value={46} delay={.38}/><small>%</small>
      </Reveal>
      <Enter delay={.7}><p>of the annual electricity bill<br/>across five modeled factories.</p></Enter>
    </div>
    <div className="share-chart">
      <Enter className="share-chart-title" delay={.28}>PEAK CHARGES AS A SHARE OF THE BILL</Enter>
      <div className="share-rows">
        {shares.map((share, index) => {
          const delay = .5 + index * .13;
          return <Enter delay={delay} className={'share-row ' + (share === 46 ? 'share-highlight' : '')} key={index}>
            <span>PLANT {'ABCDE'[index]}</span>
            <div className="share-track">
              <div style={{width: share * progress(time, delay + .18, .86) + '%'}}/>
            </div>
            <strong><Count value={share} delay={delay + .18} duration={.86}/>%</strong>
          </Enter>;
        })}
      </div>
      <Enter className="chart-source" delay={1.3}>Measured factory loads · Modeled demand tariff</Enter>
    </div>
    <Wipe duration={duration}/>
  </AbsoluteFill>;
}
