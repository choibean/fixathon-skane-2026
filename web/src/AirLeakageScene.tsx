import {Box, Cabinet, Deck, Edge, project} from './FactoryScene';
import type {Point} from './FactoryScene';

const origin=[400,260];
const receiver:Point=[-120,32];
const compressor:Point=[-94,133];
const press:Point=[158,-65];
const airTool:Point=[70,101];
const joint:Point=[9,-65,99];
const header:Point[]=[[-120,32,89],[-120,32,99],[-120,-65,99],[158,-65,99],[158,-65,54]];
const branch:Point[]=[[70,-65,99],[70,101,99],[70,101,37]];
const supply:Point[]=[[-54,133,41],[-54,133,71],[-120,133,71],[-120,43,71]];
const refillPath:Point[]=[...supply,[-120,32,89],[-120,32,99],[-120,-65,99],joint];

function at(point:Point) {
  const [x,y]=project(point);
  return [x+origin[0],y+origin[1]] as const;
}

function AirPipe({points}:{points:Point[]}) {
  const vertices=points.map(point=>at(point).join(',')).join(' ');
  return <g fill="none" strokeLinecap="round" strokeLinejoin="round">
    <polyline points={vertices} stroke="#31594e" strokeWidth="13"/>
    <polyline points={vertices} stroke="#6b9485" strokeWidth="10"/>
    <polyline points={vertices} stroke="#c3d7c9" strokeWidth="2" transform="translate(0 -3)"/>
  </g>;
}

function FloorLabel({from,x,y,children}:{from:Point;x:number;y:number;children:string}) {
  const [targetX,targetY]=at(from);
  const end=x<targetX?x+36:x-36;
  return <g>
    <path className="label-leader" d={`M${targetX} ${targetY}L${end} ${y+6}H${x}`}/>
    <text className="equipment-label" x={x} y={y} textAnchor="middle">{children}</text>
  </g>;
}

function Receiver({pressure}:{pressure:number}) {
  const needle=-125+(pressure-6.5)/1.1*250;
  return <g transform={`translate(${at(receiver)})`}>
    <Deck w={65} d={64}/>
    <Box x={-23} y={-21} z={5} w={46} d={42} h={10} kind="iron"/>
    <path d="M-25 -78 Q-25 -91 0 -91T25 -78V-25Q25 -12 0 -12T-25 -25Z" fill="url(#air-steel)" stroke="#4c685c"/>
    <ellipse cy="-78" rx="25" ry="11" fill="#c7d7c9" stroke="#698a7d"/>
    <path d="M-25 -65Q0 -47 25 -65M-25 -32Q0 -14 25 -32" fill="none" stroke="#5b7d6e"/>
    <path d="M-18 -62V-36" fill="none" stroke="#e2ece0" strokeWidth="2"/>
    <g transform="translate(9 -45)">
      <circle r="13" fill="#375548"/>
      <circle r="10.5" fill="#f3f5e9" stroke="#7b9989"/>
      <path d="M-6 4A7 7 0 1 1 6 4" fill="none" stroke="#8ba398" strokeDasharray="1 2"/>
      <path d="M0 1V-6" transform={`rotate(${needle})`} stroke="#9e421d" strokeWidth="1.5" strokeLinecap="round"/>
      <circle r="1.8" fill="#305246"/>
    </g>
  </g>;
}

function Compressor({running}:{running:boolean}) {
  return <g transform={`translate(${at(compressor)})`} className={running?'equipment on':'equipment'} data-compressor={running?'running':'standby'}>
    <Deck w={125} d={84}/>
    {running&&<ellipse rx="87" ry="40" fill="url(#air-halo)" opacity=".8"/>}
    <Box x={-51} y={-32} z={5} w={102} d={65} h={45} kind="blue-metal"/>
    <Box x={-54} y={-35} z={50} w={108} d={71} h={4} kind="blue-metal"/>
    <Cabinet x={-44} y={33} z={10} w={31} d={4} h={32}/>
    <Box x={-8} y={33} z={14} w={50} d={1} h={28} kind="iron"/>
    {Array.from({length:6},(_,i)=><Edge key={i} points={[[0,34.4,18+i*3.4],[36,34.4,18+i*3.4]]}/>)}
    {Array.from({length:5},(_,i)=><Edge key={i} points={[[51,22,18+i*4],[51,-19,18+i*4]]}/>)}
    <Edge className="pipe" points={[[38,-18,54],[38,-18,63],[43,-18,63]]}/>
    <circle cx="-24" cy="-34" r="2" className="indicator"/>
  </g>;
}

