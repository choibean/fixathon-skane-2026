from datetime import date, datetime, timedelta

from engine.automation import timing, weather


def _forecast(start: date, temps_by_day: list[float], wind: float = 3.0) -> dict:
    hourly = []
    for k, t in enumerate(temps_by_day):
        d = start + timedelta(days=k)
        for h in range(24):
            hourly.append({"time": datetime(d.year, d.month, d.day, h, tzinfo=weather.TZ).isoformat(timespec="minutes"),
                           "temp_c": t, "wind_ms": wind, "cloud_octas": 4})
    return {"hourly": hourly}


def test_cache_loads_offline(monkeypatch):
    def no_net(*a, **k):
        raise OSError("offline")
    monkeypatch.setattr(weather.urllib.request, "urlopen", no_net)
    for loc in ("lund", "malmo"):
        fc = weather.get_forecast(loc)
        assert fc["cached"] and len(fc["hourly"]) >= 24 * 7
    fc = weather.get_forecast("lund", live=True)
    assert fc["cached"] and "live_error" in fc


def test_demo_forecast_cold_morning():
    mild = weather.demo_forecast("2026-12-09")
    cold = weather.demo_forecast("2026-12-09", cold_morning=True)
    assert len(mild["ambient"]) == 96 and len(mild["hourly_temp_c"]) == 24
    for q in range(96):
        delta = cold["ambient"][q] - mild["ambient"][q]
        assert abs(delta - (-10 if 4 <= q // 4 <= 9 else 0)) < 1e-6
    for h in range(24):
        assert abs(cold["hourly_temp_c"][h] - mild["hourly_temp_c"][h] - (-10 if 4 <= h <= 9 else 0)) < 1e-6


def test_outlook_cold_weekday_high_saturday_low():
    # 2026-12-10 is a Thursday, 2026-12-12 a Saturday
    fc = _forecast(date(2026, 12, 10), [-8, 6, -8, -8, 2, 2, 2], wind=10)
    rows = weather.outlook(fc, "kraftringen", mtd_peak_kw=250)
    assert len(rows) == 7
    assert rows[0]["weekday"] == "Thursday" and rows[0]["risk"] == "high"
    assert "pre-heat from 04:00" in rows[0]["advice"]
    assert rows[1]["risk"] == "medium"
    assert rows[2]["weekday"] == "Saturday" and rows[2]["risk"] == "low"
    assert all(r["windy"] for r in rows)


def test_billed_hours():
    sat = timing.billed_hours("kraftringen", "2026-12-12")
    assert sat["billed_hours"] == [] and len(sat["free_hours"]) == 24
    thu = timing.billed_hours("kraftringen", "2026-12-10")
    assert thu["billed_hours"] == list(range(7, 21))
    assert timing.billed_hours("kraftringen", "2026-07-08")["billed_hours"] == []   # summer
    assert timing.billed_hours("kraftringen", "2026-12-25")["billed_hours"] == []   # holiday


def test_month_strategy_relax_below_top3():
    peaks = [("2026-12-01", 200), ("2026-12-02", 240), ("2026-12-03", 220), ("2026-12-04", 180),
             ("2026-12-07", 210),
             ("2026-12-08", 150), ("2026-12-09", 260), ("2026-12-10", 212)]
    s = timing.month_strategy("kraftringen", peaks, "2026-12-08")
    assert s["top_days"] == [240, 220, 210] and s["bar_kw"] == 210
    assert "2026-12-08" in s["relax_days"]
    assert "2026-12-09" in s["protect_days"] and "2026-12-10" in s["protect_days"]
    assert {d["action"] for d in s["days"] if d["weekday"] in ("Saturday", "Sunday")} == {"free"}


def test_move_to_free_hours():
    out = timing.move_to_free_hours([{"name": "granulator", "kw": 40, "duration_h": 2, "start_hour": 17, "batch": True},
                                     {"name": "oven", "kw": 30, "duration_h": 2, "start_hour": 8}],
                                    "kraftringen", "2026-12-10")
    assert out[0]["to_hour"] == 21 and out[0]["kr_saved_month"] == 40 * 60 and "Saturday" in out[0]["text"]
    assert out[1]["to_hour"] == 5
