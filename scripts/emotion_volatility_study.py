"""Run #2266's test: does the emotion in a company's news predict its next-day volatility?

The design was posted on #2266 before any emotion was read against a price. It extends #2076's
walk-forward (``scripts/gdelt_overnight_study.py``). The baseline is #2076's model: the HAR
features of ln Parkinson variance and the abnormal news count of the window. The augmented
model adds one emotion's jump in the same window (``scripts/emotion_volatility_model.py``).

- 14 per-stock trials: each of the seven emotions, in each of two news windows. The overnight
  window runs from 16:00 on t to 09:30 on t+1. The close-to-close window runs from 16:00 on
  t-1 to 16:00 on t.
- 2 index trials: the market's overnight fear, from all the universe's fear words over its
  words. One trial forecasts SPY's next-day range variance (QLIKE). The other forecasts ln
  VIXCLS at t+1 (squared error).

The 16 trials are written to the trial ledger under :data:`FAMILY` before any test runs, and
Holm's correction runs across all 16. The data is #1987's (``scripts/gdelt_volume_study.py``):
the Volume's GDELT copy, Yahoo's daily bars, and FRED's VIXCLS, in a private scratch store.
Only derived results go to ``papers/news-emotion-volatility/results.jsonl``:

    uv run python scripts/emotion_volatility_study.py
"""

from __future__ import annotations

import json
import math
import sys
import warnings
from collections.abc import Sequence
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import emotion_volatility_model as em  # noqa: E402
import gdelt_volume_model as gm  # noqa: E402
import gdelt_volume_study as gvs  # noqa: E402

from open_familyoffice.data.macro.emotions import EMOTIONS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "news-emotion-volatility" / "results.jsonl"
FAMILY = "emotion-volatility-forecast"  # the ledger's family of the 16 trials
WINDOWS = ("overnight", "close")  # the two news windows of the per-stock trials
MARKET = "fear"  # the emotion of the index trials
SPY_TRIAL, VIX_TRIAL = "market-fear-spy-qlike", "market-fear-vix-mse"


def stock_trial(emotion: str, window: str) -> str:
    """The name of one per-stock trial.

    Args:
        emotion: One of :data:`EMOTIONS`.
        window: One of :data:`WINDOWS`.

    Returns:
        The name, such as "fear-overnight-qlike".
    """
    return f"{emotion}-{window}-qlike"


TRIALS: list[dict[str, Any]] = [
    {"trial": stock_trial(e, w), "target": "ln Parkinson variance at t+1", "loss": "QLIKE",
     "baseline": "HAR + abnormal count of the window",
     "added": f"{e} jump in the {w} window"}
    for w in WINDOWS for e in EMOTIONS
] + [
    {"trial": SPY_TRIAL, "target": "SPY ln Parkinson variance at t+1", "loss": "QLIKE",
     "baseline": "HAR + the universe's abnormal overnight count",
     "added": "the universe's overnight fear jump"},
    {"trial": VIX_TRIAL, "target": "ln VIXCLS at t+1", "loss": "squared error on ln VIX",
     "baseline": "HAR on ln VIXCLS", "added": "the universe's overnight fear jump"},
]  # fmt: skip
NAMES = [t["trial"] for t in TRIALS]


def aligned(raw: Sequence[Any], window: str, fill: Any) -> list[Any]:
    """A window series, set so that index ``i`` is the window that row ``i`` reads.

    Row ``i`` of a panel forecasts ``days[i + 1]``. The overnight window ``i`` ends at the
    open of ``days[i + 1]`` (:func:`gm.overnight_windows`). So it needs no shift, and the
    last day has no window. The close-to-close window ``i`` ends at the close of
    ``days[i + 1]`` (:func:`gm.windows`). So row ``i`` reads window ``i - 1``, and the first
    day has no window.

    Args:
        raw: One value for each window.
        window: One of :data:`WINDOWS`.
        fill: The value of the day with no window.

    Returns:
        One value for each trading day.
    """
    return [*raw, fill] if window == "overnight" else [fill, *raw]


def spans(days: Sequence[date], window: str) -> list[tuple[datetime, datetime]]:
    """The news windows of one kind.

    Args:
        days: The trading days.
        window: One of :data:`WINDOWS`.

    Returns:
        The windows, as :func:`gm.overnight_windows` or :func:`gm.windows` gives them.
    """
    return gm.overnight_windows(days) if window == "overnight" else gm.windows(days)


def stock_panel(tickers: Sequence[gvs.Ticker], jumps: dict[str, list[float]]) -> gvs.Panel:
    """The rows of one per-stock trial, with the abnormal count in the baseline.

    Args:
        tickers: The tickers, each with the counts of the trial's window.
        jumps: Each ticker's emotion jump on each day, by ticker.

    Returns:
        The panel: HAR and count in ``base``, the jump in ``extra``.
    """
    p = gvs.panel(
        tickers,
        lambda t: gvs.ln(t.variance),
        lambda t, i: None if t.abnormal[i] is None else (t.abnormal[i], jumps[t.id][i]),
        lambda t, i: None if t.variance[i + 1] is None else math.log(t.variance[i + 1]),
    )
    p.base, p.extra = em.count_in_base(p.base, p.extra)
    return p


