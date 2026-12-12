from datetime import date

import numpy as np
import pandas as pd
import pytest

from engine.automation import meter_data, predict


def synthetic(days=150, seed=1):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2025-09-01", periods=days * 24, freq="h")
    hour, wd = idx.hour.to_numpy(), idx.dayofweek.to_numpy()
    base = 40 + 60 * ((hour >= 7) & (hour < 16) & (wd < 5))
    temp = np.repeat(rng.normal(5, 5, days), 24)
    kw = base + 0.8 * np.clip(10 - temp, 0, None) + rng.normal(0, 4, len(idx))
    return pd.DataFrame({"kw": kw, "temp_c": temp}, index=idx)


def test_easter_and_holidays():
    assert predict._easter(2026) == date(2026, 4, 5)
    se = predict.holidays(2026, "SE")
    assert date(2026, 6, 19) in se and date(2026, 12, 24) in se   # midsummer eve, christmas eve


def test_features_use_only_data_before_cutoff():
    df = synthetic(60)
    g = predict.Grid.from_frame(df, "SE")
    d = 40
    before = predict.features(g, d)
    g.kw[d, :] = 9999           # tomorrow itself
    g.kw[d - 1, predict.CUTOFF_HOUR:] = 9999   # the evening before, after 17:00
    after = predict.features(g, d)
    pd.testing.assert_frame_equal(before, after)


def test_forecast_tomorrow_shape_and_order():
    df = synthetic(120)
    fc = predict.forecast_tomorrow(df, date(2025, 12, 20), model="gbm", country="SE", temp_forecast_c=-10)
    assert len(fc["p50"]) == 24 and 0 <= fc["p_day"] <= 1
    assert all(a <= b <= c for a, b, c in zip(fc["p10"], fc["p50"], fc["p90"]))
    assert 7 <= fc["peak_hour"] < 16


def test_backtest_output_shape():
    r = predict.backtest_site(synthetic(150), "SE", months=2, min_train_days=60)
    for m in ("naive", "gbm"):
        assert r[m]["months"] == 2
        assert set(r[m]["sweep"]) == {str(t) for t in predict.SWEEP}
        assert 0 <= r[m]["caught"] <= 2 and r[m]["daily_peak_mape_pct"] < 50
    assert r["gbm"]["daily_peak_mae_kw"] < r["naive"]["daily_peak_mae_kw"] * 1.5


def test_csv_source_swedish_and_international(tmp_path):
    (tmp_path / "a.csv").write_text("Tid;Anläggning;Förbrukning\n2026-01-05 00:00;s1;10,5\n2026-01-05 00:15;s1;11,5\n"
                                    "2026-01-05 00:30;s1;12\n2026-01-05 00:45;s1;12\n", encoding="utf-8")
    (tmp_path / "b.csv").write_text("timestamp,site_id,kwh,temp_c\n2026-01-05T00:00:00+01:00,s2,50,-3\n"
                                    "2026-01-05T01:00:00+01:00,s2,60,-4\n")
    src = meter_data.CsvSource(folder=tmp_path)
    assert src.sites() == ["s1", "s2"]
    s1 = src.load("s1")
    assert s1["kw"].iloc[0] == pytest.approx((10.5 + 11.5 + 12 + 12))   # 4 quarter-hours of kWh -> mean kW
    s2 = src.load("s2")
    assert list(s2["kw"]) == [50, 60] and s2["temp_c"].iloc[1] == -4
