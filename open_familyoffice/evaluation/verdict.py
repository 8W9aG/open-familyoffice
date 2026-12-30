"""The verdict on a strategy or a portfolio: rejected, candidate or paper trade (#12).

The maintainer set the rule on 2026-11-28 (#12). ``docs/soundness.md`` dates each version
since. This is version 18, from 2026-12-27 (#4029), :data:`PROTOCOL_VERSION`. Any change to
it bumps that number, which ``scripts/changelog.py`` counts as breaking.

- **Rejected** when the deflated Sharpe ratio is under :data:`DSR_LEVEL`, or the oracle
  was not caught. Flat returns (v3) and gross exposure under :data:`MIN_EXPOSURE` (v4) also
  reject. From v12 (#3123), discrete event runs pass position checks with at least one bet
  or filled order (:attr:`Case.bets`).
- **Candidate** otherwise.
- **Over the bills** (v6, #1562): PSR, DSR, PBO and trial Sharpe variance use excess over
  the bill rate (:attr:`Case.bills`).
- **Paper trade** when StepM rejects alpha at :data:`FWER` (:func:`alphas`, #324). Max
  drawdown must be at most :data:`MAX_DRAWDOWN` (v13, #3118), or under it when vol-targeted.
  The monthly Sharpe gap over bills after costs and tax must beat 0 at one-sided
  :data:`GAP_LEVEL` (v14, #3583). Earlier versions used per-period gap (v11) or mean excess.
- **Other versions:** v7 (#1903) picks the harder of buy-and-hold and reset benchmarks (plus
  1/N for 2+ assets; ``cash`` stays single). v8 (#2744) judges graph-edge strategies after
  the build date (:data:`EDGES_ONLY`). v9 (#2745) uses lag-1 autocorrelation in PSR/DSR
  variance. v10 (#2836) back-adjusts continuous futures by ratio (:data:`FUTURES_ONLY`). v15
  (#3492) charges square-root price impact on each fill. v17 (#4350) drops off-contract hourly
  futures bars and aligns hourly rolls to the daily series (:data:`HOURLY_FUTURES_ONLY`). v18
  (#4029) moves a daily roll to the near session that has the jump (:data:`MOVING_ONLY`). PBO
  is reported, not gated (#5).
  Sharpe is not halved. Betting and prediction markets are judged on returns. LLM strategies
  carry a leakage warning.
"""

from __future__ import annotations

import statistics
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date

from open_familyoffice.bootstrap_blocks.gap_test import GapTest, case_gap, excess_check
from open_familyoffice.costs.cash import TOLERANCE, drawdown_check, excess_sharpe
from open_familyoffice.evaluation.evaluation import Check, Estimate, Evaluation
from open_familyoffice.evaluation.out_of_sample import SELECTION, member_selection
from open_familyoffice.evaluation.stats.metrics import dsr, psr, sharpe
from open_familyoffice.evaluation.stats.metrics import (
    mean_gross as mean_gross,  # a simulate phase reads it (#3196)
)
from open_familyoffice.evaluation.stats.overfitting import pbo
from open_familyoffice.evaluation.stats.selection import stepm

PROTOCOL_VERSION = 18  # the decision rule's version: a change to the rule bumps it
# The metric that keeps the version in an evaluation, so a reader can tell an out-of-date
# verdict (#3942). It isn't a field, because each cached simulation hashes ``evaluation.py``.
# A new field there would make every one of them stale.
PROTOCOL = "protocol"
# Targeted protocol bumps: graph edges (#2744), futures (#2836), result-selected portfolios
# (#4253), hourly futures (#4350), and daily futures whose rolls can move (#4029).
EDGES_ONLY = frozenset({8})
FUTURES_ONLY = frozenset({10})
CHOSEN_ONLY = frozenset({16})
HOURLY_FUTURES_ONLY = frozenset({17})
MOVING_ONLY = frozenset({18})
DSR_LEVEL = 0.95  # the least deflated Sharpe ratio for "candidate"
FWER = 0.10  # StepM's family-wise error rate across the ledger's trials
MIN_EXPOSURE = 0.01  # the least mean gross exposure, Σ|w|, of a run that is judged (#861)
MIN_BETS = 1  # the least bets or filled orders of a discrete event run that is judged (#3123)
MAX_DRAWDOWN = 0.50  # the largest drawdown of a "paper trade", as a share of the peak (#3118)
GAP_LEVEL = 0.10  # the largest one-sided p-value of the monthly Sharpe gap (#3583), as FWER's
PAPER = slice(2, 5)  # the places in the checks of those that "paper trade" needs over "candidate"
LEAKAGE = (
    "it calls a language model, so its backtest has a large amount of leakage: the model may "
    "have seen the outcomes. Its paper test should run longer than other strategies'."
)


