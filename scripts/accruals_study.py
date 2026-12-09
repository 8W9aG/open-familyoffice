"""Run the experiments of the paper on the strategy ``accruals-sp100`` (#2392).

Each run uses the harness's own market, simulation and costs. It reads the closes and the
filings from the shared local store that ``scripts/backtest.py`` reads. The rule's net run
must match the recorded backtest (``backtests/accruals-sp100.json``) on each day, or the study
stops. The other runs change one thing in the rule: the score, the count of names, or the
names it may hold. No run is recorded, so the study adds no trial to the family. The results
go to ``papers/accruals-sp100/results.jsonl``:

    uv run python scripts/accruals_study.py

Then draw the figures with ``scripts/paper_figures.py``.
"""

from __future__ import annotations

import copy
import json
import sys
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import accruals_model as am  # noqa: E402
import cryptovol_model as cm  # noqa: E402
import dollar_half_model as dm  # noqa: E402
import mayer_multiple_model as mm  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.benchmarks import one_over_n  # noqa: E402
from open_familyoffice.costs import VENUES  # noqa: E402
from open_familyoffice.harness import (  # noqa: E402
    Market,
    Run,
    Settings,
    simulate,
    strategy_market,
    strategy_policy,
)
from open_familyoffice.pullcache import CACHE  # noqa: E402
from open_familyoffice.store import Store  # noqa: E402
from open_familyoffice.strategies import records, targets_for  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "accruals-sp100"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
STORE = CACHE / "shared"  # the shared local store, which holds the closes and the filings
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
ALL = 1000  # a count of names above the universe's, so the book holds every scored member
LEFT_OUT = ("AMZN", "META")  # the two names whose non-cash charges the issue asks about
PERIODS = (("2009-2017", "2009-01-01", "2017-12-31"), ("2018-2026", "2018-01-01", "2026-12-31"))
# From the first quarter in which the book held ten names. Before it, one or six names were
# scored, and the book without AMZN and META held cash in 2009-Q4.
FULL = ("2010-2026", "2010-04-01", "2026-12-31")
LEADS = ("scored", "buy-and-hold", "one-over-n", "without")  # the paper trade's comparisons
BLOCK = 20  # the bootstrap's block, in trading days
REPLICATES = 5000  # the bootstrap's replicates
DRAWS = 1000  # the random books
SEED = 0  # the seed of every random draw
# The runs that change the rule, with what each one changes.
VARIANTS = ("scored", "high", "depreciation", "without")
NAMES = ("rule", "scored", "high", "depreciation", "without", "buy-and-hold", "one-over-n")
FOLLOWED = ("AMZN", "META", "COP", "INTC", "OXY", "VZ", "BKNG", "UPS")  # the figure's names


def _filed(name: str) -> dict[str, Any]:
    """The rule's node for one filed field.

    Args:
        name: The field.

    Returns:
        The node.
    """
    return {"filed": {"field": name}}


def variant(unit: units.Strategy, name: str) -> units.Strategy:
    """The unit with one thing changed, for one diagnostic run.

    Args:
        unit: The registered unit.
        name: ``scored`` holds every scored member, ``high`` the highest accruals,
            ``depreciation`` scores with depreciation added back, and ``without`` never holds
            the names in :data:`LEFT_OUT`.

    Returns:
        The changed unit.

    Raises:
        ValueError: The name is not one of :data:`VARIANTS`.
    """
    rule = copy.deepcopy(unit.rule) or {}
    cfo, ni, assets = _filed("operating_cash_flow"), _filed("net_income"), _filed("assets")
    if name == "scored":
        return replace(unit, parameters={**unit.parameters, "holdings": ALL})
    if name == "high":
        # Net income less cash from operations: the highest accruals rank first.
        rule["score"] = {"ratio": {"a": {"difference": {"a": ni, "b": cfo}}, "b": assets}}
        return replace(unit, rule=rule)
    if name == "depreciation":
        # Cash from operations less net income less depreciation: depreciation added back to
        # the accruals, which leaves mostly working-capital and other non-cash items.
        less = {"difference": {"a": {"difference": {"a": cfo, "b": ni}},
                               "b": _filed("depreciation")}}  # fmt: skip
        rule["score"] = {"ratio": {"a": less, "b": assets}}
        return replace(unit, rule=rule)
    if name == "without":
        return replace(unit, tickers=tuple(t for t in unit.tickers if t not in LEFT_OUT))
    raise ValueError(f"no variant {name!r}")


