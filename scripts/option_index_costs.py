"""Measure what a roll of each Cboe options strategy index costs a trader who copies it (#3925).

Cboe prices each new option of an index at a traded average (VWAP) or at the mid quote. So the
index leaves out the half-spread and the commission. Only VXTH buys at the ask. This script finds
the legs of each index in SPY's end-of-day chain at each monthly roll. It prints the cost of
a roll in basis points of the index's value. The ``replication`` blocks of the ``CBOE-`` tickers
in the registry state it. The chains come from Alpha Vantage, so they stay outside the repository.

    uv run python scripts/option_index_costs.py <folder of chains>

Each file, ``<roll day>.json``, has the ``day`` and its ``rows``. A row has an option's expiry,
strike, kind (``c`` or ``p``), bid, ask and delta. SPY stands for the S&P 500, because the
provider has no SPX chain. SPY's ticks and spreads are close to those of the index's options, but
they aren't the same quotes.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from functools import partial
from pathlib import Path

# IBKR Pro Fixed for a US option at a premium of USD 0.10 or more, read on 2026-12-24. It comes
# from a search extract of interactivebrokers.com/en/pricing/commissions-options.php, because
# the page refuses automated reads. Exchange and clearing fees are extra, and are left out.
COMMISSION = 0.65
SHARES = 100  # the units of SPY in one contract
MONTH = (20, 45)  # the days to expiry of a one-month option at a roll
QUARTER = (75, 100)  # and of a three-month option
SOUND = (0.35, 0.65)  # the size of an at-the-money delta that shows a chain's deltas are right
ERAS = ((2008, 2012), (2013, 2019), (2020, 2026))  # the years that the report splits by
BILLS = 10  # CNDR and BFLY hold bills of ten times the options' worst payoff


@dataclass(frozen=True)
class Option:
    """One option's quote at a roll."""

    expiry: str
    strike: float
    kind: str  # "c" or "p"
    bid: float
    ask: float
    delta: float

    @property
    def mid(self) -> float:
        """The mean of the bid and the ask."""
        return (self.bid + self.ask) / 2

    @property
    def cost(self) -> float:
        """The cost of one fill, in points of the underlying: half the spread and the commission."""
        return (self.ask - self.bid) / 2 + COMMISSION / SHARES


def expiry_rows(rows: Sequence[Option], day: date, days: tuple[int, int]) -> list[Option]:
    """The options of the expiry with the most strikes in a range of days, which is the monthly one.

    Args:
        rows: The chain.
        day: The roll's day.
        days: The fewest and the most days to expiry.

    Returns:
        That expiry's options with a bid and an ask that don't cross, or none.
    """
    by: dict[str, list[Option]] = {}
    for row in rows:
        left = (date.fromisoformat(row.expiry) - day).days
        if days[0] <= left <= days[1] and 0 < row.bid <= row.ask:
            by.setdefault(row.expiry, []).append(row)
    return max(by.values(), key=len, default=[])


def spot(rows: Sequence[Option]) -> float:
    """The underlying's level, from the strike where the call's and the put's mids are closest.

    Args:
        rows: One expiry's options.

    Returns:
        The strike plus the call's mid less the put's (put-call parity, with no carry).
    """
    mids = {(r.strike, r.kind): r.mid for r in rows}
    gaps = {k: mids[k, "c"] - mids[k, "p"] for k, kind in mids if kind == "c" and (k, "p") in mids}
    strike = min(gaps, key=lambda k: abs(gaps[k]))
    return strike + gaps[strike]


def nearest(rows: Sequence[Option], kind: str, target: float, *, delta: bool = False) -> Option:
    """The option of a kind whose strike, or delta, is nearest to a target.

    Args:
        rows: One expiry's options.
        kind: "c" or "p".
        target: The strike or the delta.
        delta: Whether ``target`` is a delta.

    Returns:
        The option.
    """
    of = [r for r in rows if r.kind == kind and (r.delta or not delta)]  # a delta of 0 is missing
    return min(of, key=lambda r: abs((r.delta if delta else r.strike) - target))


