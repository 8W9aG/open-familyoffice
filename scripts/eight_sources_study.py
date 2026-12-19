"""Compute the recorded results for the ``eight-sources-equal-risk`` paper (#3608).

Reads the portfolio's record and writes ``results.jsonl``. The record holds the net returns
of the pool, its benchmark, the bills and each member alone on the same bars. Most bars are
hourly, so the study sums them to days and months. It asks four questions. Does the pool
beat its best member? Does each source carry its share of the risk? How much does the
sizes' hindsight add? Does the high-yield fund's smooth price flatter the pool?

The pool's weighting is ``shared_pool``: each member trades at its fixed size. When the
members ask for more than the pool's capital, the pool scales each one down pro rata. A
linear rebuild is bills plus the sum of each size times the member's excess return. It
ignores the scale-down. The study reports how closely the rebuild tracks the record. It
uses the rebuild only as a yardstick, for a member's removal and for other sizes.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bonds_events_credit_study import _aggregate, _boot_sr_diff, _summary  # noqa: E402
from commodities_three_sleeves_study import (  # noqa: E402
    DAILY_BLOCK,
    MONTHLY_BLOCK,
    MONTHLY_PPY,
    PAPER_TRADE_CONST,
    _drawdown,
    _episode,
    _mask,
)

ROOT = Path(__file__).resolve().parents[1]
UNIT = "eight-sources-equal-risk"
PAPER = ROOT / "papers" / UNIT
OUT = PAPER / "results.jsonl"
SPEC = ROOT / "registry" / "portfolios" / f"{UNIT}.yaml"
RECORD = ROOT / "backtests" / "portfolios" / f"{UNIT}.json"
CRYPTO, KALSHI, FOOTBALL, QUALITY, FOMC, CREDIT, FUTURES, GOLD = (
    "crypto-dollar-falling",
    "kalshi-gdp-stock-quarter",
    "football-odds-dispersion-named-books",
    "gross-profitability-sp100",
    "pre-fomc-drift-hourly",
    "vwehx-lending-standards",
    "futures-risk-parity-commodities-vol-target",
    "gold-real-yield-shock-exit",
)
MEMBERS = (CRYPTO, KALSHI, FOOTBALL, QUALITY, FOMC, CREDIT, FUTURES, GOLD)
OVERLAP = (QUALITY, FUTURES, GOLD)  # the three that share two shares of the risk
TARGET_VOL = 0.02  # each member's risk a year, before the overlap's two-thirds
OVERLAP_SHARE = 2.0 / 3.0
WARM_UP = 365  # the days of a member's own record before an ex-ante size exists
IDLE = 1e-12  # an excess return this small marks a bar out of the market
END = "2027-01-01"
ALL_EIGHT = "2021-07-02"  # the Kalshi member's first trade
SPANS = (
    ("full", "1990-10-02", END),
    ("1990-1999", "1990-10-02", "2000-01-01"),
    ("2000-2015", "2000-01-01", "2016-01-01"),
    ("2016-2026", "2016-01-01", END),
    ("all eight", ALL_EIGHT, END),
)
VERSUS = ("full", "2016-2026", "all eight")  # the spans on which to compare the best member
COVID = ("2020-02-17", "2020-03-23")  # the thesis's dates of the fall against bills
GFC = ("2008-09-01", "2009-03-31")  # the crisis of 2008, from Lehman to the stock market's low
LO_LAGS = 11  # monthly autocorrelations that Lo's (2002) annual ratio reads: q - 1 for q = 12


def _ppy(keys: list[str]) -> float:
    """The days a year that a span of day keys really holds.

    Crypto and football trade at weekends, so a year holds 252 to 365 day keys.

    Args:
        keys: The span's day keys, in order.

    Returns:
        The day keys a year.
    """
    years = (np.datetime64(keys[-1]) - np.datetime64(keys[0])).astype(int) + 1
    return len(keys) / (years / 365.25)


def _first_trade(days: list[str], ser: dict[str, np.ndarray]) -> dict[str, str]:
    """Each member's first day out of bills.

    Args:
        days: Day keys.
        ser: Daily returns by name.

    Returns:
        The first day by member.
    """
    return {s: days[int(np.argmax(np.abs(ser[s] - ser["bills"]) > IDLE))] for s in MEMBERS}


def _rebuild(ser: dict[str, np.ndarray], sizes: dict[str, np.ndarray | float]) -> np.ndarray:
    """The linear pool: bills plus each size times its member's excess return.

    Args:
        ser: Returns by name, on one calendar.
        sizes: Each member's size, a constant or one value a period.

    Returns:
        The rebuilt pool's returns.
    """
    rf = ser["bills"]
    return rf + sum(sizes[s] * (ser[s] - rf) for s in sizes)


def _ex_ante_sizes(days: list[str], ser: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Each member's size from its own past only: the record's rule on an expanding window.

    The record's size is 2% over the member's volatility on its whole record, from its first
    trade. Here the volatility reads only the days before, and the size is 0 until the member
    has :data:`WARM_UP` days of record.

    Args:
        days: Day keys.
        ser: Daily returns by name.

    Returns:
        Each member's size a day.
    """
    first = _first_trade(days, ser)
    when = np.array(days, dtype="datetime64[D]")
    out = {}
    for s in MEMBERS:
        start = days.index(first[s])
        ex = (ser[s] - ser["bills"])[start:]
        # The mean and variance of the days before each day, from running sums.
        n = np.arange(len(ex), dtype=float)
        total = np.concatenate([[0.0], np.cumsum(ex)[:-1]])
        square = np.concatenate([[0.0], np.cumsum(ex**2)[:-1]])
        with np.errstate(divide="ignore", invalid="ignore"):
            var = square / n - (total / n) ** 2
            span = (when[start:] - when[start]).astype(float) / 365.25
            vol = np.sqrt(var * n / span)  # the rule's annualisation: the days a year it holds
            size = np.where(n >= WARM_UP, TARGET_VOL / vol, 0.0)
        size *= OVERLAP_SHARE if s in OVERLAP else 1.0
        out[s] = np.concatenate([np.zeros(start), size])
    return out