def applies(edged: bool, version: int = PROTOCOL_VERSION, *, futures: bool = False,
            chosen: bool = False, hourly: bool = False, moving: bool = False) -> int:  # fmt: skip
    """The newest version, up to ``version``, that changed the rule for a unit (#2744).

    A record made under an older version is still current when no later version changed its
    rule. A bump can target graph edges, futures (#2836), result-selected portfolios (#4253),
    hourly futures (#4350) or futures whose rolls can move (#4029).

    Args:
        edged: Whether the unit is a strategy that names graph edges.
        version: The newest version to consider.
        futures: Whether the unit trades or reads a future.
        chosen: Whether the unit is a portfolio whose members were chosen by their results.
        hourly: Whether the unit runs on hourly bars.
        moving: Whether the unit reads daily bars of a future whose rolls can move (#4029).

    Returns:
        The version.

    Examples:
        >>> applies(True, 8), applies(False, 8), applies(False, 7)
        (8, 7, 7)
        >>> applies(False, 10), applies(False, 10, futures=True), applies(True, 10)
        (9, 10, 9)
        >>> applies(False, 16), applies(False, 16, chosen=True)
        (15, 16)
        >>> applies(False, 17, futures=True), applies(False, 17, futures=True, hourly=True)
        (15, 17)
        >>> applies(False, 18), applies(False, 18, moving=True)
        (15, 18)
    """
    return max(
        v
        for v in range(1, version + 1)
        if (edged or v not in EDGES_ONLY)
        and (futures or v not in FUTURES_ONLY)
        and (chosen or v not in CHOSEN_ONLY)
        and ((futures and hourly) or v not in HOURLY_FUTURES_ONLY)
        and (moving or v not in MOVING_ONLY)
    )


