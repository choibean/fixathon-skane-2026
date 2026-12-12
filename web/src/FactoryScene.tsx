export type Point = [number, number, number?];

export const machines = [
  {name:'Compressor', position:[-150, 43], label:[119, 156], route:[[0, 0],[-150, 0],[-150, 43]]},
  {name:'Molding press', position:[-126, -140], label:[304, 57], route:[[0, 0],[-22, -22],[-126, -22],[-126, -140]]},
  {name:'Chiller', position:[52, -177], label:[695, 141], route:[[0, 0],[52, 0],[52, -177]]},
  {name:'Dryer', position:[15, 170], label:[146, 399], route:[[0, 0],[0, 170],[15, 170]]},
  {name:'Process pump', position:[162, 63], label:[590, 434], route:[[0, 0],[0, 63],[162, 63]]},
] satisfies {name:string; position:Point; label:[number, number]; route:Point[]}[];

export const project = ([x,y,z=0]:Point):[number,number] => [(x-y)*.866,(x+y)*.5-z];
const offset = (point:Point) => {
  const [x,y]=project(point);
  return [x+400,y+253] as const;
};
const polygon = (points:Point[]) => points.map(p=>project(p).join(',')).join(' ');
const line = (points:Point[]) => points.map(p=>offset(p).join(',')).join(' ');

export function Box({x,y,z=0,w,d,h,kind='steel'}:{
  x:number;y:number;z?:number;w:number;d:number;h:number;kind?:string;
}) {
  const a:Point=[x,y,z+h], b:Point=[x+w,y,z+h], c:Point=[x+w,y+d,z+h], e:Point=[x,y+d,z+h];
  return <g className={`solid ${kind}`}>
    <polygon className="face-left" points={polygon([e,c,[x+w,y+d,z],[x,y+d,z]])}/>
    <polygon className="face-right" points={polygon([b,c,[x+w,y+d,z],[x+w,y,z]])}/>
    <polygon className="face-top" points={polygon([a,b,c,e])}/>
  </g>;
}

export function Edge({points, className='etch'}:{points:Point[];className?:string}) {
  return <polyline points={polygon(points)} className={className}/>;
}

export function Deck({w,d}:{w:number;d:number}) {
  return <>
    <ellipse className="machine-shadow" cx="9" cy="12" rx={w*.58} ry={d*.28}/>
    <Box x={-w/2} y={-d/2} w={w} d={d} h={5} kind="base-metal"/>
    <Edge className="safety-edge" points={[[-w/2+5,d/2,4],[w/2-5,d/2,4]]}/>
    <Edge className="safety-edge" points={[[w/2,d/2-4,4],[w/2,-d/2+4,4]]}/>
    {[-1,1].map(side=>{
      const [x,y]=project([side*(w/2-4),d/2-4,5]);
      return <circle key={side} cx={x} cy={y} r="1.6" fill="#75847f"/>;
    })}
  </>;
}

export function Cabinet({x,y,z=0,w=30,d=25,h=36}:{x:number;y:number;z?:number;w?:number;d?:number;h?:number}) {
  return <>
    <Box x={x} y={y} z={z} w={w} d={d} h={h}/>
    <Box x={x+5} y={y+d} z={z+h-15} w={w-10} d={1.6} h={9} kind="display"/>
    {Array.from({length:3},(_,i)=><Edge key={i} points={[[x+5,y+d+.4,z+5+i*3],[x+w-5,y+d+.4,z+5+i*3]]}/>)}
  </>;
}

function Fan({x,y,r,spin}:{x:number;y:number;r:number;spin:number}) {
  return <g transform={`translate(${x} ${y}) matrix(.866 .5 -.866 .5 0 0)`}>
    <circle r={r} fill="#263e3a" stroke="#79918a"/>
    <circle r={r-3} fill="#132f2c" stroke="#607770"/>
    <g transform={`rotate(${spin})`} fill="#a2b3aa">
      {[0,90,180,270].map(a=><path key={a} transform={`rotate(${a}) scale(${r/15})`} d="M1 -2 Q7 -14 10 -8 Q11 -3 3 2Z"/>)}
    </g>
    <circle r="2.6" className="indicator"/>
  </g>;
}

