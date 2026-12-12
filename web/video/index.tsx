import {AbsoluteFill, Audio, Composition, registerRoot, Sequence, staticFile} from 'remotion';
import {AirLeakageDemoFrame, airLeakageDemoDuration} from '../src/AirLeakageDemo';
import {FactoryDemoFrame, factoryDemoDuration} from '../src/FactoryDemo';
import {Enter, fps, useSeconds, Wordmark} from './motion';
import {PeakShare, ProblemOpening, ThreeHours} from './Problem';
import {Closing, SavingsComparison, SavingsSplit} from './Savings';
import '@fontsource-variable/manrope';
import '@fontsource/ibm-plex-mono/latin-500.css';
import './launch.css';

const length = 59;
const startupAt = 15.5;
const leakageAt = startupAt + factoryDemoDuration;
const savingsAt = leakageAt + airLeakageDemoDuration;
const splitAt = 46.5;
const closingAt = 54;
const ignore = () => {};

function ProductDemo({kind}: {kind: 'startup' | 'leakage'}) {
  const time = useSeconds();
  const isStartup = kind === 'startup';
  const playback = {
    time, duration: isStartup ? factoryDemoDuration : airLeakageDemoDuration,
    playing: true, reducedMotion: false, seek: ignore, toggle: ignore, restart: ignore,
  };
  const message = isStartup
    ? time < 5.5 ? 'When machines start together, their demand spikes stack.' : 'Space out machine starts to lower the peak.'
    : time < 6 ? 'A leak keeps the compressor cycling while production is idle.' : 'Seal the leak and the compressor stays at 2 kW standby.';
  return <AbsoluteFill className="film demo-film">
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

function PeakwiseLaunch() {
  return <AbsoluteFill style={{background: '#101d18'}}>
    <Sequence name="Problem · One spike" durationInFrames={5.5 * fps}>
      <ProblemOpening duration={5.5}/>
    </Sequence>
    <Sequence name="Problem · Three hours" from={5.5 * fps} durationInFrames={5.5 * fps}>
      <ThreeHours/>
    </Sequence>
    <Sequence name="Problem · Peak charges" from={11 * fps} durationInFrames={(startupAt - 11) * fps}>
      <PeakShare duration={startupAt - 11}/>
    </Sequence>
    <Sequence name="Factory startup" from={startupAt * fps} durationInFrames={factoryDemoDuration * fps}>
      <ProductDemo kind="startup"/>
    </Sequence>
    <Sequence name="Air leakage" from={leakageAt * fps} durationInFrames={airLeakageDemoDuration * fps}>
      <ProductDemo kind="leakage"/>
    </Sequence>
    <Sequence name="Savings · Five factories" from={savingsAt * fps} durationInFrames={(splitAt - savingsAt) * fps}>
      <SavingsComparison/>
    </Sequence>
    <Sequence name="Savings · Customer share" from={splitAt * fps} durationInFrames={(closingAt - splitAt) * fps}>
      <SavingsSplit/>
    </Sequence>
    <Sequence name="Peakwise · End card" from={closingAt * fps} durationInFrames={(length - closingAt) * fps}>
      <Closing/>
    </Sequence>
    <Audio src={staticFile('peakwise-score.m4a')}/>
  </AbsoluteFill>;
}

registerRoot(() => <Composition id="PeakwiseLaunch" component={PeakwiseLaunch}
  durationInFrames={length * fps} fps={fps} width={1920} height={1080}/>);