def market_panels(spy: gvs.Ticker, vix: list[float | None],
                  fear: list[float]) -> tuple[gvs.Panel, gvs.Panel]:  # fmt: skip
    """The rows of the two index trials.

    Args:
        spy: SPY's variance, with the universe's overnight count as its count.
        vix: VIXCLS on each trading day, or None.
        fear: The universe's overnight fear jump on each day.

    Returns:
        SPY's panel (HAR and count in the baseline) and the VIX panel (HAR in the baseline).
    """
    p = gvs.panel(
        [spy],
        lambda t: gvs.ln(t.variance),
        lambda t, i: None if t.abnormal[i] is None else (t.abnormal[i], fear[i]),
        lambda t, i: None if t.variance[i + 1] is None else math.log(t.variance[i + 1]),
    )
    p.base, p.extra = em.count_in_base(p.base, p.extra)
    vol = gvs.Ticker("VIXCLS", spy.count, spy.abnormal, spy.trailing, vix, spy.volume)
    q = gvs.panel(
        [vol],
        lambda t: gvs.ln(t.variance),
        lambda t, i: None if t.abnormal[i] is None else (fear[i],),
        lambda t, i: None if t.variance[i + 1] is None else math.log(t.variance[i + 1]),
    )
    return p, q


def score_all(stocks: dict[str, tuple[list[gvs.Ticker], dict[str, dict[str, list[float]]]]],
              market: tuple[gvs.Panel, gvs.Panel], days: Sequence[date],
              first: int) -> list[dict[str, Any]]:  # fmt: skip
    """Run the 16 trials, then Holm's correction across them.

    Args:
        stocks: For each window, the tickers (with that window's counts) and each emotion's
            jumps, by emotion and then by ticker.
        market: The SPY and VIX panels (:func:`market_panels`).
        days: The trading days.
        first: The day index t of the first out-of-sample forecast.

    Returns:
        Each trial's records (:func:`gvs.score`), then the verdict.
    """
    records: list[dict[str, Any]] = []
    for window in WINDOWS:
        tickers, jumps = stocks[window]
        for emotion in EMOTIONS:
            p = stock_panel(tickers, jumps[emotion])
            records += gvs.score(stock_trial(emotion, window), p, days, first,
                                 gvs.variance_qlike, ["count", f"{emotion} jump"])  # fmt: skip
    spy, vix = market
    for trial, p, loss, names in ((SPY_TRIAL, spy, gvs.variance_qlike, ["count", "fear jump"]),
                                  (VIX_TRIAL, vix, gvs.squared, ["fear jump"])):  # fmt: skip
        with warnings.catch_warnings():  # one row a day: its terciles are empty, and dropped
            warnings.simplefilter("ignore", RuntimeWarning)
            found = gvs.score(trial, p, days, first, loss, names)
        found[2].pop("terciles")
        records += found
    tests = {r["trial"]: r for r in records if r["kind"] == "test"}
    rejects = gm.holm({k: tests[k]["p_one_sided"] for k in NAMES})
    records.append({"kind": "verdict", "holm": rejects, "alpha": gm.ALPHA,
                    "passed": sorted(k for k, v in rejects.items() if v)})  # fmt: skip
    return records


def vixcls(days: Sequence[date]) -> list[float | None]:  # pragma: no cover (network)
    """VIXCLS on each trading day, from FRED's first vintage of each day.

    Args:
        days: The trading days.

    Returns:
        Each day's close, or None where FRED has none.
    """
    from open_familyoffice.data.markets.fetchers import fred

    first: dict[date, float] = {}
    for bar in fred("VIXCLS", "daily", None):
        day = datetime.fromisoformat(bar.time).date()
        value = bar.values.get("value")
        if value is not None and day not in first:
            first[day] = float(value)
    return [first.get(d) for d in days]


Window = tuple[gvs.Ticker, dict[str, list[float]], list[dict[str, float]], list[float | None]]


Prices = tuple[list[float | None], list[float | None]]  # each day's variance and ln volume


def ticker_windows(ticker: str, path: Path, days: Sequence[date], served: Sequence[float],
                   prices: Prices) -> dict[str, Window]:  # fmt: skip
    """One ticker's series in each news window.

    Args:
        ticker: The ticker.
        path: Its GDELT file.
        days: The trading days.
        served: The POSIX time of each batch that GDELT served, sorted.
        prices: Its variance and ln volume on each trading day (:func:`gvs.prices`).

    Returns:
        For each of :data:`WINDOWS`: the ticker with that window's counts, each emotion's
        jump on each day, and each window's sums and count, unaligned.
    """
    times, columns = em.read_batches(path)
    mentions = list(zip(times, columns["mentions"], strict=True))
    out: dict[str, Window] = {}
    for window in WINDOWS:
        windows = spans(days, window)
        raw = gm.daily_counts(windows, served, mentions)
        sums = em.window_sums(windows, times, columns)
        count = aligned(raw, window, None)
        t = gvs.Ticker(ticker, count, gm.abnormal(count), gm.trailing_mean(count), *prices)
        jumps = {e: aligned(em.emotion_jumps(em.window_scores(sums, e, raw)), window, 0.0)
                 for e in EMOTIONS}  # fmt: skip
        out[window] = (t, jumps, sums, raw)
    return out


