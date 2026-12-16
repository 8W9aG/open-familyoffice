"""Compute the recorded results for the ``commodities-weekly-three-sleeves-equal`` paper (#3235).

Reads the portfolio's record and writes ``results.jsonl``. The record holds the daily net
returns of the portfolio, its benchmark, the bills and each sleeve alone on the same days.
The question is whether the mix adds value over its gold sleeve alone.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bonds_events_credit_study import (  # noqa: E402
    _aggregate,
    _boot_sr_diff,
    _nw_mean_t,
    _nw_ols,
    _summary,
)

ROOT = Path(__file__).resolve().parents[1]
UNIT = "commodities-weekly-three-sleeves-equal"
GOLD, BROAD, BASE = (
    "gold-real-yield-shock-exit",
    "commodity-etfs-financial-conditions",
    "dbb-danish-rate-easing",
)
MEMBERS = (GOLD, BROAD, BASE)
SHORT = {GOLD: "gold", BROAD: "broad", BASE: "base"}
PAPER = ROOT / "papers" / UNIT
OUT = PAPER / "results.jsonl"
DAILY_PPY, MONTHLY_PPY = 252, 12
DAILY_BLOCK, MONTHLY_BLOCK = 63, 6
PAPER_TRADE_CONST = 6.18  # 6.18 / S^2 years at 5% one-sided and 80% power (paper-trading-length)
ALL_THREE = "2008-03-04"  # the base-metals sleeve's first trade in the portfolio
EDGE_END = "2020-01-01"  # the base-metals sleeve's graph edge saw no day after 2019-12-31
END = "2027-01-01"

# (label, first day, day after the last), on daily keys; monthly spans cut the same months.
SPANS = (
    ("full", "2004-11-19", END),
    ("all three", ALL_THREE, END),
    ("two sleeves", "2004-11-19", ALL_THREE),
    ("2008-2012", ALL_THREE, "2013-01-01"),
    ("2013-2015", "2013-01-01", "2016-01-01"),
    ("2016-2019", "2016-01-01", EDGE_END),
    ("2020-2026", EDGE_END, END),
)
VERSUS_GOLD = ("full", "all three", "2020-2026")


def _mask(keys: list[str], lo: str, hi: str) -> np.ndarray:
    """Select the keys in a span.

    Args:
        keys: Day (``YYYY-MM-DD``) or month (``YYYY-MM``) keys, in order.
        lo: First day of the span.
        hi: The day after the span's last.

    Returns:
        A boolean mask over the keys.
    """
    return np.array([lo[: len(k)] <= k < hi[: len(k)] for k in keys])


def _drawdown(returns: np.ndarray) -> np.ndarray:
    """Each period's fall from the wealth's peak so far.

    Args:
        returns: Period returns.

    Returns:
        The drawdowns, 0 or negative.
    """
    wealth = np.cumprod(1.0 + returns)
    return wealth / np.maximum.accumulate(wealth) - 1.0


def _tangency(ex_a: np.ndarray, ex_b: np.ndarray, ppy: int) -> dict[str, float]:
    """The weight on ``a`` in the two-asset portfolio of highest Sharpe ratio, and that ratio.

    Args:
        ex_a: Excess returns of the first asset.
        ex_b: Excess returns of the second asset.
        ppy: Periods per year.

    Returns:
        The weight on ``a`` (the rest is on ``b``) and the portfolio's annual Sharpe ratio.
    """
    mu = np.array([ex_a.mean(), ex_b.mean()])
    raw = np.linalg.solve(np.cov(np.vstack([ex_a, ex_b])), mu)
    w = raw / raw.sum()
    mix = w[0] * ex_a + w[1] * ex_b
    return {"weight": float(w[0]), "sharpe": float(mix.mean() / mix.std(ddof=1) * ppy**0.5)}


def _versus_gold(freq: str, label: str, keys: list[str], ser: dict[str, np.ndarray]) -> dict:
    """Test whether the portfolio, and its two other sleeves, add value over the gold sleeve.

    Args:
        freq: ``daily`` or ``monthly``.
        label: The span's label in :data:`SPANS`.
        keys: Period keys.
        ser: Period returns by name.

    Returns:
        One ``versus gold`` row.
    """
    lo, hi = next((lo, hi) for name, lo, hi in SPANS if name == label)
    ppy, block = (DAILY_PPY, DAILY_BLOCK) if freq == "daily" else (MONTHLY_PPY, MONTHLY_BLOCK)
    m = _mask(keys, lo, hi)
    rf, eq, gold = ser["bills"][m], ser["eq"][m], ser[GOLD][m]
    ex_eq, ex_gold = eq - rf, gold - rf
    # The other sleeves' equal mix. Before ALL_THREE the base sleeve holds bills, so half is bills.
    others = ser["others"][m] - rf
    k = float(ex_gold.std(ddof=1) / ex_eq.std(ddof=1))  # the gold sleeve's risk over the book's
    gold_dn, eq_up = rf + ex_gold / k, rf + ex_eq * k
    lags = int(4 * (m.sum() / 100.0) ** (2.0 / 9.0))
    up_yr, up_se, up_t = _nw_mean_t(eq_up - gold, lags, ppy)
    years = m.sum() / ppy
    return {
        "kind": "versus gold",
        "freq": freq,
        "span": label,
        "periods": int(m.sum()),
        "k": k,
        "gold_dn_cagr": float(np.prod(1.0 + gold_dn) ** (1.0 / years) - 1.0),
        "gold_dn_dd": float(_drawdown(gold_dn).min()),
        "eq_up_cagr": float(np.prod(1.0 + eq_up) ** (1.0 / years) - 1.0),
        "eq_up_dd": float(_drawdown(eq_up).min()),
        "eq_up_minus_gold_yr": up_yr,
        "eq_up_minus_gold_se": up_se,
        "eq_up_minus_gold_t": up_t,
        "boot_eq_minus_gold": _boot_sr_diff(eq, gold, rf, ppy, block),
        "spanning_others_on_gold": _nw_ols(others, ex_gold, lags, ppy),
        "eq_on_gold": _nw_ols(ex_eq, ex_gold, lags, ppy),
        "tangency_gold_others": _tangency(ex_gold, others, ppy),
    }


def _contributions(keys: list[str], ser: dict[str, np.ndarray]) -> dict:
    """Each sleeve's share of the mean excess return and of the variance, with all three in.

    Uses the equal mix of the sleeves alone, so the shares sum to 1.

    Args:
        keys: Day keys.
        ser: Daily returns by name.

    Returns:
        One ``contributions`` row.
    """
    m = _mask(keys, ALL_THREE, END)
    ex = {s: ser[s][m] - ser["bills"][m] for s in MEMBERS}
    # The equal mix of the sleeves alone, not the book, so that the shares sum to 1.
    mix = sum(ex.values()) / 3.0
    return {
        "kind": "contributions",
        "span": "all three",
        "return": {SHORT[s]: float(ex[s].mean() / 3.0 / mix.mean()) for s in MEMBERS},
        "risk": {
            SHORT[s]: float(np.cov(ex[s] / 3.0, mix)[0, 1] / mix.var(ddof=1)) for s in MEMBERS
        },
        "corr": {
            f"{SHORT[a]}-{SHORT[b]}": float(np.corrcoef(ex[a], ex[b])[0, 1])
            for i, a in enumerate(MEMBERS)
            for b in MEMBERS[i + 1 :]
        },
        # A sleeve in bills has an excess return of zero, so that marks a day out of the market.
        "both_out_share": {
            f"{SHORT[a]}-{SHORT[b]}": float(
                np.mean((np.abs(ex[a]) < 1e-12) & (np.abs(ex[b]) < 1e-12))
            )
            for i, a in enumerate(MEMBERS)
            for b in MEMBERS[i + 1 :]
        },
        "out_share": {SHORT[s]: float(np.mean(np.abs(ex[s]) < 1e-12)) for s in MEMBERS},
    }


def _episode(days: list[str], returns: np.ndarray) -> dict[str, str | float]:
    """The deepest drawdown: its peak, trough and recovery days.

    Args:
        days: Day keys.
        returns: Daily returns.

    Returns:
        The depth and the three days; the recovery is ``None`` while it lasts.
    """
    dd = _drawdown(returns)
    trough = int(dd.argmin())
    peak = int(np.argmax(np.cumprod(1.0 + returns)[: trough + 1]))
    after = np.nonzero(dd[trough:] >= 0.0)[0]
    return {
        "depth": float(dd[trough]),
        "peak": days[peak],
        "trough": days[trough],
        "recovered": days[trough + int(after[0])] if after.size else None,
    }


def _years(days: list[str], ser: dict[str, np.ndarray]) -> list[dict]:
    """Calendar-year returns of each series, net.

    Args:
        days: Day keys.
        ser: Daily returns by name.

    Returns:
        One ``year`` row a year.
    """
    rows = []
    for year in sorted({d[:4] for d in days}):
        m = np.array([d[:4] == year for d in days])
        rows.append(
            {"kind": "year", "year": year,
             **{n: float(np.prod(1.0 + ser[n][m]) - 1.0) for n in ("eq", "bh", "bills", *MEMBERS)}}
        )  # fmt: skip
    return rows


def _paths(months: list[str], ser: dict[str, np.ndarray]) -> list[dict]:
    """Month-end growth of 1 and drawdown for Figure 1, from the day all three sleeves trade.

    Args:
        months: Month keys.
        ser: Monthly returns by name.

    Returns:
        One ``path`` row a month.
    """
    m = _mask(months, ALL_THREE, END)
    rf = ser["bills"][m]
    ex_gold, ex_eq = ser[GOLD][m] - rf, ser["eq"][m] - rf
    paths = {
        "eq": ser["eq"][m],
        "gold": ser[GOLD][m],
        "bh": ser["bh"][m],
        "gold_dn": rf + ex_gold * ex_eq.std(ddof=1) / ex_gold.std(ddof=1),
    }
    wealth = {k: np.cumprod(1.0 + v) for k, v in paths.items()}
    dd = {k: _drawdown(v) for k, v in paths.items()}
    return [
        {"kind": "path", "month": month,
         **{k: round(float(wealth[k][i]), 5) for k in paths},
         **{f"{k}_dd": round(float(dd[k][i]), 5) for k in paths}}
        for i, month in enumerate(np.array(months)[m])
    ]  # fmt: skip


def main() -> None:  # long-function: one deterministic pass over the record, row kind by kind
    """Compute every result and write ``results.jsonl``."""
    rec = json.loads((ROOT / "backtests" / "portfolios" / f"{UNIT}.json").read_text())
    times = [row[0] for row in rec["series"]]
    bills = np.array(rec["bills"], dtype=float)
    members = {s: np.array(rec["members"][s], dtype=float) for s in MEMBERS}
    series = {
        "eq": np.array([row[1] for row in rec["series"]], dtype=float),
        "bh": np.array([row[2] for row in rec["series"]], dtype=float),
        "bills": bills,
        **members,
        "others": (members[BROAD] + members[BASE]) / 2.0,
        "gold+broad": (members[GOLD] + members[BROAD]) / 2.0,
        "gold+base": (members[GOLD] + members[BASE]) / 2.0,
        "mean of three": sum(members.values()) / 3.0,
    }
    days, d_ser = _aggregate(times, series, lambda t: t[:10])
    months, m_ser = _aggregate(times, series, lambda t: t[:7])
    names = ("eq", "bh", *MEMBERS, "others", "gold+broad", "gold+base", "mean of three")
    checks = {c["name"]: c for c in rec["checks"]}
    rows: list[dict] = [
        {
            "kind": "record",
            "verdict": rec["verdict"],
            "start": rec["start"][:10],
            "end": rec["end"][:10],
            "periods": rec["periods"],
            "months": len(months),
            "strategy_net": rec["strategy, net"],
            "buy_and_hold": rec["buy and hold"],
            "metrics": rec["metrics"],
            "factors": rec["factors"],
            "checks": {n: c["reason"] for n, c in checks.items()},
            "mean_of_three_track": {
                "corr": float(np.corrcoef(d_ser["eq"], d_ser["mean of three"])[0, 1]),
                "mean_abs_gap": float(np.mean(np.abs(d_ser["eq"] - d_ser["mean of three"]))),
            },
        }
    ]
    for freq, keys, ser, ppy in (
        ("daily", days, d_ser, DAILY_PPY),
        ("monthly", months, m_ser, MONTHLY_PPY),
    ):
        for label, lo, hi in SPANS:
            m = _mask(keys, lo, hi)
            rows.append(
                {"kind": "span", "freq": freq, "span": label, "periods": int(m.sum()),
                 "series": {n: _summary(ser[n][m], ser["bills"][m], ppy) for n in names}}
            )  # fmt: skip
        rows.extend(_versus_gold(freq, label, keys, ser) for label in VERSUS_GOLD)
    rows.append(_contributions(days, d_ser))
    slump = _mask(days, "2013-01-01", "2016-01-01")
    rows.append(
        {"kind": "out share", "span": "2013-2015",
         **{SHORT[s]: float(np.mean(np.abs(d_ser[s][slump] - d_ser["bills"][slump]) < 1e-12))
            for s in MEMBERS}}
    )  # fmt: skip
    m3 = _mask(days, ALL_THREE, END)
    rows.append(
        {"kind": "episode", "span": "all three",
         **{n: _episode(list(np.array(days)[m3]), d_ser[n][m3]) for n in ("eq", "bh", *MEMBERS)}}
    )  # fmt: skip
    rows.extend(_years(days, d_ser))
    monthly = {
        r["span"]: r["series"] for r in rows if r["kind"] == "span" and r["freq"] == "monthly"
    }
    sharpes = {
        "record": rec["strategy, net"]["sharpe"],
        "monthly full": monthly["full"]["eq"]["sharpe"],
        "monthly all three": monthly["all three"]["eq"]["sharpe"],
        "monthly 2020-2026": monthly["2020-2026"]["eq"]["sharpe"],
    }
    # Scale the bootstrap error of the lead over gold to one year. That error gives the years
    # that a one-sided 5% test with 80% power needs, as PAPER_TRADE_CONST does for a ratio.
    lead = next(r for r in rows if r["kind"] == "versus gold" and r["freq"] == "monthly"
                and r["span"] == "all three")  # fmt: skip
    boot = lead["boot_eq_minus_gold"]
    se_year = (boot["ci_hi"] - boot["ci_lo"]) / (2 * 1.96) * (lead["periods"] / MONTHLY_PPY) ** 0.5
    rows.append(
        {"kind": "paper trade", "constant": PAPER_TRADE_CONST,
         "years": {k: PAPER_TRADE_CONST / s**2 for k, s in sharpes.items()},
         "half": PAPER_TRADE_CONST / (sharpes["monthly all three"] / 2.0) ** 2,
         "lead_se_one_year": se_year,
         "lead_years": PAPER_TRADE_CONST * (se_year / boot["sr_diff"]) ** 2}
    )  # fmt: skip
    rows.extend(_paths(months, m_ser))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} rows to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
