import {useEffect,useRef,useState} from 'react';
import {CircleAlert,Info} from 'lucide-react';
import {api,num} from '@/api/client';
import type {Meta,Month,Params,Result} from '@/api/client';
import TopBar from '@/components/TopBar';
import ScenarioBar from '@/components/ScenarioBar';
import LoadTimelineChart from '@/components/LoadTimelineChart';
import MachineGanttDrag from '@/components/MachineGanttDrag';
import SavingsCards from '@/components/SavingsCards';
import PeakRiskPanel from '@/components/PeakRiskPanel';
import OperatorPhone from '@/components/OperatorPhone';
import DisaggregationTab from '@/components/DisaggregationTab';
import MonthView from '@/components/MonthView';
import AutomatePanel from '@/components/AutomatePanel';
import OnboardPanel from '@/components/OnboardPanel';
import RealDataPanel from '@/components/RealDataPanel';
import {Reveal} from '@/components/motion';
import {cn} from '@/lib/utils';
import {Alert,AlertDescription,AlertTitle} from '@/components/ui/alert';
import {Button} from '@/components/ui/button';
import {Card,CardContent} from '@/components/ui/card';
import {Skeleton} from '@/components/ui/skeleton';
import {Tabs,TabsContent} from '@/components/ui/tabs';
import ResultsPanel from '@/components/ResultsPanel';
import {TooltipProvider} from '@/components/ui/tooltip';
import SignIn,{signedIn} from '@/components/SignIn';

const headings: Record<string,[string,string]> = {
  onboard:['Send us your energy bill and your machine information','Drop the meter export, the bill and your machine list. We read them, you check them, and in about 10 seconds you see your peaks, your bill, what we would catch and tomorrow\'s tasks.'],
  results:['Your savings','Everything included from day one: peak fees, subscription, cheaper hours, waste while closed, heating, flex. Built from your own meter, bill and machine list.'],
  automate:['Tomorrow\'s plan for your operator','We forecast tomorrow\'s peak, plan the whole site within the owner\'s rules, and send the operator a short task list. The meter shows next day what was followed.'],
  real:['Real companies, Swedish tariffs.','Backtest on open meter data: would we have caught the monthly peaks, and what are they worth?'],
  optimizer:['Make every kilowatt count.','Turn flexibility into a practical plan for your facility.'],
  nilm:['Understand your load.','See the machines behind a single meter reading.'],
  month:['See the bigger picture.','How the plan adds up across the billing month.'],
};

