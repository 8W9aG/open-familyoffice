"""Run the experiments of the paper on the strategy ``crypto-low-volatility-monthly`` (#2422).

Each run uses the harness's own market and simulation. It reads the bars that
``scripts/backtest.py crypto-low-volatility-monthly`` pulled into the unit's local store. The
net run must match the recorded backtest on each day. The nulls share one policy
(``crypto_lowvol_model.ranked_policy``), which must give the same run as the harness's rule.
If not, the script stops. No run is recorded, so the script adds no trial to the family. The
results go to ``papers/crypto-low-volatility-monthly/results.jsonl``:

    uv run python scripts/backtest.py crypto-low-volatility-monthly
    uv run python scripts/crypto_lowvol_experiments.py

Then draw the figures with ``scripts/paper_figures.py``.
"""

from __future__ import annotations

import json
import math
import random
import sys
from collections.abc import Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import crypto_lowvol_model as lm  # noqa: E402
import cryptovol_experiments as ce  # noqa: E402
import cryptovol_model as cm  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice.evaluation.benchmarks import buy_and_hold, one_over_n  # noqa: E402
from open_familyoffice.evaluation.harness import Run  # noqa: E402
from open_familyoffice.evaluation.stats.sharpe_test import hac_test  # noqa: E402

UNIT = "crypto-low-volatility-monthly"
OUT = ce.ROOT / "papers" / UNIT / "results.jsonl"
SPLIT = "2021-06-30"  # Kaya and Mostowfi's sample end
SOURCE = ("2017-01-01", "2021-06-30")  # Kaya and Mostowfi's sample
CHOICE = "2019-03-01"  # the first month in which more than four coins could be ranked
LARGE = ("BTC-USD", "ETH-USD", "LTC-USD")  # the three coins that the rule held most
WINDOWS = (90, 180, 365)  # the diagnostic grid's windows, in daily changes
TOPS = (3, 4, 5)  # the diagnostic grid's numbers of coins
DRAWS = 2000  # the random books
SEED = 0  # their seed
NULLS = ("equal-net", "btc-hold", "large-net", "high-net", "volume-net")
CURVES = ("rule-net", "equal-net", "btc-hold", "large-net")


def record() -> dict[str, Any]:  # pragma: no cover (reads the repo)
    """The unit's recorded backtest.

    Returns:
        The record.
    """
    return json.loads((ce.ROOT / "backtests" / f"{UNIT}.json").read_text())


def excess(run: Run) -> list[float]:
    """The run's daily returns over the bills.

    Args:
        run: The run.

    Returns:
        Each day's return less the bill return.
    """
    return [r - b for r, b in zip(run.returns, run.bills, strict=True)]


def all_runs(lab: ce.Lab, recorded: Mapping[str, Any]) -> dict[str, Run]:  # pragma: no cover
    """The rule net and gross, and the nulls, on the rule's days.

    Args:
        lab: The unit's lab.
        recorded: The recorded backtest, which the net run must match.

    Returns:
        Each run by its name.

    Raises:
        SystemExit: A run differs from the record, or from the harness's rule.
    """
    m, venue, unit = lab.m, lab.settings.venue, lab.unit
    bare, nofee = ce.own_fees_off(ce.unspread(m)), ce.free(venue)
    window, top = int(unit.parameters["window"]), int(unit.parameters["top"])
    tickers = list(unit.tickers)

    def ranked(**kw: Any) -> Run:
        """A ranked book on the unit's market and costs.

        Args:
            **kw: The arguments of :func:`crypto_lowvol_model.ranked_policy`.

        Returns:
            The run.
        """
        return lab.policy(lm.ranked_policy(m.closes, **kw), m, venue, unit.horizon)

    runs = {"rule-net": lab.rule(unit, m, venue), "rule-gross": lab.rule(unit, bare, nofee),
            "mine-net": ranked(window=window, top=top),
            "equal-net": lab.policy(one_over_n(tickers, m), m, venue, unit.horizon),
            "btc-hold": lab.policy(buy_and_hold(["BTC-USD"], m), m, venue, None),
            "large-net": lab.policy(lm.fixed_policy(LARGE, m.closes), m, venue, unit.horizon),
            "high-net": ranked(window=window, top=top, lowest=False),
            "volume-net": ranked(window=window, top=top, lowest=False,
                                 volumes=m.volumes)}  # fmt: skip
    worst = max(abs(a - b[1]) for a, b in zip(runs["rule-net"].returns, recorded["series"],
                                              strict=True))  # fmt: skip
    if worst > ce.TOLERANCE:
        raise SystemExit(f"the net run differs from the recorded backtest by {worst:.2e}")
    if runs.pop("mine-net").returns != runs["rule-net"].returns:
        raise SystemExit("the shared policy differs from the harness's rule")
    for name, run in runs.items():
        if run.times != runs["rule-net"].times:
            raise SystemExit(f"{name} runs on other days than the rule")
    return runs


