"""Run the experiments of the paper on the strategy ``crypto-low-skewness-quarterly`` (#2715).

Each run uses the harness's own market and simulation. It reads the bars that
``scripts/backtest.py crypto-low-skewness-quarterly`` pulled into the unit's local store. The
net run must match the recorded backtest on each day. The nulls share one policy,
``crypto_lowvol_model.ranked_policy``, with the harness's skewness as its measure. That policy
must give the same run as the harness's rule. If not, the script stops. No run is recorded, so the
script adds no trial to the family. The results go to
``papers/crypto-low-skewness-quarterly/results.jsonl``:

    uv run python scripts/backtest.py crypto-low-skewness-quarterly
    uv run python scripts/crypto_lowskew_experiments.py

Then draw the figures with ``scripts/paper_figures.py``.
"""

from __future__ import annotations

import json
import random
import statistics
import sys
from collections.abc import Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import crypto_lowvol_experiments as le  # noqa: E402
import crypto_lowvol_model as lm  # noqa: E402
import cryptovol_experiments as ce  # noqa: E402
import cryptovol_model as cm  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice.evaluation.benchmarks import buy_and_hold, reset  # noqa: E402
from open_familyoffice.evaluation.harness import Run, benchmark_runs  # noqa: E402
from open_familyoffice.evaluation.stats.sharpe_test import hac_test  # noqa: E402
from open_familyoffice.rules.change_moments import moment  # noqa: E402
from open_familyoffice.rules.interpreter_context import Short  # noqa: E402

UNIT = "crypto-low-skewness-quarterly"
SISTER = "crypto-reversal-quarterly"  # the refuted unit with the same universe and cut
OUT = ce.ROOT / "papers" / UNIT / "results.jsonl"
SPLIT = "2021-12-31"  # the source's print year, which the harness reads as its date
AFTER = "2022-01-01"  # the first day after the split
LARGE = ("BTC-USD", "ETH-USD", "LTC-USD")  # the three coins that list first on Coinbase
WINDOWS = (30, 91, 182)  # the diagnostic grid's windows, in daily changes
TOPS = (3, 4, 5)  # the diagnostic grid's numbers of coins
DRAWS = 2000  # the random books
SEED = 0  # their seed
QUARTER_STARTS = ("01", "04", "07", "10")  # the months in which a quarter starts
NULLS = ("equal-net", "btc-hold", "large-net", "high-net", "calm-net", "sister-net")
CURVES = ("rule-net", "equal-net", "btc-hold", "calm-net", "high-net")


def skewness(levels: Sequence[float]) -> float | None:
    """The harness's ``skewness`` of the closes' daily changes, or None when it has none.

    Args:
        levels: The closes, oldest first.

    Returns:
        The moment coefficient of skewness, as ``open_familyoffice.rules.change_moments.moment``.
    """
    try:
        return moment("skewness", levels)
    except Short:
        return None


def quarter_starts(times: Sequence[str]) -> list[tuple[str, int]]:
    """The label and the index of the first time of each calendar quarter.

    Args:
        times: The run's times, as ISO strings, in order.

    Returns:
        ``(YYYY-MM, index)`` for each quarter's first month.
    """
    return [(label, i) for label, i in lm.months(times) if label[5:] in QUARTER_STARTS]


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
        """A ranked book on the unit's market and costs, each quarter.

        Args:
            **kw: The arguments of :func:`crypto_lowvol_model.ranked_policy`.

        Returns:
            The run.
        """
        return lab.policy(lm.ranked_policy(m.closes, window, top, **kw), m, venue, unit.horizon)

    runs = {"rule-net": lab.rule(unit, m, venue), "rule-gross": lab.rule(unit, bare, nofee),
            "mine-net": ranked(measure=skewness),
            "equal-net": lab.policy(reset(tickers, m, unit.horizon), m, venue, None),
            "btc-hold": lab.policy(buy_and_hold(["BTC-USD"], m), m, venue, None),
            "large-net": lab.policy(lm.fixed_policy(LARGE, m.closes), m, venue, unit.horizon),
            "high-net": ranked(measure=skewness, lowest=False), "calm-net": ranked(),
            "sister-net": lab.rule(lab.registry.strategies[SISTER], m, venue)}  # fmt: skip
    worst = max(abs(a - b[1]) for a, b in zip(runs["rule-net"].returns, recorded["series"],
                                              strict=True))  # fmt: skip
    if worst > ce.TOLERANCE:
        raise SystemExit(f"the net run differs from the recorded backtest by {worst:.2e}")
    if runs.pop("mine-net").returns != runs["rule-net"].returns:
        raise SystemExit("the shared policy differs from the harness's rule")
    gate = benchmark_runs(m, tickers, venue, lab.settings.capital, unit.horizon)[0]
    if gate.returns != runs["equal-net"].returns:
        raise SystemExit("1/N differs from the benchmark that the verdict read")
    for name, run in runs.items():
        if run.times != runs["rule-net"].times:
            raise SystemExit(f"{name} runs on other days than the rule")
    return runs


