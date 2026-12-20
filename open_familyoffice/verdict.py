"""The verdict on a strategy or a portfolio: rejected, candidate or paper trade (#12).

The maintainer set the rule on 2026-11-28 (#12). ``docs/soundness.md`` dates each version
since. This is version 15, from 2026-12-20 (#3492), :data:`PROTOCOL_VERSION`. Any change to
it bumps that number, which ``scripts/changelog.py`` counts as breaking.

- **Rejected** when the deflated Sharpe ratio is under :data:`DSR_LEVEL`, or when the
  harness's planted look-ahead oracle was not caught. Statistics can't see leakage, so
  only the oracle can. Version 3 also rejects a run whose returns never vary, such as one
  that held nothing with no bill rate known. It has no Sharpe ratio to test, and version 2
  stopped with an error. Version 4 also rejects a run whose mean gross exposure is under
  :data:`MIN_EXPOSURE`. Idle cash earns the bill rate, so a run that held almost nothing
  has a steady return that the DSR takes for skill. From version 12 (#3123), a discrete
  event strategy, which bets or fills contract orders, is not held to that least. It is
  rejected only when it placed no bet and filled no order (:attr:`Case.bets`).
- **Candidate** otherwise.
- **Over the bills** from version 6 (#1562). The PSR, the DSR, PBO and the trials' Sharpe
  variance use each trial's excess over the bill rate (:attr:`Case.bills`). Raw returns
  gave a run in bills a high Sharpe ratio from the bill rate alone. That run passed the DSR.
- **Paper trade** when the studentized StepM also rejects it at :data:`FWER`, on each
  trial's alpha against zero (:func:`alphas`). Also, its Sharpe ratio after costs and tax
  must beat the benchmark's. Version 1 tested the returns against the benchmark's, which
  passed a trial for holding more of the benchmark (#324). From version 13 (#3118), its
  maximum drawdown must be at most :data:`MAX_DRAWDOWN`. Over it, the unit passes when it is
  under it at the benchmark's volatility (``cash.drawdown_check``). Else it is a candidate.

- **Price impact** from version 15 (#3492). Each price fill pays the square-root law's
  impact, Y × σ × √(Q / V), with Y = 0.5 (``fees.impact``, #699). A futures roll and a
  sleeve's move of money pay it too. Each day's order is charged alone, with no memory of
  the days before.

- **Sharpe ratio, not mean** from version 11 (#2948). The check "excess after costs and
  tax" reads :attr:`Case.sharpe_gap`. That is the trial's Sharpe ratio over the bills,
  after costs and tax, less the benchmark's. Up to version 10 it read the mean excess return, so a
  levered rule passed where its unlevered twin, with the same Sharpe ratio, failed. The
  mean excess stays in the record as a metric.

- **A tested monthly gap** from version 14 (#3583). The check "excess after costs and tax"
  passes only when the gap of the Sharpe ratios on monthly returns is above 0, and a
  one-sided test finds it so at :data:`GAP_LEVEL` (:attr:`Case.gap_test`, ``gap_test``).
  Up to version 13, any per-period gap above 0 passed. One unit passed by 1.6% of its own
  Sharpe ratio, a gap that a bootstrap put at −0.02 [−0.33, +0.28] a month. The per-period
  gap stays in the record as a metric.

- **Futures without roll gaps** from version 10 (#2836). A provider's continuous futures
  series, such as Yahoo's, is back-adjusted by ratio at each roll of the future's stated
  rule (``futures_rolls``). Each roll gap went to a holder as a return that no one could
  earn. The rule and the returns now read the adjusted prices, and a roll is charged on
  its own bar. Version 10 changes the rule only for a strategy that trades or reads a future
  (:data:`FUTURES_ONLY`).

- **Autocorrelation** from version 9 (#2745). The PSR and the DSR take the 2026 variance
  (``metrics.sr_variance``) at the threshold, with the judged returns' lag-1
  autocorrelation. Positive autocorrelation, such as a stale-priced fund's, widens the error,
  so such a fund no longer passes the DSR as easily. The DSR's threshold is still the 2014
  expected maximum. The 2026 paper's revised DSR takes its error from the trials' spread
  only, so it would drop the selected trial's autocorrelation.

- **After the graph build** from version 8 (#2744). A strategy that names dependency-graph
  edges is judged on the periods after its source's date, which is the build's date. The
  build saw every day before it, so only the window after it is evidence. The DSR, StepM and
  the excess check read that window only. The harness keeps the whole span as a report.
  Version 8 changes the rule only for such a strategy (:data:`EDGES_ONLY`).

Other parts of the rule:

- PBO is reported with the spread of its logits, but not gated on, until #5 calibrates a
  level.
- A backtest's Sharpe ratio is not halved.
- Betting and prediction-market strategies are judged on returns, like the others.
- A strategy that calls a language model may be backtested. Its verdict says that the
  backtest has a large amount of leakage, and that its paper test should run longer.

By default, the benchmark runs buy-and-hold and a horizon-reset version of the universe (#261,
#1903). Two or more assets add 1/N. From version 7 (#1903), the primary benchmark is the
harder of buy-and-hold and reset by compounded return. StepM, betas and the recorded series
read it, so dividends left in cash give no free excess. A named ticker benchmark (#961) uses
the same pair, while ``cash`` stays a single run. StepM tests excess over ``cash`` directly,
and regresses out β̂ for any risky benchmark. From version 6, it regresses the trial's excess
over the bills on the benchmark's. :attr:`Case.excess_after_tax` must beat every benchmark.
The harness also reports excess over the market's main competitor as a non-gating warning.
"""

