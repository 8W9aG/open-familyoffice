"""Compute the recorded results for the ``futures-weekly-three-sources-invvol`` paper (#3324).

Reads the portfolio's record and writes ``results.jsonl``. The record holds the daily net
returns of the portfolio, its benchmark, the bills and each sleeve alone on the same days.
The questions are whether the portfolio adds value over its risk-parity sleeve alone, and
over the fixed-thirds mix of the same three sleeves.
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
from commodities_three_sleeves_study import (  # noqa: E402
    DAILY_BLOCK,
    DAILY_PPY,
    MONTHLY_BLOCK,
    MONTHLY_PPY,
    PAPER_TRADE_CONST,
    _drawdown,
    _episode,
    _mask,
)

ROOT = Path(__file__).resolve().parents[1]
UNIT = "futures-weekly-three-sources-invvol"
RP, ES, EURO = (
    "futures-risk-parity-commodities-vol-target",
    "es-speculator-sentiment",
    "euro-futures-speculator-extremes-weekly",
)
MEMBERS = (RP, ES, EURO)
SHORT = {RP: "rp", ES: "es", EURO: "euro"}
PAPER = ROOT / "papers" / UNIT
OUT = PAPER / "results.jsonl"
ALL_THREE = "2004-08-10"  # the euro sleeve's first trade
AFTER_SOURCES = "2013-01-01"  # the year after the last member source (Tornell & Yuan, 2012)
END = "2027-01-01"

# (label, first day, day after the last), on daily keys; monthly spans cut the same months.
SPANS = (
    ("full", "2000-08-31", END),
    ("all three", ALL_THREE, END),
    ("2000-2007", "2000-08-31", "2008-01-01"),
    ("2008-2012", "2008-01-01", AFTER_SOURCES),
    ("2013-2021", AFTER_SOURCES, "2022-01-01"),
    ("2022", "2022-01-01", "2023-01-01"),
    ("2023-2026", "2023-01-01", END),
    ("after sources", AFTER_SOURCES, END),
)
VERSUS = ("full", "all three", "after sources")
NAMES = ("eq", "bh", "thirds", *MEMBERS, "others")


def _versus(  # long-function: one row of paired tests against a reference series
    freq: str, label: str, keys: list[str], ser: dict[str, np.ndarray], ref: str
) -> dict:
    """Test whether the portfolio adds value over a reference series.

    Args:
        freq: ``daily`` or ``monthly``.
        label: The span's label in :data:`SPANS`.
        keys: Period keys.
        ser: Period returns by name.
        ref: The reference series: the risk-parity sleeve or the fixed-thirds mix.

    Returns:
        One ``versus`` row.
    """
    lo, hi = next((lo, hi) for name, lo, hi in SPANS if name == label)
    ppy, block = (DAILY_PPY, DAILY_BLOCK) if freq == "daily" else (MONTHLY_PPY, MONTHLY_BLOCK)
    m = _mask(keys, lo, hi)
    rf, eq, base = ser["bills"][m], ser["eq"][m], ser[ref][m]
    ex_eq, ex_base = eq - rf, base - rf
    k = float(ex_base.std(ddof=1) / ex_eq.std(ddof=1))  # the reference's risk over the book's
    base_dn, eq_up = rf + ex_base / k, rf + ex_eq * k
    lags = int(4 * (m.sum() / 100.0) ** (2.0 / 9.0))
    up_yr, up_se, up_t = _nw_mean_t(eq_up - base, lags, ppy)
    years = m.sum() / ppy
    return {
        "kind": "versus",
        "ref": ref,
        "freq": freq,
        "span": label,
        "periods": int(m.sum()),
        "k": k,
        "ref_dn_cagr": float(np.prod(1.0 + base_dn) ** (1.0 / years) - 1.0),
        "ref_dn_dd": float(_drawdown(base_dn).min()),
        "eq_up_cagr": float(np.prod(1.0 + eq_up) ** (1.0 / years) - 1.0),
        "eq_up_dd": float(_drawdown(eq_up).min()),
        "eq_up_minus_ref_yr": up_yr,
        "eq_up_minus_ref_se": up_se,
        "eq_up_minus_ref_t": up_t,
        "boot": _boot_sr_diff(eq, base, rf, ppy, block),
        "eq_on_ref": _nw_ols(ex_eq, ex_base, lags, ppy),
        "others_on_ref": _nw_ols(ser["others"][m] - rf, ex_base, lags, ppy),
    }


def _sleeves(keys: list[str], ser: dict[str, np.ndarray]) -> dict:
    """The sleeves' correlations and time out of the market, with all three in.

    Args:
        keys: Day keys.
        ser: Daily returns by name.

    Returns:
        One ``sleeves`` row.
    """
    m = _mask(keys, ALL_THREE, END)
    ex = {s: ser[s][m] - ser["bills"][m] for s in MEMBERS}
    return {
        "kind": "sleeves",
        "span": "all three",
        "corr": {
            f"{SHORT[a]}-{SHORT[b]}": float(np.corrcoef(ex[a], ex[b])[0, 1])
            for i, a in enumerate(MEMBERS)
            for b in MEMBERS[i + 1 :]
        },
        # A sleeve in bills has an excess return of zero, so that marks a day out of the market.
        "out_share": {SHORT[s]: float(np.mean(np.abs(ex[s]) < 1e-12)) for s in MEMBERS},
    }


def _slump(days: list[str], ser: dict[str, np.ndarray], episode: dict) -> dict:
    """Each series' return over the portfolio's deepest fall, from its peak to its trough.

    Args:
        days: Day keys.
        ser: Daily returns by name.
        episode: The portfolio's deepest fall, from :func:`_episode`.

    Returns:
        One ``slump`` row.
    """
    m = np.array([episode["peak"] < d <= episode["trough"] for d in days])
    return {
        "kind": "slump",
        "peak": episode["peak"],
        "trough": episode["trough"],
        **{n: float(np.prod(1.0 + ser[n][m]) - 1.0) for n in NAMES},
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
             **{n: float(np.prod(1.0 + ser[n][m]) - 1.0) for n in ("eq", "bh", "bills", "thirds",
                                                                    *MEMBERS)}}
        )  # fmt: skip
    return rows


def _paths(months: list[str], ser: dict[str, np.ndarray]) -> list[dict]:
    """Month-end growth of 1 and drawdown for Figure 1, over the whole record.

    Args:
        months: Month keys.
        ser: Monthly returns by name.

    Returns:
        One ``path`` row a month.
    """
    paths = {"eq": ser["eq"], "rp": ser[RP], "thirds": ser["thirds"], "bh": ser["bh"]}
    wealth = {k: np.cumprod(1.0 + v) for k, v in paths.items()}
    dd = {k: _drawdown(v) for k, v in paths.items()}
    return [
        {"kind": "path", "month": month,
         **{k: round(float(wealth[k][i]), 5) for k in paths},
         **{f"{k}_dd": round(float(dd[k][i]), 5) for k in paths}}
        for i, month in enumerate(months)
    ]  # fmt: skip


def _paper_trade(rows: list[dict], rec: dict) -> dict:
    """The years of paper trading that a one-sided 5% test with 80% power needs.

    Args:
        rows: The rows so far.
        rec: The portfolio's record.

    Returns:
        One ``paper trade`` row.
    """
    monthly = {
        r["span"]: r["series"] for r in rows if r["kind"] == "span" and r["freq"] == "monthly"
    }
    sharpes = {
        "record": rec["strategy, net"]["sharpe"],
        "monthly full": monthly["full"]["eq"]["sharpe"],
        "monthly after sources": monthly["after sources"]["eq"]["sharpe"],
    }
    # Scale the bootstrap error of each lead to one year. That error gives the years that a
    # one-sided 5% test with 80% power needs, as PAPER_TRADE_CONST does for a ratio.
    leads = {}
    for ref in (RP, "thirds"):
        lead = next(r for r in rows if r["kind"] == "versus" and r["ref"] == ref
                    and r["freq"] == "monthly" and r["span"] == "full")  # fmt: skip
        boot = lead["boot"]
        years = lead["periods"] / MONTHLY_PPY
        se_year = (boot["ci_hi"] - boot["ci_lo"]) / (2 * 1.96) * years**0.5
        leads[ref] = {
            "se_one_year": se_year,
            "years": PAPER_TRADE_CONST * (se_year / boot["sr_diff"]) ** 2,
        }
    return {
        "kind": "paper trade",
        "constant": PAPER_TRADE_CONST,
        "years": {k: PAPER_TRADE_CONST / s**2 for k, s in sharpes.items()},
        "half": PAPER_TRADE_CONST / (sharpes["monthly full"] / 2.0) ** 2,
        "leads": leads,
    }


def main() -> None:  # long-function: one deterministic pass over the record, row kind by kind
    """Compute every result and write ``results.jsonl``."""
    rec = json.loads((ROOT / "backtests" / "portfolios" / f"{UNIT}.json").read_text())
    times = [row[0] for row in rec["series"]]
    members = {s: np.array(rec["members"][s], dtype=float) for s in MEMBERS}
    series = {
        "eq": np.array([row[1] for row in rec["series"]], dtype=float),
        "bh": np.array([row[2] for row in rec["series"]], dtype=float),
        "bills": np.array(rec["bills"], dtype=float),
        **members,
        # Fixed thirds of the capital in each sleeve, rebalanced each bar, with no costs.
        "thirds": sum(members.values()) / 3.0,
        "others": (members[ES] + members[EURO]) / 2.0,
    }
    days, d_ser = _aggregate(times, series, lambda t: t[:10])
    months, m_ser = _aggregate(times, series, lambda t: t[:7])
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
            "weights": rec["weights"],
            "contributions": rec["contributions"],
            "checks": {c["name"]: c["reason"] for c in rec["checks"]},
            "first_trade": {
                SHORT[s]: days[int(np.argmax(np.abs(d_ser[s] - d_ser["bills"]) > 1e-12))]
                for s in MEMBERS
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
                 "series": {n: _summary(ser[n][m], ser["bills"][m], ppy) for n in NAMES}}
            )  # fmt: skip
        rows.extend(_versus(freq, label, keys, ser, ref) for ref in (RP, "thirds")
                    for label in VERSUS)  # fmt: skip
    rows.append(_sleeves(days, d_ser))
    episodes = {n: _episode(days, d_ser[n]) for n in ("eq", "bh", "thirds", *MEMBERS)}
    rows.append({"kind": "episode", "span": "full", **episodes})
    rows.append(_slump(days, d_ser, episodes["eq"]))
    rows.extend(_years(days, d_ser))
    rows.append(_paper_trade(rows, rec))
    rows.extend(_paths(months, m_ser))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} rows to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