def market_count(counts: Sequence[Sequence[float | None]]) -> list[float | None]:
    """The universe's count in each window: the sum of its tickers' counts.

    Args:
        counts: Each ticker's count in each window, all over the same windows.

    Returns:
        Each window's sum, or None where GDELT served too few batches. That holds for every
        ticker at once, because the served batches are the same for all.
    """
    return [None if c[0] is None else sum(x for x in c if x is not None)
            for c in zip(*counts, strict=True)]  # fmt: skip


def load(now: datetime) -> dict[str, Any]:  # pragma: no cover (local store and network)
    """Every series of the 16 trials.

    Args:
        now: The time of the price pulls.

    Returns:
        The days, the per-stock tickers and jumps of each window, the market's panels, and a
        summary of the sample.
    """
    from labinacan.progress import Progress

    from open_familyoffice import units
    from open_familyoffice.store.store import Store

    registry = units.load()
    wanted = registry.strategies[gvs.UNIVERSE].tickers
    found = [t for t in wanted if (gvs.GDELT / f"{t}@hourly.jsonl").exists()]
    served = [t for t, _ in gvs.bars(gvs.GDELT / "_all@hourly.jsonl", "articles")]
    end = datetime.fromtimestamp(served[-1], UTC).astimezone(gm.NEW_YORK).date()
    days = gvs.trading_days(end - timedelta(days=1))
    store, progress = Store(gvs.STORE), Progress("tickers read", len(found))
    stocks: dict[str, Any] = {w: ([], {e: {} for e in EMOTIONS}) for w in WINDOWS}
    night: list[tuple[list[dict[str, float]], list[float | None]]] = []
    for t in found:
        symbol = next(s.symbol for s in registry.tickers[t].sources if s.dataset == gvs.YAHOO)
        prices = gvs.prices(store, symbol, days, now)
        for window, (ticker, jumps, sums, raw) in ticker_windows(
            t, gvs.GDELT / f"{t}@hourly.jsonl", days, served, prices
        ).items():
            stocks[window][0].append(ticker)
            for emotion, values in jumps.items():
                stocks[window][1][emotion][t] = values
            if window == "overnight":
                night.append((sums, raw))
        progress.step()
    total = market_count([raw for _, raw in night])
    fear = em.emotion_jumps(em.window_scores(em.combine([s for s, _ in night]), MARKET, total))
    count = aligned(total, "overnight", None)
    variance, volume = gvs.prices(store, "SPY", days, now)
    spy = gvs.Ticker("SPY", count, gm.abnormal(count), gm.trailing_mean(count), variance, volume)
    market = market_panels(spy, vixcls(days), aligned(fear, "overnight", 0.0))
    summary = {"kind": "sample", "universe": gvs.UNIVERSE, "wanted": len(wanted),
               "with_gdelt": len(found), "absent": sorted(set(wanted) - set(found)),
               "first_day": days[0].isoformat(), "last_day": days[-1].isoformat(),
               "trading_days": len(days), "emotion_window": em.WINDOW,
               "test_from": gvs.TEST_FROM.isoformat()}  # fmt: skip
    return {"days": days, "stocks": stocks, "market": market, "summary": summary}


def run(now: datetime) -> list[dict[str, Any]]:  # pragma: no cover (local store and network)
    """Load the data, register the 16 trials, then run them.

    Args:
        now: The time of the run.

    Returns:
        The records.
    """
    from claims import agent_id

    from open_familyoffice.evaluation.trials import Ledger

    data = load(now)
    registered = Ledger(gvs.LEDGER).add_all(FAMILY, TRIALS, now, agent=agent_id())
    days = data["days"]
    first = days.index(gvs.TEST_FROM) - 1
    records: list[dict[str, Any]] = [
        data["summary"],
        {"kind": "ledger", "family": FAMILY, "numbers": [t.number for t in registered]},
    ]
    return records + score_all(data["stocks"], data["market"], days, first)


def main() -> None:  # pragma: no cover (local store and network)
    """Run the study and write its records."""
    found = run(datetime.now(UTC))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in found),
                   encoding="utf-8")  # fmt: skip
    for r in found:
        if r["kind"] in ("test", "verdict", "ledger"):
            keep = ("trial", "gain", "p_one_sided", "rows", "days", "holm", "passed", "numbers")
            print(json.dumps({k: v for k, v in r.items() if k in keep}, sort_keys=True))


if __name__ == "__main__":  # pragma: no cover
    main()