@dataclass(frozen=True)
class Case:
    """What the verdict needs about one unit, from the harness (#87).

    Attributes:
        kind: "strategies" or "portfolios".
        unit: The unit's id.
        at: When the evaluation is made, as an ISO 8601 time.
        start: The first time of its out-of-sample returns.
        end: The last time of them.
        rows: The ledger's trials' returns on shared times, one row per trial
            (``Ledger.matrix``, #7). It includes the selected trial.
        selected: The row of the trial being judged.
        variance: The variance of the trials' Sharpe ratios, over the excess over ``bills``
            when the run has bills (#1562).
        benchmark: The buy-and-hold benchmark's returns on the same times, after costs.
        excess_after_tax: The mean excess return over the benchmark per period, after costs
            and tax. With two benchmarks, the smaller of the two excesses. A metric only from
            version 11 (#2948).
        oracle_caught: Whether the harness caught its planted look-ahead oracle on this run.
        uses_model: Whether the strategy calls a language model.
        block: StepM's circular bootstrap block length.
        lags: StepM's Newey–West lags.
        seed: StepM's random seed.
        reps: StepM's bootstrap samples.
        pbo_blocks: The blocks of PBO's cross-validation, even. None skips PBO, which needs
            at least 2 trials and as many times as blocks.
        exposure: The run's mean gross exposure, Σ|w| (:func:`mean_gross`). None, when it
            wasn't measured, skips the position check.
        cash_benchmark: True when the named benchmark is ``cash`` (the bill rate), so StepM
            tests excess over cash directly instead of regressing on bill-rate levels (#961).
        bills: Each period's bill return, on the rows' times, or empty when no bill rate is
            known. The PSR, the DSR, PBO and StepM's alphas are over each row less the bills
            (#1562). Empty leaves the rows as they are.
        sharpe_gap: The selected trial's per-period Sharpe ratio over ``bills``, after costs
            and tax, less the benchmark's (#2948). With two or more benchmarks, the smallest
            gap. None, for a run that pays no tax, takes the gap of the selected row over
            ``benchmark`` (:func:`sharpe_gap`).
        bets: A discrete event run's bets or filled contract orders, which the position
            check reads in place of ``exposure`` (#3123). None for continuous markets.
        trials: The trials of a search whose rows aren't kept, as a climbed pool's (#3485).
            The DSR counts them when they are more than the rows.
        times: The end of each of the rows' periods, ISO 8601, which put them in months for
            :func:`gap`. Empty puts each period in its own month.
        gap_test: The monthly Sharpe gap after costs and tax, and its test, against the
            hardest benchmark (#3583). The check "excess after costs and tax" reads it. None
            takes the test of the selected row over ``benchmark``, before tax (:func:`gap`).
        chosen_on: When a portfolio's members were chosen by their results (#4253), or None.
    """

    kind: str
    unit: str
    at: str
    start: str
    end: str
    rows: Sequence[Sequence[float]]
    selected: int
    variance: float
    benchmark: Sequence[float]
    excess_after_tax: float
    oracle_caught: bool
    uses_model: bool = False
    block: int = 5
    lags: int = 5
    seed: int = 0
    reps: int = 1000
    pbo_blocks: int | None = 16
    exposure: float | None = None
    cash_benchmark: bool = False
    bills: Sequence[float] = ()
    sharpe_gap: float | None = None
    bets: int | None = None
    trials: int = 1
    times: Sequence[str] = ()
    gap_test: GapTest | None = None
    chosen_on: date | None = None


def sharpe_gap(case: Case) -> float:
    """The gap that the check "excess after costs and tax" reads (#2948).

    Args:
        case: The case.

    Returns:
        :attr:`Case.sharpe_gap` when the harness gave it. Otherwise the selected row's
        per-period Sharpe ratio over the bills less ``benchmark``'s, before tax. A series
        whose excess over the bills doesn't vary, such as the bills themselves, has the
        ratio 0.

    Examples:
        >>> rows, bills = [[0.02, 0.0, 0.03, 0.01]], [0.01, 0.01, 0.01, 0.01]
        >>> round(sharpe_gap(Case("strategies", "u", "", "", "", rows, 0, 0.0, bills, 0.0,
        ...                       True, bills=bills)), 4)
        0.3873
    """
    if case.sharpe_gap is not None:
        return case.sharpe_gap
    ours, theirs = case.rows[case.selected], case.benchmark
    return excess_sharpe(ours, case.bills).value - excess_sharpe(theirs, case.bills).value


def gap(case: Case) -> GapTest:
    """The monthly Sharpe gap that the check "excess after costs and tax" tests (#3583).

    Args:
        case: The case.

    Returns:
        :attr:`Case.gap_test` when given, else the before-tax test on :attr:`Case.times`.
    """
    return case_gap(
        case.gap_test, case.times, case.rows[case.selected], case.benchmark, case.bills, case.seed
    )


def over_bills(row: Sequence[float], bills: Sequence[float]) -> list[float]:
    """A return series less each period's bill return: its excess over cash (#1562).

    Args:
        row: The returns.
        bills: Each period's bill return, on the same times, or empty for none.

    Returns:
        The excess returns, or the returns themselves when ``bills`` is empty.

    Raises:
        ValueError: ``bills`` is not empty and has a different number of times from ``row``.
    """
    if not bills:
        return list(row)
    if len(bills) != len(row):
        raise ValueError(f"the row has {len(row)} times and the bills {len(bills)}")
    # Lengths are checked above, so a mutant of strict is equivalent.
    return [r - b for r, b in zip(row, bills, strict=True)]  # pragma: no mutate


