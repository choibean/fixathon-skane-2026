export type Asset = { id:string; name:string; flex_class:string; start_slot?:number | null; power_kw:number[] };
export type Schedule = { total_kw:number[]; assets:Asset[] };
export type Template = { id:string; name:string; default_subscribed_kw:number; default_submeters?:string[]; assets?:Asset[] };
export type Meta = { templates:Template[]; tariffs:{id:string;name:string}[]; dates:string[] };
export type Risk = { p10:number[]; p50:number[]; p90:number[]; p_new_monthly_peak:number[]; p_overuttag:number[]; risk_level?:string[]; top_contributors?:unknown[] };
export type Savings = { today:Record<string,number>; month:Record<string,number>; annual:Record<string,number>; assumptions:Record<string,unknown> };
export type Result = { baseline:Schedule; smart:Schedule; prices:number[]; stress_flags:boolean[]; risk:{baseline:Risk;smart:Risk}; savings:Savings; operator_plan:{en:string;sv:string}; violations:string[]; solver?:{optimal:boolean;mip_gap?:number}; mtd_floor_kw?:number };
export type Params = { template_id:string; tariff_id:string; date:string; subscribed_kw:number; mtd_top_peaks:number[]; overrides:Record<string,number>; lang:string; use_llm:boolean };
export type Disaggregation = { meter_kw:number[]; reconstructed_kw:number[]; residual_kw:number[]; assets:(Asset & {submetered:boolean; confidence?:number})[]; mae_kw:number; r2_score:number };
export type Month = {days:{date:string;baseline_peak_kw:number;smart_peak_kw:number}[]; baseline:Record<string,number>; smart:Record<string,number>; savings:Record<string,number>};
async function request<T>(path:string, body?:unknown):Promise<T> {
  const response = await fetch('/api/'+path, body === undefined ? undefined : {method:'POST', headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  if (!response.ok) { let detail = response.statusText; try { const error = await response.json(); detail = typeof error.detail === 'string' ? error.detail : JSON.stringify(error.detail); } catch { /* use status */ } throw new Error(detail || `HTTP ${response.status}`); }
  return response.json() as Promise<T>;
}
export const api = {
  meta:()=>request<Meta>('meta'),
  optimize:(p:Params)=>request<Result>('optimize',p),
  evaluate:(p:Params,schedule:Schedule)=>request<Result>('evaluate-overrides',{...p,schedule}),
  disaggregate:(p:{template_id:string;date:string;submetered_ids:string[];meter_kw?:number[]})=>request<Disaggregation>('disaggregate',p),
  month:(p:{template_id:string;tariff_id:string;subscribed_kw:number})=>request<Month>('simulate-month',p),
};
export const time=(slot:number)=>`${String(Math.floor(slot/4)).padStart(2,'0')}:${String((slot%4)*15).padStart(2,'0')}`;
export const num=(n:number|undefined,d=1)=>Number.isFinite(n) ? (n as number).toLocaleString('en-GB',{maximumFractionDigits:d}) : '—';
