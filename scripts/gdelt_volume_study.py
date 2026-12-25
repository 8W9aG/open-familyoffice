"""Run #1987's test: does a ticker's GDELT mention count predict next-day volatility and volume?

The design was posted on #1987 before any count was read against a price. The data:

- GDELT's mentions per ticker per 15-minute batch, and the ``_all`` series of served batches.
  ``modal volume get open-familyoffice-data observations/gdelt <dir>`` copies them from the
  Volume into :data:`GDELT`.
- Yahoo's daily high, low and volume, pulled into a private scratch store (:data:`STORE`).
  Yahoo's terms keep its prices off the site.

The universe is ``sp100-attention``'s tickers with a GDELT series. The four trials are written
to a trial ledger (:data:`LEDGER`) before any test runs. Only derived results go to
``papers/news-count-volatility/results.jsonl``:

    uv run python scripts/gdelt_volume_study.py
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gdelt_volume_model as gm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data.macro import nyse_calendar  # noqa: E402
from open_familyoffice.data.markets.fetchers import yahoo  # noqa: E402
from open_familyoffice.evaluation.stats import scoring  # noqa: E402
from open_familyoffice.evaluation.trials import Ledger  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "news-count-volatility" / "results.jsonl"
SCRATCH = CACHE / "gdelt-volume-study"
GDELT = SCRATCH / "observations" / "gdelt"  # the Volume's GDELT series, copied here
STORE = SCRATCH / "prices"  # private: Yahoo's daily bars
LEDGER = SCRATCH / "ledger"  # the trial ledger of this study
UNIVERSE = "sp100-attention"  # the strategy whose tickers are the universe
YAHOO = "yahoo-finance"
FAMILY = "gdelt-count-forecast"  # the ledger's family of the four trials
FIRST_DAY = date(2022, 12, 30)  # the first trading day: GDELT's back-fill starts 2023-01-01
TEST_FROM = date(2024, 1, 2)  # the first target day of the out-of-sample test
FORWARD = ("volatility-qlike", "volatility-mse", "volume-mse")  # Holm runs across these
REVERSE = "reverse-mse"
HAR = ["day", "week", "month"]  # the HAR features of every model, before the added ones
TRIALS = [
    {"trial": "volatility-qlike", "target": "ln Parkinson variance at t+1",
     "loss": "QLIKE", "added": "abnormal count at t", "role": "primary"},
    {"trial": "volatility-mse", "target": "ln Parkinson variance at t+1",
     "loss": "MSE on variance", "added": "abnormal count at t", "role": "forward"},
    {"trial": "volume-mse", "target": "ln volume at t+1", "loss": "MSE on ln volume",
     "added": "abnormal count at t", "role": "forward"},
    {"trial": "reverse-mse", "target": "abnormal count at t+1", "loss": "MSE",
     "added": "ln variance and abnormal ln volume at t", "role": "reverse"},
]  # fmt: skip


@dataclass
class Ticker:
    """One ticker's daily series on the trading days."""

    id: str
    count: list[float | None]  # the count of the window that ends at each day's close
    abnormal: list[float | None]  # the abnormal count
    trailing: list[float | None]  # the count's trailing mean
    variance: list[float | None]  # Parkinson's variance
    volume: list[float | None]  # ln volume


def trading_days(end: date) -> list[date]:
    """NYSE's trading days from :data:`FIRST_DAY` to ``end``.

    Args:
        end: The last day.

    Returns:
        The days, oldest first.
    """
    cal = nyse_calendar.read(end)
    out, day = [], FIRST_DAY
    while day <= end:
        if day.weekday() < 5 and day not in cal.closed:
            out.append(day)
        day += timedelta(days=1)
    return out


def bars(path: Path, field: str) -> list[tuple[float, float]]:
    """A GDELT series' (POSIX time, value) pairs, from the Volume's JSON lines, sorted.

    Args:
        path: The series' file.
        field: The value to read, such as "mentions".

    Returns:
        The pairs, each bar once (the last record of a time wins).
    """
    kept: dict[float, float] = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            at = datetime.fromisoformat(row["time"]).timestamp()
            kept[at] = float(row["values"].get(field, 0.0))
    return sorted(kept.items())


