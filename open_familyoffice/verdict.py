"""The verdict on a strategy or a portfolio: rejected, candidate or paper trade (#12).

The maintainer set the rule on 2026-11-28 (#12). It is :data:`PROTOCOL_VERSION`, and any
change to it bumps that number, which ``scripts/changelog.py`` counts as breaking.

- **Rejected** when the deflated Sharpe ratio is under :data:`DSR_LEVEL`, or when the
  harness's planted look-ahead oracle was not caught. Statistics can't see leakage, so
  only the oracle can.
- **Candidate** otherwise.
- **Paper trade** when the studentized StepM also rejects it at :data:`FWER` against the
  benchmark. Its mean excess return over the benchmark after costs and tax must be
  positive too.

Other parts of the rule:

- PBO is reported with the spread of its logits, but not gated on, until #5 calibrates a
  level.
- A backtest's Sharpe ratio is not halved.
- Betting and prediction-market strategies are judged on returns, like the others.
- A strategy that calls a language model may be backtested. Its verdict says that the
  backtest has a large amount of leakage, and that its paper test should run longer.

The benchmark is buy-and-hold of the strategy's universe, and 1/N when it holds two or
more assets. Both are charged costs, on the strategy's own times (#261). StepM takes the
first, and :attr:`Case.excess_after_tax` must beat every benchmark.
"""

from __future__ import annotations

import operator
import statistics
from collections.abc import Sequence
from dataclasses import dataclass

from open_familyoffice.evaluation import Check, Estimate, Evaluation
from open_familyoffice.metrics import dsr, psr, sharpe
from open_familyoffice.overfitting import pbo
from open_familyoffice.selection import stepm

PROTOCOL_VERSION = 1  # the decision rule's version: a change to the rule bumps it
DSR_LEVEL = 0.95  # the least deflated Sharpe ratio for "candidate"
FWER = 0.10  # StepM's family-wise error rate across the ledger's trials
LEAKAGE = (
    "it calls a language model, so its backtest has a large amount of leakage: the model may "
    "have seen the outcomes. Its paper test should run longer than other strategies'."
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
        variance: The variance of the trials' Sharpe ratios (``Ledger.sharpes``).
        benchmark: The buy-and-hold benchmark's returns on the same times, after costs.
        excess_after_tax: The mean excess return over the benchmark per period, after costs
            and tax. With two benchmarks, the smaller of the two excesses.
        oracle_caught: Whether the harness caught its planted look-ahead oracle on this run.
        uses_model: Whether the strategy calls a language model.
        block: StepM's circular bootstrap block length.
        lags: StepM's Newey–West lags.
        seed: StepM's random seed.
        reps: StepM's bootstrap samples.
        pbo_blocks: The blocks of PBO's cross-validation, even. None skips PBO, which needs
            at least 2 trials and as many times as blocks.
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


def _deflated(case: Case) -> float:
    """The selected trial's deflated Sharpe ratio, or its PSR against 0 with one trial.

    Args:
        case: The case.

    Returns:
        The probability that its true Sharpe ratio beats the best of the trials by luck.
    """
    returns = case.rows[case.selected]
    if len(case.rows) < 2:
        return psr(returns)  # one trial: the luck of the best is 0
    return dsr(returns, len(case.rows), case.variance)


def _beats(case: Case) -> bool:
    """Whether StepM picks the selected trial over the benchmark, at the error rate FWER.

    Some trials differ from the benchmark by a constant, such as the benchmark itself. Such a
    trial can't beat it, so StepM isn't run.

    Args:
        case: The case.

    Returns:
        True when StepM rejects it.
    """
    gaps = set(map(operator.sub, case.rows[case.selected], case.benchmark))
    if len(gaps) < 2:
        return False
    return case.selected in stepm(case.rows, case.benchmark, FWER, case.block, case.lags,
                                  reps=case.reps, seed=case.seed)  # fmt: skip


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
    deflated = _deflated(case)
    metrics = {
        "sharpe": sharpe(returns),
        "psr": Estimate(psr(returns)),
        "dsr": Estimate(deflated),
        "excess after tax": Estimate(case.excess_after_tax),
    }
    if case.pbo_blocks is not None and len(case.rows) >= 2:
        result = pbo(case.rows, case.pbo_blocks)
        metrics["pbo"] = Estimate(result.pbo, statistics.pstdev(result.logits))
    chosen = _beats(case)
    checks = [
        Check("look-ahead oracle", case.oracle_caught,
              "the harness caught its planted look-ahead oracle" if case.oracle_caught else
              "the planted look-ahead oracle was not caught, so the harness may leak"),
        Check("deflated Sharpe ratio", deflated >= DSR_LEVEL,
              f"DSR {deflated:.3f} against the level {DSR_LEVEL}, over {len(case.rows)} "
              f"trial(s)"),
        Check("StepM", chosen,
              f"StepM at a family-wise error of {FWER:.0%} "
              + ("rejects" if chosen else "does not reject") + " it against the benchmark"),
        Check("excess after costs and tax", case.excess_after_tax > 0,
              f"its mean excess over the benchmark is {case.excess_after_tax:.6f} a period"),
    ]  # fmt: skip
    if case.uses_model:
        checks.append(Check("language model", True, LEAKAGE))
    candidate = checks[0].passed and checks[1].passed
    if not candidate:
        verdict = "rejected"
    elif checks[2].passed and checks[3].passed:
        verdict = "paper trade"
    else:
        verdict = "candidate"
    return Evaluation(case.kind, case.unit, case.at, case.start, case.end, len(case.rows),
                      metrics, tuple(checks), verdict)  # fmt: skip
