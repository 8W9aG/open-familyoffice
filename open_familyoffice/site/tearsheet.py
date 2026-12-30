"""The tearsheet on a strategy's or a portfolio's page: its backtest and its paper record (#236).

Both parts have one layout, so that they compare side by side. Each part comes from a series
of period returns and its buy-and-hold benchmark's. The backtest's comes from the latest
evaluation record (#87). The paper record's comes from the hourly tick's ledger, replayed
through the harness's own :func:`harness.simulate`. Every number comes from
:mod:`open_familyoffice.evaluation.stats.metrics`, which owns the formulas and their errors.
The two charts are static SVG, drawn with the site's own figure helpers.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any, ClassVar

from labinacan.figures.svg import Figure, Panel
from markupsafe import Markup

from open_familyoffice.autocorrelation import lag1
from open_familyoffice.charts import thin
from open_familyoffice.charts import trades as trade_marks
from open_familyoffice.charts import zoom as chart_zoom
from open_familyoffice.charts.time_axis import draw_time_axis, span_prefix
from open_familyoffice.costs import cash
from open_familyoffice.costs.costs import CostModel
from open_familyoffice.evaluation.benchmarks import Policy, buy_and_hold
from open_familyoffice.evaluation.evaluation import Estimate, Evaluation
from open_familyoffice.evaluation.harness import CAPITAL, Market, simulate, spells
from open_familyoffice.evaluation.stats.bootstrap import alternative_paths
from open_familyoffice.evaluation.stats.metrics import (
    cvar,
    eta,
    max_drawdown,
    min_track_record,
    moments,
    psr,
    sharpe,
    sortino,
)
from open_familyoffice.site.labels import ANNUAL, FLAT, METRICS, periods_a_year, yearly
from open_familyoffice.site.tearsheet_members import (
    GREY,
    MEMBER_CSS,
    Members,
    colours,
    legend_rows,
    table,
)
from open_familyoffice.site_cache.memo import memo

MIN_RETURNS = 3  # the fewest returns a part needs for its numbers and charts
BACKTEST_TITLE = "The backtest, net of costs"  # the Volume backtest's equity chart title
RECORDED_TITLE = "The backtest in the repo, net of costs"  # the repo backtest's equity chart title
PAPER_TITLE = "The paper record, net of costs"  # the paper part's equity chart title
SORTINO = "Sortino ratio, a year"  # the label of a series' Sortino ratio, over the bills (#1348)
CVAR = "CVaR, worst 5% of periods"  # the label of a series' conditional value at risk


@dataclass(frozen=True)
class Part:
    """One part of the tearsheet: the numbers and the charts of one series.

    Attributes:
        start: The first period's end time, as an ISO 8601 time.
        end: The last period's end time.
        numbers: Each number's label and its text, in the order shown.
        equity: The SVG of the growth of 1 against the benchmark, on a log scale. It is
            ``Markup``, because the figure escapes its own text, so the page shows it as is.
        underwater: The SVG of the fall from the last peak, also ``Markup``.
        years: Each year's returns by month (None where it has none) and the whole year's.
        members: A portfolio's table of its strategies and itself, under the equity chart
            (#1351). None for a strategy's part and for a record with no members.
        zoom: The equity chart's data for the site's script, which adds hover, zoom and
            pan (:func:`charts.zoom.data`, #2758). None for a part made by hand.
    """

    start: str
    end: str
    numbers: tuple[tuple[str, str], ...]
    equity: Markup
    underwater: Markup
    years: tuple[tuple[int, tuple[float | None, ...], float], ...]
    members: Members | None = None
    zoom: dict[str, Any] | None = None
    script: ClassVar[str] = chart_zoom.SERVED  # the script's path from the site's root (#2758)


def _estimate(e: Estimate, places: int = 3) -> str:
    """An estimate as text, with its standard error where it has one.

    Args:
        e: The estimate.
        places: The decimal places.

    Returns:
        "0.123 ± 0.045", or "0.123".
    """
    text = f"{e.value:.{places}f}"
    return text if e.se is None else f"{text} ± {e.se:.{places}f}"


def _yearly(e: Estimate, per_year: float | None, rho: float) -> Estimate:
    """A per-period ratio and its error, a year's (#1348).

    Args:
        e: The ratio, per period.
        per_year: The periods a year, or None to keep it per period.
        rho: The lag-1 autocorrelation of the returns that the ratio is of.

    Returns:
        The ratio and its error, times Lo's η(q) (``metrics.eta``, #2745).
    """
    if per_year is None:
        return e
    scale = eta(per_year, rho)
    return Estimate(e.value * scale, None if e.se is None else e.se * scale)


def numbers(returns: Sequence[float], per_year: float | None = None,
            bills: Sequence[float] = ()) -> list[tuple[str, str]]:  # fmt: skip
    """The risk and return of a series, each from ``metrics``.

    Args:
        returns: The period returns, at least :data:`MIN_RETURNS`.
        per_year: The periods a year, which annualise the Sharpe and Sortino ratios
            (#1348), or None to show them per period.
        bills: Each period's bill return, which the two ratios are over, or none.

    Returns:
        Each number's label and text. A series with no spread, such as one that stays in
        cash, has no ratio, so it gets one row that says so.
    """
    if max(returns) == min(returns):
        return [("Every return", f"{returns[0]:.2%}: no spread, so no ratio")]
    excess = [r - b for r, b in zip(returns, bills, strict=True)] if bills else list(returns)
    if max(excess) - min(excess) <= FLAT:  # all in bills, so the excess has no spread (#1348)
        return [("Every return over the bills", f"{excess[0]:.2%}: no spread, so no ratio")]
    sr, rho = sharpe(excess), lag1(excess)
    # Place bootstrapped alternative paths beside realised drawdown so tail paths stand out (#445).
    alt = alternative_paths(returns)
    try:
        sortino_text = _estimate(_yearly(sortino(excess), per_year, rho))
    except ValueError:
        sortino_text = "no return below 0"
    name = "sharpe, excess" if bills else "sharpe"
    shown = ANNUAL[name] if per_year is not None else METRICS[name][0]
    rows = [
        (shown, _estimate(_yearly(sr, per_year, rho))),
        ("PSR, against 0", f"{psr(excess):.3f}"),
        (SORTINO if per_year is not None else "Sortino ratio, a period", sortino_text),
        ("Maximum drawdown", f"{max_drawdown(returns):.1%}"),
        ("Alternative paths: median drawdown", f"{alt.median_drawdown:.1%}"),
        ("Alternative paths: 5% worst drawdown", f"{alt.worst_drawdown:.1%}"),
        ("Alternative paths: end below start", f"{alt.below_start:.1%}"),
        (f"Alternative paths: ruin (>{alt.ruin_level:.0%} drawdown)", f"{alt.ruin:.1%}"),
        (CVAR, f"{cvar(returns):.2%}"),
    ]
    if sr.value > 0:
        skew, kurt = moments(returns)
        needed = min_track_record(sr.value, skew, kurt, rho=lag1(returns))
        rows.append(("Returns needed to tell it from 0 (MinTRL)", f"{math.ceil(needed)}"))
    return rows


def _wealth(returns: Sequence[float]) -> list[float]:
    """The growth of 1, from 1 before the first period.

    Args:
        returns: The period returns.

    Returns:
        One more value than returns.
    """
    wealth = [1.0]
    for r in returns:
        wealth.append(wealth[-1] * (1 + r))
    return wealth


def _logs(wealth: Sequence[float]) -> list[float]:
    """The log10 of each growth of 1, with a floor for one of 0 or less.

    Args:
        wealth: The growth of 1.

    Returns:
        One value for each.
    """
    return [math.log10(max(w, 1e-12)) for w in wealth]


def _equity_alt(title: str, ours: Sequence[float], theirs: float, ends: Mapping[str, float],
                trades: Sequence[tuple[int, int]]) -> str:  # fmt: skip
    """The equity chart's alt text.

    Args:
        title: The chart's title, after the span that it covers.
        ours: The unit's growth of 1.
        theirs: Where buy-and-hold's growth of 1 ends.
        ends: Where each member's growth of 1 ends, by its id, or none.
        trades: Each spell in the market, as its first and last period, or none (#2757).

    Returns:
        The text: where the unit and buy-and-hold end, the best and the worst member, and
        the trades.
    """
    alt = f"{title}. It ends at {ours[-1]:.2f}, and buy-and-hold at {theirs:.2f}."
    if ends:
        best, worst = max(ends, key=ends.__getitem__), min(ends, key=ends.__getitem__)
        alt += (f" Its best strategy alone, {best}, ends at {ends[best]:.2f}, and its worst, "
                f"{worst}, at {ends[worst]:.2f}.")  # fmt: skip
    return alt + trade_marks.alt(trades, ours)


def equity(  # long-function: draws every layer of one chart
           title: str, returns: Sequence[float], benchmark: Sequence[float],
           members: Mapping[str, Sequence[float]] | None = None,
           times: Sequence[str] = (),
           trades: Sequence[tuple[int, int]] = ()) -> tuple[Markup, dict[str, Any]]:  # fmt: skip
    """The growth of 1 against the benchmark, on a log scale, as SVG, with its data (#2758).

    Args:
        title: The chart's finding, as its title.
        returns: The strategy's or portfolio's period returns.
        benchmark: The benchmark's, on the same periods.
        members: A portfolio's strategies' returns alone, on the same periods, by id, in
            the portfolio's order, or none (#1351). Each is a thinner line in its own colour
            (:func:`colours`), and the alt text names the best and the worst.
        times: Each period's end time, as ISO 8601, or empty for no x-axis labels (#1349).
        trades: Each spell in the market, as its first and last period, or none (#2757).
            :mod:`charts.trades` draws them. One spell over every period draws nothing:
            the unit always holds a position, and the alt text says so.

    Returns:
        The SVG document, and the data that makes it interactive
        (:func:`charts.zoom.data`). The SVG puts its marks in the groups that the site's
        script finds (:mod:`charts.zoom`). Its size has a bound for a number of lines,
        whatever the number of periods and trades (:mod:`charts.thin`, #5002).
    """
    ours, theirs = _wealth(returns), _wealth(benchmark)
    shown = trade_marks.shown(trades, len(returns))
    grown = {sid: _wealth(rs) for sid, rs in (members or {}).items()}
    logs = [math.log10(w) for w in [*ours, *theirs, *(w for g in grown.values() for w in g)]
            if w > 0]  # fmt: skip
    low, high = min(logs), max(logs)
    span = high - low or 0.01  # pragma: no mutate, equivalent: a flat line sits mid-panel
    ends = {sid: g[-1] for sid, g in grown.items()}
    alt = _equity_alt(f"{span_prefix(times)}{title}", ours, theirs[-1], ends, trades)
    fig = Figure([title], ["Growth of 1, log scale"], alt)
    entries = [("fc1", "This unit"), ("fneutral", "Buy-and-hold")]
    entries += trade_marks.LEGEND if shown else ()
    lines = colours(ends)
    entries += [("f" + cls[1:], sid) for sid, cls in lines.items()]
    rows = legend_rows(entries)
    room = 18 * (len(rows) - 1)  # each more row of the legend moves the panel down
    panel = Panel(fig, (60, fig.body_top + 24 + room, 660, 220), (0, len(ours) - 1),
                  (low - span * 0.05, high + span * 0.05))  # fmt: skip
    with chart_zoom.group(fig, chart_zoom.YGRID):
        panel.grid_y([low, high], places=2)
    with chart_zoom.group(fig, chart_zoom.TIME):
        draw_time_axis(panel, times)
    with chart_zoom.group(fig, chart_zoom.PLOT):
        trade_marks.draw(panel, shown, ours)  # behind every line
        fine = thin.density(2 + len(grown))
        thin.curve(panel, _logs(theirs), "line sneutral", fine)
        # Grey members first, so that the coloured ones and the portfolio draw over them.
        for sid in sorted(grown, key=lambda k: lines[k] != GREY):
            thin.curve(panel, _logs(grown[sid]), f"line member {lines[sid]}", fine)
        strong = " strong" if grown else ""
        thin.curve(panel, _logs(ours), "line sc1" + strong, fine)
        trade_marks.mark(panel, shown, ours)  # over the unit's line
    for i, row in enumerate(rows):
        fig.legend(fig.body_top + 12 + 18 * i, row)
    fig.motion += chart_zoom.CSS
    if grown:
        fig.motion += MEMBER_CSS
    svg = Markup(fig.render())  # noqa: S704 (Figure escapes every text it draws)
    return svg, chart_zoom.data(panel, times, ours, theirs, grown)


def underwater_chart(returns: Sequence[float], times: Sequence[str] = ()) -> Markup:
    """The fall of wealth from its last peak, as SVG.

    Args:
        returns: The period returns.
        times: Each period's end time, as ISO 8601, or empty for no x-axis labels (#1349).

    Returns:
        The SVG document.
    """
    wealth = _wealth(returns)
    falls, peak = [], wealth[0]
    for w in wealth:
        peak = max(peak, w)
        falls.append(w / peak - 1)
    deepest = min(falls)
    alt = f"{span_prefix(times)}Drawdown over time. The deepest fall from a peak is {-deepest:.1%}."
    fig = Figure(["Drawdown"], [f"Deepest fall from a peak: {-deepest:.1%}"], alt)
    panel = Panel(fig, (60, fig.body_top + 10, 660, 120), (0, len(falls) - 1),
                  (min(deepest, -0.01) * 1.05, 0.0))  # fmt: skip
    panel.grid_y([deepest, 0.0], places=2)
    draw_time_axis(panel, times)
    thin.curve(panel, falls, "line sc2")
    return Markup(fig.render())  # noqa: S704 (Figure escapes every text it draws)


def years(
    times: Sequence[str], returns: Sequence[float]
) -> list[tuple[int, tuple[float | None, ...], float]]:
    """Each calendar year's compounded returns by month, and for the whole year.

    Args:
        times: Each period's end time, as ISO 8601.
        returns: Each period's return.

    Returns:
        For each year in order: the year, its 12 months (None where none ended), its total.
    """
    by_month: dict[tuple[int, int], float] = {}
    for time, r in zip(times, returns, strict=True):
        t = datetime.fromisoformat(time)
        key = (t.year, t.month)
        by_month[key] = (1 + by_month.get(key, 0.0)) * (1 + r) - 1
    out = []
    for year in sorted({y for y, _ in by_month}):
        months = tuple(by_month.get((year, m)) for m in range(1, 13))
        total = math.prod(1 + v for v in months if v is not None) - 1
        out.append((year, months, total))
    return out


@memo  # the slowest call of the site's build: bootstrap paths and charts (#3353)
def part(title: str, series: Sequence[tuple[str, float, float]],
         extra: Sequence[tuple[str, str]] = (),
         bills: Sequence[float] = (),
         members: Mapping[str, Sequence[float]] | None = None,
         weights: Mapping[str, float | None] | None = None,
         means: Mapping[str, float] | None = None,
         shares: Mapping[str, float] | None = None,
         trades: Sequence[tuple[int, int]] = ()) -> Part | None:  # fmt: skip
    """One part of the tearsheet, or None when it has too few returns to say anything.

    Args:
        title: The equity chart's title.
        series: Each period's end time, return and benchmark return, in time order.
        extra: More numbers to show first, such as the verdict's.
        bills: Each period's bill return, on the series' rows, or none (#1348).
        members: A portfolio's strategies' returns alone, on the series' rows, by id, or
            none (#1351). The equity chart draws them, and the part has their table.
        weights: Each member's weight, by its id, or None where the portfolio's rule
            sets it again at each rebalance. It must name each member.
        means: Each member's mean weight over the run, from the record (#1519).
        shares: Each member's contribution to the mean return a period, from the
            record (#1519).
        trades: Each spell in the market, as its first and last row of the series, or
            none (#2757). The equity chart marks them.

    Returns:
        The part, or None with fewer than :data:`MIN_RETURNS` returns.
    """
    if len(series) < MIN_RETURNS:
        return None
    times = [row[0] for row in series]
    returns = [row[1] for row in series]
    benchmark = [row[2] for row in series]
    per_year = periods_a_year(len(times), times[0], times[-1])
    found = table(times, returns, bills, members, weights or {}, means, shares) if members else None
    svg, data = equity(title, returns, benchmark, members, times, trades)
    return Part(times[0], times[-1], (*extra, *numbers(returns, per_year, bills)), svg,
                underwater_chart(returns, times), tuple(years(times, returns)), found,
                data)  # fmt: skip


def backtest(record: Evaluation | None,
             weights: Mapping[str, float | None] | None = None) -> Part | None:  # fmt: skip
    """The backtest part, from the unit's latest evaluation record.

    The page shows the record's own metrics apart (:mod:`tearsheet_view`), so the part has
    only the numbers of its returns.

    Args:
        record: The record, or None when the unit has none.
        weights: A portfolio's strategies' weights, by id, for its member table (#1351).

    Returns:
        The part, or None when there is no record or it has no series.
    """
    if record is None:
        return None
    named = {sid: f"contribution {sid} return" for sid in record.members}
    shares = {sid: record.metrics[k].value for sid, k in named.items() if k in record.metrics}
    return part(BACKTEST_TITLE, record.series, (), record.bills,
                record.members, weights, record.weights, shares, record.trades)  # fmt: skip


def recorded(kept: Any, weights: Mapping[str, float | None] | None = None) -> Part | None:
    """The backtest part, from a backtest recorded in the repo, when the Volume has none (#1040).

    Args:
        kept: The recorded backtest (``backtests.Recorded``), or None.
        weights: A portfolio's strategies' weights, by id, for its member table (#1351).

    Returns:
        The part, or None when there is no record or it has no series.
    """
    if kept is None:
        return None
    return part(RECORDED_TITLE, kept.series, (), kept.bills,
                kept.members, weights, kept.weights, kept.contributions, kept.trades)  # fmt: skip


def paper_market(ledger: Sequence[dict[str, Any]]) -> tuple[Market, Policy] | None:
    """A paper ledger's prices as a market, and its targets as a policy to replay (#236).

    The paper record then goes through the same :func:`simulate` as the backtest, so the
    two differ only by what the strategy did.

    Args:
        ledger: The unit's ledger lines (``Store.ledger``): ``{"at", "targets", "prices"}``.

    Returns:
        The market and the policy, or None with fewer than 2 actions.

    Raises:
        ValueError: An action has a target with no price.
    """
    if len(ledger) < 2:
        return None
    times = [datetime.fromisoformat(line["at"]) for line in ledger]
    tickers = sorted({t for line in ledger for t in line["targets"]})
    closes: dict[str, dict[datetime, float]] = {t: {} for t in tickers}
    targets = {}
    for time, line in zip(times, ledger, strict=True):
        missing = sorted(set(tickers) - set(line["prices"]))
        if missing:
            raise ValueError(f"the action at {line['at']} has no price for {', '.join(missing)}")
        for ticker in tickers:
            closes[ticker][time] = line["prices"][ticker]
        targets[time] = line["targets"]
    m = Market(times, closes, {t: {} for t in tickers}, {t: {} for t in tickers})
    return m, lambda now, _drifted: dict(targets[now])


def paper_benchmark(m: Market, model: CostModel, periods: int) -> list[float]:
    """The paper part's benchmark: buy and hold of the tickers that the ledger names.

    Args:
        m: The replayed market (:func:`paper_market`).
        model: The cost model to charge.
        periods: The number of returns of the paper run.

    Returns:
        Each period's return. A ledger that names no ticker has nothing to buy and hold,
        so each is 0.
    """
    if not m.closes:
        return [0.0] * periods
    return list(simulate(m, buy_and_hold(sorted(m.closes)), model, CAPITAL).returns)


def paper(ledger: Sequence[dict[str, Any]], model: CostModel,
          bills: Sequence[dict[str, Any]] = ()) -> Part | None:  # fmt: skip
    """The paper part, from the unit's ledger, replayed through the harness's own loop.

    Idle cash earns the bill rate, as in a backtest (#461, #526). When some period had a known
    rate, the part also shows the Sharpe ratio over the bill rate. A ledger that never holds a
    ticker has no buy and hold, so its benchmark is 0 a period. With no rate known either, it
    has nothing to show.

    Args:
        ledger: The unit's ledger lines (``Store.ledger``).
        model: The cost model to charge, the same as the backtest's.
        bills: DTB3's stored lines (``Store.records(cash.RISK_FREE)``), or none. With none,
            idle cash earns nothing.

    Returns:
        The part, or None with too few actions, or with no ticker held and no rate known.
    """
    made = paper_market(ledger)
    if made is None:
        return None
    market, policy = made
    m = replace(market, cash=cash.bill_returns(bills, market.times))
    if not m.closes and not m.cash:
        return None  # never held a ticker, and its cash earned nothing
    run = simulate(m, policy, model, CAPITAL)
    held = paper_benchmark(m, model, len(run.returns))
    series = [(run.times[i], run.returns[i], held[i]) for i in range(len(run.times))]
    extra: tuple[tuple[str, str], ...] = ()
    if run.bills and len(run.returns) >= MIN_RETURNS:
        excess = cash.excess_sharpe(run.returns, run.bills)
        per_year = periods_a_year(len(run.times), run.times[0], run.times[-1])
        rho = lag1(cash.excess(run.returns, run.bills))
        extra = (yearly("sharpe, excess", excess.value, excess.se, per_year, rho),)
    return part(PAPER_TITLE, series, extra, trades=spells(run.held))