def record_line(recorded: Mapping[str, Any]) -> dict[str, Any]:
    """The recorded verdict, its checks, the split at the source's date and the factors.

    Args:
        recorded: The recorded backtest.

    Returns:
        The line (:func:`crypto_lowvol_experiments.record_line`), with this unit's split, its
        mean excess over the benchmark, its betas and its costs.
    """
    line = le.record_line(recorded)
    line["split"] = SPLIT
    metrics = recorded["metrics"]
    line["metrics"] = {k: metrics[k] for k in ("excess over competitor", "beta, benchmark",
                                               "beta, market", "beta, market down",
                                               "beta, market up", "costs")}  # fmt: skip
    return line


def period_lines(runs: Mapping[str, Run], choice: str) -> list[dict[str, Any]]:
    """The Sharpe ratios over bills of the rule and its nulls in each period.

    The periods split the run at the first quarter in which the rule could choose, and at the
    source's date. Each calendar year is a period too.

    Args:
        runs: The runs (:func:`all_runs`).
        choice: The first day of the first quarter with more coins than the rule holds.

    Returns:
        One line for each period.
    """
    times = runs["rule-net"].times
    first, last = times[0][:10], times[-1][:10]
    before = [t[:10] for t in times if t[:10] < choice]
    spans = [("with choice", choice, last), ("to source", first, SPLIT),
             ("after source", AFTER, last)]  # fmt: skip
    if before:
        spans.insert(0, ("before choice", first, before[-1]))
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


def coin_return(series: Mapping[datetime, float], start: datetime, end: datetime) -> float | None:
    """A coin's simple return from its close at ``start`` to its close at ``end``.

    Args:
        series: The coin's closes by time.
        start: The first time.
        end: The last time.

    Returns:
        The return, or None when the coin has no close at either time.
    """
    if start not in series or end not in series:
        return None
    return series[end] / series[start] - 1


def predictive(skews: Sequence[Mapping[str, float]], vols: Sequence[Mapping[str, float]],
               rets: Sequence[Mapping[str, float]]) -> dict[str, Any]:  # fmt: skip
    """How each quarter's skewness and volatility rank the coins' next-quarter returns.

    Each quarter's rank correlation is between the minus measure and the next return, so a
    positive value agrees with the source's sign. It counts only quarters with at least five
    coins that have both a score and a return.

    Args:
        skews: Each quarter's skewness of each rankable coin.
        vols: Each quarter's volatility of each rankable coin.
        rets: Each quarter's next return of each coin.

    Returns:
        The mean rank correlation and its t-statistic for each measure, and the mean rank
        correlation between the two measures.
    """
    ic_skew, ic_vol, link = [], [], []
    for skew, vol, ret in zip(skews, vols, rets, strict=True):
        coins = sorted(c for c in skew if c in vol and c in ret)
        if len(coins) < 5:
            continue
        nxt = [ret[c] for c in coins]
        ic_skew.append(cm.rank_correlation([-skew[c] for c in coins], nxt))
        ic_vol.append(cm.rank_correlation([-vol[c] for c in coins], nxt))
        link.append(cm.rank_correlation([skew[c] for c in coins], [vol[c] for c in coins]))
    if len(ic_skew) < 2:
        return {"quarters": len(ic_skew)}
    return {"quarters": len(ic_skew), "skew": lm.mean_t(ic_skew), "vol": lm.mean_t(ic_vol),
            "skew_vol": statistics.fmean(link)}  # fmt: skip