def _excess(case: Case) -> list[list[float]]:
    """Each trial's row less the case's bills: what the verdict's statistics are over.

    Args:
        case: The case.

    Returns:
        One excess row per trial, in the rows' order.
    """
    return [over_bills(row, case.bills) for row in case.rows]


def _position(case: Case) -> Check:
    """The check that a run held something (#861), or placed a bet (#3123).

    A bet or a contract holds a small share of the bankroll for a short time. So a discrete
    event run (:attr:`Case.bets`) is judged on its bets, not on its mean gross exposure. The
    DSR, StepM and the excess check read its excess over the bills, so the bills give no lift.

    Args:
        case: The case, with its bets or its mean gross exposure.

    Returns:
        The check. It fails under :data:`MIN_BETS` bets, or else under :data:`MIN_EXPOSURE`.
    """
    if case.bets is not None:
        placed = case.bets >= MIN_BETS
        return Check("position", placed, f"it placed {case.bets} bet(s) or filled order(s), "
                     + ("at least" if placed else "under") + f" the least of {MIN_BETS}: a "
                     "discrete event run is judged on its bets, not on its mean gross exposure "
                     "(#3123)")  # fmt: skip
    exposure = case.exposure or 0.0  # judge asks only when the case has bets or an exposure
    held = exposure >= MIN_EXPOSURE
    reason = (
        f"its mean gross exposure is {exposure:.2%}, "
        + ("at least" if held else "under")
        + f" the least of {MIN_EXPOSURE:.0%}"
    )
    if not held:
        reason += ": it held almost nothing, so its returns are mostly the bill rate (#861)"
    return Check("position", held, reason)


def _deflated(case: Case, rows: Sequence[Sequence[float]]) -> float:
    """The selected trial's deflated Sharpe ratio, or its PSR against 0 with one trial.

    Args:
        case: The case.
        rows: The trials' rows to judge, the excess over the bills from version 6.

    Returns:
        The probability that its true Sharpe ratio beats the best of the trials by luck.
    """
    returns = rows[case.selected]
    if (count := max(len(rows), case.trials)) < 2:
        return psr(returns)  # one trial: the luck of the best is 0
    return dsr(returns, count, case.variance)


def alphas(
    rows: Sequence[Sequence[float]],
    benchmark: Sequence[float],
    *,
    cash: bool = False,
    bills: Sequence[float] = (),
) -> list[list[float]]:
    """Each trial's alpha series, r − β̂·b, with β̂ its regression slope on the benchmark.

    β̂ is the trial's covariance with the benchmark over the benchmark's variance, both over
    all n times. A trial that holds 1.5 times the benchmark has β̂ = 1.5 and no alpha. When
    the benchmark doesn't vary, β̂ is 0 and the alpha is the return. When ``cash`` is true,
    the benchmark is the bill rate, so β is fixed at 1 and each trial's series is r − b
    (#961). When ``bills`` are given, the trial and a risky benchmark are both taken over
    them first, so the alpha is r − b_f − β̂·(m − b_f) (#1562). Over a cash benchmark that is
    still r − b.

    Args:
        rows: The trials' returns, on the benchmark's times.
        benchmark: The benchmark's returns.
        cash: Whether ``benchmark`` is the cash bill rate, tested directly as r − b.
        bills: Each period's bill return, on the same times, or empty for none.

    Returns:
        One alpha series per trial, in the rows' order.

    Raises:
        ValueError: A trial has a different number of times from the benchmark, or the
            bills from either.
    """
    if not cash and bills:
        rows = [over_bills(row, bills) for row in rows]
        benchmark = over_bills(benchmark, bills)
    for k, row in enumerate(rows):
        if len(row) != len(benchmark):
            raise ValueError(f"trial {k} has {len(row)} times and the benchmark {len(benchmark)}")
    if cash:
        # Lengths are checked above, so a mutant of strict is equivalent.
        return [
            [r - b for r, b in zip(row, benchmark, strict=True)]  # pragma: no mutate
            for row in rows
        ]
    mean_b = statistics.fmean(benchmark)
    var_b = statistics.pvariance(benchmark)
    out = []
    for row in rows:
        # The covariance. The trial's own mean drops out, because the deviations sum to 0.
        # The lengths are checked above, so a mutant of strict in either zip is equivalent.
        pairs = list(zip(row, benchmark, strict=True))  # pragma: no mutate
        cov = statistics.fmean(r * (b - mean_b) for r, b in pairs)
        beta = cov / var_b if var_b else 0.0
        out.append([r - beta * b for r, b in pairs])
    return out


