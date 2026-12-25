"""The measures of the commodity, trend and relegation pool's paper (#3766).

``scripts/relegation_pool_study.py`` calls them on the pools of ``scripts/relegation_pool.py``.
Each one gives rows of ``results.jsonl``.
"""

from __future__ import annotations

import itertools
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bonds_events_credit_study import (  # noqa: E402
    BOOT_DRAWS,
    SEED,
    _aggregate,
    _boot_sr_diff,
    _summary,
)
from commodities_three_sleeves_study import DAILY_BLOCK, MONTHLY_BLOCK  # noqa: E402
from past_risk_study import Frame, _cut  # noqa: E402
from relegation_pool import (  # noqa: E402
    BETS,
    INDEX,
    MEMBERS,
    PLATINUM,
    TREND,
    Book,
    PoolPath,
)

from open_familyoffice.evaluation.stats import metrics  # noqa: E402

POOL = "pool"
CORE = (TREND, PLATINUM)  # the two members that the thesis chose for their records
DRAWN = (INDEX, BETS)  # the two members that the draw suggested
EXPECTED = {INDEX: 0.15, TREND: 0.66, PLATINUM: 0.43, BETS: -0.11}  # the thesis's own ratios
ALL_FOUR = "2007-01-05"  # the first day on which every member has a size
TURN = "2021-07-01"  # the day from which the record's page gives the pool's lower ratio
SPANS = (
    ("full", "1997-01-01", "2027-01-01"),
    ("1997-2006", "1997-01-01", ALL_FOUR),
    ("2007-2015", ALL_FOUR, "2016-01-01"),
    ("2016-2026", "2016-01-01", "2027-01-01"),
    ("all four", ALL_FOUR, "2027-01-01"),
    ("2016-June 2021", "2016-01-01", TURN),
    ("July 2021-2026", TURN, "2027-01-01"),
)
TESTED = ("full", "all four", "2016-2026")  # the spans on which two pools are compared


def name(members: tuple[str, ...]) -> str:
    """The name of a pool's series.

    Args:
        members: The pool's members.

    Returns:
        The pool's name, or the ids joined with a plus for a smaller pool.
    """
    return POOL if members == MEMBERS else "+".join(members)


def without(*gone: str) -> str:
    """The name of the pool without some members.

    Args:
        gone: The members left out.

    Returns:
        The series' name.
    """
    return name(tuple(s for s in MEMBERS if s not in gone))


def ratio(means: np.ndarray, vols: np.ndarray, corr: np.ndarray) -> float:
    """The Sharpe ratio of a sum of sleeves, from their ratios, volatilities and correlations.

    Args:
        means: Each sleeve's own Sharpe ratio.
        vols: Each sleeve's volatility in the sum.
        corr: The correlations between the sleeves.

    Returns:
        The sum's ratio.

    Examples:
        >>> round(ratio(np.array([0.5, 0.5]), np.array([1.0, 1.0]), np.eye(2)), 3)
        0.707
    """
    return float((means * vols).sum() / math.sqrt(vols @ corr @ vols))


