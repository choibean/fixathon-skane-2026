"""Billing estimates for the explicitly declared model, SEK excluding VAT."""
from datetime import date
import numpy as np

def hourly_means(curve):
    a = np.asarray(curve,dtype=float)
    if len(a) != 96: raise ValueError('Expected exactly 96 quarter-hour values')
    return a.reshape(24,4).mean(axis=1)

def bill(tariff, days, subscribed_kw):
    if not days: raise ValueError('At least one day is required')
    months = {str(d['date'])[:7] for d in days}
    if len(months) != 1: raise ValueError('A bill covers one calendar month')
    spot_cost = grid_cost = 0.; peak = 0.; daily_peaks = []
    for day in days:
        values = np.asarray(day['total'],dtype=float); spot = np.asarray(day['spot'],dtype=float)
        if len(values)!=96 or len(spot)!=96: raise ValueError('Expected 96 values per day')
        spot_cost += float(np.dot(values,spot)*.25)
        grid_cost += float(np.dot(values,tariff['transfer_base']+tariff['transfer_spot']*spot)*.25)
        h = hourly_means(values); peak = max(peak,float(max(h)))
        dt = date.fromisoformat(str(day['date'])); lo,hi = tariff['window']
        if dt.weekday()<5 and dt.month in tariff['winter_months']:
            daily_peaks.append({'date':str(day['date']), 'peak_kw':float(max(h[lo:hi]))})
    top = sorted((x['peak_kw'] for x in daily_peaks),reverse=True)[:tariff['top_k']]
    billed = sum(top)/len(top) if top else 0.
    subscription = subscribed_kw * tariff['subscription_per_kw_month']
    # The annual winter add-on and annual overuse are shown as monthly equivalents.
    subscription += subscribed_kw * tariff.get('winter_addon_per_kw_year',0) / 12
    power = billed * tariff['power_fee']
    overuse = max(0.,peak-subscribed_kw)*tariff.get('overuse_per_kw_year',0)/12
    return {'spot_cost_sek':spot_cost,'grid_energy_fee_sek':grid_cost,'subscribed_fee_sek_month':subscription,'power_fee_sek_month':power,'overuttag_penalty_sek_month':overuse,'total_sek':spot_cost+grid_cost+subscription+power+overuse,'monthly_peak_kw':peak,'billed_power_kw':billed,'daily_peaks':daily_peaks}
