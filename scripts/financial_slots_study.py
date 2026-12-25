"""Run the experiments of the paper on ``futures-dual-ma-trend-financial-slots`` (#4179).

Each run uses the harness's own market, policy and simulation. It reads the shared local store
that ``scripts/backtest.py`` reads, as of the committed record's run. The rule's run and its
parent's must match their records on each day, or the study stops. The results go to
``papers/futures-dual-ma-trend-financial-slots/results.jsonl``, one JSON object a line, each
with a ``kind``:

- ``record``: the committed record's numbers.
- ``book``: the rule, the contracts always held, and a fixed share of each, by period, with
  ``net`` true or false. ``matched`` is the held book at the rule's volatility.
  ``past mean`` holds a contract while its mean move so far is above zero (Huang et al., 2020).
  ``buffered`` is the rule with a buffer that also works when all its slots are full.
- ``cost``: what each of those books trades and pays.
- ``gap``, ``bootstrap``: the rule against each of those books.
- ``filled``: the rule and the held book with each bar of volume 0 read as not reported.
- ``null``: the harness's exposure null, with the spells that it shuffles.
- ``parts``: the rule's excess return split into exposure, tilt and timing.
- ``shift``: the rule's timing against random shifts of its days held.
- ``own contract``, ``parent contract``: each contract's mean return with the signal on and off.
- ``unadjusted``: the same on closes with no adjustment at the rolls.
- ``contract``, ``group``, ``sets``: the rule on 21 futures, alone, by group, and in every set
  of six. Each bar of volume 0 is read as not reported.
- ``sum check``: the chosen six as one book, and as the sum of their slots.
- ``change``: the parent, each change alone, and the rule. ``old contracts held`` is the
  parent's contracts always held.
- ``trials``: the deflated Sharpe ratio by the trials counted.
- ``fall``, ``year``, ``path``: the falls, the years, and the growth of 1.
- ``leave out``: the rule without each contract.
- ``paper trade``: the years that a paper trade needs.

Usage::

    uv run python scripts/financial_slots_study.py
"""

from __future__ import annotations

import json
import re
import statistics
import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import date, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import financial_slots_model as model  # noqa: E402
from financial_slots_lab import (  # noqa: E402
    Lab,
    cost_line,
    flags_of,
    idle_bars,
    lab,
    matches,
    null_lines,
    raw_line,
)
from hyg_lending_study import BLOCK, annual_sharpe, load, paper_years, summary  # noqa: E402
from studentised_gap import p_value  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.backtests import load as kept_backtest  # noqa: E402
from open_familyoffice.backtests import returns_current  # noqa: E402
from open_familyoffice.evaluation.harness import Market, Run  # noqa: E402
from open_familyoffice.evaluation.stats.metrics import dsr, sharpe_ratio  # noqa: E402
from open_familyoffice.evaluation.verdict import over_bills  # noqa: E402
from open_familyoffice.families import aligned, members, spanned  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "futures-dual-ma-trend-financial-slots"
PARENT = "futures-dual-ma-trend"  # trial 1 of the family
BROAD = "futures-broad-trend-slow-daily"  # the unit whose 21 futures the sets draw from
RELATED = "time-series-momentum"  # the family with other trend trials on nearly the same futures
OUT = ROOT / "papers" / UNIT / "results.jsonl"
LONG_BLOCK = 252  # a year, so that a block can hold most of a fall
PERIODS = {"all": (2001, 2026), "2001-2008": (2001, 2008), "2009-2016": (2009, 2016),
           "2017-2026": (2017, 2026)}  # fmt: skip


def after_tax(checks: Sequence[Mapping[str, Any]]) -> float:
    """The mean daily excess over the benchmark after costs and UK tax, from its check's reason.

    Args:
        checks: The record's checks.

    Raises:
        ValueError: The reason gives no such number.
    """
    reason = next(c["reason"] for c in checks if c["name"] == "excess after costs and tax")
    found = re.search(r"mean excess over the benchmark is (-?[0-9.]+)", reason)
    if found is None:
        raise ValueError(f"no excess in the check's reason: {reason}")
    return float(found.group(1).rstrip("."))


