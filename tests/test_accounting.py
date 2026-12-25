"""Property tests of the accounting in `harness.simulate`, over random markets and weights (#3647).

SWE-Quant (docs/literature/swe-quant.md) studies the code that agents write for quantitative
finance. Most of its failures are silent: the code runs, the old tests pass, and an invariant
breaks. So each `check_` function here states one invariant. It works the answer out apart from
the harness: from the prices, or from the run's trades. Each one runs on the harness, and then on
a harness with a planted break, which it must catch.

The volumes are far above the orders, except where a test says so.
"""

# Reads data: open_familyoffice

import inspect
import math
import random
from collections import defaultdict
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from itertools import accumulate, pairwise
from pathlib import Path

import pytest

from open_familyoffice.costs.costs import CHECKED, VENUES, CostModel
from open_familyoffice.evaluation import harness
from open_familyoffice.evaluation.harness import Market, buy_and_hold, simulate
from open_familyoffice.fees.rules import no_fee

T0 = datetime(2020, 1, 1, 21, tzinfo=UTC)
CAPITAL = 100_000.0
PERIODS = 40
SEEDS = range(40)
NEAR = 1e-9  # the tolerance of each equality, as a share of the equity


def _model(fee):
    return CostModel("test", fee, "https://example.org/", "2026-01-01", CHECKED)


def _percent(rate, least=0.0):
    """A fee of ``rate`` of the order's value, and at least ``least`` an order."""
    return _model(lambda price, quantity, _maker: max(rate * price * quantity, least))


FREE = _model(no_fee)


def _market(r, *, costs=True):
    """A random market: 1 to 4 tickers, with dividends. ``costs`` adds spreads and bills."""
    times = [T0 + timedelta(days=d) for d in range(PERIODS + 1)]
    closes, dividends, spreads, volumes = {}, {}, {}, {}
    for ticker in "ABCD"[: r.randint(1, 4)]:
        steps = [r.gauss(0, 0.03) for _ in range(PERIODS)]
        start = math.exp(r.uniform(0, 6))  # a price from 1 to 400
        closes[ticker] = {t: start * math.exp(x) for t, x in
                          zip(times, accumulate(steps, initial=0.0), strict=True)}  # fmt: skip
        dividends[ticker] = {t: closes[ticker][t] * r.uniform(0, 0.02)
                             for t in times[1:] if r.random() < 0.1}  # fmt: skip
        wide = r.uniform(0, 0.01) if costs else 0.0
        spreads[ticker] = {f"2020-{month:02}": wide for month in (1, 2)}
        volumes[ticker] = {t: r.uniform(1e8, 1e9) for t in times}
    bill = r.uniform(0, 2e-4) if costs else 0.0
    return Market(times, closes, dividends, spreads, volumes, cash=dict.fromkeys(times[1:], bill))


def _weights(r, m, *, short=False):
    """Random weights at each time, with a gross exposure of at most 1, and some full or flat."""
    drawn = {}
    for t in m.times:
        raw = {k: r.random() * (r.choice((-1, 1)) if short else 1) for k in m.closes}
        gross = r.choice((0.0, 1.0, 1.0, r.random()))
        size = sum(abs(w) for w in raw.values())
        drawn[t] = {k: w / size * gross for k, w in raw.items()} if gross else {}
    return drawn


def _follow(weights):
    return lambda now, _drifted: weights[now]


def _wealth(run):
    """The equity at the start of the run and at each period's end."""
    return list(accumulate(run.returns, lambda e, x: e * (1 + x), initial=CAPITAL))


def _total(m, ticker, start, end):
    """What one unit is worth at ``end``, with the dividend that it paid in the period."""
    return m.closes[ticker][end] + m.dividends[ticker].get(end, 0.0)


def _books(m, run):
    """The books kept from the run's trades alone.

    For each period: the equity at its start, the costs of its rebalance, the units held over it
    and the equity at its end. The cash earns the bill rate, and pays for each trade and its costs.
    """
    by_day = defaultdict(list)
    for t in run.taxed:
        by_day[t.asset, t.day].append(t)
    cash, units, equity, books = CAPITAL, dict.fromkeys(m.closes, 0.0), CAPITAL, []
    for start, end in pairwise(m.times):
        paid = 0.0
        for k in units:
            for t in by_day[k, start.date()]:
                units[k] += t.quantity
                cash -= t.quantity * t.price + t.costs
                paid += t.costs
        cash *= 1 + m.cash[end]
        cash += sum(u * m.dividends[k].get(end, 0.0) for k, u in units.items())
        after = cash + sum(u * m.closes[k][end] for k, u in units.items())
        books.append((equity, paid, dict(units), after))
        equity = after
    return books


# The invariants


