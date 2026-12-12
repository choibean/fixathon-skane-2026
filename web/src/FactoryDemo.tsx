import {Zap} from 'lucide-react';
import {DemoHeader, DemoPlayer, useDemoPlayback} from './DemoPlayer';
import {FactoryScene, machines} from './FactoryScene';
import './factory-demo.css';

const passDuration=5.5;
export const factoryDemoDuration=passDuration*2;
const chartDuration=4.8;
const startup=.48;
const stagger=.67;
const baseLoad=15;
const chartX=(time:number)=>34+time/chartDuration*256;
const chartY=(load:number)=>164-load/240*142;
const startAt=(index:number, coordinated:boolean)=>startup+(coordinated?index*stagger:0);

function demandAt(time:number, coordinated:boolean) {
  return machines.reduce((total, _, index)=>{
    const age=time-startAt(index,coordinated);
    if(age<0) return total;
    // A brief ramp into the surge, then a return to the same running load.
    return total+Math.min(age/.14,1)*(12+30*Math.exp(-Math.max(age-.14,0)*5));
  },baseLoad);
}

function sampleCurve(coordinated:boolean) {
  const times=Array.from({length:241},(_,i)=>i*chartDuration/240);
  for(const index of machines.keys()) {
    const start=startAt(index,coordinated);
    times.push(start,start+.14);
  }
  return times.sort((a,b)=>a-b).map(time=>({time,load:demandAt(time,coordinated)}));
}

const curves=[sampleCurve(false),sampleCurve(true)];
const peaks=curves.map(curve=>curve.reduce((best,next)=>next.load>best.load?next:best));
const reduction=Math.round(100*(1-peaks[1].load/peaks[0].load));
const curvePaths=curves.map(curve=>curve.map(({time,load},index)=>
  `${index?'L':'M'}${chartX(time).toFixed(2)},${chartY(load).toFixed(2)}`
).join(' '));

function PowerChart({time, coordinated}:{time:number;coordinated:boolean}) {
  const index=Number(coordinated);
  const at=Math.min(time,chartDuration);
  const x=chartX(at);
  const load=demandAt(at,coordinated);
  const path=curvePaths[index];
  const peak=peaks[index];
  const peakVisible=at>=peak.time;
  return <aside className="demo-readout" aria-label="Power demand">
    <div className="demo-panel-title"><Zap size={14} aria-hidden="true"/> Power demand</div>
    <div className="demo-peak">
      <span>{peakVisible?Math.round(peak.load):'—'}</span><small>kW peak</small>
    </div>
    <div className="demo-chart">
      <svg viewBox="0 0 302 187" role="img" aria-label={`Illustrative demand. Simultaneous startup peaks at ${Math.round(peaks[0].load)} kW; staggered startup peaks at ${Math.round(peaks[1].load)} kW.`}>
        <defs>
          <linearGradient id="demo-chart-fill" x1="0%" y1="0%" x2="0%" y2="100%"><stop stopColor="var(--trace)" stopOpacity=".25"/><stop offset="1" stopColor="var(--trace)" stopOpacity="0"/></linearGradient>
          <clipPath id="demo-chart-reveal"><rect x="34" y="12" width={x-34} height="155"/></clipPath>
        </defs>
        {[0,60,120,180,240].map(tick=><g key={tick}>
          <line className="chart-grid" x1="34" x2="290" y1={chartY(tick)} y2={chartY(tick)}/>
          <text x="25" y={chartY(tick)+3} textAnchor="end">{tick}</text>
        </g>)}
        {coordinated&&<path className="chart-reference" d={curvePaths[0]}/>}
        <g clipPath="url(#demo-chart-reveal)">
          <path fill="url(#demo-chart-fill)" d={`${path} L290 164 H34 Z`}/>
          <path className="chart-trace" d={path}/>
        </g>
        {peakVisible&&<circle className="chart-peak-dot" cx={chartX(peak.time)} cy={chartY(peak.load)} r="4"/>}
        <circle className="chart-tip" cx={x} cy={chartY(load)} r="3"/>
        <text x="34" y="184">Startup</text><text x="290" y="184" textAnchor="end">Time →</text>
      </svg>
    </div>
    <div className="demo-chart-note">
      <span><i/> {coordinated?'Staggered':'Simultaneous'}</span>
      {coordinated&&<span><i className="reference-key"/> Simultaneous</span>}
    </div>
    {coordinated&&peakVisible&&<div className="demo-result"><span>↓ {reduction}%</span> lower peak</div>}
  </aside>;
}

export default function FactoryDemo() {
  const playback=useDemoPlayback(factoryDemoDuration,'Factory startup');
  return <FactoryDemoFrame playback={playback}/>;
}

export function FactoryDemoFrame({playback}:{playback:ReturnType<typeof useDemoPlayback>}) {
  const {time,seek,reducedMotion}=playback;
  const coordinated=time>=passDuration;
  const localTime=time-(coordinated?passDuration:0);
  const ages=machines.map((_,index)=>localTime-startAt(index,coordinated));
  const activeCount=ages.filter(age=>age>=0).length;

  return <div className="demo-page">
    <DemoHeader otherDemo={{href:'/air-leakage-demo',title:'Air leakage'}}/>
    <main className="demo-main">
      <div className="demo-heading">
        <h1>Factory startup</h1>
        <div className="demo-chapters" aria-label="Startup sequence">
          <button type="button" aria-pressed={!coordinated} onClick={()=>seek(0)}>Simultaneous</button>
          <button type="button" aria-pressed={coordinated} onClick={()=>seek(passDuration)}>Staggered</button>
        </div>
      </div>
      <section className={`demo-stage ${coordinated?'coordinated':''}`} aria-label="Factory startup simulation">
        <div className="demo-stage-grid">
          <div className="demo-floor">
            <div className="demo-floor-heading">
              <span className="demo-panel-title">Factory floor</span>
              <span className="demo-machine-status"><i aria-hidden="true"/> {activeCount} / {machines.length} online</span>
            </div>
            <FactoryScene ages={ages} reducedMotion={reducedMotion}/>
          </div>
          <PowerChart time={localTime} coordinated={coordinated}/>
        </div>
        <DemoPlayer playback={playback} chapter={coordinated?'staggered startup':'simultaneous startup'}/>
      </section>
      <p className="demo-caption">Illustrative power demand</p>
    </main>
  </div>;
}

