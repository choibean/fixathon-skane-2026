import {AbsoluteFill} from 'remotion';
import {AirLeakageDemoFrame, airLeakageDemoDuration} from '../src/AirLeakageDemo';
import {FactoryDemoFrame, factoryDemoDuration} from '../src/FactoryDemo';
import {Enter, useSeconds, Wordmark} from './motion';

const startupAt = 15.5;
const leakageAt = startupAt + factoryDemoDuration;

export const demoTiming = {
  startupAt,
  leakageAt,
  savingsAt: leakageAt + airLeakageDemoDuration,
  startupDuration: factoryDemoDuration,
  leakageDuration: airLeakageDemoDuration,
};

const ignore = () => {};

export function ProductDemo({kind, glass = false}: {kind: 'startup' | 'leakage'; glass?: boolean}) {
  const time = useSeconds();
  const isStartup = kind === 'startup';
  const playback = {
    time, duration: isStartup ? factoryDemoDuration : airLeakageDemoDuration,
    playing: true, reducedMotion: false, seek: ignore, toggle: ignore, restart: ignore,
  };
  const message = isStartup
    ? time < 5.5 ? 'When machines start together, their demand spikes stack.' : 'Space out machine starts to lower the peak.'
    : time < 6 ? 'A leak keeps the compressor cycling while production is idle.' : 'Seal the leak and the compressor stays at 2 kW standby.';
  return <AbsoluteFill className={'film demo-film' + (glass ? ' glass-demo' : '')}>
    {glass && <div className="glass-demo-light" style={{transform: 'translateX(' + 240 * Math.sin(time / 4) + 'px)'}}/>}
    <div className="demo-film-header">
      <Wordmark/>
      <span className="plate-label"><i/>Product demo</span>
    </div>
    <div className="demo-window">
      {isStartup ? <FactoryDemoFrame playback={playback}/> : <AirLeakageDemoFrame playback={playback}/>}
    </div>
    <div className="demo-film-caption">
      <Enter key={message}>{message}</Enter>
      <div className="demo-film-meter"><span style={{width: time / playback.duration * 100 + '%'}}/></div>
    </div>
  </AbsoluteFill>;
}