def prices(store: Store, symbol: str, days: Sequence[date],
           now: datetime) -> tuple[list[float | None], list[float | None]]:  # fmt: skip
    """A ticker's Parkinson variance and ln volume on each trading day, from Yahoo.

    Args:
        store: The scratch store.
        symbol: The Yahoo symbol.
        days: The trading days.
        now: The time of the pull.

    Returns:
        Each day's variance and ln volume, or None where Yahoo has no usable bar.
    """
    source = Source(YAHOO, symbol)
    have = store.bars(source)
    store.record(source, yahoo(symbol, "daily", have[-1].time if have else None), now)
    by_day = {datetime.fromisoformat(b.time).astimezone(gm.NEW_YORK).date(): b.values
              for b in store.bars(source)}  # fmt: skip
    variance: list[float | None] = []
    volume: list[float | None] = []
    for d in days:
        v = by_day.get(d, {})
        variance.append(gm.parkinson(v.get("High", 0.0), v.get("Low", 0.0)))
        vol = v.get("Volume", 0.0)
        volume.append(math.log(vol) if vol > 0 else None)
    return variance, volume


def load(now: datetime) -> tuple[list[date], list[Ticker], dict]:  # pragma: no cover (network)
    """Every ticker's daily series, and the coverage of the news windows.

    Args:
        now: The time of the price pulls.

    Returns:
        The trading days, the tickers, and a summary of the sample.
    """
    registry = units.load()
    wanted = registry.strategies[UNIVERSE].tickers
    found = [t for t in wanted if (GDELT / f"{t}@hourly.jsonl").exists()]
    served = [t for t, _ in bars(GDELT / "_all@hourly.jsonl", "articles")]
    end = datetime.fromtimestamp(served[-1], UTC).astimezone(gm.NEW_YORK).date()
    days = trading_days(end - timedelta(days=1))  # the last full day before the last batch
    spans = gm.windows(days)
    covered = gm.daily_counts(spans, served, [])  # None where the window is missing
    from labinacan.progress import Progress

    store = Store(STORE)
    progress = Progress("tickers read", len(found))
    out = []
    for t in found:
        ticker = registry.tickers[t]
        symbol = next(s.symbol for s in ticker.sources if s.dataset == YAHOO)
        count = [None, *gm.daily_counts(spans, served, bars(GDELT / f"{t}@hourly.jsonl",
                                                             "mentions"))]  # fmt: skip
        variance, volume = prices(store, symbol, days, now)
        out.append(Ticker(t, count, gm.abnormal(count), gm.trailing_mean(count), variance,
                          volume))  # fmt: skip
        progress.step()
    missing = [days[i + 1].isoformat() for i, c in enumerate(covered) if c is None]
    summary = {"kind": "sample", "universe": UNIVERSE, "wanted": len(wanted),
               "with_gdelt": len(found), "absent": sorted(set(wanted) - set(found)),
               "first_day": days[0].isoformat(), "last_day": days[-1].isoformat(),
               "trading_days": len(days), "missing_windows": len(missing),
               "missing_days": missing, "covered": gm.COVERED, "window": gm.WINDOW,
               "least": gm.LEAST, "floor": gm.FLOOR, "step": gm.STEP,
               "test_from": TEST_FROM.isoformat()}  # fmt: skip
    return days, out, summary


@dataclass
class Panel:
    """The rows of one test: each (ticker, day t) with its features and its target at t+1."""

    days: list[int]  # the day t of each row
    tickers: list[str]
    base: np.ndarray  # the baseline's features
    extra: np.ndarray  # the added features
    target: np.ndarray  # the target at t+1
    trailing: np.ndarray  # the count's trailing mean at t, for the exploratory terciles


def panel(tickers: Sequence[Ticker], series: Callable[[Ticker], list[float | None]],
          added: Callable[[Ticker, int], tuple[float, ...] | None],
          target: Callable[[Ticker, int], float | None]) -> Panel:  # fmt: skip
    """The rows where the HAR features, the added features and the target all exist.

    Args:
        tickers: The tickers.
        series: The series whose HAR features are the baseline's.
        added: The added features of a ticker at day t, or None.
        target: The target of a ticker for day t (its value at t+1), or None.

    Returns:
        The panel.
    """
    days, names, base, extra, ys, trail = [], [], [], [], [], []
    for t in tickers:
        features = gm.har(series(t))
        for i, f in enumerate(features[:-1]):
            more, y = added(t, i), target(t, i)
            if f is None or more is None or y is None:
                continue
            days.append(i)
            names.append(t.id)
            base.append(f)
            extra.append(more)
            ys.append(y)
            trail.append(t.trailing[i])
    return Panel(days, names, np.array(base), np.array(extra), np.array(ys),
                 np.array(trail, dtype=float))  # fmt: skip


def ln(values: list[float | None]) -> list[float | None]:
    """The natural log of each value, keeping None.

    Args:
        values: The values, each positive or None.

    Returns:
        The logs.
    """
    return [None if v is None else math.log(v) for v in values]


