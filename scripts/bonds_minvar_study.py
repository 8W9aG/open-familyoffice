"""Compute the recorded results for the ``bonds-hourly-events-credit-minvar`` paper (#3564).

It reads three records. The first is the portfolio. The second is its family's other trial,
``bonds-hourly-events-credit-equal``. The third is the portfolio before #3552. Then it writes
``results.jsonl``. The helpers come from the equal-weight paper's study, so that both papers
measure in the same way.
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bonds_events_credit_study import (  # noqa: E402
    BOOT_DRAWS,
    DAILY_BLOCK,
    DAILY_PPY,
    MEMBERS,
    MONTHLY_BLOCK,
    MONTHLY_PPY,
    PAPER_TRADE_CONST,
    SEED,
    _aggregate,
    _boot_sr_diff,
    _nw_mean_t,
    _nw_ols,
    _summary,
)

from open_familyoffice.evaluation.stats import metrics  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "bonds-hourly-events-credit-minvar"
TWIN = "bonds-hourly-events-credit-equal"
RECORD = f"backtests/portfolios/{UNIT}.json"
# The last commit before #3552 changed the clock; git history keeps its record unchanged.
OLD_REF = "7a546a35^"
PAPER = ROOT / "papers" / UNIT
OUT = PAPER / "results.jsonl"
ACTIVE_EPS = 1e-12  # a sleeve whose bar return differs from the bill by more is in the market
BOOK_EPS = 1e-7  # the book's returns are rounded to 7 places, so a smaller gap from the bill is 0
TLT_START = "2002-07-30"  # the first hourly TLT bar; before it, only the credit sleeve can trade

DAILY_SPANS = (
    ("1980-2026", "1980-01-01", "2027-01-01"),
    ("1990-2026", "1990-07-03", "2027-01-01"),
    ("1990-2002", "1990-07-03", "2002-07-30"),
    ("2002-2026", "2002-07-30", "2027-01-01"),
    ("2002-2013", "2002-07-30", "2014-01-01"),
    ("2014-2026", "2014-01-01", "2027-01-01"),
)
MONTHLY_SPANS = (
    ("1980-2026", "1980-01", "2027-01"),
    ("1990-2026", "1990-07", "2027-01"),
    ("1990-2002", "1990-07", "2002-08"),
    ("2002-2026", "2002-08", "2027-01"),
    ("2002-2013", "2002-08", "2014-01"),
    ("2014-2026", "2014-01", "2027-01"),
)
TEST_SPANS = ("1980-2026", "1990-2026", "2002-2026", "2014-2026")


def _load(rel: str) -> dict:
    """Load a JSON file relative to the repository root.

    Args:
        rel: Relative path from the repository root.

    Returns:
        The parsed JSON.
    """
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _load_old() -> dict:
    """Load the portfolio's record as it was before #3552, from git history.

    Returns:
        The parsed JSON of the earlier record.
    """
    text = subprocess.run(
        ["git", "show", f"{OLD_REF}:{RECORD}"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return json.loads(text)


def _bar_sharpe(ex: np.ndarray) -> float:
    """The Sharpe ratio of one bar's excess returns, not annualised.

    Args:
        ex: Excess returns.

    Returns:
        The mean over the standard deviation.
    """
    return float(np.mean(ex) / np.std(ex, ddof=1))


def _dsr_rows(ex: dict[str, np.ndarray], ex_d: dict[str, np.ndarray]) -> dict[str, float]:
    """The deflated Sharpe ratio of the book over one trial and over the family's two.

    Args:
        ex: Bar excess returns of ``mv`` and ``eq``.
        ex_d: Daily excess returns of ``mv`` and ``eq``.

    Returns:
        The probabilistic and deflated Sharpe ratios, per bar and daily.
    """
    var_bar = float(np.var([_bar_sharpe(ex["mv"]), _bar_sharpe(ex["eq"])], ddof=1))
    var_d = float(np.var([_bar_sharpe(ex_d["mv"]), _bar_sharpe(ex_d["eq"])], ddof=1))
    return {
        "psr_1trial_bar": float(metrics.psr(ex["mv"], 0.0)),
        "dsr_2trials_bar": float(metrics.dsr(ex["mv"], 2, var_bar)),
        "psr_1trial_daily": float(metrics.psr(ex_d["mv"], 0.0)),
        "dsr_2trials_daily": float(metrics.dsr(ex_d["mv"], 2, var_d)),
    }


def _versus_row(  # long-function: matched risk, bootstrap and regression for one pair and span
    freq: str,
    span: str,
    other: str,
    r1: np.ndarray,
    r2: np.ndarray,
    rf: np.ndarray,
    ppy: int,
    block_len: int,
) -> dict:
    """Compare the book with one yardstick on one span.

    Args:
        freq: ``daily`` or ``monthly``.
        span: The span's label.
        other: The yardstick's name, ``bh`` or ``eq``.
        r1: The book's returns.
        r2: The yardstick's returns.
        rf: The bill returns.
        ppy: Periods per year.
        block_len: The bootstrap's block length.

    Returns:
        One row of ``results.jsonl``.
    """
    ex1, ex2 = r1 - rf, r2 - rf
    # Scale the yardstick to the book's volatility, so drawdowns compare at one risk.
    k = float(np.std(ex2, ddof=1) / np.std(ex1, ddof=1))
    scaled = rf + ex2 / k
    years = len(r1) / ppy
    wealth = np.cumprod(1.0 + scaled)
    lags = int(4 * (len(r1) / 100.0) ** (2.0 / 9.0))
    diff_yr, diff_se, diff_t = _nw_mean_t((rf + k * ex1) - r2, lags, ppy)
    return {
        "kind": "versus",
        "freq": freq,
        "span": span,
        "other": other,
        "periods": len(r1),
        "k": k,
        "other_scaled_cagr": float(wealth[-1] ** (1.0 / years) - 1.0),
        "other_scaled_dd": float(np.min(wealth / np.maximum.accumulate(wealth) - 1.0)),
        "diff_up_yr": diff_yr,
        "diff_up_se": diff_se,
        "diff_up_t": diff_t,
        **_boot_sr_diff(r1, r2, rf, ppy, block_len),
        **_nw_ols(ex1, ex2, lags, ppy),
    }


def _activity_row(times: list[str], ex: np.ndarray, members: dict[str, np.ndarray]) -> dict:
    """How often each set of sleeves holds risk, and the weight the book gives it then.

    The record keeps only the mean weights. So, on the bars of each set of active sleeves,
    fit the book's excess return on those sleeves' excess returns, with no intercept. The fit
    gives the weights that the book held on those bars.

    Args:
        times: Per-bar timestamps.
        ex: The book's bar excess returns.
        members: Each member's bar excess returns.

    Returns:
        One row of ``results.jsonl``.
    """
    since = np.array([t >= TLT_START for t in times])
    # Count from the first TLT bar above, so every sleeve can hold risk on the bars counted.
    active = {k: np.abs(v) > ACTIVE_EPS for k, v in members.items()}
    patterns = ["".join("1" if active[k][i] else "0" for k in MEMBERS) for i in range(len(ex))]
    shares = Counter(p for p, s in zip(patterns, since, strict=True) if s)
    total = int(since.sum())
    fitted: dict[str, dict[str, float]] = {}
    for pattern in sorted(shares):
        held = [k for k, bit in zip(MEMBERS, pattern, strict=True) if bit == "1"]
        mask = np.array([p == pattern for p in patterns]) & since
        if not held:
            continue
        x = np.column_stack([members[k][mask] for k in held])
        beta = np.linalg.lstsq(x, ex[mask], rcond=None)[0]
        fitted[pattern] = {k: float(b) for k, b in zip(held, beta, strict=True)}
    return {
        "kind": "activity",
        "order": list(MEMBERS),
        "bars_2002_2026": total,
        "pattern_bars": {p: int(n) for p, n in sorted(shares.items())},
        "pattern_share": {p: n / total for p, n in sorted(shares.items())},
        "fitted_weights": fitted,
    }


def _clock_rows(  # long-function: compares the two clocks bar by bar, by pattern and by year
    times: list[str],
    new: np.ndarray,
    old_rec: dict,
    bills: np.ndarray,
    members: dict[str, np.ndarray],
) -> list[dict]:
    """Compare the book under the old clock (#3552) with the book under the new one.

    Args:
        times: Per-bar timestamps of the new record.
        new: The new book's bar returns.
        old_rec: The record before #3552.
        bills: The bill returns of the new record.
        members: Each member's bar excess returns, from the new record.

    Returns:
        Rows of ``results.jsonl``.
    """
    old_times = [row[0] for row in old_rec["series"]]
    # The two runs share their grid up to the last days, where the data's end moved.
    n = next(i for i, (a, b) in enumerate(zip(times, old_times, strict=False)) if a != b)
    old = np.array([row[1] for row in old_rec["series"]][:n], dtype=float)
    cut_new, rf = new[:n], bills[:n]
    credit_on = np.abs(members[MEMBERS[2]][:n]) > ACTIVE_EPS
    old_risky = np.abs(old - rf) > BOOK_EPS
    # Before TLT trades, the old book should hold VWEHX exactly when the credit sleeve does.
    # Each run of bars where it does not starts on the day the old book switched by itself.
    early = np.array([t < TLT_START for t in times[:n]])
    apart = early & (old_risky != credit_on)
    switches = [times[i][:10] for i in range(1, n) if apart[i] and not apart[i - 1]]
    by_year: dict[str, list[float]] = {}
    for t, a, b in zip(times[:n], cut_new, old, strict=True):
        acc = by_year.setdefault(t[:4], [1.0, 1.0])
        acc[0] *= 1.0 + float(a)
        acc[1] *= 1.0 + float(b)
    rows = [
        {
            "kind": "clock",
            "bars_compared": n,
            "bars_differ": int((np.abs(cut_new - old) > BOOK_EPS).sum()),
            "early_switches": switches,
            "old_net": old_rec["strategy, net"],
            "old_verdict": old_rec["verdict"],
            "old_dsr": old_rec["metrics"]["dsr"],
            "old_turnover": old_rec["metrics"]["turnover"],
            "old_costs": old_rec["metrics"]["costs"],
            "old_mean_gross_exposure": old_rec["metrics"]["mean gross exposure"],
            "old_weights": old_rec["weights"],
            "old_checks": {c["name"]: c["reason"] for c in old_rec["checks"]},
        }
    ]
    rows.extend(
        {"kind": "clock_year", "year": y, "new": a - 1.0, "old": b - 1.0, "diff": a / b - 1.0}
        for y, (a, b) in sorted(by_year.items())
    )
    return rows


def _path_rows(m_keys: list[str], m_ser: dict[str, np.ndarray]) -> list[dict]:
    """Month-end wealth and drawdowns of the book, its yardsticks and its old clock.

    Args:
        m_keys: Ordered month keys (``YYYY-MM``).
        m_ser: Monthly aggregated return arrays.

    Returns:
        Rows of ``results.jsonl``.
    """
    rf = m_ser["bills"]
    # Scale buy and hold to the book's monthly risk, so that Figure 1 compares drawdowns fairly.
    k = float(np.std(m_ser["bh"] - rf, ddof=1) / np.std(m_ser["mv"] - rf, ddof=1))
    paths = {
        "mv": m_ser["mv"],
        "old": m_ser["old"],
        "eq": m_ser["eq"],
        "bh": m_ser["bh"],
        "bh_dn": rf + (m_ser["bh"] - rf) / k,
    }
    wealth = {name: np.cumprod(1.0 + v) for name, v in paths.items()}
    dd = {name: w / np.maximum.accumulate(w) - 1.0 for name, w in wealth.items()}
    return [
        {
            "kind": "path",
            "month": month,
            **{name: round(float(wealth[name][i]), 6) for name in paths},
            **{f"{name}_dd": round(float(dd[name][i]), 6) for name in paths},
        }
        for i, month in enumerate(m_keys)
    ]


def _record_metrics(m: dict, eq: dict, ex: dict[str, np.ndarray], dsr: dict) -> dict:
    """The book's recorded metrics, its Sharpe ratios per bar, and the equal trial's costs.

    Args:
        m: The book's recorded metrics.
        eq: The equal-weight trial's recorded metrics.
        ex: Bar excess returns of ``mv``, ``eq`` and ``bh``.
        dsr: The PSR and DSR values from ``_dsr_rows``.

    Returns:
        The ``metrics`` field of the record row.
    """
    return {
        # The per-bar Sharpe ratios are the ones that the evaluator's excess check compares.
        "dsr_recorded_1trial": m["dsr"],
        **dsr,
        "sharpe_excess_bar": _bar_sharpe(ex["mv"]),
        "bh_sharpe_excess_bar": _bar_sharpe(ex["bh"]),
        "eq_sharpe_excess_bar": _bar_sharpe(ex["eq"]),
        "sharpe_diff_bar": _bar_sharpe(ex["mv"]) - _bar_sharpe(ex["bh"]),
        "mean_excess_bar": float(np.mean(ex["mv"] - ex["bh"])),
        "costs": m["costs"],
        "turnover": m["turnover"],
        "mean_gross_exposure": m["mean gross exposure"],
        "time_in_market": m["time in market"],
        "capital_efficiency": m["capital efficiency"],
        "exposure_null_p": m["exposure null p-value"],
        "beta_benchmark": m["beta, benchmark"],
        "beta_market": m["beta, market"],
        "eq_costs": eq["costs"],
        "eq_turnover": eq["turnover"],
        "eq_mean_gross_exposure": eq["mean gross exposure"],
        "eq_capital_efficiency": eq["capital efficiency"],
        "corr_mv_eq_bar": float(np.corrcoef(ex["mv"], ex["eq"])[0, 1]),
    }


def _record_row(mv: dict, eq: dict, ex: dict[str, np.ndarray], dsr: dict, days: int,
                months: int) -> dict:  # fmt: skip
    """The recorded verdict, checks and metrics, with the family's two-trial DSR.

    Args:
        mv: The book's record.
        eq: The equal-weight trial's record.
        ex: Bar excess returns of ``mv``, ``eq`` and ``bh``.
        dsr: The PSR and DSR values from ``_dsr_rows``.
        days: The number of trading days.
        months: The number of months.

    Returns:
        One row of ``results.jsonl``.
    """
    return {
        # Keep each check's reason, so that the paper can quote the margins the evaluator printed.
        "kind": "record",
        "unit": UNIT,
        "verdict": mv["verdict"],
        "run": mv["run"],
        "start": mv["start"],
        "end": mv["end"],
        "periods": mv["periods"],
        "days": days,
        "months": months,
        "strategy_net": mv["strategy, net"],
        "buy_and_hold": mv["buy and hold"],
        "equal_net": eq["strategy, net"],
        "equal_verdict": eq["verdict"],
        "checks": {c["name"]: {"passed": c["passed"], "reason": c["reason"]} for c in mv["checks"]},
        "metrics": _record_metrics(mv["metrics"], eq["metrics"], ex, dsr),
        "weights": mv["weights"],
        "contributions_bar": mv["contributions"],
        "factors": mv["factors"],
    }


def _paper_trade_row(headline: float, rows: list[dict]) -> dict:
    """The years a paper trade needs to confirm the book's Sharpe ratio over bills.

    Args:
        headline: The record's Sharpe ratio over bills.
        rows: The span rows computed so far.

    Returns:
        One row of ``results.jsonl``.
    """
    sr = {r["span"]: r["series"] for r in rows if r["kind"] == "span" and r["freq"] == "monthly"}
    return {
        "kind": "paper_trade",
        "constant": PAPER_TRADE_CONST,
        "boot": {"draws": BOOT_DRAWS, "seed": SEED},
        "years": {
            "headline_sr": PAPER_TRADE_CONST / headline**2,
            "monthly_1980_2026_sr": PAPER_TRADE_CONST / sr["1980-2026"]["mv"]["sharpe"] ** 2,
            "monthly_2002_2026_sr": PAPER_TRADE_CONST / sr["2002-2026"]["mv"]["sharpe"] ** 2,
        },
    }


def main() -> None:  # long-function: orchestrates all recorded JSONL rows in one deterministic pass
    """Compute all results and write ``results.jsonl``."""
    mv, eq, old = _load(RECORD), _load(f"backtests/portfolios/{TWIN}.json"), _load_old()
    times = [row[0] for row in mv["series"]]
    if times != [row[0] for row in eq["series"]]:
        raise SystemExit(f"{UNIT} and {TWIN} have different bars: rerun both")
    bills = np.array(mv["bills"], dtype=float)
    series = {
        "mv": np.array([row[1] for row in mv["series"]], dtype=float),
        "bh": np.array([row[2] for row in mv["series"]], dtype=float),
        "eq": np.array([row[1] for row in eq["series"]], dtype=float),
        **{k: np.array(mv["members"][k], dtype=float) for k in MEMBERS},
    }
    # The old record ends a few bars earlier; give it bill returns there, so it aligns.
    old_r = [row[1] for row in old["series"]]
    series["old"] = np.array(old_r + list(bills[len(old_r) :]), dtype=float)
    ex = {k: v - bills for k, v in series.items()}
    d_keys, d_ser = _aggregate(times, {**series, "bills": bills}, lambda t: t[:10])
    m_keys, m_ser = _aggregate(times, {**series, "bills": bills}, lambda t: t[:7])
    ex_d = {k: d_ser[k] - d_ser["bills"] for k in ("mv", "eq")}

    dsr = _dsr_rows(ex, ex_d)
    rows: list[dict] = [_record_row(mv, eq, ex, dsr, len(d_keys), len(m_keys))]
    names = ("mv", "eq", "bh", "old", *MEMBERS)
    for freq, spans, keys, ser, ppy, block in (
        ("daily", DAILY_SPANS, d_keys, d_ser, DAILY_PPY, DAILY_BLOCK),
        ("monthly", MONTHLY_SPANS, m_keys, m_ser, MONTHLY_PPY, MONTHLY_BLOCK),
    ):
        for label, lo, hi in spans:
            mask = np.array([lo <= k < hi for k in keys])
            rf = ser["bills"][mask]
            rows.append(
                {"kind": "span", "freq": freq, "span": label, "periods": int(mask.sum()),
                 "series": {n: _summary(ser[n][mask], rf, ppy) for n in names}}
            )  # fmt: skip
            if label not in TEST_SPANS:
                continue
            for other in ("bh", "eq"):
                rows.append(
                    _versus_row(freq, label, other, ser["mv"][mask], ser[other][mask], rf,
                                ppy, block)
                )  # fmt: skip
    rows.append(_activity_row(times, ex["mv"], {k: ex[k] for k in MEMBERS}))
    rows.extend(_clock_rows(times, series["mv"], old, bills, {k: ex[k] for k in MEMBERS}))

    rows.append(_paper_trade_row(mv["strategy, net"]["sharpe"], rows))
    rows.extend(_path_rows(m_keys, m_ser))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} rows to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