function Equipment({index, spin}:{index:number;spin:number}) {
  switch(index) {
    case 0:
      return <>
        <Deck w={108} d={68}/>
        <Box x={-42} y={-18} z={5} w={12} d={37} h={15} kind="iron"/>
        <Box x={25} y={-18} z={5} w={12} d={37} h={15} kind="iron"/>
        <g transform="translate(-35 -29) matrix(.866 .5 0 1 0 0)">
          <path d="M2 -14H78Q92 -14 92 0T78 14H2Z" fill="url(#demo-tank)" stroke="#385952"/>
          <ellipse cx="2" rx="8" ry="14" fill="#a8b8b0" stroke="#385952"/>
          <path d="M13 -13v26M68 -13v26" stroke="#4d6c61" opacity=".8"/>
          <path d="M16 -8h49" stroke="#eef3e8" opacity=".7"/>
        </g>
        <Box x={-17} y={-12} z={36} w={40} d={20} h={12} kind="iron"/>
        <Box x={-8} y={-9} z={48} w={20} d={14} h={5}/>
        <Edge className="pipe" points={[[14,0,50],[34,0,50],[34,0,34]]}/>
        <Cabinet x={-44} y={19} w={18} d={10} z={5} h={24}/>
      </>;
    case 1:
      return <>
        <Deck w={134} d={67}/>
        <Box x={-56} y={-24} z={5} w={112} d={48} h={14} kind="iron"/>
        <Cabinet x={27} y={-23} z={19} w={28} d={46} h={37}/>
        <Box x={-52} y={-20} z={19} w={21} d={40} h={34}/>
        <Box x={-29} y={-17} z={19} w={11} d={34} h={29} kind="iron"/>
        {[-14,14].map(y=><g key={y}>{[25,46].map(z=><Edge key={z} className="rod" points={[[-31,y,z],[27,y,z]]}/>)}</g>)}
        <Box x={2} y={-15} z={22} w={13} d={30} h={19} kind="warm-metal"/>
        <Box x={15} y={-7} z={27} w={12} d={14} h={9} kind="iron"/>
        <Box x={35} y={-12} z={56} w={15} d={18} h={12}/>
        <Edge points={[[-45,20,47],[-37,20,47],[-37,20,29],[-45,20,29],[-45,20,47]]}/>
      </>;
    case 2:
      return <>
        <Deck w={94} d={76}/>
        <Box x={-41} y={-31} z={5} w={82} d={62} h={48}/>
        <Box x={-38} y={-28} z={53} w={76} d={56} h={3} kind="iron"/>
        <Fan x={-18} y={-67} r={21} spin={spin}/>
        <Fan x={16} y={-47} r={21} spin={spin}/>
        {Array.from({length:8},(_,i)=><Edge key={i} points={[[41,25,11+i*4],[41,-24,11+i*4]]}/>)}
        <Box x={-34} y={31} z={16} w={32} d={2} h={28} kind="iron"/>
        <Box x={-28} y={33} z={34} w={19} d={.8} h={4} kind="display"/>
        <Edge className="pipe" points={[[23,31,20],[23,42,20],[23,42,8]]}/>
      </>;
    case 3:
      return <>
        <Deck w={94} d={74}/>
        <Cabinet x={9} y={-29} z={5} w={25} d={32} h={44}/>
        <Box x={-37} y={-19} z={5} w={40} d={35} h={6} kind="iron"/>
        <g transform="translate(-19 -4)">
          <path d="M-25 -65V-37Q-25 -29 -9 -17L-6 -12H6L9 -17Q25 -29 25 -37V-65Z" fill="url(#demo-tank)" stroke="#45635b"/>
          <ellipse cy="-65" rx="25" ry="11" fill="#d2dcd0" stroke="#45635b"/>
          <ellipse cy="-65" rx="10" ry="4" fill="#7f9a8e" stroke="#45635b"/>
          <path d="M-25 -55Q0 -38 25 -55" fill="none" stroke="#547268"/>
          <path d="M-17 -52v18" stroke="#e8eee1" strokeWidth="2"/>
          <path d="M-20 -33v29m40-29v29M-20 -11l40 6" fill="none" stroke="#3b5b51" strokeWidth="3"/>
        </g>
        <Edge className="pipe" points={[[20,-16,48],[20,-16,73],[-11,-16,73],[-11,-16,67]]}/>
        <Box x={-8} y={18} z={5} w={35} d={5} h={10} kind="warm-metal"/>
      </>;
    default:
      return <>
        <Deck w={105} d={74}/>
        <Box x={-41} y={-18} z={5} w={78} d={38} h={8} kind="iron"/>
        <g transform="translate(2 -20) matrix(.866 -.5 0 1 0 0)">
          <path d="M-9 -18H16Q32 -18 32 0T16 18H-9Z" fill="url(#demo-tank)" stroke="#385952"/>
          <circle cx="-9" r="18" fill="#597d72" stroke="#385952" strokeWidth="2"/>
          <circle cx="-9" r="11" fill="#a9bcb0" stroke="#45635b"/>
          <g transform={`rotate(${spin} -9 0)`} stroke="#385952" strokeWidth="2"><path d="M-17 0h16m-8 -8v16"/></g>
          <circle cx="-9" r="3" className="indicator"/>
        </g>
        <Edge className="pipe thick" points={[[25,-4,30],[36,-4,30],[36,-4,53],[36,-28,53]]}/>
        <Edge className="pipe-highlight" points={[[25,-4,31],[36,-4,31],[36,-4,54],[36,-28,54]]}/>
        <Cabinet x={-39} y={-12} z={13} w={22} d={27} h={25}/>
      </>;
  }
}

