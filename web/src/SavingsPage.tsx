import {useEffect, useState} from 'react';
import {ArrowDown, ArrowRight, ArrowUpRight, CalendarDays, Gauge, ReceiptText, Wind, Zap} from 'lucide-react';
import {DemoHeader} from './DemoPlayer';
import './factory-demo.css';
import './problem-page.css';
import './savings-page.css';

// Rounded backtest results from problem.md, with pricing from the concluding remarks.
const factories = [
  {id:'A', description:'Large factory', savings:231_000, mornings:73},
  {id:'B', description:'Two shifts', savings:99_000, mornings:113},
  {id:'C', description:'High peak load', savings:66_000, mornings:68},
  {id:'D', description:'Steady load', savings:71_000, mornings:146},
  {id:'E', description:'Small workshop', savings:37_000, mornings:90},
];
const peakwiseShare=20;
const factoryShare=100-peakwiseShare;
const broaderSaving=250_000;
const largestSaving=Math.max(...factories.map(factory=>factory.savings));
const peakSaving=141_000;
const format=new Intl.NumberFormat('en-GB');
const sek=(amount:number)=>`${format.format(amount)} SEK`;
const shareOf=(saving:number, percent:number)=>saving*percent/100;

function SavingsHero() {
  const plantSaving=factories[0].savings;
  return <section className="problem-hero savings-hero" aria-labelledby="savings-title">
    <div className="problem-intro">
      <p className="problem-label">The business case</p>
      <h1 id="savings-title"><em>Lower bills.</em> More operating profit.</h1>
      <p className="problem-lead">Peakwise helps factories lower demand peaks, shift work to cheaper hours and find avoidable energy use. You keep <strong>{factoryShare}% of every saving verified on your invoice.</strong></p>
      <a className="problem-jump" href="#factory-savings">Compare the five factories <ArrowDown size={16} aria-hidden="true"/></a>
    </div>
    <figure className="problem-calendar savings-hero-ledger">
      <figcaption className="problem-calendar-heading">
        <span>Plant A · Start-list backtest</span>
        <span>Annual savings before fees</span>
      </figcaption>
      <div className="savings-hero-number">{format.format(plantSaving)} <small>SEK / year</small></div>
      <div className="savings-stack" aria-hidden="true">
        <span style={{flex:peakSaving}}/><span style={{flex:plantSaving-peakSaving}}/>
      </div>
      <div className="savings-stack-key">
        <div><span><i/> Lower peak charges</span><strong>{sek(peakSaving)}</strong></div>
        <div><span><i/> Cheaper hours</span><strong>{sek(plantSaving-peakSaving)}</strong></div>
      </div>
      <p>Plant A would keep <strong>{sek(shareOf(plantSaving,factoryShare))} a year</strong> at the {peakwiseShare}% fee.</p>
    </figure>
  </section>;
}

function FactorySavings() {
  const [selected,setSelected]=useState(0);
  const factory=factories[selected];
  const fee=shareOf(factory.savings,peakwiseShare);
  const net=factory.savings-fee;

  return <section className="problem-comparison" id="factory-savings" aria-labelledby="factory-savings-title">
    <div className="problem-section-heading">
      <div>
        <h2 id="factory-savings-title">What each factory could save</h2>
        <p>Annual savings from the start list in a replay of five measured factory load profiles. Select a plant to see what it could keep.</p>
      </div>
    </div>
    <div className="problem-ledger savings-compare">
      <div className="savings-rows" role="group" aria-label="Select a factory">
        {factories.map(({id,savings},index)=><button type="button" className="savings-row" key={id}
          aria-pressed={selected===index}
          aria-label={`Plant ${id}, ${sek(savings)} estimated annual savings before fees`}
          onClick={()=>setSelected(index)}>
          <span>Plant {id}</span>
          <span className="savings-row-track" aria-hidden="true"><i style={{width:`${savings/largestSaving*100}%`}}/></span>
          <strong>{format.format(savings/1_000)}k</strong>
        </button>)}
      </div>
      <div className="savings-detail" aria-live="polite" aria-atomic="true">
        <p className="problem-label">Plant {factory.id} · {factory.description}</p>
        <div className="savings-detail-total">{format.format(net)} <small>SEK</small></div>
        <p className="savings-detail-caption">Annual savings kept by the factory</p>
        <dl className="savings-receipt">
          <div><dt>Modeled gross savings</dt><dd>{sek(factory.savings)}</dd></div>
          <div><dt>Peakwise share ({peakwiseShare}%)</dt><dd>−{sek(fee)}</dd></div>
        </dl>
        <p className="savings-effort"><CalendarDays size={15} aria-hidden="true"/> {factory.mornings} mornings to act per year</p>
      </div>
    </div>
  </section>;
}