def gap_split(frame: Frame) -> list[dict]:
    """The fall from the thesis's ratio to the result, in three parts, by span.

    The thesis assumed its members' ratios, equal volatilities and no correlation. Each part
    swaps one of these for what the pool held. It is the mean over the six orders of the swaps.

    Args:
        frame: The daily series.

    Returns:
        One ``gap`` row a span.
    """
    rows = []
    for label, lo, hi in (s for s in SPANS if s[0] in TESTED):
        ser, ppy = _cut(frame, lo, hi)
        x = np.array([ser[f"part {s}"] for s in MEMBERS])
        sd = x.std(axis=1, ddof=1)
        ends = {
            "ratios": (np.array([EXPECTED[s] for s in MEMBERS]), x.mean(1) / sd * ppy**0.5),
            "volatilities": (np.ones(len(MEMBERS)), sd),
            "correlations": (np.eye(len(MEMBERS)), np.corrcoef(x)),
        }
        parts = dict.fromkeys(ends, 0.0)
        orders = list(itertools.permutations(ends))
        for order in orders:
            at = dict.fromkeys(ends, 0)
            before = ratio(*(ends[k][0] for k in ends))
            for key in order:
                at[key] = 1
                after = ratio(*(ends[k][at[k]] for k in ends))
                parts[key] += (after - before) / len(orders)
                before = after
        rows.append({"kind": "gap", "span": label,
                     "expected": ratio(*(ends[k][0] for k in ends)),
                     "result": ratio(*(ends[k][1] for k in ends)), "parts": parts,
                     "corr": ends["correlations"][1].tolist(),
                     "ratios": dict(zip(MEMBERS, ends["ratios"][1].tolist(), strict=True)),
                     "vols": dict(zip(MEMBERS, (sd * ppy**0.5).tolist(), strict=True)),
                     "risk": dict(zip(MEMBERS, (np.cov(x).sum(1) / np.cov(x).sum()).tolist(),
                                      strict=True))})  # fmt: skip
    return rows


def span_rows(frames: dict[str, Frame], names: list[str]) -> list[dict]:
    """The summary of each pool and each member's part, by span and frequency.

    Args:
        frames: The daily and the monthly series.
        names: The pools.

    Returns:
        One ``span`` row for each span and frequency.
    """
    rows = []
    for (freq, frame), (label, lo, hi) in itertools.product(frames.items(), SPANS):
        ser, ppy = _cut(frame, lo, hi)
        series = {n: _summary(ser[n], ser["bills"], ppy) for n in names}
        parts = {s: {"excess": float(ser[f"part {s}"].mean() * ppy),
                     "vol": float(ser[f"part {s}"].std(ddof=1) * ppy**0.5)}
                 for s in MEMBERS}  # fmt: skip
        rows.append({"kind": "span", "freq": freq, "span": label, "ppy": ppy,
                     "periods": len(ser["bills"]), "series": series, "parts": parts,
                     "excess": float((ser[POOL] - ser["bills"]).mean() * ppy)})  # fmt: skip
    return rows


def compare(frames: dict[str, Frame]) -> list[dict]:
    """The pool's ratio less that of each rival, with paired bootstrap intervals.

    Args:
        frames: The daily and the monthly series.

    Returns:
        One ``versus`` row for each rival, span and frequency.
    """
    rivals = [*(without(s) for s in MEMBERS), TREND, name(CORE), name(DRAWN)]
    rows = []
    for (freq, frame), (label, lo, hi) in itertools.product(
        frames.items(), (s for s in SPANS if s[0] in TESTED)
    ):
        ser, ppy = _cut(frame, lo, hi)
        block = DAILY_BLOCK if freq == "daily" else MONTHLY_BLOCK
        for rival in dict.fromkeys(rivals):
            boot = _boot_sr_diff(ser[POOL], ser[rival], ser["bills"], ppy, block)
            rows.append({"kind": "versus", "freq": freq, "span": label, "rival": rival,
                         "boot": boot})  # fmt: skip
    return rows