def abnormal_volume(t: Ticker) -> list[float | None]:
    """Each day's ln volume less its mean over the previous 60 trading days.

    Args:
        t: The ticker.

    Returns:
        The abnormal ln volume, or None.
    """
    means = gm.trailing_mean(t.volume)
    return [None if v is None or m is None else v - m
            for v, m in zip(t.volume, means, strict=True)]  # fmt: skip


def fits_line(trial: str, fits: Sequence[gm.Fit], names: Sequence[str]) -> dict:
    """The augmented model's coefficients at each refit.

    Args:
        trial: The trial.
        fits: Each refit.
        names: The features' names, after the intercept.

    Returns:
        The record.
    """
    return {"kind": "fits", "trial": trial, "names": ["intercept", *names],
            "starts": [f.start for f in fits], "rows": [f.rows for f in fits],
            "coefficients": [list(f.coefficients) for f in fits],
            "variance": [f.variance for f in fits]}  # fmt: skip


Loss = Callable[[np.ndarray, np.ndarray, np.ndarray], np.ndarray]  # forecast, target, s²


def residual_variance(days: Sequence[int], fits: Sequence[gm.Fit]) -> np.ndarray:
    """Each row's residual variance: that of the fit of its block.

    Args:
        days: Each row's day index.
        fits: Each block's fit, in order.

    Returns:
        The variances, NaN for a row before the first block.
    """
    day = np.asarray(days)
    out = np.full(len(day), np.nan)
    starts = [f.start for f in fits]
    for f, nxt in zip(fits, [*starts[1:], math.inf], strict=True):
        out[(day >= f.start) & (day < nxt)] = f.variance
    return out


def score(trial: str, p: Panel, days: Sequence[date], first: int, loss: Loss,
          names: Sequence[str]) -> list[dict]:  # fmt: skip
    """Fit the baseline and the augmented model walk-forward, and test their losses.

    Args:
        trial: The trial's name.
        p: The panel.
        days: The trading days, to date each row's target.
        first: The day index t of the first forecast.
        loss: Each row's loss, from its forecast, its target and its fit's residual variance.
        names: The added features' names.

    Returns:
        The trial's records: its test, its daily differences, its exploratory splits and its
        fits.
    """
    both = np.column_stack([p.base, p.extra])
    base_f, base_fits = gm.walk_forward(p.days, p.base, p.target, first)
    aug_f, aug_fits = gm.walk_forward(p.days, both, p.target, first)
    tested = ~np.isnan(base_f)
    rows = [d for d, k in zip(p.days, tested, strict=True) if k]
    base_loss = loss(base_f, p.target, residual_variance(p.days, base_fits))[tested]
    aug_loss = loss(aug_f, p.target, residual_variance(p.days, aug_fits))[tested]
    when, base_daily = gm.daily_means(rows, base_loss)
    _, aug_daily = gm.daily_means(rows, aug_loss)
    dm = scoring.compare(aug_daily, base_daily)
    diff = [a - b for a, b in zip(aug_daily, base_daily, strict=True)]
    years: dict[int, list[float]] = {}
    for d, x in zip(when, diff, strict=True):
        years.setdefault(days[d + 1].year, []).append(x)
    terciles = gm.terciles(rows, p.trailing[tested], base_loss, aug_loss)
    test = {"kind": "test", "trial": trial, "rows": int(tested.sum()), "days": len(when),
            "tickers": len(set(np.array(p.tickers)[tested])),
            "first": days[when[0] + 1].isoformat(), "last": days[when[-1] + 1].isoformat(),
            "base": float(np.mean(base_daily)), "augmented": float(np.mean(aug_daily)),
            "mean": dm.mean, "se": dm.se, "statistic": dm.statistic,
            "p_two_sided": dm.p_value, "p_one_sided": gm.one_sided(dm.statistic),
            "lags": dm.lags,
            "gain": 1 - float(np.mean(aug_daily)) / float(np.mean(base_daily))}  # fmt: skip
    daily = {"kind": "daily", "trial": trial, "days": [days[d + 1].isoformat() for d in when],
             "difference": diff, "base": base_daily}  # fmt: skip
    split = {"kind": "exploratory", "trial": trial,
             "years": {str(y): {"days": len(x), "mean": sum(x) / len(x)}
                       for y, x in sorted(years.items())},
             "terciles": terciles}  # fmt: skip
    return [test, daily, split, fits_line(trial, aug_fits, [*HAR, *names])]