def record_line(recorded: Mapping[str, Any]) -> dict[str, Any]:
    """The recorded verdict, its checks, the split at the source's date and the factors.

    Args:
        recorded: The recorded backtest.

    Returns:
        The line. The bad-tick warnings are counted, not listed.
    """
    checks = [c for c in recorded["checks"] if c["name"] != "bad tick"]
    oos = recorded["out of sample"]
    return {"experiment": "record", "verdict": recorded["verdict"],
            "dsr": recorded["metrics"]["dsr"], "trials": 1, "run": recorded["run"][:10],
            "fingerprint": recorded["fingerprint"], "start": recorded["start"][:10],
            "end": recorded["end"][:10], "periods": recorded["periods"],
            "net": recorded["strategy, net"], "buy_and_hold": recorded["buy and hold"],
            "one_over_n": recorded["1/N"], "split": SPLIT, "before": oos["before"],
            "after": oos["after"], "turnover": recorded["metrics"]["turnover"],
            "carhart": recorded["factors"]["Carhart"],
            "ff5_momentum": recorded["factors"]["FF5 + momentum"],
            "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
            "bad_ticks": len(recorded["checks"]) - len(checks)}  # fmt: skip


def run_lines(runs: Mapping[str, Run], nulls: Sequence[str] = NULLS) -> list[dict[str, Any]]:
    """Each run's measures, and the test of the rule's Sharpe ratio against each null's.

    Args:
        runs: The runs (:func:`all_runs`).
        nulls: The runs to test the rule against.

    Returns:
        A line for each run, then one for each null's test.
    """
    out = []
    rule = runs["rule-net"]
    for name, run in runs.items():
        print(f"measuring {name}", file=sys.stderr, flush=True)  # (#1120)
        out.append({"experiment": "run", "name": name, "start": run.times[0][:10],
                    "end": run.times[-1][:10], **cm.risk(run.returns, run.bills),
                    "turnover": run.turnover})  # fmt: skip
    for name in nulls:
        d = hac_test(excess(rule), excess(runs[name]))
        out.append({"experiment": "difference", "null": name, "delta": d.delta * cm.ANN**0.5,
                    "se": d.se * cm.ANN**0.5, "p": d.p_value})  # fmt: skip
    return out


def period_lines(runs: Mapping[str, Run]) -> list[dict[str, Any]]:
    """The Sharpe ratios over bills of the rule and its nulls in each period.

    The periods split the run at the first month in which the rule could choose, and at the
    source's sample end. Each calendar year is a period too.

    Args:
        runs: The runs (:func:`all_runs`).

    Returns:
        One line for each period.
    """
    times = runs["rule-net"].times
    first, last = times[0][:10], times[-1][:10]
    spans = [
        ("before choice", first, "2019-02-28"),
        ("with choice", CHOICE, last),
        ("to source end", first, SPLIT),
        ("after source end", "2021-07-01", last),
    ]
    spans += [(y, f"{y}-01-01", f"{y}-12-31") for y in sorted({t[:4] for t in times})]
    out = []
    for label, start, end in spans:
        cut = lm.window_slice(times, start, end)
        row: dict[str, Any] = {"experiment": "period", "period": label, "start": start,
                               "end": end, "periods": cut.stop - cut.start}  # fmt: skip
        for name in ("rule-net", *NULLS):
            run = runs[name]
            got = cm.risk(run.returns[cut], run.bills[cut], dd_se=False)
            row[name] = {"excess_sharpe": got["excess_sharpe"], "total": got["total"],
                         "max_dd": got["max_dd"]}  # fmt: skip
        out.append(row)
    return out