def _resampled(x: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Draws of the mean and the deviation of each series, by circular blocks of days.

    Args:
        x: The series, one a row.
        rng: The random numbers.

    Returns:
        The draws: draw by series by mean and deviation.
    """
    n = x.shape[1]
    out = np.empty((BOOT_DRAWS, x.shape[0], 2))
    for k in range(BOOT_DRAWS):
        starts = rng.integers(0, n, size=math.ceil(n / DAILY_BLOCK))
        idx = ((starts[:, None] + np.arange(DAILY_BLOCK)) % n).ravel()[:n]
        out[k, :, 0], out[k, :, 1] = x[:, idx].mean(1), x[:, idx].std(1, ddof=1)
    return out


def fall(frame: Frame) -> dict:
    """The pool before and after the turn of 2021, and each member's part of the change.

    The two spans share no day, so each is resampled on its own.

    Args:
        frame: The daily series.

    Returns:
        One ``fall`` row. Each ``change`` is later less earlier, with a 95% interval.
    """
    rng = np.random.default_rng(SEED)
    seen, draws = [], []
    for label in ("2016-June 2021", "July 2021-2026"):
        lo, hi = next((lo, hi) for n, lo, hi in SPANS if n == label)
        ser, ppy = _cut(frame, lo, hi)
        x = np.array([ser[POOL] - ser["bills"], *(ser[f"part {s}"] for s in MEMBERS)])
        scale = np.array([ppy, ppy**0.5])
        seen.append(np.stack([x.mean(1), x.std(1, ddof=1)], axis=1) * scale)
        draws.append(_resampled(x, rng) * scale)
    row: dict = {"kind": "fall", "change": {}}
    for i, who in enumerate((POOL, *MEMBERS)):
        mean = draws[1][:, i, 0] - draws[0][:, i, 0]
        row["change"][who] = {
            "before": float(seen[0][i, 0]), "after": float(seen[1][i, 0]),
            "excess": float(seen[1][i, 0] - seen[0][i, 0]),
            "excess_ci": np.percentile(mean, [2.5, 97.5]).tolist(),
            "sharpe_before": float(seen[0][i, 0] / seen[0][i, 1]),
            "sharpe_after": float(seen[1][i, 0] / seen[1][i, 1]),
        }  # fmt: skip
    # Only the pool's ratio has an interval: a draw can hold no bets, and then that member's
    # volatility is 0.
    late, early = (d[:, 0, 0] / d[:, 0, 1] for d in reversed(draws))
    row["sharpe_ci"] = np.percentile(late - early, [2.5, 97.5]).tolist()
    return row


def overlap(full: dict, less: dict, bills: list[dict]) -> list[dict]:
    """The pool with and without the shared contracts in the index and in the trend sleeve.

    Args:
        full: The members' runs.
        less: The runs without the shared contracts.
        bills: The stored lines of the bill rate.

    Returns:
        One ``overlap`` row for each choice of the two sleeves and each span.
    """
    daily: dict[tuple[bool, bool], Frame] = {}
    for a, c in itertools.product((False, True), repeat=2):
        book = Book({**full, **({INDEX: less[INDEX]} if a else {}),
                     **({TREND: less[TREND]} if c else {})}, bills)  # fmt: skip
        daily[a, c] = frame_of(book, {POOL: book.pool()}, "daily")
    rows = []
    for (a, c), (label, lo, hi) in itertools.product(daily, (s for s in SPANS if s[0] in TESTED)):
        ser, ppy = _cut(daily[a, c], lo, hi)
        x = np.array([ser[f"part {s}"] for s in MEMBERS])
        row = {"kind": "overlap", "span": label, "index_without": a, "trend_without": c,
               "sharpe": _summary(ser[POOL], ser["bills"], ppy)["sharpe"],
               "corr": np.corrcoef(x).tolist(),
               "ratios": dict(zip(MEMBERS, (x.mean(1) / x.std(1, ddof=1) * ppy**0.5).tolist(),
                                  strict=True))}  # fmt: skip
        if a or c:  # the pool less the recorded one, on the days that both calendars hold
            both = sorted(set(daily[a, c][0]) & set(daily[False, False][0]))
            at = [dict(zip(daily[k][0], range(len(daily[k][0])), strict=True))
                  for k in ((a, c), (False, False))]  # fmt: skip
            days = [d for d in both if lo <= d < hi]
            one, base = (daily[k][1] for k in ((a, c), (False, False)))
            i, j = ([m[d] for d in days] for m in at)
            row["days"] = len(days)
            row["boot"] = _boot_sr_diff(one[POOL][i], base[POOL][j], base["bills"][j], ppy,
                                        DAILY_BLOCK)  # fmt: skip
        rows.append(row)
    return rows


def frame_of(book: Book, pools: dict[str, PoolPath], freq: str) -> Frame:
    """The daily or monthly series of some pools, of the bills and of each member's part.

    A part is the member's share of the pool's excess return, so it is summed and not compounded.

    Args:
        book: The members' runs.
        pools: The pools by name, with the portfolio's own.
        freq: ``daily`` or ``monthly``.

    Returns:
        The keys, and each series by name.
    """
    width = len("2026-01-01") if freq == "daily" else len("2026-01")
    keys, ser = _aggregate(
        book.times,
        {**{n: p.returns for n, p in pools.items()}, "bills": book.bills},
        lambda t: t[:width],
    )
    spot = {k: i for i, k in enumerate(keys)}
    at = np.array([spot[t[:width]] for t in book.times])
    for s in MEMBERS:
        ser[f"part {s}"] = np.bincount(at, pools[POOL].parts[s], minlength=len(keys))
    return keys, ser


def longest_fall(book: Book, pool: PoolPath, episode: dict) -> dict:
    """Each member's part of the pool's deepest fall, from its peak to its trough.

    Args:
        book: The members' runs.
        pool: The portfolio's pool.
        episode: The fall, with its ``peak`` and ``trough`` days.

    Returns:
        One ``fall parts`` row.
    """
    inside = np.array([episode["peak"] < t[:10] <= episode["trough"] for t in book.times])
    return {"kind": "fall parts", "parts": {s: float(x[inside].sum())
                                            for s, x in pool.parts.items()}}  # fmt: skip


def live_ratios(frame: Frame) -> list[dict]:
    """Each member's Sharpe ratio in the pool from the day on which it first earned something.

    On the full run, a member that joined late has zeros before it joined. They lower its ratio.

    Args:
        frame: The daily series.

    Returns:
        One ``live`` row a member, with its first day.
    """
    days, ser = frame
    rows = []
    for s in MEMBERS:
        first = days[int(np.flatnonzero(ser[f"part {s}"])[0])]
        own, ppy = _cut(frame, first, SPANS[0][2])
        x = own[f"part {s}"]
        rows.append({"kind": "live", "member": s, "first": first,
                     "sharpe": float(x.mean() / x.std(ddof=1) * ppy**0.5)})  # fmt: skip
    return rows


def evidence(book: Book, pools: dict[str, PoolPath]) -> list[dict]:
    """The chance that a pool's true ratio is above zero, by the harness's own formula.

    For one trial, the deflated Sharpe ratio is this probability.

    Args:
        book: The members' runs.
        pools: The pools by name.

    Returns:
        One ``evidence`` row for each span and pool, with the t-statistic of the mean.
    """
    rows = []
    for who, (label, lo, hi) in itertools.product((POOL, name(CORE), name(DRAWN)), SPANS):
        m = np.array([lo <= t[:10] < hi for t in book.times])
        x = (pools[who].returns - book.bills)[m]
        t = float(x.mean() / x.std(ddof=1) * len(x) ** 0.5)
        rows.append({"kind": "evidence", "pool": who, "span": label, "t": t,
                     "psr": metrics.psr(x.tolist())})  # fmt: skip
    return rows


def bet_days(book: Book) -> list[dict]:
    """The days on which a bet settled, and those that made money, by span.

    Args:
        book: The members' runs.

    Returns:
        One ``bets`` row a span.
    """
    rows = []
    for label, lo, hi in SPANS:
        x = np.array([v for t, v in zip(book.times, book.alone[BETS], strict=True)
                      if v and lo <= t[:10] < hi])  # fmt: skip
        rows.append({"kind": "bets", "span": label, "days": len(x), "up": int((x > 0).sum())})
    return rows
