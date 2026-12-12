"""The tearsheet on a strategy's or a portfolio's page: its backtest and its paper record (#236).

Both parts have one layout, so that they compare side by side. Each part comes from a series
of period returns and its buy-and-hold benchmark's. The backtest's comes from the latest
evaluation record (#87). The paper record's comes from the hourly tick's ledger, replayed
through the harness's own :func:`harness.simulate`. Every number comes from
:mod:`open_familyoffice.metrics`, which owns the formulas and their errors. The two charts
are static SVG, drawn with the site's own figure helpers.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any

from labinacan.figures.svg import Figure, Panel
from markupsafe import Markup

from open_familyoffice import cash
from open_familyoffice.benchmarks import Policy, buy_and_hold
from open_familyoffice.bootstrap import alternative_paths
from open_familyoffice.charts.time_axis import draw_time_axis, span_prefix
from open_familyoffice.costs import CostModel
from open_familyoffice.evaluation import Estimate, Evaluation
from open_familyoffice.harness import CAPITAL, Market, simulate, spells
from open_familyoffice.labels import ANNUAL, FLAT, METRICS, periods_a_year, yearly
from open_familyoffice.metrics import (
    cvar,
    max_drawdown,
    min_track_record,
    moments,
    psr,
    sharpe,
    sortino,
)
from open_familyoffice.tearsheet_members import (
    GREY,
    MEMBER_CSS,
    Members,
    colours,
    legend_rows,
    table,
)

MIN_RETURNS = 3  # the fewest returns a part needs for its numbers and charts
PAPER_TITLE = "The paper record, net of costs"  # the paper part's equity chart title
SORTINO = "Sortino ratio, a year"  # the label of a series' Sortino ratio, over the bills (#1348)
CVAR = "CVaR, worst 5% of periods"  # the label of a series' conditional value at risk
MARKED = 60  # the most trades whose entry and exit the equity chart marks on the line (#2757)
SHADE = 0.18  # the strength of a trade's band behind the lines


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
    """

    start: str
    end: str
    numbers: tuple[tuple[str, str], ...]
    equity: Markup
    underwater: Markup
    years: tuple[tuple[int, tuple[float | None, ...], float], ...]
    members: Members | None = None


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