def record_line(record: Mapping[str, Any]) -> dict:
    """The committed record's numbers that the paper quotes.

    Args:
        record: The record.
    """
    m, factors = record["metrics"], record["factors"]["FF5 + momentum"]
    split = record["out of sample"]
    return {"kind": "record", "strategy": record["strategy"], "run": record["run"],
            "start": record["start"][:10], "end": record["end"][:10],
            "periods": record["periods"], "verdict": record["verdict"],
            "net": record["strategy, net"], "dsr": m["dsr"], "costs share": m["costs"],
            "turnover": m["turnover"], "exposure": m["mean gross exposure"],
            "time in market": m["time in market"], "capital efficiency": m["capital efficiency"],
            "beta, market": m["beta, market"], "null p": m["exposure null p-value"],
            "excess after tax": after_tax(record["checks"]), "alpha": factors["alpha"],
            "loadings": factors["loadings"], "r2": factors["r2"], "split": split["split"],
            "before": split["before"], "after": split["after"],
            "suspect ticks": sum(c["name"] == "bad tick" for c in record["checks"])}  # fmt: skip


def spans(days: Sequence[date]) -> dict[str, np.ndarray]:
    """The days of each period of ``PERIODS``.

    Args:
        days: The days.
    """
    years = np.array([d.year for d in days])
    return {name: (years >= low) & (years <= high) for name, (low, high) in PERIODS.items()}


def book_lines(books: Mapping[str, np.ndarray], bills: np.ndarray, days: Sequence[date],
               *, net: bool) -> list[dict]:  # fmt: skip
    """Each book's measures in each period.

    Args:
        books: The daily returns, by book.
        bills: The daily bill returns.
        days: The days.
        net: Whether the returns are net of costs.
    """
    out = []
    for period, part in spans(days).items():
        some = [d for d, p in zip(days, part, strict=True) if p]
        out += [{"kind": "book", "book": name, "net": net, "period": period}
                | summary(v[part], bills[part], some) for name, v in books.items()]  # fmt: skip
    return out


def test_lines(books: Mapping[str, np.ndarray], bills: np.ndarray, days: Sequence[date],
               block: int = BLOCK) -> list[dict]:  # fmt: skip
    """The rule against each other book: the Sharpe ratio's gap, and the drawdown's.

    Args:
        books: The daily returns net of costs, by book, with ``rule``.
        bills: The daily bill returns.
        days: The days.
        block: The length of the blocks, in days.

    Returns:
        A ``gap`` line a period with the studentised p-value, and two ``bootstrap`` lines
        over the whole record, with short and with long blocks, for each other book.
    """
    out, rule = [], books["rule"]
    for name in [b for b in books if b != "rule"]:
        other = books[name]
        for period, part in spans(days).items():
            mine, theirs = (rule - bills)[part], (other - bills)[part]
            out.append({"kind": "gap", "against": name, "period": period,
                        "difference": annual_sharpe(list(mine)) - annual_sharpe(list(theirs)),
                        "p": p_value(mine, theirs, block)})  # fmt: skip
        out += [{"kind": "bootstrap", "against": name}
                | model.paired_bootstrap(rule, other, bills, b)
                for b in (block, LONG_BLOCK)]  # fmt: skip
    return out


def trial_lines(rule: Run, others: Mapping[str, Sequence[Sequence[tuple[str, float]]]],
                counts: Mapping[str, Sequence[str]]) -> list[dict]:  # fmt: skip
    """The rule's deflated Sharpe ratio, by the trials that are counted.

    It takes the variance of the trials' ratios as ``backtests.recorded_family`` does.

    Args:
        rule: The rule's run.
        others: The other trials' (time, return) series, by group.
        counts: The groups to count, by the line's name.
    """
    own = over_bills(list(rule.returns), rule.bills)
    out = []
    for name, groups in counts.items():
        ratios = [sharpe_ratio(own)]
        for series in [s for g in groups for s in others[g]]:
            row = over_bills(aligned(rule.times, series), rule.bills)
            ratios.append(sharpe_ratio(row[spanned(rule.times, series)]))
        found = [r for r in ratios if r is not None]
        out.append({"kind": "trials", "counted": name, "trials": len(ratios),
                    "dsr": dsr(own, len(ratios), statistics.variance(found)),
                    "best other": max(found[1:]) * model.YEAR**0.5})  # fmt: skip
    return out


def year_lines(books: Mapping[str, np.ndarray], days: Sequence[date]) -> list[dict]:
    """Each book's return in each calendar year.

    Args:
        books: The daily returns, by book.
        days: The days.
    """
    years = np.array([d.year for d in days])
    return [{"kind": "year", "year": y}
            | {k: float(np.prod(1 + v[years == y]) - 1) for k, v in books.items()}
            for y in sorted(set(years.tolist()))]  # fmt: skip