def _beats(case: Case) -> bool:
    """Whether StepM picks the selected trial's alpha over zero, at the error rate FWER.

    A trial whose alpha doesn't vary, such as the benchmark itself, can't beat zero, so StepM
    isn't run. Another such trial in the family is left out of StepM: its studentized alpha
    has no spread to divide by (#956).

    Args:
        case: The case.

    Returns:
        True when StepM rejects it.
    """
    rows = alphas(case.rows, case.benchmark, cash=case.cash_benchmark, bills=case.bills)
    if len(set(rows[case.selected])) < 2:
        return False
    varied = [k for k, row in enumerate(rows) if len(set(row)) > 1]
    picked = stepm([rows[k] for k in varied], [0.0] * len(case.benchmark), FWER, case.block,
                   case.lags, reps=case.reps, seed=case.seed)  # fmt: skip
    return varied.index(case.selected) in picked


def _oracle(case: Case) -> Check:
    """Whether the harness caught its planted look-ahead oracle.

    Args:
        case: What the harness knows about the unit.

    Returns:
        The check.
    """
    caught = "the harness caught its planted look-ahead oracle"
    missed = "the planted look-ahead oracle was not caught, so the harness may leak"
    return Check("look-ahead oracle", case.oracle_caught, caught if case.oracle_caught else missed)


def _flat(case: Case, reason: str) -> Evaluation:
    """The verdict on a run whose returns never vary: rejected, since it has no Sharpe ratio.

    Args:
        case: What the harness knows about the unit.
        reason: What never varied, for the check.

    Returns:
        The evaluation record, rejected, with the oracle's check and the reason.
    """
    checks = (_oracle(case), Check("returns vary", False, reason))
    metrics = {  # no Sharpe ratio to gap
        "excess after tax": Estimate(case.excess_after_tax),
        PROTOCOL: Estimate(PROTOCOL_VERSION),
    }
    return Evaluation(case.kind, case.unit, case.at, case.start, case.end, len(case.rows),
                      metrics, checks, "rejected")  # fmt: skip


def _metrics(case: Case, excess: Sequence[Sequence[float]], deflated: float,
             tested: GapTest) -> dict[str, Estimate]:  # fmt: skip
    """The verdict's metrics: the raw Sharpe ratio, and the PSR, DSR and PBO over the bills.

    Args:
        case: The case.
        excess: Each trial's row less the bills (:func:`_excess`).
        deflated: The selected trial's DSR.
        tested: The monthly Sharpe gap's test (:func:`gap`).

    Returns:
        The metrics, by name. PBO is left out with one trial, or when ``pbo_blocks`` is None.
    """
    metrics = {
        "sharpe": sharpe(case.rows[case.selected]),
        "psr": Estimate(psr(excess[case.selected])),
        "dsr": Estimate(deflated),
        "excess after tax": Estimate(case.excess_after_tax),
        "sharpe gap after tax": Estimate(sharpe_gap(case)),
        "monthly sharpe gap after tax": Estimate(tested.gap),
        "monthly sharpe gap p-value": Estimate(tested.p_value),
        PROTOCOL: Estimate(PROTOCOL_VERSION),
    }
    if case.pbo_blocks is not None and len(case.rows) >= 2:
        result = pbo(excess, case.pbo_blocks)
        metrics["pbo"] = Estimate(result.pbo, statistics.pstdev(result.logits))
    return metrics