export function FactoryScene({ages, reducedMotion}:{ages:number[];reducedMotion:boolean}) {
  const active=ages.filter(age=>age>=0).length;
  const surge=Math.max(...ages.map(age=>age<0?0:Math.max(0,1-age/.48)));
  return <svg className="factory-scene" viewBox="0 0 800 473" role="img" aria-label="Isometric factory with five machines wired to a central control hub">
    <defs>
      <linearGradient id="demo-tank" x2="0" y2="1" gradientUnits="objectBoundingBox"><stop stopColor="#829e90"/><stop offset=".38" stopColor="#d2ded2"/><stop offset="1" stopColor="#5f8276"/></linearGradient>
      <radialGradient id="demo-light"><stop stopColor="var(--signal)" stopOpacity=".46"/><stop offset="1" stopColor="var(--signal)" stopOpacity="0"/></radialGradient>
      <pattern id="demo-grid" width="18" height="18" patternUnits="userSpaceOnUse"><path d="M18 0H0V18" fill="none" stroke="#819389" strokeWidth=".55" opacity=".47"/></pattern>
      <filter id="demo-shadow" x="-.3" y="-.6" width="1.6" height="2.2"><feGaussianBlur stdDeviation="9"/></filter>
    </defs>
    <ellipse cx="404" cy="304" rx="283" ry="111" fill="#526f61" opacity=".11" filter="url(#demo-shadow)"/>
    <g transform="translate(400 253)">
      <Box x={-203} y={-197} z={-13} w={406} d={394} h={13} kind="floor"/>
      <g transform="matrix(.866 .5 -.866 .5 0 0)">
        <rect x="-201" y="-195" width="402" height="390" fill="url(#demo-grid)"/>
        <rect x="-188" y="-182" width="376" height="364" fill="none" stroke="#a3b2a7" strokeWidth="1.1" strokeDasharray="4 5"/>
        {[-1,1].map(x=>[-1,1].map(y=><path key={`${x}${y}`} d={`M${x*170} ${y*177}H${x*185}V${y*162}`} stroke="#738e80" fill="none" strokeWidth="1.5"/>))}
      </g>
    </g>
    {machines.map((machine,i)=><g key={machine.name}>
      <polyline className="conduit-casing" points={line(machine.route)}/>
      <polyline className="conduit" points={line(machine.route)}/>
      {ages[i]>=0&&<>
        <polyline className="conduit-live" points={line(machine.route)}/>
        {!reducedMotion&&<polyline className="conduit-packet" points={line(machine.route)} pathLength="100" strokeDashoffset={-ages[i]*108}/>}
      </>}
    </g>)}
    {machines.map(({name, position, label},i)=>{
      const [x,y]=offset(position);
      const age=ages[i];
      const spin=age>=0&&!reducedMotion?age*245:0;
      const leader=label[0]<x?label[0]+34:label[0]-34;
      return <g key={name}>
        <path className="label-leader" d={`M${label[0]} ${label[1]+6} H${leader} L${x} ${y-8}`}/>
        <g transform={`translate(${x} ${y})`} className={age>=0?'equipment on':'equipment'} data-machine={name} data-active={age>=0}>
          {age>=0&&<ellipse rx="87" ry="39" fill="url(#demo-light)" opacity={.45+(!reducedMotion?Math.max(0,1-age/.55):0)*.55}/>}
          {!reducedMotion&&age>=0&&age<.55&&
            <ellipse className="startup-ring" rx={55+age*90} ry={23+age*37} opacity={1-age/.55}/>}
          <Equipment index={i} spin={spin}/>
        </g>
        <text className="equipment-label" x={label[0]} y={label[1]} textAnchor="middle">{name}</text>
      </g>;
    })}
    <g transform="translate(400 253)" className={active?'equipment on':'equipment'}>
      {!!active&&<ellipse rx="92" ry="52" fill="url(#demo-light)" opacity={.38+surge*.62}/>}
      <Deck w={70} d={70}/>
      <Box x={-26} y={-25} z={5} w={52} d={50} h={15} kind="iron"/>
      <Box x={-21} y={-20} z={20} w={42} d={40} h={4} kind="hub-cap"/>
      <path d="m-3 -33 -7 10 8 -1 -3 9 14 -14 -9 1 4 -5z" className="hub-bolt"/>
      {[0,1,2,3,4].map(i=>{
        const [x,y]=project([-16+i*8,25,12]);
        return <circle key={i} cx={x} cy={y} r="1.8" className={i<active?'indicator':'indicator-off'}/>;
      })}
      <text className="equipment-label hub-label" x="0" y="56" textAnchor="middle">Control hub</text>
    </g>
  </svg>;
}