@dataclass(frozen=True)
class Lab:  # pragma: no cover (harness and local store)
    """The unit, its market, the rule's run and each variant's run, with their books.

    Attributes:
        unit: The registered unit.
        settings: The venue and the tax regime of its recorded run.
        m: Its market.
        runs: Each run by its name (:data:`NAMES`).
        books: The weights at each decision of the rule and of each variant, by name.
        starts: The decisions' ISO times.
    """

    unit: units.Strategy
    settings: Settings
    m: Market
    runs: dict[str, Run]
    books: dict[str, list[dict[str, float]]]
    starts: list[str]

    def replay(self, weights: dict[str, dict[str, float]]) -> Run:
        """Simulate fixed books at the decisions, on the unit's market and costs.

        Args:
            weights: The weights at each decision, keyed by its ISO time.

        Returns:
            The run.
        """
        venue = self.settings.venue
        return simulate(self.m, dm.fixed(weights), venue, self.settings.capital,
                        self.unit.horizon)  # fmt: skip


def spied(
    registry: units.Registry, unit: units.Strategy, data: Any, m: Market, settings: Settings
) -> tuple[Run, dict[str, dict[str, float]]]:  # pragma: no cover
    """Run a unit's rule on a market, and keep its targets at each decision.

    Args:
        registry: The registry.
        unit: The unit.
        data: The records.
        m: The market.
        settings: The venue and the tax regime.

    Returns:
        The run, and the targets keyed by the decision's ISO time.
    """
    policy = strategy_policy(registry, unit, data, targets_for(unit), settings.feed)
    seen: dict[str, dict[str, float]] = {}

    def spy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The rule's targets, kept by time.

        Args:
            now: The time.
            drifted: The weights drifted to it.

        Returns:
            The rule's targets.
        """
        targets = policy(now, drifted)
        seen[now.isoformat()] = {k: v for k, v in targets.items() if v}
        return targets

    run = simulate(m, spy, settings.venue, settings.capital, unit.horizon)
    return run, seen


def lab(recorded: dict[str, Any]) -> Lab:  # pragma: no cover (harness and local store)
    """Load the unit and its market as of its recorded run, and run the rule and its variants.

    Args:
        recorded: The recorded backtest.

    Returns:
        The lab.

    Raises:
        SystemExit: The rule's net run differs from the record, or a run's days or decisions
            differ from the rule's.
    """
    registry = units.load()
    unit = registry.strategies[UNIT]
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    changed = {name: variant(unit, name) for name in VARIANTS}
    data = records(registry, Store(STORE), [unit, *changed.values()])
    m = strategy_market(registry, data, unit, datetime.fromisoformat(recorded["run"]), settings)
    rule, seen = spied(registry, unit, data, m, settings)
    worst = max(abs(a - b[1]) for a, b in zip(rule.returns, recorded["series"], strict=True))
    if worst > TOLERANCE:
        raise SystemExit(f"the rule's run differs from the recorded backtest by {worst:.2e}")
    starts = sorted(seen)
    runs: dict[str, Run] = {"rule": rule}
    books = {"rule": [seen[t] for t in starts]}
    for name, u in changed.items():
        print(f"running the variant {name}", file=sys.stderr, flush=True)  # (#1120)
        runs[name], got = spied(registry, u, data, m, settings)
        if sorted(got) != starts:
            raise SystemExit(f"{name} decides at other times than the rule")
        books[name] = [got[t] for t in starts]
    runs["one-over-n"] = simulate(m, one_over_n(list(unit.tickers), m), settings.venue,
                                  settings.capital)  # fmt: skip
    for name, run in runs.items():
        if run.times != rule.times:
            raise SystemExit(f"{name} runs on other days than the rule")
    out = Lab(unit, settings, m, runs, books, starts)
    again = out.replay(dict(zip(starts, books["rule"], strict=True)))
    worst = max(abs(a - b) for a, b in zip(again.returns, rule.returns, strict=True))
    if worst > TOLERANCE:
        raise SystemExit(f"the rule's books, replayed, differ from the rule by {worst:.2e}")
    return out


def returns_of(lab_: Lab, recorded: dict[str, Any]) -> dict[str, list[float]]:
    """Each run's daily returns, with buy-and-hold's from the record.

    Args:
        lab_: The lab.
        recorded: The recorded backtest, whose series holds the benchmark's returns.

    Returns:
        The daily returns by the run's name (:data:`NAMES`).
    """
    out = {k: list(v.returns) for k, v in lab_.runs.items()}
    out["buy-and-hold"] = [row[2] for row in recorded["series"]]
    return out


def risk_line(name: str, returns: list[float], bills: list[float], **extra: Any) -> dict:
    """One run's yearly return, volatility, Sharpe ratio and drawdown.

    Args:
        name: The run's name.
        returns: Its daily returns.
        bills: The daily bill returns on the same days.
        **extra: More keys for the line.

    Returns:
        The line.
    """
    got = cm.risk(returns, bills, dd_se=False, ann=am.ANN)
    keep = ("periods", "total", "a_year", "volatility", "excess_sharpe", "excess_sharpe_se",
            "sortino", "max_dd", "cvar")  # fmt: skip
    return {"experiment": "run", "name": name, **extra, **{k: got[k] for k in keep}}


def run_lines(times: list[str], returns: dict[str, list[float]],
              bills: list[float]) -> list[dict[str, Any]]:  # fmt: skip
    """Each run's measures over the whole record and over each half.

    Args:
        times: The runs' times.
        returns: The daily returns by name.
        bills: The daily bill returns.

    Returns:
        A line for each run and span.
    """
    out = [risk_line(k, returns[k], bills, span="all") for k in NAMES]
    for label, start, end in (*PERIODS, FULL):
        idx = am.span_indices(times, start, end)
        for name in NAMES:
            r = returns[name]
            out.append(risk_line(name, [r[i] for i in idx], [bills[i] for i in idx],
                                 span=label))  # fmt: skip
    return out


def record_line(recorded: dict[str, Any]) -> dict[str, Any]:
    """The recorded backtest's verdict, its numbers, its checks and its factor fits.

    Args:
        recorded: The recorded backtest.

    Returns:
        The line. The bad-tick warnings are counted, not listed.
    """
    checks = [c for c in recorded["checks"] if c["name"] != "bad tick"]
    met = recorded["metrics"]
    keep = ("costs", "turnover", "mean gross exposure", "time in market", "capital efficiency",
            "dsr", "beta, benchmark", "beta, market", "beta, market down", "beta, market up",
            "excess over competitor", "excess over exposure-matched buy and hold")  # fmt: skip
    return {"experiment": "record", "verdict": recorded["verdict"], "run": recorded["run"][:10],
            "start": recorded["start"][:10], "end": recorded["end"][:10],
            "periods": recorded["periods"], "fingerprint": recorded["fingerprint"],
            "net": recorded["strategy, net"], "buy and hold": recorded["buy and hold"],
            "one over n": recorded["1/N"], "metrics": {k: met[k] for k in keep},
            "factors": recorded.get("factors", {}), "in_market": recorded.get("in_market", {}),
            "out of sample": recorded.get("out of sample", {}),
            "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
            "bad_ticks": len(recorded["checks"]) - len(checks)}  # fmt: skip


def book_lines(lab_: Lab, returns: dict[str, list[float]]) -> list[dict[str, Any]]:
    """The names held, the overlaps, the quarterly spreads and each quarter's books.

    Args:
        lab_: The lab.
        returns: The daily returns by name.

    Returns:
        The ``held`` line, the ``spread`` lines, and one ``quarter`` line for each decision.
    """
    books, starts = lab_.books, lab_.starts
    times = [t.isoformat() for t in lab_.m.times]
    spans = dm.segments(times, starts)
    by_run = {k: dm.period_returns(returns[k], spans) for k in NAMES}
    out: list[dict[str, Any]] = [{
        "experiment": "held", "decisions": len(starts),
        "counts": {k: am.held_counts(books[k]) for k in ("rule", "depreciation", "without")},
        "scored": [len(b) for b in books["scored"]], "rule_size": [len(b) for b in books["rule"]],
        "doubled": am.doubled(books["rule"]),
        "overlap": {k: am.overlap(books["rule"], books[k]) for k in ("depreciation", "without")},
    }]  # fmt: skip
    full = [i for i, b in enumerate(books["rule"]) if len(b) == lab_.unit.parameters["holdings"]]
    for a, b in (("rule", "scored"), ("rule", "high"), ("depreciation", "scored"),
                 ("rule", "buy-and-hold")):  # fmt: skip
        got = am.paired_t([by_run[a][i] for i in full], [by_run[b][i] for i in full])
        out.append({"experiment": "spread", "a": a, "b": b, "first": starts[full[0]][:10], **got})
    for i, at in enumerate(starts):
        out.append({"experiment": "quarter", "quarter": am.quarter_label(at), "start": at[:10],
                    "scored": len(books["scored"][i]),
                    "books": {k: sorted(books[k][i]) for k in ("rule", "high", "depreciation")},
                    "returns": {k: v[i] for k, v in by_run.items()}})  # fmt: skip
    out.append({"experiment": "frames", "names": list(FOLLOWED),
                "rows": am.frames(books["rule"], starts, FOLLOWED)})  # fmt: skip
    return out


def gap_lines(times: list[str], returns: dict[str, list[float]],
              bills: list[float]) -> list[dict[str, Any]]:  # fmt: skip
    """The bootstrap intervals on the rule's Sharpe gap over each other run.

    Args:
        times: The runs' times.
        returns: The daily returns by name.
        bills: The daily bill returns.

    Returns:
        One ``bootstrap`` line for each comparison, over the whole record and over
        :data:`FULL`.
    """
    out = []
    full = am.span_indices(times, FULL[1], FULL[2])
    for span, idx in (("all", list(range(len(times)))), (FULL[0], full)):
        r = {k: [v[i] for i in idx] for k, v in returns.items()}
        excess = {k: [v[n] - bills[i] for n, i in enumerate(idx)] for k, v in r.items()}
        for other in NAMES[1:]:
            got = mm.sharpe_gap(excess["rule"], excess[other], block=BLOCK,
                                replicates=REPLICATES, seed=SEED, ann=am.ANN)  # fmt: skip
            out.append({"experiment": "bootstrap", "span": span, "against": other,
                        "block": BLOCK, "replicates": REPLICATES, "seed": SEED,
                        "log_gap": mm.log_gap(r["rule"], r[other]), **got})  # fmt: skip
    return out


def lead_lines(times: list[str], returns: dict[str, list[float]],
               bills: list[float]) -> list[dict[str, Any]]:  # fmt: skip
    """The paper trade's length: for the rule over bills, and for its lead over other runs.

    A lead's length reads the information ratio of the daily difference. It does not read the
    gap of two Sharpe ratios, because a test of a lead tests the difference's mean.

    Args:
        times: The runs' times.
        returns: The daily returns by name.
        bills: The daily bill returns.

    Returns:
        One ``paper_trade`` line for the rule, then one for each lead and span.
    """
    sharpe = cm.risk(returns["rule"], bills, dd_se=False, ann=am.ANN)["excess_sharpe"]
    out: list[dict[str, Any]] = [{"experiment": "paper_trade", "span": "all", "over": "bills",
                                  "ratio": sharpe, "years": am.years_for(sharpe)}]  # fmt: skip
    full = am.span_indices(times, FULL[1], FULL[2])
    for span, idx in (("all", list(range(len(times)))), (FULL[0], full)):
        for other in LEADS:
            ratio = am.information_ratio([returns["rule"][i] for i in idx],
                                         [returns[other][i] for i in idx], am.ANN)  # fmt: skip
            out.append({"experiment": "paper_trade", "span": span, "over": other,
                        "ratio": ratio, "years": am.years_for(ratio)})  # fmt: skip
    return out


def placebo_line(
    lab_: Lab, returns: dict[str, list[float]], bills: list[float]
) -> dict[str, Any]:  # pragma: no cover (harness)
    """The rule against random books of the same size from the same scored members.

    Args:
        lab_: The lab.
        returns: The daily returns by name.
        bills: The daily bill returns.

    Returns:
        The ``placebo`` line: where the rule's and the variants' Sharpe ratios sit among the
        random books', and each random book's Sharpe ratio and yearly return.
    """
    size = int(lab_.unit.parameters["holdings"])
    scored = [sorted(b) for b in lab_.books["scored"]]
    bar = Progress("random books", DRAWS)  # (#1120)
    sharpes, years = [], []
    for draw in am.random_books(scored, size, DRAWS, SEED):
        run = lab_.replay({at: am.equal(book) for at, book in zip(lab_.starts, draw, strict=True)})
        got = cm.risk(list(run.returns), bills, dd_se=False, ann=am.ANN)
        sharpes.append(got["excess_sharpe"])
        years.append(got["a_year"])
        bar.step()
    own = {k: cm.risk(returns[k], bills, dd_se=False, ann=am.ANN)["excess_sharpe"]
           for k in ("rule", "high", "depreciation", "without", "scored")}  # fmt: skip
    return {
        "experiment": "placebo",
        "draws": DRAWS,
        "seed": SEED,
        "size": size,
        "sharpes": {k: dm.rank_share(v, sharpes) for k, v in own.items()},
        "values": [[round(s, 5), round(y, 5)] for s, y in zip(sharpes, years, strict=True)],
    }


def summary_lines(
    lab_: Lab, returns: dict[str, list[float]]
) -> list[dict[str, Any]]:  # pragma: no cover (harness)
    """The costs of the rule, and the curves.

    Args:
        lab_: The lab.
        returns: The daily returns by name.

    Returns:
        The ``costs`` line and the ``curves`` line.
    """
    bare = replace(lab_.m, spreads={t: {} for t in lab_.m.spreads}, fees={})
    gross = simulate(bare, dm.fixed(dict(zip(lab_.starts, lab_.books["rule"], strict=True))),
                     free(lab_.settings.venue), lab_.settings.capital,
                     lab_.unit.horizon)  # fmt: skip
    times = list(lab_.runs["rule"].times)
    out: list[dict[str, Any]] = [
        {"experiment": "costs", **cm.cost_share(list(gross.returns), returns["rule"], am.ANN),
         "turnover": lab_.runs["rule"].turnover},
        {"experiment": "curves", **{k: cm.weekly(times, returns[k]) for k in NAMES}},
    ]  # fmt: skip
    return out


def free(model: Any) -> Any:
    """The venue's cost model with no fee.

    Args:
        model: The venue's model.

    Returns:
        The same model, with every fill free.
    """
    return replace(model, fee=lambda _price, _quantity, _maker: 0.0)


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write the results."""
    recorded = json.loads(RECORD.read_text())
    print("running the rule and its variants, and checking the rule against the record",
          file=sys.stderr, flush=True)  # fmt: skip
    lab_ = lab(recorded)
    returns = returns_of(lab_, recorded)
    bills = list(lab_.runs["rule"].bills)
    times = list(lab_.runs["rule"].times)
    lines = [record_line(recorded), *run_lines(times, returns, bills), *book_lines(lab_, returns),
             *gap_lines(times, returns, bills), *lead_lines(times, returns, bills),
             *summary_lines(lab_, returns),
             placebo_line(lab_, returns, bills)]  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