function WorkCell({kind}:{kind:'press'|'tool'}) {
  if(kind==='press') return <g transform={`translate(${at(press)})`}>
    <Deck w={106} d={79}/>
    <Box x={-43} y={-31} z={5} w={90} d={58} h={10} kind="iron"/>
    <Box x={-38} y={-27} z={15} w={12} d={51} h={43}/>
    <Box x={26} y={-27} z={15} w={12} d={51} h={43}/>
    <Box x={-38} y={-26} z={58} w={76} d={49} h={8}/>
    <Box x={-9} y={-11} z={42} w={20} d={24} h={16} kind="iron"/>
    <Box x={-4} y={-6} z={32} w={10} d={13} h={10} kind="warm-metal"/>
    <Box x={-23} y={-14} z={15} w={48} d={35} h={5} kind="blue-metal"/>
    <Cabinet x={30} y={25} z={5} w={16} d={10} h={34}/>
  </g>;
  return <g transform={`translate(${at(airTool)})`}>
    <Deck w={104} d={76}/>
    {[-43,28].map(x=><Box key={x} x={x} y={-24} z={5} w={11} d={44} h={35} kind="iron"/>)}
    <Box x={-46} y={-27} z={40} w={87} d={55} h={5}/>
    <Box x={-36} y={-21} z={45} w={26} d={39} h={19} kind="iron"/>
    <Edge className="pipe thick" points={[[0,0,45],[8,0,49],[22,0,49]]}/>
    <Edge className="pipe-highlight" points={[[8,0,51],[22,0,51]]}/>
    <Edge className="etch" points={[[22,0,49],[39,0,49]]}/>
    <path d="M8 -42q1 14 13 13t9 -11t-11 0t13 14" stroke="#5b7f71" fill="none" strokeWidth="2"/>
  </g>;
}

function LeakJoint({motionTime, repair, reducedMotion}:{
  motionTime:number;repair:number;reducedMotion:boolean;
}) {
  const [x,y]=at(joint);
  const open=1-repair;
  const phase=reducedMotion?0:motionTime;
  return <g transform={`translate(${x} ${y})`} data-joint={repair===1?'sealed':'open'}>
    {open>0&&<g style={{opacity:open}}>
      <ellipse cx="22" cy="-23" rx="60" ry="38" fill="url(#air-halo)" transform="rotate(-39 22 -23)"/>
      <g fill="none" strokeLinecap="round" transform="rotate(-43)">
        <path d="M0 0Q17 -4 35 0T81 -1" stroke="#d89553" strokeWidth="1.4" opacity=".8"/>
        {Array.from({length:15},(_,index)=>{
          const drift=(index*.197+phase*(.9+(index%4)*.13))%1;
          const distance=7+drift*106;
          const spread=(index%7-3)*(.9+drift*4.4);
          const height=spread+Math.sin(drift*4+index)*5;
          return <path key={index} d={`M${distance} ${height} l${4+drift*15} ${spread*.19}`}
            stroke={index%3===0?'#ab5326':'#de9d63'} strokeWidth={index%3===0?2:1.2}
            opacity={(1-drift)*.81+.05}/>;
        })}
      </g>
      <circle r="11" fill="none" stroke="#a64b20" strokeDasharray="2 3" opacity=".65"/>
    </g>}
    <g transform="rotate(30)">
      <rect x="-7" y="-8" width="14" height="16" rx="2.5" fill={open>0?'#ae6235':'#598878'} stroke="#426253"/>
      <path d="M-5 -5H5" stroke="#ebcc9d" strokeWidth="1.4" opacity={open}/>
      <circle cy="-7" r="2.4" fill="#5b3b29" opacity={open}/>
    </g>
    {repair>0&&<g transform={`translate(${open*28} ${-open*42}) rotate(30)`} opacity={Math.min(1,repair*5)}>
      <rect x="-11" y="-10" width="22" height="20" rx="4" fill="#a9ccb8" stroke="#426f5a" strokeWidth="1.4"/>
      <path d="M-9 -5H9M-9 5H9M-4 -9V9M4 -9V9" stroke="#537e69" strokeWidth="1.15"/>
      <circle cx="-6" cy="-8" r="2" fill="#e4ede1" stroke="#537e69"/>
      <circle cx="6" cy="8" r="2" fill="#e4ede1" stroke="#537e69"/>
    </g>}
  </g>;
}