from __future__ import annotations

import statistics
from collections.abc import Sequence
from dataclasses import dataclass

from open_familyoffice.cash import TOLERANCE, drawdown_check, excess_sharpe
from open_familyoffice.evaluation import Check, Estimate, Evaluation
from open_familyoffice.gap_test import GapTest, against
from open_familyoffice.metrics import dsr, psr, sharpe
from open_familyoffice.metrics import mean_gross as mean_gross  # a simulate phase reads it (#3196)
from open_familyoffice.overfitting import pbo
from open_familyoffice.selection import stepm

PROTOCOL_VERSION = 15  # the decision rule's version: a change to the rule bumps it
# The versions that changed the rule only for a strategy that names graph edges (#2744).
EDGES_ONLY = frozenset({8})
# The versions that changed the rule only for a strategy that trades or reads a future.
# Version 10 back-adjusts a provider's continuous series at each roll (#2836).
FUTURES_ONLY = frozenset({10})
DSR_LEVEL = 0.95  # the least deflated Sharpe ratio for "candidate"
FWER = 0.10  # StepM's family-wise error rate across the ledger's trials
MIN_EXPOSURE = 0.01  # the least mean gross exposure, Σ|w|, of a run that is judged (#861)
MIN_BETS = 1  # the least bets or filled orders of a discrete event run that is judged (#3123)
MAX_DRAWDOWN = 0.50  # the largest drawdown of a "paper trade", as a share of the peak (#3118)
GAP_LEVEL = 0.10  # the largest one-sided p-value of the monthly Sharpe gap (#3583), as FWER's
LEAKAGE = (
    "it calls a language model, so its backtest has a large amount of leakage: the model may "
    "have seen the outcomes. Its paper test should run longer than other strategies'."
)


def applies(edged: bool, version: int = PROTOCOL_VERSION, *, futures: bool = False) -> int:
    """The newest version, up to ``version``, that changed the rule for a unit (#2744).

    A record made under an older version is still current for a unit that no later version
    changed. A bump can change the rule only for strategies with graph edges, or only for
    those that trade or read a future (#2836). Such a bump doesn't make every other record
    stale.

    Args:
        edged: Whether the unit is a strategy that names graph edges.
        version: The newest version to consider.
        futures: Whether the unit trades or reads a future.

    Returns:
        The version.

    Examples:
        >>> applies(True, 8), applies(False, 8), applies(False, 7)
        (8, 7, 7)
        >>> applies(False, 10), applies(False, 10, futures=True), applies(True, 10)
        (9, 10, 9)
    """
    return max(
        v
        for v in range(1, version + 1)
        if (edged or v not in EDGES_ONLY) and (futures or v not in FUTURES_ONLY)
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
        :attr:`Case.gap_test` when the harness gave it. Otherwise the test of the selected
        row over ``benchmark``, before tax, on :attr:`Case.times`, with StepM's seed.
    """
    if case.gap_test is not None:
        return case.gap_test
    ours = case.rows[case.selected]
    # With no times, each period is its own month: a distinct "month" key for each.
    times = case.times or [f"{k:07d}" for k in range(len(ours))]  # pragma: no mutate
    return against(times, ours, case.benchmark, case.bills, case.seed)


def _excess_check(case: Case, tested: GapTest) -> Check:
    """The check "excess after costs and tax": a monthly Sharpe gap that a test finds above 0.

    Args:
        case: The case, for the mean excess and the per-period gap that the reason gives.
        tested: The monthly gap's test (:func:`gap`).

    Returns:
        The check. It passes when the gap is above 0 and its one-sided p-value is at most
        :data:`GAP_LEVEL`.
    """
    passed = tested.gap > 0 and tested.p_value <= GAP_LEVEL
    reason = (f"its monthly Sharpe ratio over the bills beats the benchmark's by "
              f"{tested.gap:.4f}, one-sided p {tested.p_value:.4f} over {tested.months} "
              f"month(s), " + ("at most" if passed else "not at most") + f" the level "
              f"{GAP_LEVEL:.0%} with a gap above 0 (#3583); per period the gap is "
              f"{sharpe_gap(case):.6f} (#2948), and its mean excess over the benchmark is "
              f"{case.excess_after_tax:.6f}")  # fmt: skip
    return Check("excess after costs and tax", passed, reason)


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
    metrics = {"excess after tax": Estimate(case.excess_after_tax)}  # no Sharpe ratio to gap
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
    }
    if case.pbo_blocks is not None and len(case.rows) >= 2:
        result = pbo(excess, case.pbo_blocks)
        metrics["pbo"] = Estimate(result.pbo, statistics.pstdev(result.logits))
    return metrics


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
        _excess_check(case, tested),
        drawdown_check(returns, case.benchmark, case.bills, MAX_DRAWDOWN),
    ]  # fmt: skip
    if case.uses_model:
        checks.append(Check("language model", True, LEAKAGE))
    if case.bets is not None or case.exposure is not None:  # neither: not checked
        checks.append(_position(case))
    held = all(c.passed for c in checks if c.name == "position")
    candidate = checks[0].passed and checks[1].passed and held
    paper = checks[2].passed and checks[3].passed and checks[4].passed  # drawdown (#3118)
    verdict = "paper trade" if candidate and paper else "candidate" if candidate else "rejected"
    return Evaluation(case.kind, case.unit, case.at, case.start, case.end, len(case.rows),
                      metrics, tuple(checks), verdict)  # fmt: skip
