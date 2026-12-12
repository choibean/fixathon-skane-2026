"""Value stack and energy record on a synthetic meter series with a known closed-hours share."""
import numpy as np
import pandas as pd
import pytest

from engine.automation import record, value


def synthetic_year():
    """2025: 100 kW weekday 05-22 (with a 08-10 bump to 150 kW), 20 kW while closed."""
    idx = pd.date_range("2025-01-01", "2026-01-01", freq="h", inclusive="left")
    closed = (idx.day_of_week >= 5) | (idx.hour >= 22) | (idx.hour < 5)
    kw = np.where(closed, 20.0, 100.0)
    kw[(~closed) & (idx.hour >= 8) & (idx.hour < 10)] = 150.0
    return pd.Series(kw, index=idx, name="kw"), closed


def test_closed_share_is_measured_exactly():
    h, closed = synthetic_year()
    expected = h[closed].sum() / h.sum()
    assert value.closed_share(h) == pytest.approx(expected, rel=1e-12)
    vs = value.value_stack("test:synthetic", "kraftringen", hourly=h)
    line = next(l for l in vs["lines"] if l["key"] == "closed_hours_waste")
    assert line["closed_share"] == pytest.approx(expected, rel=1e-12)
    assert line["tag"] == "half measured"
    assert line["mid"] == pytest.approx(expected * h.sum() * 0.25 * 0.8)


@pytest.mark.parametrize("tariff", ["kraftringen", "oresundskraft", "eon"])
def test_totals_ordered_and_fee(tariff):
    h, _ = synthetic_year()
    vs = value.value_stack("test:synthetic", tariff, hourly=h)
    t = vs["totals"]
    assert t["low"] <= t["mid"] <= t["high"]
    assert vs["our_fee"] == pytest.approx(0.30 * t["mid"])
    keys = {l["key"] for l in vs["lines"]}
    assert {"peak_fees", "subscription_follows_peak", "subscription_right_size", "cheaper_hours",
            "closed_hours_waste", "heating", "flex", "audit_and_advisor"} <= keys
    assert all(l["tag"] in ("measured", "estimate", "half measured") and l["basis"] for l in vs["lines"])
    assert 0 < vs["saving_pct_of_spend"]["mid"] < 100


def test_subscription_follows_peak_is_measured_and_positive():
    h, _ = synthetic_year()
    vs = value.value_stack("test:synthetic", "kraftringen", hourly=h)
    sub = next(l for l in vs["lines"] if l["key"] == "subscription_follows_peak")
    assert sub["tag"] == "measured" and sub["mid"] > 0
    assert sub["subscribed_kw_after"] < sub["subscribed_kw_before"]
    rs = value.value_stack("test:synthetic", "oresundskraft", hourly=h)
    right = next(l for l in rs["lines"] if l["key"] == "subscription_right_size")
    assert right["tag"] == "estimate" and right["mid"] > 0 and right["low"] == 0


def test_audit_threshold():
    h, _ = synthetic_year()
    small = value.value_stack("test:synthetic", hourly=h)
    assert small["energy_audit_obligation"] is False
    big = value.value_stack("test:synthetic", hourly=h * 40)       # ~19 GWh/yr
    assert big["energy_audit_obligation"] is True
    audit = next(l for l in big["lines"] if l["key"] == "audit_and_advisor")
    assert audit["mid"] == pytest.approx(25_000)
    assert "not yet passed" in big["energy_audit_rule"]


def test_record_has_twelve_months_and_csv():
    h, closed = synthetic_year()
    r = record.energy_record("test:synthetic", hourly=h)
    assert len(r["months"]) == 12
    assert sum(m["kwh"] for m in r["months"]) == pytest.approx(h.sum())
    assert r["closed_share"] == pytest.approx(h[closed].sum() / h.sum())
    assert r["load_groups"][0]["group"] == "whole site"
    assert "prop. 2026/27:20" in r["note"] and r["above_10_tj"] is False
    assert any(m["key"] == "subscription_follows_peak" for m in r["top_measures"])
    text = record.to_csv(r)
    assert text.count("\nmonth,") == 12 and "above 10 TJ" in text


def test_template_record_twelve_months():
    r = record.energy_record("plastics_factory")
    assert len(r["months"]) == 12
    assert {g["group"] for g in r["load_groups"]} >= {"shiftable", "fixed"}