def only_choice_fails(verdict: str, checks: Sequence[tuple[str, bool]]) -> bool:
    """Whether the choice of its members alone keeps a portfolio from "paper trade" (#4834).

    Args:
        verdict: The portfolio's verdict.
        checks: Each of its record's checks, in :func:`judge`'s order: its name and whether it
            passed.

    Returns:
        True for a "candidate" that passed each check in :data:`PAPER` and failed
        ``member selection``. :func:`judge` would give it "paper trade" with no
        ``chosen_by_results`` date.

    Examples:
        >>> passed = [("a", True), ("b", True), ("c", True), ("d", True), ("e", True)]
        >>> only_choice_fails("candidate", [*passed, ("member selection", False)])
        True
        >>> only_choice_fails("candidate", passed)
        False
    """
    return (verdict == "candidate" and all(passed for _, passed in checks[PAPER])
            and (SELECTION, False) in checks)  # fmt: skip


def judge(case: Case) -> Evaluation:
    """The verdict on one unit, with each check's result and reason.

    Args:
        case: What the harness knows about the unit.

    Returns:
        The evaluation record (#6), with the metrics and the verdict.

    Raises:
        ValueError: The selected row is not one of the rows.
    """
    if not 0 <= case.selected < len(case.rows):
        raise ValueError(f"row {case.selected} is not one of the {len(case.rows)} trials")
    returns = case.rows[case.selected]
    if len(set(returns)) < 2:  # no Sharpe ratio to test: rejected, not an error (#882)
        return _flat(case, f"every period returned {returns[0]:.6g}, so it has no Sharpe ratio "
                           "to test: for example, it held nothing and no bill rate was known "
                           "(#882)")  # fmt: skip
    excess = _excess(case)  # the PSR, the DSR and PBO are over the bills (#1562)
    over = excess[case.selected]
    # Within TOLERANCE is float error, so mutants of the < and of the index are equivalent.
    if max(over) - min(over) < TOLERANCE:  # pragma: no mutate
        first = over[0]  # pragma: no mutate
        return _flat(case, f"every period returned the bill rate plus {first:.6g}, so its "
                           "excess over the bills has no Sharpe ratio to test (#1562)")  # fmt: skip
    tested = gap(case)
    metrics = _metrics(case, excess, deflated := _deflated(case, excess), tested)
    checks = [
        _oracle(case),
        Check("deflated Sharpe ratio", deflated >= DSR_LEVEL,
              f"DSR {deflated:.3f} against the level {DSR_LEVEL}, over "
              f"{max(len(case.rows), case.trials)} trial(s)"),
        Check("StepM", chosen := _beats(case),
              f"StepM on alpha at a family-wise error of {FWER:.0%} "
              + ("rejects" if chosen else "does not reject") + " it against zero"),
        excess_check(tested, sharpe_gap(case), case.excess_after_tax, GAP_LEVEL),
        drawdown_check(returns, case.benchmark, case.bills, MAX_DRAWDOWN),
    ]  # fmt: skip
    if case.uses_model:
        checks.append(Check("language model", True, LEAKAGE))
    if case.bets is not None or case.exposure is not None:  # neither: not checked
        checks.append(_position(case))
    checks += [member_selection(case, judge)] if case.chosen_on is not None else []
    held = all(c.passed for c in checks if c.name == "position")
    candidate = checks[0].passed and checks[1].passed and held
    paper = all(c.passed for c in checks[PAPER]) and (case.chosen_on is None or checks[-1].passed)
    verdict = "paper trade" if candidate and paper else "candidate" if candidate else "rejected"
    return Evaluation(case.kind, case.unit, case.at, case.start, case.end, len(case.rows),
                      metrics, tuple(checks), verdict)  # fmt: skip