def variance_qlike(forecast: np.ndarray, target: np.ndarray, s2: np.ndarray) -> np.ndarray:
    """The QLIKE loss of a ln-variance forecast, scored on the variance.

    The variance forecast is exp(fit + s²/2), which is unbiased for a log-normal error.

    Args:
        forecast: The ln-variance forecasts.
        target: The realised ln variances.
        s2: Each row's residual variance of its fit.

    Returns:
        The losses, NaN where there is no forecast.
    """
    return gm.qlike(np.exp(target), np.exp(forecast + s2 / 2))


def variance_mse(forecast: np.ndarray, target: np.ndarray, s2: np.ndarray) -> np.ndarray:
    """The squared error of a ln-variance forecast, scored on the variance.

    Args:
        forecast: The ln-variance forecasts.
        target: The realised ln variances.
        s2: Each row's residual variance of its fit.

    Returns:
        The losses, NaN where there is no forecast.
    """
    return (np.exp(target) - np.exp(forecast + s2 / 2)) ** 2


def squared(forecast: np.ndarray, target: np.ndarray, s2: np.ndarray) -> np.ndarray:
    """The squared error of each forecast, in the target's own units.

    Args:
        forecast: The forecasts.
        target: The targets.
        s2: Not read: the error needs no residual variance.

    Returns:
        The losses.
    """
    del s2
    return (target - forecast) ** 2


def reverse_panel(tickers: Sequence[Ticker]) -> Panel:
    """The reverse test's rows: the count's HAR features, with ln variance and abnormal volume.

    Args:
        tickers: The tickers.

    Returns:
        The panel, whose target is the abnormal count at t+1.
    """
    abv = {t.id: abnormal_volume(t) for t in tickers}

    def added(t: Ticker, i: int) -> tuple[float, ...] | None:
        """The ln variance and the abnormal ln volume of a ticker at day ``i``.

        Args:
            t: The ticker.
            i: The day.

        Returns:
            The two features, or None.
        """
        v, a = t.variance[i], abv[t.id][i]
        return None if v is None or a is None else (math.log(v), a)

    return panel(tickers, lambda t: t.abnormal, added, lambda t, i: t.abnormal[i + 1])


def run(now: datetime) -> list[dict]:  # pragma: no cover (local store and network)
    """Register the trials, then run them.

    Args:
        now: The time of the run.

    Returns:
        The records.
    """
    from claims import agent_id

    ledger = Ledger(LEDGER)
    days, tickers, summary = load(now)
    registered = ledger.add_all(FAMILY, TRIALS, now, agent=agent_id())  # before any test
    first = days.index(TEST_FROM) - 1  # the forecast at t = first is for TEST_FROM
    records: list[dict] = [
        summary,
        {"kind": "ledger", "family": FAMILY, "numbers": [t.number for t in registered]},
    ]
    vol = panel(
        tickers,
        lambda t: ln(t.variance),
        lambda t, i: None if t.abnormal[i] is None else (t.abnormal[i],),
        lambda t, i: None if t.variance[i + 1] is None else math.log(t.variance[i + 1]),
    )
    records += score("volatility-qlike", vol, days, first, variance_qlike, ["count"])
    records += score("volatility-mse", vol, days, first, variance_mse, ["count"])
    volume = panel(
        tickers,
        lambda t: t.volume,
        lambda t, i: None if t.abnormal[i] is None else (t.abnormal[i],),
        lambda t, i: t.volume[i + 1],
    )
    records += score("volume-mse", volume, days, first, squared, ["count"])
    added = ["ln variance", "abnormal ln volume"]
    records += score(REVERSE, reverse_panel(tickers), days, first, squared, added)
    tests = {r["trial"]: r for r in records if r["kind"] == "test"}
    rejects = gm.holm({k: tests[k]["p_one_sided"] for k in FORWARD})
    records.append({"kind": "verdict", "holm": rejects, "alpha": gm.ALPHA,
                    "reverse_rejects": tests[REVERSE]["p_one_sided"] < gm.ALPHA})  # fmt: skip
    counts = [{"ticker": t.id, "mean": float(np.mean([c for c in t.count if c is not None]))}
              for t in tickers]  # fmt: skip
    records.append({"kind": "counts", "tickers": counts})
    return records


def main() -> None:  # pragma: no cover (local store and network)
    """Run the study and write its records."""
    found = run(datetime.now(UTC))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in found))
    for r in found:
        if r["kind"] in ("test", "verdict"):
            print(json.dumps({k: v for k, v in r.items() if k != "kind"}))


if __name__ == "__main__":  # pragma: no cover
    main()