def _lo_sharpe(ex: np.ndarray) -> dict[str, float]:
    """The annual Sharpe ratio from monthly excess returns, with and without Lo's correction.

    Lo (2002, eq. 18) annualises a monthly ratio by
    ``q / sqrt(q + 2 * sum_k (q - k) * rho_k)`` with ``q = 12``, in place of ``sqrt(12)``.

    Args:
        ex: Monthly excess returns.

    Returns:
        The naive ratio, the ratio corrected on all the lags and on the first lag alone, and
        the autocorrelations.
    """
    q = MONTHLY_PPY
    rho = [float(np.corrcoef(ex[:-k], ex[k:])[0, 1]) for k in range(1, LO_LAGS + 1)]
    eta = q / math.sqrt(q + 2.0 * sum((q - k) * r for k, r in enumerate(rho, start=1)))
    eta_one = q / math.sqrt(q + 2.0 * (q - 1) * rho[0])  # the first lag alone
    monthly = float(ex.mean() / ex.std(ddof=1))
    return {
        "naive": monthly * math.sqrt(q),
        "lo": monthly * eta,
        "lo_first": monthly * eta_one,
        "rho": rho,
    }


def _spans(days: list[str], d: dict[str, np.ndarray],
           months: list[str], mo: dict[str, np.ndarray]) -> list[dict]:  # fmt: skip
    """The summary of every series on each span, daily and monthly.

    Args:
        days: Day keys.
        d: Daily returns by name.
        months: Month keys.
        mo: Monthly returns by name.

    Returns:
        One ``span`` row a span and frequency.
    """
    rows = []
    for label, lo, hi in SPANS:
        m = _mask(days, lo, hi)
        keys = [k for k, x in zip(days, m, strict=True) if x]
        ppy = _ppy(keys)
        names = ("eq", "lin", "ex_ante", *MEMBERS)
        rows.append({"kind": "span", "freq": "daily", "span": label, "periods": int(m.sum()),
                     "ppy": ppy, "first": keys[0], "last": keys[-1],
                     "corr_eq_lin": float(np.corrcoef(d["eq"][m] - d["bills"][m],
                                                      d["lin"][m] - d["bills"][m])[0, 1]),
                     "series": {n: _summary(d[n][m], d["bills"][m], ppy)
                                for n in names}})  # fmt: skip
        mm = _mask(months, lo, hi)
        rows.append({"kind": "span", "freq": "monthly", "span": label, "periods": int(mm.sum()),
                     "series": {n: _summary(mo[n][mm], mo["bills"][mm], MONTHLY_PPY)
                                for n in names}})  # fmt: skip
    return rows


