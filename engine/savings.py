"""Transparent estimated savings; future and unobserved billing data are assumptions."""
import numpy as np
from . import tariffs


def calculate_savings(template: dict, tariff: dict, market: dict, baseline: dict,
                      smart: dict, subscribed_kw: float, month_result: dict | None = None,
                      date: str = "2026-12-01") -> dict:
    before = np.asarray(baseline["total"], dtype=float); after = np.asarray(smart["total"], dtype=float)
    h_before = before.reshape(24, 4).mean(axis=1); h_after = after.reshape(24, 4).mean(axis=1)
    overuse_rate = float(tariff.get("overuse_per_kw_year", 0))
    over_before = max(0., float(h_before.max()) - subscribed_kw) if overuse_rate else 0.
    over_after = max(0., float(h_after.max()) - subscribed_kw) if overuse_rate else 0.
    stress = np.asarray(market["stress"], dtype=bool)
    if month_result is None:
        b = tariffs.bill(tariff, [{"date": date, "total": before.tolist(), "spot": market["spot"]}], subscribed_kw)
        s = tariffs.bill(tariff, [{"date": date, "total": after.tolist(), "spot": market["spot"]}], subscribed_kw)
        month_result = {"baseline": b, "smart": s, "simulated_weekdays": 1,
                        "assumption": "One-day billing illustration, not a full-month estimate."}
    b, s = month_result["baseline"], month_result["smart"]
    diff = lambda key: float(b.get(key, 0) - s.get(key, 0))
    peak = diff("power_fee_sek_month") + diff("subscribed_fee_sek_month") + diff("overuttag_penalty_sek_month")
    energy = diff("spot_cost_sek") + diff("grid_energy_fee_sek")
    days = max(1, int(month_result.get("simulated_weekdays", 1)))
    winter_months = len(tariff.get("winter_months", []))
    annual_power = diff("power_fee_sek_month") * winter_months
    annual_subscription = diff("subscribed_fee_sek_month") * 12
    if tariff.get("subscription_model") in ("six_month_ratchet", "annual_max"):
        # Subscription follows the site's peaks (Kraftringen: mean of the 6 highest monthly
        # peaks; Öresundskraft: subscribed kW set at the highest hour), so a peak cut that
        # repeats every month lowers the subscribed kW by the same amount.
        sub_cut_kw = max(0., float(h_before.max() - h_after.max()))
        annual_subscription = sub_cut_kw * (tariff["subscription_per_kw_month"] * 12 + tariff.get("winter_addon_per_kw_year", 0))
    annual_over = diff("overuttag_penalty_sek_month") * 12
    annual_energy = energy / days * 250
    return {
        "today": {"peak_cut_kw": float(h_before.max() - h_after.max()),
                  "peak_15min_cut_kw": float(before.max() - after.max()),
                  "overuttag_avoided_kw": over_before - over_after,
                  "overuttag_avoided_sek": (over_before - over_after) * overuse_rate / 12,
                  "grid_stress_kwh_avoided": float((before[stress].sum() - after[stress].sum()) * .25)},
        "month": {"peak_fee_saved_sek": peak, "spot_energy_saved_sek": energy,
                  "spot_saved_sek": diff("spot_cost_sek"), "grid_energy_saved_sek": diff("grid_energy_fee_sek"),
                  "total_saved_sek": peak + energy, "baseline": b, "smart": s,
                  "simulated_weekdays": days, "period_description": month_result.get("assumption", "Simulated period only")},
        "annual": {"total_saved_sek": annual_power + annual_subscription + annual_over + annual_energy,
                   "power_fee_saved_sek": annual_power, "subscription_saved_sek": annual_subscription,
                   "overuttag_saved_sek": annual_over, "energy_saved_sek": annual_energy,
                   "formula": "period power-fee difference × billed months + subscription (peak-following tariffs: hourly peak cut × kr/kW/yr) + overuse difference × 12 + energy difference / simulated weekdays × 250"},
        "assumptions": {"eur_sek": 11.0, "production_weekdays_per_year": 250,
                        "excludes": "VAT, energy tax, supplier margins, and fixed customer fees",
                        "scope": "Synthetic assets and schedules, observed prices; rolling simulation includes weekdays only, including for cold storage. The day view applies the template even on weekends. Annual projection assumes representative days and repeated monthly power reductions.",
                        "tariff_caveats": "Kalmar transfer coefficients are from 2027; Öresundskraft power/add-on tariff column is uncertain; Kraftringen ratchet is an assumption."}
    }