export default function AirLeakageScene({time, running, pressure, repair, reducedMotion}:{
  time:number;running:boolean;pressure:number;repair:number;reducedMotion:boolean;
}) {
  const [jointX,jointY]=at(joint);
  return <svg className="factory-scene air-scene" viewBox="0 0 800 473" role="img"
    aria-label="Isometric compressed air system with a compressor, air receiver, and two idle workstations">
    <defs>
      <linearGradient id="air-steel" x1="0%" x2="100%"><stop stopColor="#648575"/><stop offset=".37" stopColor="#cbdacf"/><stop offset=".67" stopColor="#abc1b4"/><stop offset="1" stopColor="#6d8c7f"/></linearGradient>
      <radialGradient id="air-halo"><stop stopColor="var(--signal)" stopOpacity=".34"/><stop offset="1" stopColor="var(--signal)" stopOpacity="0"/></radialGradient>
      <pattern id="air-grid" width="18" height="18" patternUnits="userSpaceOnUse"><path d="M18 0H0V18" fill="none" stroke="#819389" strokeWidth=".55" opacity=".47"/></pattern>
      <filter id="air-shadow" x="-.3" y="-.6" width="1.6" height="2.2"><feGaussianBlur stdDeviation="9"/></filter>
    </defs>
    <ellipse cx="405" cy="307" rx="283" ry="107" fill="#526f61" opacity=".11" filter="url(#air-shadow)"/>
    <g transform={`translate(${origin})`}>
      <Box x={-204} y={-182} z={-13} w={408} d={364} h={13} kind="floor"/>
      <g transform="matrix(.866 .5 -.866 .5 0 0)">
        <rect x="-203" y="-181" width="406" height="362" fill="url(#air-grid)"/>
        <rect x="-189" y="-167" width="378" height="334" fill="none" stroke="#9fb4a6" strokeDasharray="4 5"/>
        <path d="M-178 -164h-9v13m365-13h9v13m-365 315h-9v-13m365 13h9v-13" fill="none" stroke="#698f7e" strokeWidth="1.6"/>
      </g>
      {[-85,113].map(x=><g key={x}>
        <Box x={x-8} y={-74} w={16} d={19} h={4} kind="base-metal"/>
        <Box x={x-2} y={-68} z={4} w={4} d={6} h={92} kind="iron"/>
        <Box x={x-9} y={-73} z={92} w={18} d={16} h={4} kind="base-metal"/>
      </g>)}
    </g>
    <FloorLabel from={[-120,32,60]} x={150} y={151}>Air receiver</FloorLabel>
    <Receiver pressure={pressure}/>
    <AirPipe points={supply}/>
    <AirPipe points={header}/>
    <AirPipe points={branch}/>
    <g fill="none" stroke="#87aa9a" strokeWidth="2">
      {[-95,-64,70,113,144].map(x=>{
        const [cx,cy]=at([x,-65,99]);
        return <ellipse key={x} cx={cx} cy={cy} rx="3" ry="7" transform={`rotate(30 ${cx} ${cy})`}/>;
      })}
    </g>
    {running&&!reducedMotion&&<polyline points={refillPath.map(point=>at(point).join(',')).join(' ')}
      pathLength="100" strokeDasharray="3 7" strokeDashoffset={-time*110} strokeWidth="2.5" strokeLinecap="round"
      fill="none" stroke="#e3df9c"/>}
    <WorkCell kind="press"/>
    <WorkCell kind="tool"/>
    <Compressor running={running}/>
    <FloorLabel from={[-106,143,10]} x={123} y={323}>Compressor</FloorLabel>
    <FloorLabel from={[192,-68,12]} x={673} y={292}>Pneumatic press</FloorLabel>
    <FloorLabel from={[72,122,8]} x={299} y={393}>Air tool</FloorLabel>
    <LeakJoint motionTime={time} repair={repair} reducedMotion={reducedMotion}/>
    <g className="air-joint-label">
      <path d={`M${jointX} ${jointY+9}l21 32h31`}/>
      <text x={jointX+59} y={jointY+45}>{repair===1?'Sealed joint':'Leaking joint'}</text>
    </g>
  </svg>;
}