def _versus(days: list[str], d: dict[str, np.ndarray],
            months: list[str], mo: dict[str, np.ndarray]) -> list[dict]:  # fmt: skip
    """The pool against its best member on each span of :data:`VERSUS`.

    The best member is the one with the highest daily Sharpe ratio on that span.

    Args:
        days: Day keys.
        d: Daily returns by name.
        months: Month keys.
        mo: Monthly returns by name.

    Returns:
        One ``versus`` row a span and frequency.
    """
    rows = []
    for label in VERSUS:
        lo, hi = next((lo, hi) for name, lo, hi in SPANS if name == label)
        m = _mask(days, lo, hi)
        ppy = _ppy([k for k, x in zip(days, m, strict=True) if x])
        rf = d["bills"][m]
        sharpe = {s: _summary(d[s][m], rf, ppy)["sharpe"] for s in MEMBERS}
        best = max(sharpe, key=lambda s: sharpe[s])
        mm = _mask(months, lo, hi)
        for freq, ser, mask, p, block in (
            ("daily", d, m, round(ppy), DAILY_BLOCK),
            ("monthly", mo, mm, MONTHLY_PPY, MONTHLY_BLOCK),
        ):
            rows.append({"kind": "versus", "span": label, "freq": freq, "best": best,
                         "periods": int(mask.sum()),
                         "boot": _boot_sr_diff(ser["eq"][mask], ser[best][mask],
                                               ser["bills"][mask], p, block)})  # fmt: skip
    return rows


def _shares(days: list[str], d: dict[str, np.ndarray], sizes: dict[str, float]) -> list[dict]:
    """Each member's share of the rebuilt pool's risk and return, on each span.

    A member's share of the risk is the covariance of its sized excess return with the
    pool's, over the pool's variance. The shares sum to 1.

    Args:
        days: Day keys.
        d: Daily returns by name.
        sizes: Each member's size in the record.

    Returns:
        One ``shares`` row a span.
    """
    rows = []
    for label, lo, hi in SPANS:
        m = _mask(days, lo, hi)
        rf = d["bills"][m]
        x = np.column_stack([sizes[s] * (d[s][m] - rf) for s in MEMBERS])
        cov = np.cov(x.T)
        mean = x.mean(axis=0)
        rows.append({"kind": "shares", "span": label,
                     "risk": dict(zip(MEMBERS, (cov.sum(axis=1) / cov.sum()).tolist(),
                                      strict=True)),
                     "return": dict(zip(MEMBERS, (mean / mean.sum()).tolist(), strict=True)),
                     "vol": dict(zip(MEMBERS, (np.sqrt(np.diag(cov)) * math.sqrt(
                         _ppy([k for k, y in zip(days, m, strict=True) if y]))).tolist(),
                         strict=True))})  # fmt: skip
    return rows


def _drop_one(days: list[str], d: dict[str, np.ndarray], sizes: dict[str, float]) -> list[dict]:
    """The rebuilt pool's Sharpe ratio with each member left out, the others' sizes unchanged.

    Args:
        days: Day keys.
        d: Daily returns by name.
        sizes: Each member's size in the record.

    Returns:
        One ``drop`` row a span.
    """
    rows = []
    for label, lo, hi in SPANS[3:]:
        m = _mask(days, lo, hi)
        ppy = _ppy([k for k, x in zip(days, m, strict=True) if x])
        sub = {k: v[m] for k, v in d.items()}
        full = _summary(_rebuild(sub, sizes), sub["bills"], ppy)["sharpe"]
        without = {
            s: _summary(_rebuild(sub, {k: v for k, v in sizes.items() if k != s}),
                        sub["bills"], ppy)["sharpe"]
            for s in MEMBERS
        }  # fmt: skip
        rows.append({"kind": "drop", "span": label, "all": full, "without": without})
    return rows


