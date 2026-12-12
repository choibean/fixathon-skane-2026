import {Zap} from 'lucide-react';
import AirLeakageScene from './AirLeakageScene';
import {DemoHeader, DemoPlayer, useDemoPlayback} from './DemoPlayer';
import './factory-demo.css';
import './air-leakage-demo.css';

const passDuration=6;
export const airLeakageDemoDuration=passDuration*2;
const repairDuration=.55;
const cycles=3;
const bleedTime=1.2;
const refillTime=.6;
const cycleTime=bleedTime+refillTime;
const sampleDuration=cycles*cycleTime;
const standbyDraw=2;
const refillDraw=24;
const fullPressure=7.4;
const lowPressure=6.6;
const openAverage=(standbyDraw*bleedTime+refillDraw*refillTime)/cycleTime;
const reducedDraw=Math.round(100*(1-standbyDraw/openAverage));
const chartX=(time:number)=>28+time/sampleDuration*260;
const chartY=(load:number)=>159-load/24*134;

function readSystem(time:number, sealed:boolean) {
  const phase=time<sampleDuration?time%cycleTime:0;
  const running=!sealed&&phase>=bleedTime;
  const pressureFraction=running?(phase-bleedTime)/refillTime:1-phase/bleedTime;
  return {
    running,
    pressure:sealed?fullPressure:lowPressure+(fullPressure-lowPressure)*pressureFraction,
    draw:running?refillDraw:standbyDraw,
  };
}

function powerPath(sealed:boolean) {
  let path=`M28 ${chartY(standbyDraw)}`;
  if(!sealed) {
    for(let i=0;i<cycles;i++) {
      path+=`H${chartX(i*cycleTime+bleedTime)}V${chartY(refillDraw)}H${chartX((i+1)*cycleTime)}V${chartY(standbyDraw)}`;
    }
  }
  return `${path}H288`;
}
const openPath=powerPath(false);
const sealedPath=powerPath(true);

function CompressorChart({time, sealed, draw}:{time:number;sealed:boolean;draw:number}) {
  const x=chartX(time);
  const completed=time>=sampleDuration;
  const path=sealed?sealedPath:openPath;
  return <aside className="demo-readout air-readout" aria-label="Compressor power">
    <div className="demo-panel-title"><Zap size={14} aria-hidden="true"/> Compressor power</div>
    <div className="demo-peak"><span>{draw}</span><small>kW now</small></div>
    <div className="demo-chart">
      <svg viewBox="0 0 302 187" role="img" aria-label="With the leak open, the compressor repeatedly cycles between 2 and 24 kW. Once sealed, it stays at 2 kW.">
        <defs>
          <linearGradient id="air-chart-fill" x1="0%" y1="0%" x2="0%" y2="100%"><stop stopColor="var(--trace)" stopOpacity=".23"/><stop offset="1" stopColor="var(--trace)" stopOpacity="0"/></linearGradient>
          <clipPath id="air-chart-reveal"><rect x="28" y="12" width={x-28} height="150"/></clipPath>
        </defs>
        {[0,8,16,24].map(tick=><g key={tick}>
          <line className="chart-grid" x1="28" x2="288" y1={chartY(tick)} y2={chartY(tick)}/>
          <text x="21" y={chartY(tick)+3} textAnchor="end">{tick}</text>
        </g>)}
        {sealed&&<path className="chart-reference" d={openPath}/>}
        <g clipPath="url(#air-chart-reveal)">
          <path fill="url(#air-chart-fill)" d={`${path}V159H28Z`}/>
          <path className="chart-trace" d={path}/>
        </g>
        <circle className="chart-tip" cx={x} cy={chartY(draw)} r="3"/>
        <text x="28" y="181">Idle shift</text><text x="288" y="181" textAnchor="end">Time →</text>
      </svg>
    </div>
    <div className="demo-chart-note">
      <span><i/> {sealed?'Leak sealed':'Leak open'}</span>
      {sealed&&<span><i className="reference-key"/> Leak open</span>}
    </div>
    <div className="air-average">
      {completed&&<><strong>{sealed?`↓ ${reducedDraw}%`:`${openAverage.toFixed(1)} kW`}</strong> {sealed?'lower average draw':'average draw'}</>}
    </div>
  </aside>;
}

export default function AirLeakageDemo() {
  const playback=useDemoPlayback(airLeakageDemoDuration,'Air leakage');
  return <AirLeakageDemoFrame playback={playback}/>;
}

export function AirLeakageDemoFrame({playback}:{playback:ReturnType<typeof useDemoPlayback>}) {
  const {time,seek,reducedMotion}=playback;
  const sealed=time>=passDuration;
  const localTime=time-(sealed?passDuration:0);
  const repair=sealed?(reducedMotion?1:Math.min(1,localTime/repairDuration)):0;
  const sampleTime=Math.min(sampleDuration,Math.max(0,localTime-(sealed?repairDuration:0)));
  const {running,pressure,draw}=readSystem(sampleTime,sealed);
  return <div className="demo-page">
    <DemoHeader otherDemo={{href:'/factory-demo',title:'Factory startup'}}/>
    <main className="demo-main">
      <div className="demo-heading">
        <h1>Air leakage</h1>
        <div className="demo-chapters" aria-label="Leak condition">
          <button type="button" aria-pressed={!sealed} onClick={()=>seek(0)}>Leak open</button>
          <button type="button" aria-pressed={sealed} onClick={()=>seek(passDuration+repairDuration)}>Leak sealed</button>
        </div>
      </div>
      <section className={`demo-stage air-stage ${sealed?'coordinated':''}`} aria-label="Compressed air leakage simulation">
        <div className="demo-stage-grid">
          <div className="demo-floor">
            <div className="demo-floor-heading">
              <span className="demo-panel-title">Compressed air</span>
              <span className="demo-machine-status"><i aria-hidden="true"/> Production idle</span>
            </div>
            <AirLeakageScene time={time} running={running} pressure={pressure} repair={repair} reducedMotion={reducedMotion}/>
            <div className="air-floor-readings">
              <span><small>Line pressure</small><strong>{pressure.toFixed(1)} bar</strong></span>
              <span><small>Compressor</small><strong>{running?'Refilling':'Standby'}</strong></span>
            </div>
          </div>
          <CompressorChart time={sampleTime} sealed={sealed} draw={draw}/>
        </div>
        <DemoPlayer playback={playback} chapter={sealed?'leak sealed':'leak open'}/>
      </section>
      <p className="demo-caption">Illustrative compressor load while production is idle</p>
    </main>
  </div>;
}