function BusinessValue() {
  const [margin,setMargin]=useState(5);
  const expenseSaving=100_000;
  const equivalentSales=Math.round(expenseSaving*100/margin);

  return <section className="problem-evidence savings-value" aria-labelledby="business-value-title">
    <h2 id="business-value-title">What it’s worth to the business</h2>
    <div className="savings-value-grid">
      <article className="problem-card savings-equation">
        <div className="problem-card-icon"><ArrowUpRight size={19} aria-hidden="true"/></div>
        <h3>The same profit as more sales</h3>
        <div className="savings-equation-numbers" aria-live="polite" aria-atomic="true">
          <div><strong>{format.format(expenseSaving)}</strong><span>SEK in net cost savings</span></div>
          <span aria-hidden="true">=</span>
          <div><strong>{format.format(equivalentSales)}</strong><span>SEK in equivalent new sales</span></div>
        </div>
        <label className="savings-margin">
          <span>Operating margin (EBIT) <strong>{margin}%</strong></span>
          <input type="range" min="2" max="15" step="1" value={margin}
            aria-valuetext={`${margin} percent`} onChange={event=>setMargin(Number(event.target.value))}/>
        </label>
        <p>At a {margin}% operating margin, this is the extra revenue needed to generate the same operating profit as 100,000 SEK in net savings.</p>
      </article>
      <article className="problem-card savings-opportunity">
        <div className="problem-card-icon"><Gauge size={19} aria-hidden="true"/></div>
        <h3>Beyond the start list</h3>
        <p className="problem-card-number">9–11<small>%</small></p>
        <p>Potential reduction in the electricity bill from a broader set of measures, including scheduling, idle loads, compressed air and equipment upgrades.</p>
        <p className="savings-ebit">A modeled 500 kW plant saves around <strong>{sek(broaderSaving)} a year</strong> across these measures and keeps around <strong>{sek(shareOf(broaderSaving,factoryShare))}</strong> after the fee.</p>
      </article>
    </div>
  </section>;
}

function Takeaways() {
  const sectors=[
    {name:'Heat treatment',small:'12.5%',large:'11%'},
    {name:'Industrial laundry',small:'10%',large:'9%'},
    {name:'Injection moulding',small:'8%',large:'7%'},
  ];

  return <section className="problem-evidence savings-takeaways" aria-labelledby="takeaways-title">
    <h2 id="takeaways-title">From meter data to verified savings</h2>
    <div className="savings-value-grid">
      <article className="problem-card">
        <div className="problem-card-icon"><ReceiptText size={19} aria-hidden="true"/></div>
        <h3>No savings, no fee</h3>
        <div className="savings-customer-split" aria-label="The factory keeps 80 percent and Peakwise receives 20 percent">
          <div className="savings-stack" aria-hidden="true">
            <span style={{flex:factoryShare}}/><span style={{flex:peakwiseShare}}/>
          </div>
          <div className="savings-stack-key">
            <div><span><i/> Factory keeps</span><strong>{factoryShare}%</strong></div>
            <div><span><i/> Peakwise receives</span><strong>{peakwiseShare}%</strong></div>
          </div>
        </div>
        <p>Start with a replay of the last 12 months. Peakwise then sends an evening start list. Operators decide which changes to make, and savings are checked against the invoice.</p>
        <p><strong>0 SEK upfront.</strong> Getting started requires no new hardware. Setup uses existing meter and invoice data and takes about an hour in the onboarding model. Peakwise works without access to machine controls.</p>
      </article>
      <article className="problem-card">
        <div className="problem-card-icon"><ArrowUpRight size={19} aria-hidden="true"/></div>
        <h3>Operating profit after the fee</h3>
        <table className="savings-sector-table">
          <thead><tr><th scope="col">Sector</th><th scope="col">500 kW</th><th scope="col">1,000 kW</th></tr></thead>
          <tbody>{sectors.map(sector=><tr key={sector.name}>
            <th scope="row">{sector.name}</th><td>+{sector.small}</td><td>+{sector.large}</td>
          </tr>)}</tbody>
        </table>
        <p>Modeled EBIT uplift after Peakwise’s share, using sector margins and the broader set of savings measures.</p>
      </article>
    </div>
  </section>;
}