def _corr(days: list[str], d: dict[str, np.ndarray]) -> dict:
    """The correlations of the members' weekly excess returns, with all eight trading.

    Args:
        days: Day keys.
        d: Daily returns by name.

    Returns:
        One ``corr`` row.
    """
    m = _mask(days, ALL_EIGHT, END)
    week = [str(np.datetime64(k, "W")) for k, x in zip(days, m, strict=True) if x]
    sub = {s: d[s][m] - d["bills"][m] for s in MEMBERS}
    _, wk = _aggregate(week, sub, lambda t: t)
    mat = np.corrcoef(np.vstack([wk[s] for s in MEMBERS]))
    off = mat[np.triu_indices(len(MEMBERS), 1)]
    return {"kind": "corr", "span": "all eight", "weeks": len(wk[CRYPTO]),
            "matrix": mat.tolist(), "mean": float(off.mean()),
            "min": float(off.min()), "max": float(off.max())}  # fmt: skip


def _smoothing(months: list[str], mo: dict[str, np.ndarray], d: dict[str, np.ndarray]) -> dict:
    """The high-yield fund's autocorrelation, and Lo's annual Sharpe ratio of it and the pool.

    Args:
        months: Month keys.
        mo: Monthly returns by name.
        d: Daily returns by name.

    Returns:
        One ``smoothing`` row.
    """
    out: dict = {"kind": "smoothing"}
    ex = d[CREDIT] - d["bills"]
    active = ex[np.abs(ex) > IDLE]
    out["credit_daily_rho"] = [float(np.corrcoef(active[:-k], active[k:])[0, 1]) for k in (1, 2, 3)]
    out["credit_daily_days"] = int(active.size)
    for label in VERSUS:
        lo, hi = next((lo, hi) for name, lo, hi in SPANS if name == label)
        mm = _mask(months, lo, hi)
        out[label] = {n: _lo_sharpe(mo[n][mm] - mo["bills"][mm]) for n in ("eq", CREDIT)}
    return out


def _window(days: list[str], d: dict[str, np.ndarray], sizes: dict[str, float],
            lo: str, hi: str, name: str) -> dict:  # fmt: skip
    """The pool and each member's part of it over one window of days, both ends included.

    A member's part is the sum of its sized daily excess returns. To first order, the parts
    and the bills add up to the rebuilt pool's simple return.

    Args:
        days: Day keys.
        d: Daily returns by name.
        sizes: Each member's size in the record.
        lo: The first day.
        hi: The last day.
        name: The window's label.

    Returns:
        One ``window`` row.
    """
    m = np.array([lo <= k <= hi for k in days])
    rf = d["bills"][m]
    excess = np.cumprod(1.0 + d["eq"][m]) / np.cumprod(1.0 + rf)
    return {"kind": "window", "name": name, "first": lo, "last": hi,
            "eq": float(np.prod(1.0 + d["eq"][m]) - 1.0),
            "eq_over_bills": float(excess[-1] - 1.0),
            "eq_over_bills_low": float((excess / np.maximum.accumulate(
                np.concatenate([[1.0], excess]))[1:]).min() - 1.0),
            "parts": {s: float(sizes[s] * (d[s][m] - rf).sum()) for s in MEMBERS},
            "alone": {s: float(np.prod(1.0 + d[s][m]) - 1.0) for s in MEMBERS}}  # fmt: skip


def _paths(months: list[str], mo: dict[str, np.ndarray], first: dict[str, str]) -> list[dict]:
    """Month-end growth of 1, the fall from peak, and the sources trading, for Figure 1.

    Args:
        months: Month keys.
        mo: Monthly returns by name.
        first: Each member's first trade.

    Returns:
        One ``path`` row a month.
    """
    paths = {"eq": mo["eq"], "best": mo[CRYPTO], "credit": mo[CREDIT], "bills": mo["bills"]}
    wealth = {k: np.cumprod(1.0 + v) for k, v in paths.items()}
    dd = {k: _drawdown(v) for k, v in paths.items()}
    return [
        {"kind": "path", "month": month,
         "sources": sum(first[s][:7] <= month for s in MEMBERS),
         **{k: round(float(wealth[k][i]), 5) for k in paths},
         **{f"{k}_dd": round(float(dd[k][i]), 5) for k in paths}}
        for i, month in enumerate(months)
    ]  # fmt: skip