def holding_lines(runs: Mapping[str, Run], lab: ce.Lab) -> list[dict[str, Any]]:
    """What the rule held each quarter, each coin's skewness then, and the books' overlaps.

    Args:
        runs: The runs (:func:`all_runs`).
        lab: The unit's lab.

    Returns:
        A line for each quarter, then one with the counts, the overlaps and the rank
        correlations of the two measures with the next quarter's returns.
    """
    m, unit = lab.m, lab.unit
    window, top = int(unit.parameters["window"]), int(unit.parameters["top"])
    sister = lab.registry.strategies[SISTER]
    lookback = int(sister.parameters["lookback"])
    times = runs["rule-net"].times
    starts = [datetime.fromisoformat(times[i]) for _, i in quarter_starts(times)]
    out: list[dict[str, Any]] = []
    rows, calm, losers, skews, vols, rets = [], [], [], [], [], []
    for k, now in enumerate(starts):
        skew = lm.scores(m.closes, now, window, measure=skewness)
        vol = lm.scores(m.closes, now, window)
        held = sorted(lm.choose(skew, top))
        past = lm.scores(m.closes, now, lookback, measure=lambda xs: xs[-1] / xs[0] - 1)
        rows.append({"coins": held})
        calm.append({"coins": sorted(lm.choose(vol, top))})
        losers.append({"coins": sorted(lm.choose(past, top))})
        skews.append(skew)
        vols.append(vol)
        end = starts[k + 1] if k + 1 < len(starts) else None
        rets.append({} if end is None else
                    {c: r for c in skew
                     if (r := coin_return(m.closes[c], now, end)) is not None})  # fmt: skip
        out.append({"experiment": "quarter", "quarter": now.isoformat()[:7], "held": held,
                    "skewness": {c: round(v, 6) for c, v in sorted(skew.items())},
                    "volatility": {c: round(v, 6) for c, v in sorted(vol.items())},
                    "next": {c: round(r, 6) for c, r in sorted(rets[-1].items())}})  # fmt: skip
    large = [{"coins": list(LARGE)} for _ in rows]
    chose = [r for r in out if len(r["skewness"]) > top]
    out.append({"experiment": "holdings", "quarters": len(rows), "counts": lm.counts(rows),
                "choice_quarters": len(chose), "first_choice": chose[0]["quarter"],
                "overlap_calm": lm.overlap(rows, calm), "overlap_sister": lm.overlap(rows, losers),
                "overlap_large": lm.overlap(rows, large),
                "btc_held": sum("BTC-USD" in r["coins"] for r in rows),
                "predictive": predictive(skews, vols, rets),
                "predictive_after": predictive(*_after(starts, skews, vols, rets))})  # fmt: skip
    return out


def _after(starts: Sequence[datetime], *cols: Sequence[Any]) -> tuple[list[Any], ...]:
    """The entries of each column for the quarters that start after the source's date.

    Args:
        starts: Each quarter's first time.
        *cols: The columns, one entry a quarter.

    Returns:
        Each column, cut to the quarters after :data:`SPLIT`.
    """
    keep = [k for k, now in enumerate(starts) if now.isoformat()[:10] > SPLIT]
    return tuple([col[k] for k in keep] for col in cols)


def random_line(
    runs: Mapping[str, Run], lab: ce.Lab, choice: str
) -> dict[str, Any]:  # pragma: no cover, fmt: skip
    """Where the rule falls among books that hold random coins of those it could rank.

    Args:
        runs: The runs (:func:`all_runs`).
        lab: The unit's lab.
        choice: The first day of the first quarter in which the rule could choose.

    Returns:
        The line: the rule's Sharpe ratio over bills, over the whole run and from ``choice``,
        its percentile among the draws, and the draws' quantiles.
    """
    m, venue, unit = lab.m, lab.settings.venue, lab.unit
    window, top = int(unit.parameters["window"]), int(unit.parameters["top"])
    rng = random.Random(SEED)
    rule = runs["rule-net"]
    cut = lm.window_slice(rule.times, choice, rule.times[-1][:10])
    whole, later = [], []
    bar = Progress("random books", DRAWS)
    for _ in range(DRAWS):
        pol = lm.random_policy(m.closes, window, top, rng, measure=skewness)
        run = lab.policy(pol, m, venue, unit.horizon)
        whole.append(cm.risk(run.returns, run.bills, dd_se=False)["excess_sharpe"])
        later.append(cm.risk(run.returns[cut], run.bills[cut], dd_se=False)["excess_sharpe"])
        bar.step()
    own = cm.risk(rule.returns, rule.bills, dd_se=False)["excess_sharpe"]
    own_later = cm.risk(rule.returns[cut], rule.bills[cut], dd_se=False)["excess_sharpe"]
    return {"experiment": "random", "draws": DRAWS, "seed": SEED, "sharpe": own,
            "percentile": lm.percentile(own, whole), "sharpe_later": own_later,
            "percentile_later": lm.percentile(own_later, later), "from": choice,
            "whole": le.quantiles(whole), "later": le.quantiles(later),
            "draws_whole": [round(x, 4) for x in whole],
            "draws_later": [round(x, 4) for x in later]}  # fmt: skip


