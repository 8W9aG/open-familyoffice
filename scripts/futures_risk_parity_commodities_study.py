"""Study for the paper on ``futures-risk-parity-commodities`` (#2967 / OFO-1429).

Reads committed records in ``backtests/`` for the seven trials in family
``futures-risk-parity-vol-target``. Writes deterministic JSONL rows to
``papers/futures-risk-parity-commodities/results.jsonl``.

Run:
    uv run python scripts/futures_risk_parity_commodities_study.py
"""

from __future__ import annotations

import json
import math
import sys
from datetime import date
from pathlib import Path
from statistics import NormalDist

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from futures_risk_parity_commodities_helpers import (  # noqa: E402
    PERIODS_A_YEAR,
    ROOT,
    UNIT,
    build_family_rows,
    build_stepm_dsr,
    lo_autocorr,
    monthly_compound,
    nw_tstat,
    paired_boot,
    parse_after_tax,
    summary_stats,
)

TWIN = "futures-risk-parity-commodities-vol-target"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
Z_SUM = NormalDist().inv_cdf(0.95) + NormalDist().inv_cdf(0.80)
PERIODS = (
    ("all", 2001, 2026),
    ("2001-2010", 2001, 2010),
    ("2011-2019", 2011, 2019),
    ("2020-2026", 2020, 2026),
    ("2011-2026", 2011, 2026),
)
CRISES = (
    ("2008 GFC", "2007-10-09", "2009-03-09"),
    ("2011-2015 Gold Bear", "2011-09-06", "2015-12-17"),
    ("2020 COVID Crash", "2020-02-19", "2020-03-23"),
    ("2022 Rate-Hike Shock", "2022-01-03", "2022-10-21"),
)


def build_record_row(rec: dict) -> dict:  # long-function: unpacks harness JSON fields
    """Build the top-level ``record`` summary row from the backtest JSON.

    Args:
        rec: Parsed backtest JSON for the strategy.

    Returns:
        Dictionary of recorded harness fields.
    """
    sr_tax, ex_tax = parse_after_tax(rec["checks"])
    # Unpack harness verdict, tax-gap, factor, and data-quality metadata into one row.
    speed = next(c["reason"] for c in rec["checks"] if c["name"] == "trading speed")
    tail = next(c["reason"] for c in rec["checks"] if c["name"] == "tail exponent")
    m = rec["metrics"]
    return {
        "kind": "record",
        "strategy": rec["strategy"],
        "family": rec["family"],
        "verdict": rec["verdict"],
        "start": rec["start"][:10],
        "end": rec["end"][:10],
        "periods": rec["periods"],
        "net": rec["strategy, net"],
        "buy_and_hold": rec["buy and hold"],
        "one_over_n": rec["1/N"],
        "dsr": m["dsr"],
        "trials": 7,
        "mean_gross_exposure": m["mean gross exposure"],
        "turnover_daily": m["turnover"],
        "turnover_annual": m["turnover"] * PERIODS_A_YEAR,
        "costs_share_capital": m["costs"],
        "costs_share_sharpe": float(speed.split("take ")[1].split("%")[0]) / 100.0,
        "after_tax_sharpe_diff_daily": sr_tax,
        "after_tax_sharpe_diff_annual": sr_tax * math.sqrt(PERIODS_A_YEAR),
        "after_tax_mean_excess_daily": ex_tax,
        "after_tax_mean_excess_annual": ex_tax * PERIODS_A_YEAR,
        "ljung_box_p": m["ljung-box p"],
        "autocorr_lag1": m["autocorrelation"],
        "beta_benchmark": m["beta, benchmark"],
        "beta_market": m["beta, market"],
        "beta_market_down": m["beta, market down"],
        "beta_market_up": m["beta, market up"],
        "exposure_null_p": m["exposure null p-value"],
        "in_market_sharpe_diff_daily": rec["in_market"]["sharpe_diff"][0],
        "in_market_sharpe_diff_se": rec["in_market"]["sharpe_diff"][1],
        "tail_reason": tail,
        "bad_tick_count": sum(1 for c in rec["checks"] if c["name"] == "bad tick"),
        "out_of_sample": rec["out of sample"],
        "factors_ff5_mom": rec["factors"]["FF5 + momentum"],
        "factors_carhart": rec["factors"]["Carhart"],
    }