def path_lines(books: Mapping[str, np.ndarray], flags: np.ndarray,
               days: Sequence[date]) -> list[dict]:  # fmt: skip
    """The growth of 1 in each book at each month end, with the number of contracts held.

    Args:
        books: The daily returns, by book.
        flags: The flags, one contract a column.
        days: The days.
    """
    growth = {k: np.cumprod(1 + v) for k, v in books.items()}
    ends = [i for i in range(len(days)) if i + 1 == len(days) or days[i + 1].month != days[i].month]
    return [{"kind": "path", "month": days[i].strftime("%Y-%m"), "held": int(flags[i].sum())}
            | {k: float(g[i]) for k, g in growth.items()} for i in ends]  # fmt: skip


def ready(flags_from: Market, tickers: Sequence[str], window: int) -> int:
    """The first period at whose start every contract has the slow mean's window of closes.

    Args:
        flags_from: The market of all the contracts.
        tickers: The contracts.
        window: The slow mean's window, in bars.
    """
    return max(flags_from.times.index(sorted(flags_from.closes[t])[window]) for t in tickers)


def rule_lines(  # long-function: the experiments on the unit's own contracts, in order
    own: Lab, run: Run
) -> list[dict]:  # pragma: no cover (the harness)
    """The timing questions, on the unit's own six contracts.

    Args:
        own: The unit's lab.
        run: The rule's run.
    """
    tickers, slot = own.unit.tickers, float(own.unit.parameters["slot"])
    flags, moves, bills = own.signal(), own.moves(), np.array(run.bills)
    days = [datetime.fromisoformat(t).date() for t in run.times]
    share = {t: float(np.mean([h.get(t, 0.0) for h in run.held])) for t in tickers}
    always = {t: np.ones(len(days), dtype=bool) for t in tickers}
    runs = {"rule": run, "held": own.slots(dict.fromkeys(tickers, slot), always),
            "fixed share": own.slots(share, always)}  # fmt: skip
    past = model.past_mean(moves)
    for name, on in (("past mean", past), ("buffered", flags)):
        runs[name] = own.slots(dict.fromkeys(tickers, slot),
                               {t: on[:, j] for j, t in enumerate(tickers)})  # fmt: skip
    net = {k: np.array(r.returns) for k, r in runs.items()}
    gross = {k: np.array(r.returns) + np.array(r.drags) for k, r in runs.items()}
    # The held book at the rule's volatility: a part of it, with the rest of the book in bills.
    scale = float(net["rule"].std(ddof=1) / net["held"].std(ddof=1))
    net["matched"] = bills + scale * (net["held"] - bills)
    lines = [{"kind": "matched", "scale": scale, "share": share}]
    lines += book_lines(net, bills, days, net=True) + book_lines(gross, bills, days, net=False)
    lines += test_lines(net, bills, days)
    lines += [cost_line(k, r) for k, r in runs.items()]
    lines += null_lines(own, run, net["held"])
    full = own.filled()
    done = {"rule": full.rule(), "held": full.slots(dict.fromkeys(tickers, slot), always)}
    both = {k: np.array(r.returns) for k, r in done.items()}
    held = flags_of(run, tickers)
    lines.append({"kind": "filled", "cut fills": run.capped,
                  "bars of volume 0": idle_bars(own.m.volumes, own.m.times[0], own.m.times[-1]),
                  "cut fills, filled": done["rule"].capped,
                  "missed": {t: int((flags[:, j] & ~held[:, j]).sum())
                             for j, t in enumerate(tickers)},
                  "p": p_value(both["rule"] - bills, both["held"] - bills, BLOCK)}
                 | {k: summary(v, bills, days) for k, v in both.items()})  # fmt: skip
    lines.append({"kind": "parts"} | model.parts(flags, moves, slot))
    lines += [model.shift_test(flags, moves, bills, slot, together=t) for t in (False, True)]
    lines += [{"kind": "own contract", "ticker": t, "weight": share[t],
               "excess a year": float((slot * flags[:, j] * moves[:, j]).mean() * model.YEAR),
               "held a year": float((slot * moves[:, j]).mean() * model.YEAR)}
              | model.gap(flags[:, j], moves[:, j]) for j, t in enumerate(tickers)]  # fmt: skip
    for j, t in enumerate(tickers):
        keep = [i for i in range(len(tickers)) if i != j]
        lines.append({"kind": "leave out", "ticker": t}
                     | {k: annual_sharpe(list((f[:, keep] * moves[:, keep]).sum(axis=1)))
                        for k, f in (("rule", flags), ("held", np.ones_like(flags)))})  # fmt: skip
    for of in ("held", "rule"):
        lines += model.fall_lines(net, days, of)
    invested = [sum(h.values()) for h in run.held]
    for line in [x for x in lines if x["kind"] == "fall"]:
        peak, trough = (days.index(date.fromisoformat(line[k])) for k in ("peak", "trough"))
        line |= {"rule invested, peak": invested[peak], "rule invested, trough": invested[trough]}
    for k in ("bills", "held", "fixed share", "matched"):
        sharpe = annual_sharpe(list(net["rule"] - (bills if k == "bills" else net[k])))
        lines.append({"kind": "paper trade", "over": k, "sharpe": sharpe,
                      "years": paper_years(sharpe) if sharpe > 0 else None})  # fmt: skip
    lines += [raw_line(own, t, run) for t in tickers]
    return lines + year_lines(net, days) + path_lines(net | {"bills": bills}, flags, days)


