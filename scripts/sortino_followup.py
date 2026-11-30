"""The Sortino study's follow-up experiments (#710), which ``sortino_experiments`` runs.

- ``maxnull``: a threshold from the null distribution of the maximum. Each trial is
  demeaned, and the days are redrawn jointly across trials with the stationary bootstrap.
  The best trial is promoted when it beats the 95th percentile of the draws' maxima.
- ``real``: the four intervals' coverage on real daily and monthly returns. Each replicate
  is a stationary-bootstrap sample of the series, whose true ratio is the full series'.

The real series are Yahoo's adjusted closes, fetched into a scratch cache and never
committed. The results file keeps only the derived numbers.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from sortino_inference import ratios, stationary, wilson

DRAWS = 199  # the bootstrap draws of the maximum's null distribution
CHUNK = 20  # the draws computed at once, to bound the memory of 50 trials × 10 years
QUANTILE = 0.95  # the threshold's quantile of the maximum
# The real series, with each one's first day. The window ends on the same day for all.
SERIES = {"SPY": "2006-01-01", "TLT": "2006-01-01", "GLD": "2006-01-01",
          "EEM": "2006-01-01", "HYG": "2008-01-01", "BTC-USD": "2015-01-01"}  # fmt: skip
END = "2026-01-01"  # the window's end, exclusive: the series run to the end of 2025
CACHE = Path.home() / ".cache" / "open-familyoffice" / "sortino-real"  # never committed
Array = np.ndarray
Rng = np.random.Generator


def _sharpe(y: Array) -> Array:
    """The Sharpe ratio of each row, at a risk-free rate of 0.

    Args:
        y: The returns, one sample per row.

    Returns:
        The ratios.
    """
    return np.asarray(y.mean(axis=1) / y.std(axis=1, ddof=1))


def null_maxima(y: Array, rng: Rng, draws: int = DRAWS) -> tuple[Array, Array]:
    """The maximum Sortino and Sharpe ratio over the trials, in each null draw.

    Each trial is demeaned, so no trial has an edge. Each draw takes the same days from
    every trial, with the stationary bootstrap, so the trials keep their correlation and
    each its own dependence.

    Args:
        y: The trials' returns, one per row.
        rng: The random generator.
        draws: The bootstrap draws.

    Returns:
        The draws' maximum Sortino ratios, and their maximum Sharpe ratios.
    """
    centred = y - y.mean(axis=1, keepdims=True)
    trials, n = centred.shape
    sortino, sharpe = [], []
    for start in range(0, draws, CHUNK):
        idx = stationary(rng, n, min(CHUNK, draws - start))
        # One row per (draw, trial): every trial on the draw's days.
        drawn = centred[:, idx].transpose(1, 0, 2).reshape(-1, n)
        s, _ = ratios(drawn)
        sortino.append(np.nanmax(s.reshape(-1, trials), axis=1))
        sharpe.append(_sharpe(drawn).reshape(-1, trials).max(axis=1))
    return np.concatenate(sortino), np.concatenate(sharpe)


def judge_max(y: Array, rng: Rng) -> tuple[bool, bool, bool, bool]:
    """Whether the best trial beats the 95th percentile of the null maxima.

    Args:
        y: The trials' returns, one per row. An edge, if any, is the first trial.
        rng: The random generator.

    Returns:
        Whether the Sortino rule promotes its best trial, and the Sharpe rule its own.
        Then whether each best trial is the first, the one with an edge.
    """
    s, _ = ratios(y)
    sharpes = _sharpe(y)
    k, j = int(np.nanargmax(s)), int(np.argmax(sharpes))
    sortino_null, sharpe_null = null_maxima(y, rng)
    sortino = bool(s[k] > np.nanquantile(sortino_null, QUANTILE))
    sharpe = bool(sharpes[j] > np.quantile(sharpe_null, QUANTILE))
    return sortino, sharpe, k == 0, j == 0


def summarise_max(cell: Any, verdicts: Array, replicates: int) -> dict[str, Any]:
    """The share of replicates that each rule promoted, and found the edge in.

    Args:
        cell: The cell's settings, a mapping.
        verdicts: One row of :func:`judge_max` per replicate.
        replicates: The replicates.

    Returns:
        The cell's line.
    """
    out = dict(cell) | {"replicates": replicates, "draws": DRAWS}
    for i, rule in enumerate(("max_sortino", "max_sharpe")):
        out[rule] = round(float(verdicts[:, i].mean()), 4)
        out[f"{rule}_ci"] = wilson(int(verdicts[:, i].sum()), replicates)
        if cell["ratio"]:
            out[f"{rule}_found"] = round(float((verdicts[:, i] & verdicts[:, i + 2]).mean()), 4)
    return out


def load(symbol: str) -> Array:  # pragma: no cover (it reads Yahoo over the network)
    """A series' daily total returns over its window, from the cache or from Yahoo.

    Args:
        symbol: Yahoo's symbol, a key of :data:`SERIES`.

    Returns:
        The returns, in time order.
    """
    path = CACHE / f"{symbol}.json"
    if not path.is_file():
        import yfinance

        frame = yfinance.Ticker(symbol).history(start=SERIES[symbol], end=END,
                                                auto_adjust=False)  # fmt: skip
        closes = frame["Adj Close"].dropna()
        CACHE.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({str(t.date()): float(v) for t, v in closes.items()}))
    closes = json.loads(path.read_text())
    values = np.array([closes[d] for d in sorted(closes)])
    return np.asarray(values[1:] / values[:-1] - 1)


def monthly(daily: Array, per: int = 21) -> Array:
    """Daily returns compounded into blocks of ``per`` days, about a month each.

    Args:
        daily: The daily returns.
        per: The days in a block. A last, partial block is dropped.

    Returns:
        The blocks' returns.
    """
    full = daily[: daily.size // per * per].reshape(-1, per)
    return np.asarray(np.prod(1 + full, axis=1) - 1)


def real_samples(series: Array, n: int, rng: Rng, replicates: int) -> tuple[float, Array]:
    """The full series' ratio, and ``replicates`` stationary-bootstrap samples of ``n``.

    Each day is drawn with equal chance, so the population's ratio is the full series'.

    Args:
        series: The returns.
        n: Each sample's length.
        rng: The random generator.
        replicates: The samples.

    Returns:
        The true ratio, per period, and the samples, one per row.
    """
    truth, _ = ratios(series[None, :])
    idx = stationary(rng, series.size, replicates)[:, :n]
    return float(truth[0]), np.asarray(series[idx])


def annual(x: float, freq: int) -> float:
    """A per-period ratio as an annual one, rounded.

    Args:
        x: The ratio.
        freq: The periods a year.

    Returns:
        The annual ratio.
    """
    return round(float(x) * math.sqrt(freq), 4)