def main() -> None:  # long-function: orchestrates deterministic study output
    """Run the full study and write ``results.jsonl``."""
    family_rows, records = build_family_rows()
    # Build matched-exposure, matched-volatility, financing, and twin series on common dates.
    rec, twin_rec = records[UNIT], records[TWIN]
    days = [date.fromisoformat(row[0][:10]) for row in rec["series"]]
    rule = np.array([row[1] for row in rec["series"]], dtype=float)
    bh = np.array([row[2] for row in rec["series"]], dtype=float)
    bills = np.array(rec["bills"], dtype=float)
    tmap = {row[0][:10]: row[1] for row in twin_rec["series"]}
    twin = np.array([tmap[d.isoformat()] for d in days], dtype=float)

    kd = float(np.std(rule - bills, ddof=1) / np.std(bh - bills, ddof=1))
    ku = 1.0 / kd
    bh_sd, rule_up = bills + kd * (bh - bills), bills + ku * (rule - bills)
    smap = {
        "rule": rule,
        "buy_and_hold": bh,
        "bh_scaled_down": bh_sd,
        "rule_scaled_up": rule_up,
        "rule_scaled_up_150bp": rule_up - (ku - 1.0) * (0.015 / PERIODS_A_YEAR),
        "rule_scaled_up_500bp": rule_up - (ku - 1.0) * (0.050 / PERIODS_A_YEAR),
        "levered_twin": twin,
    }
    rho = float(np.corrcoef(rule - bills, bh - bills)[0, 1])
    te_bh = float(np.std(rule - bh, ddof=1) * math.sqrt(PERIODS_A_YEAR))
    te_sd = float(np.std(rule - bh_sd, ddof=1) * math.sqrt(PERIODS_A_YEAR))
    lines: list[dict] = [
        build_record_row(rec),
        {
            "kind": "scaling",
            "k_down_bh_to_rule": kd,
            "k_up_rule_to_bh": ku,
            "corr_rule_bh": rho,
            "corr_rule_twin": float(np.corrcoef(rule - bills, twin - bills)[0, 1]),
            "tracking_error_rule_bh": te_bh,
            "tracking_error_rule_scaled_down": te_sd,
        },
    ]

    yrs = np.array([d.year for d in days])
    for pname, lo, hi in PERIODS:
        m = (yrs >= lo) & (yrs <= hi)
        sdays = [days[i] for i in np.flatnonzero(m)]
        for sk, sv in smap.items():
            row = {"kind": "period", "period": pname, "series": sk}
            lines.append(row | summary_stats(sv[m], bills[m], sdays))
        for sk in ("rule", "buy_and_hold", "levered_twin"):
            mr, mb = monthly_compound(smap[sk][m], bills[m], sdays)
            exm = mr - mb
            msr = float(np.mean(exm) / np.std(exm, ddof=1) * math.sqrt(12))
            lines.append(
                {"kind": "monthly", "period": pname, "series": sk, "months": len(mr), "sharpe": msr}
            )
        pairs = (
            ("rule_minus_bh", rule - bh),
            ("rule_minus_bh_scaled_down", rule - bh_sd),
            ("rule_scaled_up_minus_bh", rule_up - bh),
            ("rule_minus_twin", rule - twin),
            ("twin_minus_bh", twin - bh),
        )
        for lbl, diff in pairs:
            sd = diff[m]
            mu = float(np.mean(sd))
            t_iid = mu / float(np.std(sd, ddof=1) / math.sqrt(len(sd)))
            lines.append(
                {
                    "kind": "excess",
                    "period": pname,
                    "pair": lbl,
                    "mean_daily": mu,
                    "annualized": mu * PERIODS_A_YEAR,
                    "t_iid": t_iid,
                    "t_hac": nw_tstat(sd),
                }
            )
        er, eb, et = (rule - bills)[m], (bh - bills)[m], (twin - bills)[m]
        for blk, freq in ((63, "daily_63"), (30, "daily_30")):
            hdr = {"kind": "bootstrap", "period": pname, "pair": "rule_vs_bh", "freq": freq}
            lines.append(hdr | paired_boot(er, eb, blk, 5000, PERIODS_A_YEAR))
        mrr, mbr = monthly_compound(rule[m], bills[m], sdays)
        mrb, mbb = monthly_compound(bh[m], bills[m], sdays)
        hdr_m = {"kind": "bootstrap", "period": pname, "pair": "rule_vs_bh", "freq": "monthly_6"}
        lines.append(hdr_m | paired_boot(mrr - mbr, mrb - mbb, 6, 5000, 12))
        if pname in ("all", "2001-2010", "2011-2026"):
            hdr_t = {
                "kind": "bootstrap",
                "period": pname,
                "pair": "rule_vs_twin",
                "freq": "daily_63",
            }
            lines.append(hdr_t | paired_boot(er, et, 63, 5000, PERIODS_A_YEAR))

    for yr in sorted(set(yrs.tolist())):
        m = yrs == yr
        lines.append(
            {
                "kind": "year",
                "year": int(yr),
                "days": int(m.sum()),
                "rule": float(np.prod(1.0 + rule[m]) - 1.0),
                "buy_and_hold": float(np.prod(1.0 + bh[m]) - 1.0),
                "bh_scaled_down": float(np.prod(1.0 + bh_sd[m]) - 1.0),
                "levered_twin": float(np.prod(1.0 + twin[m]) - 1.0),
            }
        )

    iso = [d.isoformat() for d in days]
    for cname, d0, d1 in CRISES:
        idx = [i for i, ds in enumerate(iso) if d0 <= ds <= d1]
        lines.append(
            {
                "kind": "crisis",
                "name": cname,
                "start": d0,
                "end": d1,
                "days": len(idx),
                "rule": float(np.prod(1.0 + rule[idx]) - 1.0),
                "buy_and_hold": float(np.prod(1.0 + bh[idx]) - 1.0),
                "bh_scaled_down": float(np.prod(1.0 + bh_sd[idx]) - 1.0),
                "levered_twin": float(np.prod(1.0 + twin[idx]) - 1.0),
            }
        )

    f14, i914 = [i for i, ds in enumerate(iso) if ds < "2001-09-25"], iso.index("2001-09-14")
    lines.append(
        {
            "kind": "sept2001",
            "first14_days": len(f14),
            "first14_rule": float(np.prod(1.0 + rule[f14]) - 1.0),
            "first14_bh": float(np.prod(1.0 + bh[f14]) - 1.0),
            "day_2001_09_14_rule": float(rule[i914]),
            "day_2001_09_14_bh": float(bh[i914]),
        }
    )
    lines.append(lo_autocorr(rule - bills))

    for pname, lo, hi in (("all", 2001, 2026), ("2011-2026", 2011, 2026)):
        m = (yrs >= lo) & (yrs <= hi)
        streams = (
            ("rule_over_bills", (rule - bills)[m]),
            ("rule_minus_bh", (rule - bh)[m]),
            ("rule_minus_bh_scaled_down", (rule - bh_sd)[m]),
        )
        for lbl, st in streams:
            sr = float(np.mean(st) / np.std(st, ddof=1) * math.sqrt(PERIODS_A_YEAR))
            pt_y = (Z_SUM / sr) ** 2 if sr > 0 else None
            lines.append(
                {"kind": "paper_trade", "period": pname, "of": lbl, "sharpe": sr, "years": pt_y}
            )
    sr_tax = parse_after_tax(rec["checks"])[0] * math.sqrt(PERIODS_A_YEAR)
    sr_pre = summary_stats(rule, bills, days)["sharpe"] - summary_stats(bh, bills, days)["sharpe"]
    for lbl, dsr_a in (("paired_sr_pre_tax", sr_pre), ("paired_sr_after_tax", sr_tax)):
        pt_y = 2.0 * (1.0 - rho) * (Z_SUM / dsr_a) ** 2 if dsr_a > 0 else None
        lines.append(
            {"kind": "paper_trade", "period": "all", "of": lbl, "delta_sr": dsr_a, "years": pt_y}
        )

    lines.extend(family_rows)
    lines.extend(build_stepm_dsr(records))

    wr, wb = np.cumprod(1.0 + rule), np.cumprod(1.0 + bh)
    ws, wt = np.cumprod(1.0 + bh_sd), np.cumprod(1.0 + twin)
    ddr = wr / np.maximum.accumulate(wr) - 1.0
    ddb = wb / np.maximum.accumulate(wb) - 1.0
    ddt = wt / np.maximum.accumulate(wt) - 1.0
    for i, d in enumerate(days):
        if i == len(days) - 1 or days[i + 1].month != d.month:
            lines.append(
                {
                    "kind": "path",
                    "month": d.strftime("%Y-%m"),
                    "rule": float(wr[i]),
                    "buy_and_hold": float(wb[i]),
                    "bh_scaled_down": float(ws[i]),
                    "levered_twin": float(wt[i]),
                    "dd_rule": float(ddr[i]),
                    "dd_bh": float(ddb[i]),
                    "dd_twin": float(ddt[i]),
                }
            )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(row) + "\n" for row in lines))
    print(f"Wrote {len(lines)} lines to {OUT}")


if __name__ == "__main__":
    main()