def broad_lines(  # long-function: one market, then the experiments on it, in order
    registry: units.Registry, unit: units.Strategy, at: datetime
) -> list[dict]:  # pragma: no cover (the harness)
    """The rule on 21 futures: each alone, the groups, and every set of six.

    Args:
        registry: The registry.
        unit: The unit.
        at: The time of the evaluation.
    """
    tickers = registry.strategies[BROAD].tickers
    wide = lab(registry, replace(unit, tickers=tickers), at).filled()
    slot, flags, moves = float(unit.parameters["slot"]), wide.signal(), wide.moves()
    first = ready(wide.m, tickers, int(unit.parameters["slow"]))
    times = [t.isoformat() for t in wide.m.times[1:]]
    bills = np.array([wide.m.cash.get(t, 0.0) for t in wide.m.times[1:]])
    timed, held = [], []
    for j, t in enumerate(tickers):
        print(f"contract {j + 1} of {len(tickers)}: {t}", flush=True)
        always = np.ones(len(flags), dtype=bool)
        timed.append(np.array(wide.slots({t: slot}, {t: flags[:, j]}).returns) - bills)
        held.append(np.array(wide.slots({t: slot}, {t: always}).returns) - bills)
    flags, moves, bills = flags[first:], moves[first:], bills[first:]
    excess, hold = np.array(timed).T[first:], np.array(held).T[first:]
    gaps = model.shifted_gaps(flags, moves)
    chosen = [tickers.index(t) for t in unit.tickers]
    lines: list[dict] = [{"kind": "broad", "start": times[first][:10],
                          "end": times[-1][:10], "periods": len(bills)}]  # fmt: skip
    for j, t in enumerate(tickers):
        lines.append({"kind": "contract", "ticker": t, "chosen": t in unit.tickers,
                      "rule": annual_sharpe(list(excess[:, j])),
                      "held": annual_sharpe(list(hold[:, j])),
                      "p": model.upper_p(gaps[1:, j], float(gaps[0, j]))}
                     | model.gap(flags[:, j], moves[:, j]))  # fmt: skip
    rest = [j for j in range(len(tickers)) if j not in chosen]
    parents = registry.strategies[PARENT].tickers
    dropped = [tickers.index(t) for t in parents if t not in unit.tickers]
    lines += [model.group_line(name, cols, gaps) for name, cols in
              (("all", range(len(tickers))), ("the chosen six", chosen), ("the others", rest),
               ("the parent's physical three", dropped))]  # fmt: skip
    lines.append(model.group_line("the chosen six less the others", chosen, gaps, rest))
    # The six run as one book, to check that a set's slots can be added up.
    own = np.array(lab(registry, unit, at).filled().rule().returns)[-len(bills) :] - bills
    lines.append({"kind": "sum check", "together": annual_sharpe(list(own)),
                  "added up": annual_sharpe(list(excess[:, chosen].sum(axis=1)))})  # fmt: skip
    every = [np.array(x).sum(axis=1) for x in (excess, hold)]
    lines.append({"kind": "all 21", "rule": annual_sharpe(list(every[0])),
                  "held": annual_sharpe(list(every[1])),
                  "p": p_value(every[0], every[1], BLOCK)})  # fmt: skip
    print("every set of six", flush=True)
    return [*lines, model.sets_of(len(chosen), excess, hold, bills, chosen)]


def old_held(five: Lab, own: Run) -> dict:  # pragma: no cover (the harness)
    """The parent's contracts always held in fixed slots, on the days of the rule's run.

    Args:
        five: The lab of the rule on the parent's contracts.
        own: The rule's run.
    """
    tickers = five.unit.tickers
    always = {t: np.ones(len(five.m.times) - 1, dtype=bool) for t in tickers}
    run = five.slots(dict.fromkeys(tickers, 1 / len(tickers)), always)
    returns = np.array(aligned(own.times, list(zip(run.times, run.returns, strict=True))))
    days = [datetime.fromisoformat(t).date() for t in own.times]
    return {"kind": "old contracts held"} | summary(returns, np.array(own.bills), days)


