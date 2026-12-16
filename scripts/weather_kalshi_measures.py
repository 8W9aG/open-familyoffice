"""The measures of the paper on GFS forecasts and Kalshi's daily-high markets (#3119).

The functions here read no file and no network, so the tests can check each one.
``weather_kalshi_study.py`` pulls the data and calls them.

The notation:

- A market pays 1 dollar when the day's high, an integer in degrees Fahrenheit, is in its
  range ``[low, high]``. :func:`bucket` turns Kalshi's strike fields into that range.
- The forecast's chance of a range is the chance that ``Normal(f + b, s)`` falls in
  ``[low - 0.5, high + 0.5]``. ``f`` is the forecast high, and ``b`` and ``s`` are the mean
  and the standard deviation of the past errors (:func:`error_model`, :func:`chance`).
- A taker buys yes at the ask, or no at one minus the bid, and pays Kalshi's taker fee.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Iterable, Mapping, Sequence
from datetime import UTC, date, datetime, time, timedelta, timezone

import numpy as np
from scipy import stats

UNBOUNDED = 1000  # degrees: a range end that no high reaches
BANDS = (0.0, 0.05, 0.15, 0.30, 0.50, 0.70, 0.85, 0.95, 1.0)  # the calibration bands of price
FLOOR = 0.01  # the lowest chance that the log score reads, so that a 0 or 1 price scores
WINDOW = 365  # days of past errors in the error model
FEWEST = 90  # the fewest past errors that give an error model
STALE = 6 * 3600  # seconds: the oldest quote that counts as the quote at a decision time
LAG = 2  # days: the newest error that the model of day D reads is from day D - LAG

Fee = Callable[[float, float, bool], float]  # (price, contracts, maker) -> dollars


def bucket(market: Mapping) -> tuple[int, int] | None:
    """The integer highs at which a market pays, from its strike fields.

    Kalshi's ``greater`` market with floor 71 pays when the high is above 71, so from 72.
    Its ``less`` market with cap 64 pays below 64, so up to 63. Its ``between`` market with
    floor 70 and cap 71 pays at 70 and at 71.

    Kalshi's records of 2021 and 2022 have no strike fields. Then the range comes from the
    yes side's subtitle (:func:`titled`).

    Args:
        market: Kalshi's record, with ``strike_type``, ``floor_strike`` and ``cap_strike``,
            or with ``yes_sub_title``.

    Returns:
        The lowest and the highest high that pay, or None for another kind of strike.
    """
    kind = market.get("strike_type")
    if kind is None:
        return titled(market.get("yes_sub_title") or "")
    if kind == "greater":
        return math.floor(market["floor_strike"]) + 1, UNBOUNDED
    if kind == "less":
        return -UNBOUNDED, math.ceil(market["cap_strike"]) - 1
    if kind == "between":
        return math.ceil(market["floor_strike"]), math.floor(market["cap_strike"])
    return None


def titled(text: str) -> tuple[int, int] | None:
    """The integer highs at which a market pays, from the yes side's subtitle.

    The subtitles are such as "91° or higher", "64.5° or lower", "86° to 87°", "86 to 87°",
    "90°" and "<64°".

    Args:
        text: The subtitle.

    Returns:
        The lowest and the highest high that pay, or None for a subtitle of no known form.
    """
    numbers = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", text)]
    if len(numbers) == 2 and " to " in text:
        return math.ceil(numbers[0]), math.floor(numbers[1])
    if len(numbers) != 1:
        return None
    value = numbers[0]
    if re.search(r"or (higher|above)", text):
        return math.ceil(value), UNBOUNDED
    if re.search(r"or (lower|below)", text):
        return -UNBOUNDED, math.floor(value)
    if text.startswith("<"):
        return -UNBOUNDED, math.ceil(value) - 1
    if text.startswith(">"):
        return math.floor(value) + 1, UNBOUNDED
    if value.is_integer():
        return int(value), int(value)
    return None


def pays(span: tuple[int, int], high: int) -> bool:
    """Whether a market with this range pays at this high.

    Args:
        span: The lowest and the highest high that pay.
        high: The day's high.
    """
    return span[0] <= high <= span[1]


def at_local(day: date, hour: int, offset: int) -> datetime:
    """An hour of a day in local standard time, in UTC.

    Args:
        day: The day.
        hour: The hour, local standard time.
        offset: The standard offset from UTC, in hours.
    """
    local = datetime.combine(day, time(hour), timezone(timedelta(hours=offset)))
    return local.astimezone(UTC)


def daily_highs(hours: Sequence[str], values: Sequence[float | None], offset: int
                ) -> dict[date, float]:  # fmt: skip
    """The highest hourly value of each climate day that has all 24 hours.

    Args:
        hours: The UTC hours, as ``YYYY-MM-DDTHH:MM`` (Open-Meteo with ``timezone=GMT``).
        values: The value at each hour, or None where the archive has none.
        offset: The station's standard offset from UTC, in hours.

    Returns:
        The high of each day with 24 values.
    """
    days: dict[date, list[float]] = {}
    for stamp, value in zip(hours, values, strict=True):
        if value is None:
            continue
        local = datetime.fromisoformat(stamp) + timedelta(hours=offset)
        days.setdefault(local.date(), []).append(value)
    return {day: max(found) for day, found in days.items() if len(found) == 24}


def error_model(errors: Mapping[date, float], day: date) -> tuple[float, float] | None:
    """The mean and the standard deviation of the errors known before a day.

    The model of day ``D`` reads the errors of the :data:`WINDOW` days up to ``D - LAG``.

    Args:
        errors: The observed high minus the forecast high, by day.
        day: The day forecast.

    Returns:
        The mean and the standard deviation, or None with fewer than :data:`FEWEST` errors.
    """
    last = day - timedelta(days=LAG)
    first = last - timedelta(days=WINDOW - 1)
    found = [e for d, e in errors.items() if first <= d <= last]
    if len(found) < FEWEST:
        return None
    return float(np.mean(found)), float(np.std(found, ddof=1))


def chance(span: tuple[int, int], forecast: float, model: tuple[float, float]) -> float:
    """The forecast's chance that the high is in a range.

    Args:
        span: The lowest and the highest high that pay.
        forecast: The forecast high.
        model: The mean and the standard deviation of the error.
    """
    mean, spread = forecast + model[0], model[1]
    return float(stats.norm.cdf(span[1] + 0.5, mean, spread)
                 - stats.norm.cdf(span[0] - 0.5, mean, spread))  # fmt: skip


def quote_at(hours: Mapping[int, tuple], at: int, stale: int = STALE
             ) -> tuple[float | None, float | None]:  # fmt: skip
    """The latest quote at or before a time, and no older than ``stale`` seconds.

    Kalshi gives no candle for an hour in which nothing changed, so the last candle before
    the decision holds the quote at the decision.

    Args:
        hours: By the hour's end as a UNIX time, the bid and the ask.
        at: The decision time, as a UNIX time.
        stale: The oldest quote that counts, in seconds before ``at``.

    Returns:
        The bid and the ask, or None and None when no candle is recent enough.
    """
    ends = [end for end in hours if at - stale <= end <= at]
    return hours[max(ends)] if ends else (None, None)


def mid(bid: float, ask: float) -> float:
    """The midpoint of a quote.

    Args:
        bid: The best yes bid.
        ask: The best yes ask.
    """
    return (bid + ask) / 2


def two_sided(bid: float | None, ask: float | None) -> bool:
    """Whether a quote has a bid and an ask that a trader can take.

    Args:
        bid: The best yes bid, or None.
        ask: The best yes ask, or None.
    """
    return bid is not None and ask is not None and 0 < bid < ask < 1


def brier(chances: Sequence[float], outcomes: Sequence[int]) -> float:
    """The mean squared error of the chances.

    Args:
        chances: Each chance.
        outcomes: 1 when the market paid, else 0.
    """
    return float(np.mean((np.asarray(chances) - np.asarray(outcomes)) ** 2))


def log_score(chances: Sequence[float], outcomes: Sequence[int]) -> float:
    """The mean negative log likelihood, with the chances clipped to [FLOOR, 1 - FLOOR].

    Args:
        chances: Each chance.
        outcomes: 1 when the market paid, else 0.
    """
    p = np.clip(np.asarray(chances, dtype=float), FLOOR, 1 - FLOOR)
    y = np.asarray(outcomes, dtype=float)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def logit(p: Sequence[float]) -> np.ndarray:
    """The log odds, with the chances clipped to [FLOOR, 1 - FLOOR].

    Args:
        p: The chances.
    """
    q = np.clip(np.asarray(p, dtype=float), FLOOR, 1 - FLOOR)
    return np.log(q / (1 - q))


def logistic(columns: Sequence[Sequence[float]], outcomes: Sequence[int],
             clusters: Sequence[object], steps: int = 50) -> dict[str, list[float]]:  # fmt: skip
    """A logistic regression with an intercept, by Newton's method, with clustered errors.

    The standard errors are the sandwich estimate with the scores summed in each cluster,
    so the markets of one day count as one draw.

    Args:
        columns: The regressors, one sequence each.
        outcomes: 1 when the market paid, else 0.
        clusters: The cluster of each row, such as its city and day.
        steps: The most Newton steps.

    Returns:
        ``coef`` and ``se``, the intercept first.
    """
    x = np.column_stack([np.ones(len(outcomes)), *[np.asarray(c, dtype=float) for c in columns]])
    y = np.asarray(outcomes, dtype=float)
    beta = np.zeros(x.shape[1])
    for _ in range(steps):
        p = 1 / (1 + np.exp(-x @ beta))
        hessian = x.T @ (x * (p * (1 - p))[:, None])
        move = np.linalg.solve(hessian, x.T @ (y - p))
        beta += move
        if np.max(np.abs(move)) < 1e-10:
            break
    p = 1 / (1 + np.exp(-x @ beta))
    scores = x * (y - p)[:, None]
    keys = {k: i for i, k in enumerate(dict.fromkeys(clusters))}
    summed = np.zeros((len(keys), x.shape[1]))
    np.add.at(summed, [keys[c] for c in clusters], scores)
    bread = np.linalg.inv(x.T @ (x * (p * (1 - p))[:, None]))
    cov = bread @ (summed.T @ summed) @ bread
    return {"coef": beta.tolist(), "se": np.sqrt(np.diag(cov)).tolist()}


def calibration(chances: Sequence[float], outcomes: Sequence[int],
                bands: Sequence[float] = BANDS) -> list[dict]:  # fmt: skip
    """The mean chance and the share that paid, in each band of chance.

    Args:
        chances: Each chance.
        outcomes: 1 when the market paid, else 0.
        bands: The edges of the bands. The last band includes its upper edge.

    Returns:
        One row a band with markets in it: ``low``, ``high``, ``n``, ``chance``, ``paid``
        and ``se``, the standard error of the share that paid.
    """
    p = np.asarray(chances, dtype=float)
    y = np.asarray(outcomes, dtype=float)
    rows = []
    # The last band includes its upper edge, so a chance of exactly 1 counts.
    for k, (low, high) in enumerate(zip(bands[:-1], bands[1:], strict=True)):
        last = k == len(bands) - 2
        inside = (p >= low) & ((p <= high) if last else (p < high))
        n = int(inside.sum())
        if n:
            paid = float(y[inside].mean())
            rows.append(
                {
                    "low": low,
                    "high": high,
                    "n": n,
                    "chance": float(p[inside].mean()),
                    "paid": paid,
                    "se": math.sqrt(paid * (1 - paid) / n),
                }
            )
    return rows


def take(chance_: float, bid: float, ask: float, paid: int, gap: float, fee: Fee,
         contracts: float = 100) -> dict | None:  # fmt: skip
    """A taker's trade when the forecast's chance beats a side's price by a gap.

    It buys yes at the ask when ``chance - ask >= gap``, and no at ``1 - bid`` when
    ``bid - chance >= gap``. Each contract pays its share of Kalshi's fee on ``contracts``
    contracts. So the fee's rounding up to a cent is spread as on a real order.

    Args:
        chance_: The forecast's chance that the market pays.
        bid: The best yes bid.
        ask: The best yes ask.
        paid: 1 when the market paid, else 0.
        gap: The least edge, in dollars.
        fee: Kalshi's fee model, ``(price, contracts, maker) -> dollars``.
        contracts: The size of the order that the fee is spread over.

    Returns:
        ``side``, ``price``, ``fee`` and ``profit`` a contract, or None when no side clears
        the gap.
    """
    if chance_ - ask >= gap:
        side, price, won = "yes", ask, paid
    elif bid - chance_ >= gap:
        side, price, won = "no", 1 - bid, 1 - paid
    else:
        return None
    charge = fee(price, contracts, False) / contracts
    return {"side": side, "price": price, "fee": charge, "profit": won - price - charge}


def clustered_mean(values: Sequence[float], clusters: Sequence[object]) -> dict[str, float]:
    """The mean of the values, with a standard error that treats each cluster as one draw.

    Args:
        values: The values, such as each trade's profit.
        clusters: The cluster of each value, such as its city and day.

    Returns:
        ``n``, ``clusters``, ``mean``, ``se`` and ``t``. With one cluster, ``se`` and ``t``
        are NaN.
    """
    v = np.asarray(values, dtype=float)
    # Sum each cluster. The error is the spread of the sums about the mean times each size.
    groups: dict[object, float] = {}
    sizes: dict[object, int] = {}
    for value, key in zip(v, clusters, strict=True):
        groups[key] = groups.get(key, 0.0) + value
        sizes[key] = sizes.get(key, 0) + 1
    mean = float(v.mean())
    g = len(groups)
    if g < 2:
        return {"n": len(v), "clusters": g, "mean": mean, "se": math.nan, "t": math.nan}
    sums = np.asarray(list(groups.values()))
    counts = np.asarray([sizes[key] for key in groups])
    residual = sums - mean * counts
    se = math.sqrt(g / (g - 1) * float(np.sum(residual**2))) / len(v)
    return {
        "n": len(v),
        "clusters": g,
        "mean": mean,
        "se": se,
        "t": mean / se if se > 0 else math.nan,
    }


def years(rows: Iterable[Mapping]) -> list[int]:
    """The years of the rows' days, each once, in order.

    Args:
        rows: Rows with a ``day`` field as a date.
    """
    return sorted({row["day"].year for row in rows})