const initial:Params={template_id:'plastics_factory',tariff_id:'kraftringen',date:'2026-12-01',subscribed_kw:220,mtd_top_peaks:[],overrides:{},lang:'en',use_llm:false};
export default function App(){const [authed,setAuthed]=useState(signedIn());const [meta,setMeta]=useState<Meta>();const [params,setParams]=useState(initial);const [result,setResult]=useState<Result>();const [month,setMonth]=useState<Month>();const [tab,setTabState]=useState(()=>{const h=window.location.hash.slice(1);return ['onboard','automate','results'].includes(h)?h:'onboard'});const setTab=(t:string)=>{setTabState(t);history.replaceState(null,'','#'+t)};useEffect(()=>{const f=()=>{const h=window.location.hash.slice(1);if(['onboard','automate','real','results'].includes(h))setTabState(h)};window.addEventListener('hashchange',f);return()=>window.removeEventListener('hashchange',f)},[]);const [busy,setBusy]=useState(false);const [error,setError]=useState('');const seq=useRef(0);useEffect(()=>{api.meta().then(m=>{setMeta(m);setParams(p=>({...p,template_id:m.templates[0]?.id??p.template_id,tariff_id:m.tariffs[0]?.id??p.tariff_id,date:m.dates[0]??p.date,subscribed_kw:m.templates[0]?.default_subscribed_kw??p.subscribed_kw}))}).catch(e=>setError(e.message))},[]);
async function optimize(p:Params){const id=++seq.current;setBusy(true);setError('');try{const r=await api.optimize(p);if(id===seq.current)setResult(r)}catch(e){if(id===seq.current)setError(e instanceof Error?e.message:String(e))}finally{if(id===seq.current)setBusy(false)}}
useEffect(()=>{if(!meta)return;const timer=setTimeout(()=>void optimize(params),250);return()=>clearTimeout(timer)},[meta,params.template_id,params.tariff_id,params.date,params.subscribed_kw]);
async function drag(id:string,slot:number){if(!result)return;const p={...params,overrides:{...params.overrides,[id]:slot}};setParams(p);const requestId=++seq.current;setBusy(true);setError('');try{const r=await api.evaluate(p,result.smart);if(requestId===seq.current)setResult(r)}catch(e){if(requestId===seq.current)setError(e instanceof Error?e.message:String(e))}finally{if(requestId===seq.current)setBusy(false)}}
function reset(){const p={...params,overrides:{}};setParams(p);void optimize(p)}
useEffect(()=>{if(tab!=='month')return;let active=true;setMonth(undefined);api.month({template_id:params.template_id,tariff_id:params.tariff_id,subscribed_kw:params.subscribed_kw}).then(r=>{if(active)setMonth(r)}).catch(e=>{if(active)setError(e.message)});return()=>{active=false}},[tab,params.template_id,params.tariff_id,params.subscribed_kw]);
if(!authed)return <SignIn onDone={()=>{setAuthed(true);setTabState('onboard');history.replaceState(null,'','#onboard')}}/>;
if(!meta)return (
  <main className="mx-auto max-w-7xl space-y-6 px-4 py-12 sm:px-8">
    <div className="space-y-2" role="status">
      <h1 className="text-3xl font-semibold tracking-tight">Preparing your energy workspace</h1>
      <p className={error?'text-destructive':'text-muted-foreground'}>{error||'Loading facility and tariff data…'}</p>
    </div>
    {!error&&<><Skeleton className="h-28 rounded-xl"/><Skeleton className="h-96 rounded-xl"/></>}
  </main>
);
const template=meta.templates.find(t=>t.id===params.template_id);
const assets=result?.smart.assets??template?.assets??[];
const defaults=template?.default_submeters??[];
const [title,subtitle]=headings[tab];
return (
  <TooltipProvider>
    <Tabs value={tab} onValueChange={setTab} className="min-h-screen gap-0">
      <TopBar tab={tab}/>
      <main className="mx-auto w-full max-w-7xl flex-1 space-y-6 px-4 py-8 sm:px-8 md:py-12">
        <div key={tab} className="max-w-3xl space-y-3 py-2 animate-in fade-in slide-in-from-bottom-2 duration-500 md:py-4">
          {(tab==='optimizer'||tab==='nilm'||tab==='month')&&<p className="text-sm font-semibold text-primary tabular-nums">{params.date} · SE4</p>}
          <h1 className="text-3xl font-semibold tracking-tight text-balance sm:text-4xl md:text-5xl md:leading-[1.1]">{title}</h1>
          <p className="text-base leading-7 text-muted-foreground text-pretty sm:text-lg">{subtitle}</p>
        </div>
        <TabsContent value="onboard"><OnboardPanel /></TabsContent>
          <TabsContent value="automate"><AutomatePanel/></TabsContent>
          <TabsContent value="results"><ResultsPanel/></TabsContent>
        <TabsContent value="real"><RealDataPanel/></TabsContent>
        {(tab==='optimizer'||tab==='nilm'||tab==='month')&&<div className="animate-in fade-in slide-in-from-bottom-3 fill-mode-backwards delay-100 duration-500"><ScenarioBar meta={meta} params={params} busy={busy} onOptimize={()=>void optimize(params)} onChange={p=>{
          if(p.template_id&&p.template_id!==params.template_id){seq.current++;setResult(undefined)}
          setParams(old=>({...old,...p}));
        }}/></div>}
        {error&&(
          <Alert variant="destructive" className="animate-in fade-in slide-in-from-top-2">
            <CircleAlert/>
            <AlertTitle>{error}</AlertTitle>
            <AlertDescription><Button variant="outline" size="sm" onClick={()=>setError('')}>Dismiss</Button></AlertDescription>
          </Alert>
        )}
        <TabsContent value="optimizer" aria-busy={busy} className={cn('space-y-6 transition-opacity duration-300',busy&&result&&'opacity-60')}>
          {result?.solver?.optimal===false&&(
            <Alert variant="warning" className="animate-in fade-in slide-in-from-top-2">
              <Info/>
              <AlertDescription>The solver returned a feasible schedule but did not prove it optimal{result.solver.mip_gap!=null?` (gap ${num(result.solver.mip_gap*100,1)}%)`:''}.</AlertDescription>
            </Alert>
          )}
          {result?(
            <>
              <SavingsCards savings={result.savings}/>
              <Reveal delay={250}><LoadTimelineChart result={result} subscribed={params.subscribed_kw} floor={result.mtd_floor_kw??0} tariff={params.tariff_id}/></Reveal>
              <Reveal><MachineGanttDrag baseline={result.baseline} schedule={result.smart} overrides={params.overrides} violations={result.violations??[]} busy={busy} onDrag={drag} onReset={reset} onOptimize={()=>void optimize(params)}/></Reveal>
              <div className="grid gap-6 lg:grid-cols-2">
                <Reveal><PeakRiskPanel baseline={result.risk?.baseline} smart={result.risk?.smart}/></Reveal>
                <Reveal delay={120}><OperatorPhone messages={result.operator_plan}/></Reveal>
              </div>
            </>
          ):busy?(
            <div role="status" aria-label="Calculating your schedule" className="space-y-6"><Skeleton className="h-32 rounded-xl"/><Skeleton className="h-96 rounded-xl"/></div>
          ):(
            <Card><CardContent className="py-12 text-center text-muted-foreground">No schedule available.</CardContent></Card>
          )}
        </TabsContent>
        <TabsContent value="nilm"><DisaggregationTab template={params.template_id} date={params.date} assets={assets} defaults={defaults}/></TabsContent>
        <TabsContent value="month"><MonthView month={month}/></TabsContent>
      </main>
      <footer className="border-t px-4 py-8 text-center text-xs text-muted-foreground">Peakwise · Built for Fixathon Skåne 2026 · Simulated assets, real SE4 market data</footer>
    </Tabs>
  </TooltipProvider>
);
}
