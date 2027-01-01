"""Run the VWEHX papers' rules on HYG, whose price is not stale, and split 2022 (#2747).

Each rule of :data:`UNITS` runs on VWEHX and, with only its ticker changed, on HYG. Both use
the harness's own market, policy and simulation, and read the shared local store. These runs
are diagnostics, not trials: no record or verdict reads them. Each run on VWEHX must match
the unit's recorded backtest. HYG starts in 2007, so each measure covers the days from then
that both funds have. The results go to ``papers/<unit>/market_price.jsonl``:

    uv run python scripts/high_yield_market_price.py            # or name some of the units
"""

from __future__ import annotations

import dataclasses
import json
import sys
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import lending_experiments as le  # noqa: E402
import lending_model as lm  # noqa: E402
from cryptovol_experiments import exposure  # noqa: E402
from curve_exit_experiments import lab_for  # noqa: E402
from studentised_gap import p_value  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.evaluation.benchmarks import buy_and_hold  # noqa: E402
from open_familyoffice.evaluation.harness import Run  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNITS = ("vwehx-cpi-easing", "vwehx-lending-standards", "vwehx-lending-standards-level-or-easing")
FUND, MARKET, TREASURY = "VWEHX", "HYG", "IEF"
STORE = CACHE / "shared"  # one store, so every run reads the same pull
YEAR = "2022"
GAP_BLOCK = 3  # months in a block of the gap's bootstrap: the rules decide each quarter
# HYG's duration over IEF's, an assumption: the paper hyg-ief-relative-momentum takes about 4
# and 7.5 years (0.53). The outer two show how far the split rests on the ratio.
RATIOS = (0.4, 0.5, 0.6)
# The last fall of the crisis, from the CPI rule's first day back in the fund.
FALL = ("2009-01-03", "2009-03-09")
# The runs differ from the records of mid-December on the days that a rule sells, by about the
# square of the day's cost. That is 1.1e-6 at most, and 1.6e-5 in all over 46 years.
TOLERANCE = 2e-6
Series = dict[str, float]


def by_day(run: Run, values: Sequence[float] | None = None) -> Series:
    """A run's returns, or other values of its periods, by the day each period ends.

    Args:
        run: The run.
        values: One value for each period, or None for the returns.

    Returns:
        The values by day, as "YYYY-MM-DD".
    """
    return {t[:10]: v for t, v in zip(run.times, values or run.returns, strict=True)}


def measures(returns: Sequence[float], bills: Sequence[float], ann: float) -> dict[str, float]:
    """A run's return, risk, Sharpe ratios and lag-1 autocorrelation.

    Args:
        returns: The daily returns.
        bills: The bills' returns on the same days.
        ann: The periods in a year.

    Returns:
        The measures. The autocorrelation is of the excess returns.
    """
    excess = [r - b for r, b in zip(returns, bills, strict=True)]
    monthly = lm.excess_sharpe(lm.blocks(returns, le.MONTH), lm.blocks(bills, le.MONTH),
                               ann / le.MONTH)  # fmt: skip
    return {**cm.risk(returns, bills, dd_se=False, ann=ann), "monthly_sharpe": monthly,
            "rho1": lm.autocorrelation(excess)}  # fmt: skip


def compare(fund: str, rule: Series, hold: Series, bills: Series,
            days: Sequence[str]) -> dict[str, Any]:  # fmt: skip
    """One rule beside its fund held, on the given days.

    Args:
        fund: The fund that both hold.
        rule: The rule's net returns by day.
        hold: The fund's returns by day, held.
        bills: The bills' returns by day.
        days: The days to measure, in order.

    Returns:
        The line: the measures of both, the rule's alpha over the fund, and the two-sided
        p-value of the gap of their monthly Sharpe ratios.
    """
    ann = le.years_per(list(days))
    r, h, b = ([s[d] for d in days] for s in (rule, hold, bills))
    excess = [[x - y for x, y in zip(a, b, strict=True)] for a in (r, h)]
    monthly = [lm.blocks(x, le.MONTH) for x in excess]
    return {"experiment": "fund", "fund": fund, "start": days[0], "end": days[-1],
            "rule": measures(r, b, ann), "hold": measures(h, b, ann),
            "spanning": cm.spanning(*excess, lags=le.SPAN_LAGS, ann=ann),
            "gap_p": p_value(*monthly, GAP_BLOCK)}  # fmt: skip


