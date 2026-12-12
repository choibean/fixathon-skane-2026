import {AbsoluteFill, Audio, Composition, registerRoot, Sequence, staticFile} from 'remotion';
import {fps} from './motion';
import {demoTiming, ProductDemo} from './ProductDemo';
import {PeakShare, ProblemOpening, ThreeHours} from './Problem';
import {Closing, SavingsComparison, SavingsSplit} from './Savings';
import {GlassLaunch} from './glass/GlassLaunch';
import '@fontsource-variable/manrope';
import '@fontsource/ibm-plex-mono/latin-500.css';
import './launch.css';

const length = 59;
const {startupAt, leakageAt, savingsAt, startupDuration, leakageDuration} = demoTiming;
const splitAt = 46.5;
const closingAt = 54;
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
    <Sequence name="Factory startup" from={startupAt * fps} durationInFrames={startupDuration * fps}>
      <ProductDemo kind="startup"/>
    </Sequence>
    <Sequence name="Air leakage" from={leakageAt * fps} durationInFrames={leakageDuration * fps}>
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

registerRoot(() => <>
  <Composition id="PeakwiseLaunch" component={PeakwiseLaunch}
    durationInFrames={length * fps} fps={fps} width={1920} height={1080}/>
  <Composition id="PeakwiseGlassLaunch" component={GlassLaunch}
    durationInFrames={length * fps} fps={fps} width={1920} height={1080}/>
</>);