def condor(short: Sequence[Option], long: Sequence[Option]) -> tuple[float, float] | None:
    """The cost of a roll of four legs, and the bills that the index holds against them.

    Args:
        short: The call and the put that are sold.
        long: The call and the put that are bought.

    Returns:
        The four fills' cost, and :data:`BILLS` times the worst payoff: the wider wing less the
        premium that the four legs pay. None when a bought strike isn't outside its sold one, or
        the options can't lose: the chain has no such position.
    """
    if long[0].strike <= short[0].strike or long[1].strike >= short[1].strike:
        return None
    width = max(long[0].strike - short[0].strike, short[1].strike - long[1].strike)
    worst = width - (sum(o.mid for o in short) - sum(o.mid for o in long))
    return (sum(o.cost for o in (*short, *long)), BILLS * worst) if worst > 0 else None


def costs(rows: Sequence[Option], day: date) -> dict[str, tuple[float, float]]:
    """Each index's cost of one roll and the capital it is paid from, as shares of the spot.

    Args:
        rows: SPY's chain at the roll.
        day: The roll's day.

    Returns:
        The two shares by index, without an index whose legs the chain lacks. CLL needs a
        three-month expiry, and it buys its put in one roll of three. BXMD and CNDR choose by
        delta, so they need a chain whose at-the-money call and put have deltas in
        :data:`SOUND`: many of 2008's are wrong. Empty when the chain has no monthly expiry.
    """
    month = expiry_rows(rows, day, MONTH)
    if not month:
        return {}
    s = spot(month)
    call, put = (partial(nearest, month, kind) for kind in "cp")
    out = {
        "BXM": (call(s).cost, s),
        "PUT": (put(s).cost, s),
        "PPUT": (put(0.95 * s).cost, s),
        "BFLY": condor((call(s), put(s)), (call(1.05 * s), put(0.95 * s))),
    }
    if all(SOUND[0] <= abs(at(s).delta) <= SOUND[1] for at in (call, put)):
        out["BXMD"] = (call(0.30, delta=True).cost, s)
        out["CNDR"] = condor((call(0.20, delta=True), put(-0.20, delta=True)),
                             (call(0.05, delta=True), put(-0.05, delta=True)))  # fmt: skip
    if quarter := expiry_rows(rows, day, QUARTER):
        out["CLL"] = (call(1.10 * s).cost + nearest(quarter, "p", 0.95 * s).cost / 3, s)
    return {name: (pair[0] / s, pair[1] / s) for name, pair in out.items() if pair is not None}


def bps(rolls: Iterable[tuple[float, float]]) -> float:
    """The cost of a roll in basis points: the rolls' whole cost over their whole capital.

    A few rolls of BFLY and CNDR have almost no worst payoff, so their capital is near 0. A mean
    of each roll's own ratio would rest on them.

    Args:
        rolls: Each roll's cost and capital.

    Returns:
        The cost, or NaN with no roll.
    """
    pairs = list(rolls)
    capital = sum(c for _, c in pairs)
    return 1e4 * sum(c for c, _ in pairs) / capital if capital else float("nan")


def report(rolls: Mapping[date, Mapping[str, tuple[float, float]]],
           show: Callable[[str], None] = print) -> None:  # fmt: skip
    """Print each index's cost of a roll, over all the rolls and in each era.

    Args:
        rolls: Each roll's costs (:func:`costs`).
        show: Where each line goes.
    """
    for name in sorted({n for c in rolls.values() for n in c}):
        by = {d: c[name] for d, c in rolls.items() if name in c}
        eras = [f"{a}-{b} {bps(p for d, p in by.items() if a <= d.year <= b):.2f}"
                for a, b in ERAS]  # fmt: skip
        show(f"{name}: {len(by)} rolls, {bps(by.values()):.2f} bp a roll; {', '.join(eras)}")


def main() -> None:
    """Read the folder of chains, and print the costs."""
    parser = argparse.ArgumentParser(description="The cost of a roll of each Cboe options index.")
    parser.add_argument("chains", type=Path, help="the folder of <roll day>.json files")
    rolls = {}
    for path in sorted(parser.parse_args().chains.glob("*.json")):
        chain = json.loads(path.read_text())
        day = date.fromisoformat(chain["day"])
        rolls[day] = costs([Option(*row) for row in chain["rows"]], day)
    report(rolls)


if __name__ == "__main__":
    main()