def _yearly(e: Estimate, per_year: float | None) -> Estimate:
    """A per-period ratio and its error, a year's (#1348).

    Args:
        e: The ratio, per period.
        per_year: The periods a year, or None to keep it per period.

    Returns:
        The ratio and its error, times the root of the periods a year.
    """
    if per_year is None:
        return e
    scale = math.sqrt(per_year)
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
    sr = sharpe(excess)
    # Place bootstrapped alternative paths beside realised drawdown so tail paths stand out (#445).
    alt = alternative_paths(returns)
    try:
        sortino_text = _estimate(_yearly(sortino(excess), per_year))
    except ValueError:
        sortino_text = "no return below 0"
    name = "sharpe, excess" if bills else "sharpe"
    shown = ANNUAL[name] if per_year is not None else METRICS[name][0]
    rows = [
        (shown, _estimate(_yearly(sr, per_year))),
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
        needed = min_track_record(sr.value, skew, kurt)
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


def _trades_alt(trades: Sequence[tuple[int, int]], ours: Sequence[float], marked: bool) -> str:
    """The alt text's sentence on the trades (#2757).

    Args:
        trades: Each spell in the market, as its first and last period.
        ours: The unit's growth of 1, one more value than its returns.
        marked: True when the chart marks each entry and exit on the line.

    Returns:
        The sentence, with a space first.
    """
    gained = sum(ours[last + 1] >= ours[first] for first, last in trades)
    said = (f" It made {len(trades)} trade(s): {gained} gained, shaded green, and "
            f"{len(trades) - gained} lost, shaded orange.")  # fmt: skip
    if not marked:
        said += f" With more than {MARKED} trades, it doesn't mark each entry and exit."
    return said


def _draw_trades(panel: Panel, trades: Sequence[tuple[int, int]], ours: Sequence[float]) -> None:
    """Shade each trade over the panel's height: green when it gained, orange when it lost (#2757).

    Period ``i`` spans ``x = i`` to ``x = i + 1``, so a trade over periods ``first`` to
    ``last`` moves the growth of 1 from ``ours[first]`` to ``ours[last + 1]``.

    Args:
        panel: The equity chart's panel, on a log scale.
        trades: Each spell in the market, as its first and last period.
        ours: The unit's growth of 1, one more value than its returns.
    """
    top, bottom = panel.top, panel.top + panel.height
    for first, last in trades:
        x0, x1 = panel.x(first), panel.x(last + 1)
        fill = "fc3" if ours[last + 1] >= ours[first] else "fc2"
        panel.figure.shaded([(x0, top), (x1, top), (x1, bottom), (x0, bottom)], fill, SHADE)


def _mark_trades(panel: Panel, trades: Sequence[tuple[int, int]], ours: Sequence[float]) -> None:
    """Mark each trade's entry with a dot and its exit with a ring, on the unit's line (#2757).

    A trade still open at the end has no ring.

    Args:
        panel: The equity chart's panel, on a log scale.
        trades: Each spell in the market, as its first and last period.
        ours: The unit's growth of 1, one more value than its returns.
    """
    for first, last in trades:
        panel.figure.dot(panel.x(first), panel.y(math.log10(max(ours[first], 1e-12))), 3, "fc1")
        if last + 1 < len(ours) - 1:  # else it is still open at the end
            end = math.log10(max(ours[last + 1], 1e-12))
            panel.figure.dot(panel.x(last + 1), panel.y(end), 3, "open sc1")


def equity_chart(title: str, returns: Sequence[float], benchmark: Sequence[float],
                 members: Mapping[str, Sequence[float]] | None = None,
                 times: Sequence[str] = (),
                 trades: Sequence[tuple[int, int]] = ()) -> Markup:  # fmt: skip
    """The growth of 1 against the benchmark, on a log scale, as SVG.

    Args:
        title: The chart's finding, as its title.
        returns: The strategy's or portfolio's period returns.
        benchmark: The benchmark's, on the same periods.
        members: A portfolio's strategies' returns alone, on the same periods, by id, in
            the portfolio's order, or none (#1351). Each is a thinner line in its own colour
            (:func:`colours`), and the alt text names the best and the worst.
        times: Each period's end time, as ISO 8601, or empty for no x-axis labels (#1349).
        trades: Each spell in the market, as its first and last period, or none (#2757).
            A band behind the lines shows each one, green when it gained and orange when
            it lost. With no more than :data:`MARKED` of them, a dot marks each entry and a
            ring each exit. One spell over every period draws nothing: the unit always
            holds a position, and the alt text says so.

    Returns:
        The SVG document.
    """
    ours, theirs = _wealth(returns), _wealth(benchmark)
    always = list(trades) == [(0, len(returns) - 1)]
    shown = () if always else tuple(trades)
    grown = {sid: _wealth(rs) for sid, rs in (members or {}).items()}
    logs = [math.log10(w) for w in [*ours, *theirs, *(w for g in grown.values() for w in g)]
            if w > 0]  # fmt: skip
    low, high = min(logs), max(logs)
    span = high - low or 0.01  # pragma: no mutate, equivalent: a flat line sits mid-panel
    alt = (f"{span_prefix(times)}{title}. It ends at {ours[-1]:.2f}, and buy-and-hold "
           f"at {theirs[-1]:.2f}.")  # fmt: skip
    ends = {sid: g[-1] for sid, g in grown.items()}
    if ends:
        best, worst = max(ends, key=ends.__getitem__), min(ends, key=ends.__getitem__)
        alt += (f" Its best strategy alone, {best}, ends at {ends[best]:.2f}, and its worst, "
                f"{worst}, at {ends[worst]:.2f}.")  # fmt: skip
    if always:
        alt += " It holds a position in every period."
    elif shown:
        alt += _trades_alt(shown, ours, len(shown) <= MARKED)
    fig = Figure([title], ["Growth of 1, log scale"], alt)
    entries = [("fc1", "This unit"), ("fneutral", "Buy-and-hold")]
    if shown:
        entries += [("fc3", "Trade gained"), ("fc2", "Trade lost")]
    lines = colours(ends)
    entries += [("f" + cls[1:], sid) for sid, cls in lines.items()]
    rows = legend_rows(entries)
    room = 18 * (len(rows) - 1)  # each more row of the legend moves the panel down
    panel = Panel(fig, (60, fig.body_top + 24 + room, 660, 220), (0, len(ours) - 1),
                  (low - span * 0.05, high + span * 0.05))  # fmt: skip
    panel.grid_y([low, high], places=2)
    draw_time_axis(panel, times)
    _draw_trades(panel, shown, ours)  # behind every line
    xs = list(range(len(ours)))
    panel.curve(xs, [math.log10(max(w, 1e-12)) for w in theirs], "line sneutral")
    # Grey members first, so that the coloured ones and the portfolio draw over them.
    for sid in sorted(grown, key=lambda k: lines[k] != GREY):
        panel.curve(
            xs, [math.log10(max(w, 1e-12)) for w in grown[sid]], f"line member {lines[sid]}"
        )
    panel.curve(
        xs, [math.log10(max(w, 1e-12)) for w in ours], "line sc1" + (" strong" if grown else "")
    )
    if len(shown) <= MARKED:
        _mark_trades(panel, shown, ours)  # over the unit's line
    for i, row in enumerate(rows):
        fig.legend(fig.body_top + 12 + 18 * i, row)
    if grown:
        fig.motion += MEMBER_CSS
    return Markup(fig.render())  # noqa: S704 (Figure escapes every text it draws)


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
    panel.curve(list(range(len(falls))), falls, "line sc2")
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
    return Part(times[0], times[-1], (*extra, *numbers(returns, per_year, bills)),
                equity_chart(title, returns, benchmark, members, times, trades),
                underwater_chart(returns, times),
                tuple(years(times, returns)), found)  # fmt: skip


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
    return part("The backtest, net of costs", record.series, (), record.bills,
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
    return part("The backtest in the repo, net of costs", kept.series, (), kept.bills,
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
        extra = (yearly("sharpe, excess", excess.value, excess.se, per_year),)
    return part(PAPER_TITLE, series, extra, trades=spells(run.held))