def fall_line(fund: str, rule: Series, hold: Series) -> dict[str, Any]:
    """What a rule and its fund lost in :data:`FALL`, the last fall of the crisis.

    Args:
        fund: The fund that both hold.
        rule: The rule's net returns by day.
        hold: The fund's returns by day, held.

    Returns:
        The line, with both compound returns.
    """
    return {"experiment": "fall", "fund": fund, "start": FALL[0], "end": FALL[1],
            **{name: cm.window_return(list(s), list(s.values()), *FALL)["total"]
               for name, s in (("rule", rule), ("hold", hold))}}  # fmt: skip


def split(market: Series, treasury: Series, bills: Series, days: Sequence[str],
          ratio: float) -> dict[str, float]:  # fmt: skip
    """A bond fund's excess return over some days, as a Treasury part and a credit part.

    The Treasury part is the Treasury fund's excess return times the ratio of the durations.
    The credit part is the rest. Both are sums of daily returns, so they add up exactly.

    Args:
        market: The bond fund's returns by day.
        treasury: The Treasury fund's returns by day.
        bills: The bills' returns by day.
        days: The days.
        ratio: The bond fund's duration over the Treasury fund's.

    Returns:
        The ratio, the days, and the three sums.
    """
    total = sum(market[d] - bills[d] for d in days)
    rates = ratio * sum(treasury[d] - bills[d] for d in days)
    return {"ratio": ratio, "days": len(days), "excess": total, "treasury": rates,
            "credit": total - rates}  # fmt: skip


def check(run: Run, recorded: dict[str, Any], unit: str) -> float:
    """The largest gap between a run and its recorded backtest on any day.

    Args:
        run: The run.
        recorded: The recorded backtest.
        unit: The unit, for the error.

    Returns:
        The gap.

    Raises:
        SystemExit: The gap is above the tolerance, or the days differ.
    """
    kept = {row[0][:10]: row[1] for row in recorded["series"]}
    got = by_day(run)
    if got.keys() != kept.keys():
        raise SystemExit(f"{unit}: the run covers other days than the recorded backtest")
    worst = max(abs(got[d] - kept[d]) for d in got)
    if worst > TOLERANCE:
        raise SystemExit(f"{unit}: the run differs from the recorded backtest by {worst:.2e}")
    return worst


def unit_lines(registry: units.Registry, name: str,
               store: Store) -> list[dict[str, Any]]:  # pragma: no cover (harness)  # fmt: skip
    """One unit's comparison on each fund, and its split of 2022.

    Args:
        registry: The registry.
        name: The unit.
        store: The store of every series.

    Returns:
        The lines.
    """
    recorded = json.loads((ROOT / "backtests" / f"{name}.json").read_text())
    at, unit = datetime.fromisoformat(recorded["run"]), registry.strategies[name]
    runs: dict[str, tuple[Run, Run]] = {}
    for fund in (FUND, MARKET, TREASURY):
        print(f"{name}: running on {fund}", file=sys.stderr, flush=True)  # (#1120)
        lab = lab_for(registry, dataclasses.replace(unit, tickers=(fund,), benchmark=None),
                      store, at)  # fmt: skip
        held_fund = lab.run(buy_and_hold([fund], lab.m), horizon=None)
        runs[fund] = (held_fund if fund == TREASURY else lab.run(lab.policy)), held_fund
    gap = check(runs[FUND][0], recorded, name)
    rule, hold = ({f: by_day(pair[i]) for f, pair in runs.items()} for i in (0, 1))
    bills = by_day(runs[MARKET][1], list(runs[MARKET][1].bills))
    days = sorted(rule[FUND].keys() & rule[MARKET].keys() & hold[TREASURY].keys())
    lines = [{"experiment": "check", "unit": name, "worst": gap, "run": recorded["run"],
              "dropped": len(rule[MARKET].keys() - set(days))}]  # fmt: skip
    lines += [compare(f, rule[f], hold[f], bills, days) for f in (FUND, MARKET)]
    lines += [fall_line(f, rule[f], hold[f]) for f in (FUND, MARKET)]
    year = [d for d in days if d.startswith(YEAR)]
    held = by_day(runs[MARKET][0], exposure(runs[MARKET][0]))
    out = [d for d in year if held[d] == 0]
    for span, some in (("year", year), ("in bills", out)):
        lines += [{"experiment": "split", "span": span, **split(
            hold[MARKET], hold[TREASURY], bills, some, ratio)} for ratio in RATIOS]  # fmt: skip
    return lines


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every unit and write each paper's results."""
    registry, store = units.load(), Store(STORE)
    for name in sys.argv[1:] or UNITS:
        lines = unit_lines(registry, name, store)
        path = ROOT / "papers" / name / "market_price.jsonl"
        path.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
        print(f"wrote {len(lines)} lines to {path.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