def grid_lines(runs: Mapping[str, Run], lab: ce.Lab) -> list[dict[str, Any]]:  # pragma: no cover
    """The rule with other windows and numbers of coins: a diagnostic, not trials.

    Args:
        runs: The runs (:func:`all_runs`).
        lab: The unit's lab.

    Returns:
        One line for each window and number, on the rule's days.
    """
    m, venue, unit = lab.m, lab.settings.venue, lab.unit
    times = runs["rule-net"].times
    out = []
    for window in WINDOWS:
        for top in TOPS:
            pol = lm.ranked_policy(m.closes, window, top, measure=skewness)
            run = lab.policy(pol, m, venue, unit.horizon)
            cut = lm.window_slice(run.times, times[0][:10], times[-1][:10])
            got = cm.risk(run.returns[cut], run.bills[cut], dd_se=False)
            out.append({"experiment": "grid", "window": window, "top": top,
                        "excess_sharpe": got["excess_sharpe"], "max_dd": got["max_dd"],
                        "a_year": got["a_year"]})  # fmt: skip
    return out


def quarterly_line(runs: Mapping[str, Run]) -> dict[str, Any]:
    """The rule's mean quarterly return over 1/N's, with its t-statistic, before and after.

    Args:
        runs: The runs (:func:`all_runs`).

    Returns:
        The line: for each null in :data:`NULLS`, the mean gap a quarter over the whole run,
        before :data:`SPLIT` and after it.
    """
    rule = runs["rule-net"]
    own = quarterly(rule.times, rule.returns)
    out: dict[str, Any] = {"experiment": "quarterly"}
    for name in NULLS:
        other = dict(quarterly(runs[name].times, runs[name].returns))
        gaps = [(q, r - other[q]) for q, r in own]
        out[name] = {"whole": lm.mean_t([g for _, g in gaps]),
                     "before": lm.mean_t([g for q, g in gaps if q <= SPLIT[:7]]),
                     "after": lm.mean_t([g for q, g in gaps if q > SPLIT[:7]]),
                     "wins": sum(g > 0 for _, g in gaps), "quarters": len(gaps)}  # fmt: skip
    return out


def quarterly(times: Sequence[str], returns: Sequence[float]) -> list[tuple[str, float]]:
    """The compounded return of each calendar quarter, labelled by its first month.

    Args:
        times: The run's times, as ISO strings.
        returns: Its return over each period.

    Returns:
        ``(YYYY-MM, return)`` for each quarter.
    """
    out: dict[str, float] = {}
    for t, r in zip(times, returns, strict=True):
        label = f"{t[:4]}-{3 * ((int(t[5:7]) - 1) // 3) + 1:02d}"
        out[label] = (1 + out.get(label, 0.0)) * (1 + r) - 1
    return list(out.items())


def length_line(runs: Mapping[str, Run]) -> dict[str, Any]:
    """The years of paper trading that the rule's Sharpe ratios would need.

    Args:
        runs: The runs (:func:`all_runs`).

    Returns:
        The years for the whole run's Sharpe ratio over bills, for its gap over 1/N, and for
        that gap after the source's date.
    """
    rule, eq = runs["rule-net"], runs["equal-net"]
    cut = lm.window_slice(rule.times, AFTER, rule.times[-1][:10])
    whole = cm.risk(rule.returns, rule.bills, dd_se=False)["excess_sharpe"]
    gap = hac_test(le.excess(rule), le.excess(eq)).delta * cm.ANN**0.5
    after = hac_test(le.excess(rule)[cut], le.excess(eq)[cut]).delta * cm.ANN**0.5
    return {"experiment": "length", "sharpe": whole, "years": cm.paper_trade_years(whole),
            "gap": gap, "years_gap": cm.paper_trade_years(gap), "gap_after": after,
            "years_gap_after": cm.paper_trade_years(after)}  # fmt: skip


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write the results."""
    recorded = json.loads((ce.ROOT / "backtests" / f"{UNIT}.json").read_text())
    lab = ce.lab(recorded, UNIT)
    runs = all_runs(lab, recorded)
    held = holding_lines(runs, lab)
    choice = f"{held[-1]['first_choice']}-01"
    lines = [record_line(recorded), *le.run_lines(runs, NULLS), *period_lines(runs, choice),
             *held, quarterly_line(runs), le.cost_line(runs), length_line(runs),
             *grid_lines(runs, lab), random_line(runs, lab, choice),
             le.curve_line(runs, CURVES)]  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(line, sort_keys=True) + "\n" for line in lines))
    print(f"wrote {len(lines)} lines to {OUT}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover
    main()
