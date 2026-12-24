"""Unit tests for the ``since(split)`` operator (#1369)."""

from __future__ import annotations

from open_familyoffice.data.markets.actions import SPLIT
from open_familyoffice.data.markets.fetchers import Bar
from open_familyoffice.rules import spec
from open_familyoffice.strategies import Data
from open_familyoffice.units import Registry, Source, Ticker


def _registry() -> Registry:
    """Build a minimal registry with one ticker for split-event tests.

    Returns:
        A registry holding a single Yahoo Finance equity ticker ``TST``.
    """
    ticker = Ticker(
        id="TST",
        name="Test Co",
        market="equities",
        venue="NASDAQ",
        regulated=True,
        currency="USD",
        sources=(Source("yahoo-finance", "TST"),),
    )
    return Registry(datasets={}, tickers={"TST": ticker}, strategies={}, portfolios={})


def test_since_split_counts_calendar_days_after_forward_split() -> None:
    """``Data.since(ticker, 'split')`` counts calendar days after forward splits only."""
    bars = [
        Bar("2026-11-17T21:00:00+00:00", {"Close": 99.0}),
        Bar("2026-11-18T21:00:00+00:00", {"Close": 100.0, SPLIT: 1.0}),  # 1:1 ignored
        Bar("2026-11-19T21:00:00+00:00", {"Close": 101.0, SPLIT: 0.5}),  # reverse split ignored
        Bar("2026-11-20T21:00:00+00:00", {"Close": 90.0, SPLIT: 1.5}),  # 3-for-2 forward split
        Bar("2026-11-23T21:00:00+00:00", {"Close": 95.0}),
        Bar("2026-11-25T21:00:00+00:00", {"Close": 96.0}),
    ]
    data = Data(registry=_registry(), series={Source("yahoo-finance", "TST"): bars})

    out = data.since("TST", spec.SPLIT)

    assert [(b.time[:10], b.values["days"]) for b in out] == [
        ("2026-11-20", 0.0),
        ("2026-11-23", 3.0),
        ("2026-11-25", 5.0),
    ]


def test_since_split_returns_empty_without_forward_splits() -> None:
    """``Data.since(ticker, 'split')`` returns an empty list when no forward split occurred."""
    bars = [
        Bar("2026-11-18T21:00:00+00:00", {"Close": 100.0}),
        Bar("2026-11-19T21:00:00+00:00", {"Close": 101.0, SPLIT: 1.0}),
    ]
    data = Data(registry=_registry(), series={Source("yahoo-finance", "TST"): bars})

    assert data.since("TST", spec.SPLIT) == []