def check_capital_budget(seed):
    """The positions are worth no more than the equity left after the costs."""
    r = random.Random(seed)
    m = _market(r)
    model = r.choice((FREE, _percent(0.01, 1.0), VENUES["ibkr-us-stocks"]))
    run = harness.simulate(m, _follow(_weights(r, m)), model, CAPITAL)
    assert run.capped == 0 and run.ruined is None
    for start, wealth, (_, paid, units, _) in zip(m.times, _wealth(run), _books(m, run),
                                                  strict=False):  # fmt: skip
        assert 0 <= paid <= wealth
        held = sum(abs(u) * m.closes[k][start] for k, u in units.items())
        assert held <= (wealth - paid) * (1 + NEAR), f"seed {seed}, {start:%Y-%m-%d}"


def check_capital_budget_with_held_sales(seed):
    """The budget holds too when the volume cap cuts orders, or when maker orders don't fill."""
    r = random.Random(seed)
    m = _market(r)
    # Bars that trade 1 to 20 times the equity, so the cap lets 10% to 200% of it through.
    thin = {k: {t: r.uniform(1, 20) * CAPITAL / c for t, c in by.items()}
            for k, by in m.closes.items()}  # fmt: skip
    highs = {k: {t: c * r.uniform(1, 1.03) for t, c in by.items()} for k, by in m.closes.items()}
    lows = {k: {t: c * r.uniform(0.97, 1) for t, c in by.items()} for k, by in m.closes.items()}
    drawn, horizon = _weights(r, m), r.choice((None, "weekly"))
    for held_up, maker in ((replace(m, volumes=thin), False),
                           (replace(m, highs=highs, lows=lows), True)):  # fmt: skip
        run = harness.simulate(held_up, _follow(drawn), _percent(0.002), CAPITAL, horizon,
                               maker=maker)  # fmt: skip
        for start, wealth, (_, paid, units, _) in zip(m.times, _wealth(run), _books(m, run),
                                                      strict=False):  # fmt: skip
            held = sum(abs(u) * m.closes[k][start] for k, u in units.items())
            assert held <= (wealth - paid) * (1 + NEAR), f"seed {seed}, {start:%Y-%m-%d}"


def check_conservation(seed):
    """At no cost and no bill rate, a return is the sum of weight × the ticker's return."""
    r = random.Random(seed)
    m = _market(r, costs=False)
    weights = _weights(r, m, short=True)
    run = harness.simulate(m, _follow(weights), FREE, CAPITAL, y=0.0)
    expected = [sum(w * (_total(m, k, start, end) / m.closes[k][start] - 1)
                    for k, w in weights[start].items())
                for start, end in pairwise(m.times)]  # fmt: skip
    assert run.returns == pytest.approx(expected, abs=NEAR), f"seed {seed}"
    assert run.costs == run.financing == 0


def check_books(seed):
    """With costs and bills, the trades' cash and units give the run's equity at each time."""
    r = random.Random(seed)
    m = _market(r)
    # A short closed on the bar of its dividend buys back too many units (#4244), so a run with
    # shorts has no dividends here.
    if short := seed % 2 == 1:
        m = replace(m, dividends={k: {} for k in m.closes})
    run = harness.simulate(m, _follow(_weights(r, m, short=short)), _percent(0.002, 1.0), CAPITAL)
    books = _books(m, run)
    assert [b[3] for b in books] == pytest.approx(_wealth(run)[1:], rel=NEAR), f"seed {seed}"
    assert sum(b[1] for b in books) == pytest.approx(run.costs)


def check_zero_cost_identity(seed):
    """Buy and hold's weights, from the prices alone, give buy and hold's returns."""
    r = random.Random(seed)
    m = _market(r, costs=False)
    grown = {k: [1.0] for k in m.closes}  # one unit of cash in each ticker, dividends reinvested
    for start, end in pairwise(m.times):
        for k, path in grown.items():
            path.append(path[-1] * _total(m, k, start, end) / m.closes[k][start])
    pool = [sum(path[i] for path in grown.values()) for i in range(len(m.times))]
    weights = {t: {k: path[i] / pool[i] for k, path in grown.items()}
               for i, t in enumerate(m.times)}  # fmt: skip
    expected = pytest.approx([b / a - 1 for a, b in pairwise(pool)], abs=NEAR)
    held = harness.simulate(m, buy_and_hold(list(m.closes)), FREE, CAPITAL, y=0.0)
    followed = harness.simulate(m, _follow(weights), FREE, CAPITAL, y=0.0)
    assert followed.returns == expected, f"seed {seed}"
    assert held.returns == expected, f"seed {seed}"


