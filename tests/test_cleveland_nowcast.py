"""The Cleveland Fed's daily inflation nowcasts (draw-1208223629)."""

import io
import json
from datetime import timedelta

import pytest

from open_familyoffice.data.macro import cleveland_nowcast as n
from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.fetchers import BACKFILL
from open_familyoffice.store.store import Bar


def _chart(month, days, **measures):
    """One month's chart. A day of None is a release's mark, which has no value."""
    axis = [{"label": d} if d else {"label": "CPI Feb", "vline": "true"} for d in days]
    return {
        "chart": {"subcaption": month},
        "categories": [{"category": axis}],
        "dataset": [{"seriesname": n.MEASURES[k.replace("_", "-")],
                     "data": [{"value": v} for v in values]} for k, values in measures.items()],
    }  # fmt: skip


def test_bars_join_the_two_months_that_are_forecast_on_one_day():
    charts = [
        _chart("2025-3", ["03/31", None, "04/01", "04/02"], CPI=["0.02", "0.03", ""]),
        _chart("2025-4", ["04/01", "04/02"], CPI=["0.31", "0.33"]),
    ]
    assert n.bars(charts, "CPI Inflation") == [
        Bar("2025-03-31T00:00:00+00:00", {"value": 0.02}),
        Bar("2025-04-01T00:00:00+00:00", {"prior": 0.03, "value": 0.31}),
        Bar("2025-04-02T00:00:00+00:00", {"value": 0.33}),
    ]


def test_bars_put_an_axis_day_before_the_forecast_month_in_the_next_year():
    charts = [
        _chart("2026-1", ["01/02"], CPI=["0.4"]),
        _chart("2025-12", ["12/31", "01/02"], CPI=["0.1", "0.2"]),
    ]
    assert n.bars(charts, "CPI Inflation") == [
        Bar("2025-12-31T00:00:00+00:00", {"value": 0.1}),
        Bar("2026-01-02T00:00:00+00:00", {"prior": 0.2, "value": 0.4}),
    ]


def test_bars_leave_out_a_month_forecast_two_months_later_and_a_day_with_no_value():
    charts = [
        _chart("2025-10", ["11/28", "12/01"], CPI=["0.18", "0.18"]),
        _chart("2025-12", ["12/01"], CPI=["0.3"]),
    ]
    # 28 November has October's nowcast but none of its own month, so it has no bar.
    assert n.bars(charts, "CPI Inflation") == [Bar("2025-12-01T00:00:00+00:00", {"value": 0.3})]


def test_bars_go_on_after_a_day_with_no_value():
    chart = _chart("2025-3", ["03/03", "03/04"], CPI=["", "0.1"])
    assert n.bars([chart], "CPI Inflation") == [Bar("2025-03-04T00:00:00+00:00", {"value": 0.1})]


def test_bars_refuse_a_chart_that_does_not_line_up_or_a_value_that_is_not_finite():
    with pytest.raises(ValueError, match="zip"):
        n.bars([_chart("2025-3", ["03/03", "03/04"], CPI=["0.1"])], "CPI Inflation")
    with pytest.raises(ValueError, match=r"^CPI Inflation: nan on 03/03 for 2025-3$"):
        n.bars([_chart("2025-3", ["03/03"], CPI=["nan"])], "CPI Inflation")


def test_fetch_reads_the_measure_of_its_symbol(monkeypatch):
    asked = []

    def urlopen(request, timeout):
        asked.append((request.full_url, request.get_header("User-agent"), timeout))
        chart = _chart("2025-3", ["03/03"], CPI=["0.1"], CORE_CPI=["0.2"])
        return io.BytesIO(json.dumps([chart]).encode())

    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    day = "2025-03-03T00:00:00+00:00"
    assert n.fetch("CPI", "daily", None) == [Bar(day, {"value": 0.1})]
    assert n.fetch("CORE-CPI", "daily", day) == [Bar(day, {"value": 0.2})]
    assert asked == [(n.URL, web.AGENT, 120)] * 2


def test_fetch_caps_the_reply_and_names_the_dataset(monkeypatch):
    monkeypatch.setattr("urllib.request.urlopen", lambda request, timeout: io.BytesIO(b"[]   "))
    monkeypatch.setattr("open_familyoffice.data.markets.web.MAX_BYTES", 4)
    with pytest.raises(ValueError, match="^cleveland-fed-nowcast: the reply is over 4 bytes$"):
        n.fetch("CPI", "daily", None)


def test_fetch_refuses_another_symbol():
    with pytest.raises(
        ValueError, match="^PPI: the measure must be one of CPI, CORE-CPI, PCE, CORE-PCE$"
    ):
        n.fetch("PPI", "daily", None)


def test_a_back_filled_day_counts_as_known_from_the_next_day():
    assert BACKFILL[n.DATASET] == timedelta(days=1)
