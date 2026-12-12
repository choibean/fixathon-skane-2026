import {lazy, StrictMode, Suspense} from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';

const path=window.location.pathname.replace(/\/$/,'');
const Page=lazy(
  path==='/factory-demo'?()=>import('./FactoryDemo'):
  path==='/air-leakage-demo'?()=>import('./AirLeakageDemo'):
  path==='/problem'?()=>import('./ProblemPage'):
  path==='/savings'?()=>import('./SavingsPage'):
  ()=>import('./App'),
);
ReactDOM.createRoot(document.getElementById('root')!).render(
  <StrictMode><Suspense fallback={null}><Page /></Suspense></StrictMode>,
);