def change_lines(registry: units.Registry, own: Run, parent: Run,
                 at: datetime) -> list[dict]:  # pragma: no cover (the harness)  # fmt: skip
    """The two changes run apart, and the deflated Sharpe ratio with their trials counted.

    Args:
        registry: The registry.
        own: The rule's run.
        parent: The parent's run.
        at: The time of the evaluation.
    """
    new, old = registry.strategies[UNIT], registry.strategies[PARENT]
    five = replace(new, tickers=old.tickers,
                   parameters={**new.parameters, "slot": 1 / len(old.tickers)})  # fmt: skip
    six = replace(old, tickers=new.tickers)
    runs = {("parent's", "parent's"): parent,
            ("six financial", "parent's"): lab(registry, six, at).rule(),
            ("parent's", "fixed slots"): lab(registry, five, at).rule(),
            ("six financial", "fixed slots"): own}  # fmt: skip
    bills, times, lines = np.array(own.bills), own.times, []
    days = [datetime.fromisoformat(t).date() for t in times]
    pairs: dict[tuple[str, str], list[tuple[str, float]]] = {}
    for (contracts, sizing), run in runs.items():
        pairs[contracts, sizing] = list(zip(run.times, run.returns, strict=True))
        before = [(t, r + d) for t, r, d in zip(run.times, run.returns, run.drags, strict=True)]
        net, gross = (np.array(aligned(times, s)) for s in (pairs[contracts, sizing], before))
        lines.append({"kind": "change", "contracts": contracts, "sizing": sizing,
                      "gross sharpe": annual_sharpe(list(gross - bills)),
                      "turnover": run.turnover,
                      "exposure": float(np.mean([sum(h.values()) for h in run.held])),
                      "weights": {t: float(np.mean([h.get(t, 0.0) for h in run.held]))
                                  for t in (new if contracts != "parent's" else old).tickers}}
                     | summary(net, bills, days))  # fmt: skip
    lines.append(old_held(lab(registry, five, at), own))
    root = registry.strategies[RELATED]
    related = []
    for other in [root, *members(registry.strategies, root)]:
        kept = kept_backtest(other)
        if kept is None or not returns_current(kept, registry, other):
            raise SystemExit(f"{other.id} has no current backtest")
        related.append([(t, r) for t, r, _ in kept.series])
    apart = [pairs[k] for k in list(runs)[1:3]]
    groups = {"parent": [pairs["parent's", "parent's"]],
                                          "apart": apart, "related": related}  # fmt: skip
    counts = {"the family": ["parent"], "and each change alone": ["parent", "apart"],
              "and time-series-momentum": ["parent", "related"],
              "all of these": ["parent", "apart", "related"]}  # fmt: skip
    return lines + trial_lines(own, groups, counts)


def part(name: str) -> list[dict]:  # pragma: no cover (the local store)
    """One of the study's independent parts, for a process of its own.

    Args:
        name: ``rule``, ``change`` or ``broad``.
    """
    registry = units.load()
    kept = {u: load(ROOT / "backtests" / f"{u}.json") for u in (UNIT, PARENT)}
    at = datetime.fromisoformat(kept[UNIT]["run"])
    if name == "broad":
        return broad_lines(registry, registry.strategies[UNIT], at)
    labs = {u: lab(registry, registry.strategies[u], at) for u in kept}
    runs = {u: labs[u].rule() for u in kept}
    for u, record in kept.items():
        matches(runs[u], record)
    if name == "change":
        old = labs[PARENT]
        flags, moves = old.signal(), old.moves()
        gaps = [{"kind": "parent contract", "ticker": t} | model.gap(flags[:, j], moves[:, j])
                for j, t in enumerate(old.unit.tickers)]  # fmt: skip
        gaps += [raw_line(old, t, runs[PARENT]) for t in old.unit.tickers]
        return change_lines(registry, runs[UNIT], runs[PARENT], at) + gaps
    return [record_line(kept[u]) for u in kept] + rule_lines(labs[UNIT], runs[UNIT])


def main() -> None:  # pragma: no cover (the local store)
    """Run every experiment, each part in its own process, and write the paper's results."""
    with ProcessPoolExecutor(3) as pool:
        lines = [line for some in pool.map(part, ("rule", "change", "broad")) for line in some]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(line) + "\n" for line in lines))
    for line in lines:
        if line["kind"] != "path":
            print(json.dumps({k: v for k, v in line.items() if "bins" not in k}))


if __name__ == "__main__":
    main()