def holding_lines(runs: Mapping[str, Run], lab: ce.Lab) -> list[dict[str, Any]]:
    """What the rule held each month, each coin's volatility then, and the books' overlaps.

    Args:
        runs: The runs (:func:`all_runs`).
        lab: The unit's lab.

    Returns:
        A line for each month, then one with the counts and the overlaps.
    """
    m, unit = lab.m, lab.unit
    window, top = int(unit.parameters["window"]), int(unit.parameters["top"])
    times = runs["rule-net"].times
    starts = [datetime.fromisoformat(times[i]) for _, i in lm.months(times)]
    rows, out = [], []
    for now in starts:
        score = lm.scores(m.closes, now, window)
        held = lm.choose(score, top)
        rows.append({"month": now.isoformat()[:7], "coins": sorted(held)})
        out.append({"experiment": "month", "month": now.isoformat()[:7], "held": sorted(held),
                    "volatility": {c: round(v, 6) for c, v in sorted(score.items())}})  # fmt: skip
    volume = []
    for now in starts:
        volume.append({"coins": sorted(lm.choose(lm.scores(m.closes, now, window, m.volumes),
                                                 top, lowest=False))})  # fmt: skip
    large = [{"coins": list(LARGE)} for _ in rows]
    chose = [r for r in out if len(r["volatility"]) > top]
    out.append({"experiment": "holdings", "months": len(rows), "counts": lm.counts(rows),
                "choice_months": len(chose), "first_choice": chose[0]["month"],
                "overlap_volume": lm.overlap(rows, volume),
                "overlap_large": lm.overlap(rows, large),
                "all_large_held": sum(set(LARGE) <= set(r["coins"]) for r in rows)})  # fmt: skip
    return out


def random_line(runs: Mapping[str, Run], lab: ce.Lab) -> dict[str, Any]:  # pragma: no cover
    """Where the rule falls among books that hold random coins of those it could rank.

    Args:
        runs: The runs (:func:`all_runs`).
        lab: The unit's lab.

    Returns:
        The line: the rule's Sharpe ratio over bills, over the whole run and from
        :data:`CHOICE`, its percentile among the draws, and the draws' quantiles.
    """
    m, venue, unit = lab.m, lab.settings.venue, lab.unit
    window, top = int(unit.parameters["window"]), int(unit.parameters["top"])
    rng = random.Random(SEED)
    rule = runs["rule-net"]
    cut = lm.window_slice(rule.times, CHOICE, rule.times[-1][:10])
    whole, later = [], []
    bar = Progress("random books", DRAWS)
    for _ in range(DRAWS):
        run = lab.policy(lm.random_policy(m.closes, window, top, rng), m, venue, unit.horizon)
        whole.append(cm.risk(run.returns, run.bills, dd_se=False)["excess_sharpe"])
        later.append(cm.risk(run.returns[cut], run.bills[cut], dd_se=False)["excess_sharpe"])
        bar.step()
    own = cm.risk(rule.returns, rule.bills, dd_se=False)["excess_sharpe"]
    own_later = cm.risk(rule.returns[cut], rule.bills[cut], dd_se=False)["excess_sharpe"]
    return {"experiment": "random", "draws": DRAWS, "seed": SEED, "sharpe": own,
            "percentile": lm.percentile(own, whole), "sharpe_later": own_later,
            "percentile_later": lm.percentile(own_later, later),
            "whole": quantiles(whole), "later": quantiles(later),
            "draws_whole": [round(x, 4) for x in whole],
            "draws_later": [round(x, 4) for x in later]}  # fmt: skip


def quantiles(xs: Sequence[float]) -> dict[str, float]:
    """The 5th, 50th and 95th percentiles and the mean.

    Args:
        xs: The values.

    Returns:
        ``p05``, ``p50``, ``p95`` and ``mean``.
    """
    s = sorted(xs)

    def at(q: float) -> float:
        """The value at quantile ``q``, by the nearest rank.

        Args:
            q: The quantile.

        Returns:
            The value.
        """
        return s[min(len(s) - 1, int(q * len(s)))]

    return {"p05": at(0.05), "p50": at(0.5), "p95": at(0.95), "mean": sum(s) / len(s)}


