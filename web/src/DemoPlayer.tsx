import {useEffect, useRef, useState} from 'react';
import {ArrowLeft, Pause, Play, RotateCcw, Zap} from 'lucide-react';

export function useDemoPlayback(duration:number, title:string) {
  const [time,setTime]=useState(0);
  const [playing,setPlaying]=useState(false);
  const [reducedMotion,setReducedMotion]=useState(false);
  const position=useRef(0);

  useEffect(()=>{
    document.title=`${title} · Peakwise`;
    const preference=window.matchMedia('(prefers-reduced-motion: reduce)');
    const update=()=>setReducedMotion(preference.matches);
    update();
    preference.addEventListener('change',update);
    return ()=>preference.removeEventListener('change',update);
  },[title]);

  useEffect(()=>{
    if(!playing) return;
    let previous:number|undefined;
    let frame:number;
    function tick(now:number) {
      if(previous!==undefined) {
        position.current=Math.min(duration,position.current+(now-previous)/1000);
        setTime(position.current);
      }
      previous=now;
      if(position.current>=duration) setPlaying(false);
      else frame=requestAnimationFrame(tick);
    }
    frame=requestAnimationFrame(tick);
    return ()=>cancelAnimationFrame(frame);
  },[duration,playing]);

  function seek(next:number) {
    position.current=Math.min(next,duration);
    setTime(position.current);
  }
  function toggle() {
    if(position.current>=duration) seek(0);
    setPlaying(!playing);
  }
  function restart() {
    seek(0);
    setPlaying(false);
  }
  return {time, duration, playing, reducedMotion, seek, toggle, restart};
}

function formatTime(seconds:number) {
  return `0:${String(Math.floor(seconds)).padStart(2,'0')}`;
}

export function DemoPlayer({playback, chapter}:{
  playback:ReturnType<typeof useDemoPlayback>;
  chapter:string;
}) {
  const {time, duration, playing, seek, toggle, restart}=playback;
  const finished=time>=duration;
  return <div className="demo-player">
    <button type="button" className="demo-play" onClick={toggle} aria-label={playing?'Pause demo':finished?'Replay demo':'Play demo'}>
      {playing?<Pause size={15} fill="currentColor"/>:finished?<RotateCcw size={15}/>:<Play size={15} fill="currentColor"/>}
      <span>{playing?'Pause':finished?'Replay':'Play'}</span>
    </button>
    <input type="range" min="0" max={duration} step=".01" value={Math.round(time*100)/100}
      onChange={event=>seek(Number(event.target.value))}
      aria-label="Demo timeline"
      aria-valuetext={`${formatTime(time)} of ${formatTime(duration)}, ${chapter}`}
      style={{'--progress':`${time/duration*100}%`} as React.CSSProperties}/>
    <span className="demo-time">{formatTime(time)} <span>/ {formatTime(duration)}</span></span>
    <button type="button" className="demo-reset" aria-label="Reset demo" onClick={restart}><RotateCcw size={17}/></button>
  </div>;
}

export function DemoHeader({otherDemo}:{otherDemo?:{href:string; title:string}}) {
  return <header className="demo-header">
    <a href="/" className="demo-brand"><Zap size={19} aria-hidden="true"/> Peakwise</a>
    <nav className="demo-links" aria-label="Page links">
      {otherDemo&&<a href={otherDemo.href} className="demo-back">{otherDemo.title}</a>}
      <a href="/" className="demo-back"><ArrowLeft size={15} aria-hidden="true"/> Workspace</a>
    </nav>
  </header>;
}
