import {useEffect, useState} from 'react';
import {ArrowDown, ArrowRight, Clock3, Moon, TrendingUp} from 'lucide-react';
import {DemoHeader} from './DemoPlayer';
import './factory-demo.css';
import './problem-page.css';

// Five factory summaries from problem.md. Bill values come from the tariff model.
const plants = [
  {id:'A',peak:1252,average:513,bill:5.35,charge:1.59,share:30,offHours:39},
  {id:'B',peak:523,average:170,bill:2.03,charge:.67,share:33,offHours:21},
  {id:'C',peak:391,average:67,bill:.98,charge:.45,share:46,offHours:21},
  {id:'D',peak:369,average:171,bill:1.81,charge:.49,share:27,offHours:29},
  {id:'E',peak:169,average:60,bill:.66,charge:.22,share:33,offHours:43},
];
const months=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const formatNumber=new Intl.NumberFormat('en-GB');

function PeakCalendar() {
  return <figure className="problem-calendar" aria-labelledby="problem-calendar-title">
    <figcaption className="problem-calendar-heading">
      <span id="problem-calendar-title">The 12 intervals that count</span>
      <span>One per month</span>
    </figcaption>
    <div className="problem-month-grid" aria-hidden="true">
      {months.map(month=><div className="problem-month" key={month}>
        <span>{month}</span>
        <span className="problem-month-time"><i/>15 min</span>
      </div>)}
    </div>
    <div className="problem-calendar-total">
      <span>12 monthly peaks <b>×</b> 15 minutes</span>
      <strong>3 hours</strong>
    </div>
  </figure>;
}

function FactoryComparison() {
  const [selected,setSelected]=useState(0);
  const plant=plants[selected];
  const loadFactor=Math.round(plant.average/plant.peak*100);
  return <section className="problem-comparison" id="factory-comparison" aria-labelledby="comparison-title">
    <div className="problem-section-heading">
      <div>
        <h2 id="comparison-title">What the peak costs</h2>
        <p>Compare five factories under the same modeled tariff.</p>
      </div>
      <div className="problem-plant-picker" role="group" aria-label="Compare factories">
        {plants.map(({id},index)=><button type="button" aria-label={`Plant ${id}`}
          aria-pressed={selected===index} key={id} onClick={()=>setSelected(index)}>{id}</button>)}
      </div>
    </div>
    <div className="problem-ledger" aria-live="polite">
      <div className="problem-ledger-bill">
        <p className="problem-label">Plant {plant.id} <span>·</span> Annual peak charges</p>
        <strong className="problem-charge">{plant.charge.toFixed(2)} <small>MSEK</small></strong>
        <p>of a {plant.bill.toFixed(2)} MSEK modeled electricity bill</p>
        <div className="problem-bill-bar" aria-hidden="true"><span style={{width:`${plant.share}%`}}/></div>
        <div className="problem-bill-key">
          <span><i/> Peak charges <b>{plant.share}%</b></span>
          <span>Other modeled costs</span>
        </div>
      </div>
      <div className="problem-ledger-load">
        <p className="problem-label">Plant {plant.id} <span>·</span> Measured demand</p>
        <div className="problem-load-row">
          <span>Highest 15 minutes</span><strong>{formatNumber.format(plant.peak)} kW</strong>
        </div>
        <div className="problem-load-bar peak" aria-hidden="true"><span/></div>
        <div className="problem-load-row">
          <span>Yearly average</span><strong>{formatNumber.format(plant.average)} kW</strong>
        </div>
        <div className="problem-load-bar" aria-hidden="true"><span style={{width:`${loadFactor}%`}}/></div>
        <p>Average demand was <strong>{loadFactor}%</strong> of the plant’s peak.</p>
      </div>
    </div>
  </section>;
}

function Evidence() {
  return <section className="problem-evidence" aria-labelledby="evidence-title">
    <h2 id="evidence-title">When electricity gets expensive</h2>
    <div className="problem-cards">
      <article className="problem-card">
        <div className="problem-card-icon"><Clock3 size={19} aria-hidden="true"/></div>
        <h3>Peaks cluster at startup</h3>
        <p className="problem-card-number">12 <small>of 12</small></p>
        <div className="problem-peak-dots" aria-hidden="true">{months.map(month=><span key={month}/>)}</div>
        <p>Every monthly peak at Plant C fell between 05:00 and 11:00.</p>
        <a href="/factory-demo">See the startup demo <ArrowRight size={15} aria-hidden="true"/></a>
      </article>
      <article className="problem-card">
        <div className="problem-card-icon"><Moon size={18} aria-hidden="true"/></div>
        <h3>Power use continues after hours</h3>
        <p className="problem-card-number">21–43<small>%</small></p>
        <div className="problem-off-hours">
          {plants.map(({id,offHours})=><div key={id}>
            <span aria-label={`Plant ${id}`}>{id}</span>
            <i aria-hidden="true"><span style={{width:`${offHours}%`}}/></i>
            <strong>{offHours}%</strong>
          </div>)}
        </div>
        <p>That’s the share of electricity used on weekends, before 05:00, or after 22:00.</p>
        <a href="/air-leakage-demo">See the air leakage demo <ArrowRight size={15} aria-hidden="true"/></a>
      </article>
      <article className="problem-card">
        <div className="problem-card-icon"><TrendingUp size={19} aria-hidden="true"/></div>
        <h3>Prices move within the day</h3>
        <p className="problem-card-number">186 <small>days</small></p>
        <div className="problem-price-range" role="img" aria-label="In 2025, the spot price ranged from minus 0.28 to 5.71 Swedish kronor per kilowatt-hour">
          <div className="problem-price-track" aria-hidden="true"><i/></div>
          <div aria-hidden="true"><span>−0.28</span><span>5.71 SEK/kWh</span></div>
        </div>
        <p>Southern Sweden’s spot price moved more than 1 SEK/kWh within the day on 186 days in 2025.</p>
      </article>
    </div>
  </section>;
}

export default function ProblemPage() {
  useEffect(()=>{document.title='The problem · Peakwise'},[]);
  return <div className="demo-page problem-page">
    <DemoHeader otherDemo={{href:'/factory-demo',title:'Factory startup'}}/>
    <main className="problem-main">
      <section className="problem-hero" aria-labelledby="problem-title">
        <div className="problem-intro">
          <p className="problem-label">The problem</p>
          <h1 id="problem-title"><em>Three hours</em> shape a year’s power bill.</h1>
          <p className="problem-lead">In this billing model, each month’s highest 15-minute demand sets its peak charge. Across five factories, peak charges make up <strong>27–46%</strong> of the annual bill.</p>
          <a className="problem-jump" href="#factory-comparison">Compare the five factories <ArrowDown size={16} aria-hidden="true"/></a>
        </div>
        <PeakCalendar/>
      </section>
      <FactoryComparison/>
      <Evidence/>
      <footer className="problem-method">
        <h2>Behind the numbers</h2>
        <p>We replayed measured 15-minute demand from five anonymous German factories against 2025 spot prices in southern Sweden (SE4). Bill estimates use a modeled peak tariff of 116 SEK/kW per month.</p>
        <div><a href="https://zenodo.org/records/3899018">KIT factory load data</a><a href="https://api.energy-charts.info/">Energy-Charts spot data</a></div>
      </footer>
    </main>
  </div>;
}