def grid_lines(runs: Mapping[str, Run], lab: ce.Lab) -> list[dict[str, Any]]:  # pragma: no cover
    """The rule with other windows and numbers of coins: a diagnostic, not trials.

    Args:
        runs: The runs (:func:`all_runs`).
        lab: The unit's lab.

    Returns:
        One line for each window and number. Each run starts on the rule's first day.
    """
    m, venue, unit = lab.m, lab.settings.venue, lab.unit
    times = runs["rule-net"].times
    out = []
    for window in WINDOWS:
        for top in TOPS:
            run = lab.policy(lm.ranked_policy(m.closes, window, top), m, venue, unit.horizon)
            cut = lm.window_slice(run.times, times[0][:10], times[-1][:10])
            got = cm.risk(run.returns[cut], run.bills[cut], dd_se=False)
            out.append({"experiment": "grid", "window": window, "top": top,
                        "excess_sharpe": got["excess_sharpe"], "max_dd": got["max_dd"],
                        "a_year": got["a_year"]})  # fmt: skip
    return out


def source_line(runs: Mapping[str, Run]) -> dict[str, Any]:
    """The rule's mean monthly return and its t-statistic, in the source's sample and after.

    Kaya and Mostowfi's Table 1 reports the mean monthly log return of each long book, before
    the risk-free rate. So the line gives the mean of the simple and of the log returns. The
    cell nearest the rule is a six-month look-back, held one month.

    Args:
        runs: The runs (:func:`all_runs`).

    Returns:
        The line.
    """
    out: dict[str, Any] = {"experiment": "source"}
    for name in ("rule-net", "equal-net", "high-net"):
        rows = lm.monthly_returns(runs[name].times, runs[name].returns)
        inside = [r for month, r in rows if SOURCE[0][:7] <= month <= SOURCE[1][:7]]
        after = [r for month, r in rows if month > SOURCE[1][:7]]
        out[name] = {"inside": lm.mean_t(inside), "after": lm.mean_t(after),
                     "inside_log": lm.mean_t([math.log1p(r) for r in inside]),
                     "after_log": lm.mean_t([math.log1p(r) for r in after])}  # fmt: skip
    return out


def cost_line(runs: Mapping[str, Run]) -> dict[str, Any]:
    """The costs' share of the result.

    Args:
        runs: The runs (:func:`all_runs`).

    Returns:
        The line.
    """
    return {"experiment": "costs",
            **cm.cost_share(runs["rule-gross"].returns, runs["rule-net"].returns)}  # fmt: skip


def length_line(runs: Mapping[str, Run]) -> dict[str, Any]:
    """The years of paper trading that the rule's Sharpe ratios would need.

    Args:
        runs: The runs (:func:`all_runs`).

    Returns:
        The years for the whole run's Sharpe ratio over bills, for the ratio after the
        source's sample end, and for its gap over 1/N after that date.
    """
    rule, eq = runs["rule-net"], runs["equal-net"]
    cut = lm.window_slice(rule.times, "2021-07-01", rule.times[-1][:10])
    whole = cm.risk(rule.returns, rule.bills, dd_se=False)["excess_sharpe"]
    after = cm.risk(rule.returns[cut], rule.bills[cut], dd_se=False)["excess_sharpe"]
    gap = hac_test(excess(rule)[cut], excess(eq)[cut]).delta * cm.ANN**0.5
    return {"experiment": "length", "sharpe": whole, "years": cm.paper_trade_years(whole),
            "sharpe_after": after, "years_after": cm.paper_trade_years(after),
            "gap_after": gap, "years_gap": cm.paper_trade_years(gap)}  # fmt: skip


def curve_line(runs: Mapping[str, Run], names: Sequence[str] = CURVES) -> dict[str, Any]:
    """The weekly wealth and drawdown of the rule and its main nulls, for the figures.

    Args:
        runs: The runs (:func:`all_runs`).
        names: The runs to draw.

    Returns:
        The line.
    """
    return {"experiment": "curves",
            **{n: cm.weekly(runs[n].times, runs[n].returns) for n in names}}  # fmt: skip


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write the results."""
    recorded = record()
    lab = ce.lab(recorded, UNIT)
    runs = all_runs(lab, recorded)
    lines = [record_line(recorded), *run_lines(runs), *period_lines(runs),
             *holding_lines(runs, lab), source_line(runs), cost_line(runs), length_line(runs),
             *grid_lines(runs, lab), random_line(runs, lab), curve_line(runs)]  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(line, sort_keys=True) + "\n" for line in lines))
    print(f"wrote {len(lines)} lines to {OUT}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover
    main()
