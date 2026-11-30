"""The harness's own metrics and warnings, added to a verdict's record.

The verdict (``verdict.judge``) gives the decision. This adds what a reader needs beside it:
turnover, costs, financing, the minimum track record and the excess Sharpe ratio. It also adds
checks that warn without changing the verdict: tax, survivorship, regulated venues, futures
rolls and the borrow fee. It was ``harness._report``, moved out so that the harness stays
under its line limit (#435).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace
from typing import TYPE_CHECKING

from open_familyoffice import cash
from open_familyoffice.evaluation import Check, Estimate, Evaluation
from open_familyoffice.metrics import min_track_record, moments, sharpe_ratio
from open_familyoffice.units import Registry

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.harness import Run, Settings


def with_checks(e: Evaluation, run: Run, registry: Registry, tickers: Sequence[str],
            settings: Settings, extra: dict[str, Estimate]) -> Evaluation:  # fmt: skip
    """The verdict's record, with the harness's own metrics and checks added.

    Args:
        e: The verdict's record.
        run: The strategy's run.
        registry: The registry.
        tickers: The tickers it trades: a strategy's, or the union of a portfolio's.
        settings: The settings.
        extra: More metrics to add, such as the stress report's.

    Returns:
        The record. The added checks don't change the verdict.
    """
    metrics = {**e.metrics, "turnover": Estimate(run.turnover),
               "costs": Estimate(run.costs / settings.capital),
               "financing": Estimate(run.financing / settings.capital), **extra}  # fmt: skip
    sr = sharpe_ratio(run.returns)
    if sr is not None and sr > 0:  # pragma: no mutate, equivalent: no float run's ratio is 0
        skew, kurt = moments(run.returns)
        metrics["min track record"] = Estimate(min_track_record(sr, skew, kurt))
    metrics["sharpe, excess"] = cash.excess_sharpe(run.returns, run.bills)
    sources = {s for t in tickers for s in registry.tickers[t].sources}
    biased = sorted({s.dataset for s in sources
                     if registry.datasets[s.dataset].survivorship == "biased"})  # fmt: skip
    loose = sorted(t for t in tickers if not registry.tickers[t].regulated)
    checks: tuple[Check, ...] = (
        cash.check(run.bills),
        Check("tax", not run.short, f"after tax under {settings.regime}, with open positions "
              "not sold at the end" if not run.short else
              "it holds short positions, which the tax rules here don't cover: before tax"),
        Check("survivorship", not biased, "a warning that doesn't change the verdict (#231): "
              + (f"it reads {', '.join(biased)}, which drop delisted assets" if biased
                 else "its data keep delisted assets")),
        Check("regulated venues", not loose, "a warning that doesn't change the verdict "
              "(#231): " + (f"{', '.join(loose)} trade on unregulated venues" if loose
                            else "every ticker trades on a regulated venue")),
    )  # fmt: skip
    unadjusted = sorted(t for t in tickers if (c := registry.tickers[t].contract) is not None
                        and c.adjustment == "none")  # fmt: skip
    if unadjusted:  # each roll is a jump in the returns: a warning that doesn't change the verdict
        checks += (Check("futures roll", False, "a warning that doesn't change the verdict "
                         f"(#464): {', '.join(unadjusted)} put one contract after another, "
                         "unadjusted, so each roll is a price jump in the returns that no one "
                         "could trade"),)  # fmt: skip
    if run.short:  # a default fee, not each stock's: a warning that doesn't change the verdict
        checks += (Check("borrow fee", False, "a warning that doesn't change the verdict (#554): "
                         f"shorts pay a default fee of {settings.venue.borrow_fee:.2%} a year, "
                         "not each stock's own rate"),)  # fmt: skip
    return replace(e, metrics=metrics, checks=e.checks + checks)