function WiderImpact() {
  return <section className="problem-evidence savings-impact" aria-labelledby="impact-title">
    <h2 id="impact-title">Less strain on the grid, less waste at the plant</h2>
    <div className="savings-value-grid">
      <article className="problem-card">
        <div className="problem-card-icon"><Zap size={19} aria-hidden="true"/></div>
        <h3>Shift demand away from peaks</h3>
        <p className="problem-card-number">8–12<small>%</small></p>
        <p>Lower average monthly peaks in the five factory backtests. Plant A’s start list called for changes on about six mornings a month.</p>
        <p>Shifting loads can also lower energy costs. In SE4, the spot price swung by more than 1 SEK/kWh within the day on 186 days in 2025.</p>
      </article>
      <article className="problem-card">
        <div className="problem-card-icon"><Wind size={19} aria-hidden="true"/></div>
        <h3>Cut electricity use</h3>
        <p className="problem-card-number">~100 <small>MWh / year</small></p>
        <p>Electricity that a modeled mid-sized laundry could avoid using, about 7% of its annual consumption. The opportunities include idle loads, air leaks and equipment upgrades.</p>
        <p>The same data can help grid operators identify flexible demand, equipment partners qualify upgrades, and auditors map energy use.</p>
      </article>
    </div>
    <figure className="problem-calendar savings-scenario">
      <figcaption className="problem-calendar-heading">
        <span>If 20% of the qualified EU market adopted Peakwise</span>
        <span>Scenario · 1,600–3,000 factories</span>
      </figcaption>
      <div className="savings-scenario-metrics">
        <div><strong>€23–44M</strong><span>Annual savings kept by factories</span></div>
        <div><strong>80–120 MW</strong><span>Modeled peak demand reduction</span></div>
        <div><strong>160–300 GWh</strong><span>Electricity avoided per year</span></div>
      </div>
      <p>The scenario assumes €29–55M in annual gross savings, with €6–11M going to Peakwise if those savings are verified.</p>
    </figure>
    <details className="savings-capacity">
      <summary>What would 1.1 GW of peak reduction take?</summary>
      <p>At an illustrative 40–50 kW per site, roughly 22,000–28,000 factories would need to reduce demand at the same time. This is a wider-market scenario for peak power capacity. Annual electricity savings are measured separately in GWh.</p>
    </details>
  </section>;
}

export default function SavingsPage() {
  useEffect(()=>{document.title='Potential savings · Peakwise'},[]);

  return <div className="demo-page problem-page savings-page">
    <DemoHeader/>
    <main className="problem-main">
      <SavingsHero/>
      <FactorySavings/>
      <BusinessValue/>
      <Takeaways/>
      <WiderImpact/>
      <section className="savings-actions" aria-label="How the savings happen">
        <div>
          <h2>How the savings happen</h2>
          <p>Peakwise gives operators a start list and flags avoidable use. Operators decide what to change.</p>
          <p>In the Plant A model, following 80% of start-list recommendations retained 79% of the savings.</p>
        </div>
        <div className="savings-action-links">
          <a href="/factory-demo"><CalendarDays size={17} aria-hidden="true"/> See the startup demo <ArrowRight size={16} aria-hidden="true"/></a>
          <a href="/air-leakage-demo"><Wind size={17} aria-hidden="true"/> See the air leakage demo <ArrowRight size={16} aria-hidden="true"/></a>
        </div>
      </section>
      <footer className="problem-method">
        <h2>Behind the numbers</h2>
        <p>The start-list backtest assumes full follow-through. It uses measured load from five anonymous German factories, 2025 SE4 prices and an unverified tariff assumption of 116 SEK/kW per month. In this model, the highest 15 minutes each month drive 27–46% of the annual bill. Annual figures are rounded. The sector results and market scenarios are estimates.</p>
        <div><a href="https://zenodo.org/records/3899018">KIT factory load data</a><a href="https://api.energy-charts.info/">Energy-Charts spot data</a></div>
      </footer>
    </main>
  </div>;
}