def _paper_trade(rec: dict, rows: list[dict]) -> dict:
    """The years of paper trading that a one-sided 5% test with 80% power needs.

    Args:
        rec: The portfolio's record.
        rows: The rows so far.

    Returns:
        One ``paper trade`` row.
    """
    monthly = {r["span"]: r["series"]["eq"]["sharpe"]
               for r in rows if r["kind"] == "span" and r["freq"] == "monthly"}  # fmt: skip
    smooth = next(r for r in rows if r["kind"] == "smoothing")
    sharpes = {
        "monthly full": monthly["full"],
        "monthly 2016-2026": monthly["2016-2026"],
        "monthly all eight": monthly["all eight"],
        "lo full": smooth["full"]["eq"]["lo"],
    }
    lead = next(r for r in rows if r["kind"] == "versus" and r["span"] == "2016-2026"
                and r["freq"] == "monthly")["boot"]  # fmt: skip
    years = next(r for r in rows if r["kind"] == "versus" and r["span"] == "2016-2026"
                 and r["freq"] == "monthly")["periods"] / MONTHLY_PPY  # fmt: skip
    se_year = (lead["ci_hi"] - lead["ci_lo"]) / (2 * 1.96) * years**0.5
    return {
        "kind": "paper trade",
        "constant": PAPER_TRADE_CONST,
        "record_sharpe": rec["strategy, net"]["sharpe"],
        "years": {k: PAPER_TRADE_CONST / s**2 for k, s in sharpes.items()},
        "half": PAPER_TRADE_CONST / (sharpes["monthly all eight"] / 2.0) ** 2,
        "lead_se_one_year": se_year,
        "lead_years": PAPER_TRADE_CONST * (se_year / lead["sr_diff"]) ** 2,
    }


def main() -> None:  # long-function: one deterministic pass over the record, row kind by kind
    """Compute every result and write ``results.jsonl``."""
    rec = json.loads(RECORD.read_text(encoding="utf-8"))
    sizes = {s: float(v) for s, v in yaml.safe_load(SPEC.read_text())["pool"]["sizes"].items()}
    times = [row[0] for row in rec["series"]]
    series = {
        "eq": np.array([row[1] for row in rec["series"]], dtype=float),
        "bills": np.array(rec["bills"], dtype=float),
        **{s: np.array(rec["members"][s], dtype=float) for s in MEMBERS},
    }
    days, d = _aggregate(times, series, lambda t: t[:10])
    months, mo = _aggregate(times, series, lambda t: t[:7])
    d["lin"] = _rebuild(d, sizes)
    d["ex_ante"] = _rebuild(d, _ex_ante_sizes(days, d))
    for name in ("lin", "ex_ante"):  # compound the rebuilt days to months
        _, extra = _aggregate(days, {name: d[name]}, lambda t: t[:7])
        mo[name] = extra[name]
    first = _first_trade(days, d)
    rows: list[dict] = [{
        "kind": "record", "verdict": rec["verdict"], "start": rec["start"][:10],
        "end": rec["end"][:10], "periods": rec["periods"], "days": len(days),
        "months": len(months), "strategy_net": rec["strategy, net"],
        "metrics": rec["metrics"], "weights": rec["weights"],
        "contributions": rec["contributions"],
        "checks": {c["name"]: {"passed": c["passed"], "reason": c["reason"]}
                   for c in rec["checks"]},
        "sizes": sizes, "first_trade": first,
        "hourly_share": float(np.mean([t[11:13] not in ("00", "04", "05") for t in times])),
    }]  # fmt: skip
    rows.extend(_spans(days, d, months, mo))
    rows.extend(_versus(days, d, months, mo))
    rows.extend(_shares(days, d, sizes))
    rows.extend(_drop_one(days, d, sizes))
    rows.append(_corr(days, d))
    rows.append(_smoothing(months, mo, d))
    rows.append({"kind": "episode", **_episode(days, d["eq"])})
    rows.append(_window(days, d, sizes, *COVID, "covid"))
    rows.append(_window(days, d, sizes, *GFC, "gfc"))
    rows.append(_paper_trade(rec, rows))
    rows.extend(_paths(months, mo, first))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} rows to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