def check_short_sign(seed):
    """A long and an equal short of one price path earn the bills, less the costs."""
    r = random.Random(seed)
    m = _market(r)
    m = replace(m, **{name: {"A": getattr(m, name)["A"], "B": getattr(m, name)["A"]}
                      for name in ("closes", "dividends", "spreads", "volumes")})  # fmt: skip
    sizes = {t: r.uniform(0.05, 0.5) for t in m.times}
    pair = {t: {"A": w, "B": -w} for t, w in sizes.items()}
    unspread = replace(m, spreads={"A": {}, "B": {}})
    free = harness.simulate(unspread, _follow(pair), FREE, CAPITAL, y=0.0)
    assert free.returns == pytest.approx(free.bills, abs=NEAR), f"seed {seed}"
    run = harness.simulate(m, _follow(pair), _percent(0.002), CAPITAL)
    kept = [1 - paid / equity for equity, paid, _, _ in _books(m, run)]
    expected = [k * (1 + bill) - 1 for k, bill in zip(kept, run.bills, strict=True)]
    assert run.returns == pytest.approx(expected, abs=NEAR), f"seed {seed}"
    assert run.costs > 0


def check_monotone_costs(seed):
    """A higher fee, spread or impact never gives more wealth at any time."""
    r = random.Random(seed)
    m = _market(r)
    policy = _follow(_weights(r, m, short=True) | {m.times[0]: {"A": 1.0}})  # it trades at once
    wider = replace(m, spreads={k: {month: 3 * s + 0.001 for month, s in by.items()}
                                for k, by in m.spreads.items()})  # fmt: skip
    # Volumes at which the impact counts, and the cap still cuts no order.
    thin = replace(m, volumes={k: {t: 50 * CAPITAL / min(m.closes[k].values()) for t in m.times}
                               for k in m.closes})  # fmt: skip
    ladders = {
        "fee": [(m, _percent(rate), 0.5) for rate in (0.0, 0.0005, 0.005)],
        "least fee": [(m, _percent(0.001, least), 0.5) for least in (0.0, 50.0, 200.0)],
        "spread": [(x, _percent(0.001), 0.5) for x in (m, wider)],
        "impact": [(thin, _percent(0.001), y) for y in (0.0, 0.5, 2.0)],
    }
    for name, steps in ladders.items():
        runs = [harness.simulate(x, policy, model, CAPITAL, y=y) for x, model, y in steps]
        assert all(run.capped == 0 for run in runs)
        for less, more in pairwise(map(_wealth, runs)):
            assert all(b <= a * (1 + 1e-12) for a, b in zip(less, more, strict=True)), (
                f"seed {seed}: a higher {name} gave more wealth"
            )
            assert more[-1] < less[-1], f"seed {seed}: a higher {name} cost nothing"


# Each invariant, on the harness and on a planted break


@pytest.mark.parametrize("check", [
    check_capital_budget, check_capital_budget_with_held_sales, check_conservation, check_books,
    check_zero_cost_identity, check_short_sign, check_monotone_costs,
])  # fmt: skip
def test_the_harness_keeps_the_invariant(check):
    for seed in SEEDS:
        check(seed)


# Each break is one line of `simulate`, as an agent could write it, and the check that catches it.
BREAKS = {
    # SWE-Quant's example: the units are sized before the costs, so the orders pass the equity.
    "sized before the costs": (check_capital_budget,
        "ledger.resize(units, target, capital - cost,", "ledger.resize(units, target, capital,"),
    "purchases that wait for no sale": (check_capital_budget_with_held_sales,
        "fills.afford(orders, target, weights, retry, limit)", "pass"),
    "a dividend left out": (check_conservation,
        " + sum(bar_divs.get(t, {}).values())", ""),
    "a cost left out": (check_books, "cost += fill", "cost += 0.5 * fill"),
    "weights that don't drift": (check_zero_cost_identity, "/ (1 + gross) for t, w", "for t, w"),
    "a short that earns as a long": (check_short_sign,
        "invested = sum(w * (moves[t]", "invested = sum(abs(w) * (moves[t]"),
    "a cost that is paid to the run": (check_monotone_costs,
        "after = (capital - cost)", "after = (capital + cost)"),
}  # fmt: skip


# mutmut puts a trampoline in place of `simulate`, so its copy has no line to plant a break in.
@pytest.mark.skipif("mutants" in Path(harness.__file__).parts, reason="mutmut rewrote simulate")
@pytest.mark.parametrize(("check", "line", "broken"), BREAKS.values(), ids=BREAKS)
def test_each_check_catches_its_planted_break(monkeypatch, check, line, broken):
    source = inspect.getsource(simulate)
    assert source.count(line) == 1, "simulate changed: plant this break in its new code"
    planted = dict(vars(harness))
    exec(source.replace(line, broken), planted)  # noqa: S102  (the repository's own source)
    monkeypatch.setattr(harness, "simulate", planted["simulate"])
    with pytest.raises(AssertionError, match="seed "):
        for seed in SEEDS:
            check(seed)


def test_a_cost_above_the_capital_ruins_the_run():
    m = _market(random.Random(0))
    run = simulate(m, lambda _now, _drifted: {"A": 1.0}, _percent(0.0, 2 * CAPITAL), CAPITAL)
    assert run.ruined == m.times[1].isoformat()
    assert run.returns == (-1.0,) + (0.0,) * (PERIODS - 1)
