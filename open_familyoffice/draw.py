"""The draw: a seeded choice of the next unit to build or ticker to research, by no person (#610).

A draw has four stages, in the order the maintainer set on 2026-11-29:

1. **Kind:** a strategy, a portfolio or a research report, 10 to 1 to 2 (:data:`KIND_ODDS`,
   the maintainer's odds of 2026-12-03, #1706). With fewer than two strategies a portfolio
   can't be built, so the draw becomes a strategy, with a note. A research draw chooses one
   ticker (:func:`_research`) and has no other stage. With no ticker whose report is missing
   or stale, it becomes a strategy, with a note.
2. **Mode:** explore a new idea, or revise a unit already built. Revise grows more likely as
   units of the kind grow, up to :data:`REVISE_CAP`. With nothing to revise in the drawn
   market and horizon, the draw explores, with a note.
3. **Market:** a market that trades (not ``economic``), weighted towards markets with few units.
4. **Horizon:** weighted the same way.

When no registered dataset can price the drawn market at the drawn horizon, that stage alone is
drawn again, and the draw records why. A market and horizon that a recent draw holds weigh
less, so agents spread out. The agent must accept the draw: drawing again for a better one is
cherry-picking. Each draw is a file of its own in the draw ledger (:data:`LEDGER`). The claim
commits it, so a draw that comes to nothing still counts. A shared file would make two claims
conflict (#1076).
"""

from __future__ import annotations

import json
import random
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from open_familyoffice import ticker_reports
from open_familyoffice.ticker_reports import MISSING, Report
from open_familyoffice.units import (
    ECONOMIC,
    HORIZONS,
    HOURLY,
    MARKETS,
    PREDICTION,
    SHARED_POOL,
    SPORTS_BETTING,
    WEIGHTINGS,
    Registry,
    Strategy,
)

LEDGER = Path("registry/draws")  # one file per draw, <id>.json, so no two draws touch one file
RESEARCH = "research"  # the kind of a draw that researches one ticker (#1706)
# The maintainer's 10 to 1 (2026-11-29), and 2 for research (2026-12-03, #1706)
KIND_ODDS = (("strategies", 10), ("portfolios", 1), (RESEARCH, 2))
REVISE_HALF = 20  # the units of a kind at which revise has half its cap
REVISE_CAP = 0.5  # the most likely revise ever is, so the search keeps exploring
CLAIM_DAYS = 7  # how long a draw holds its market and horizon
CLAIMED_WEIGHT = 0.5  # a held market and horizon's share of its weight
SUGGESTIONS = 5  # the datasets and tickers an explore draw suggests
TRADED = tuple(m for m in MARKETS if m != ECONOMIC)  # economic series are read, not traded

# The environment variable that names the model working a draw, when it isn't Claude.
# scripts/provider.py sets it, with the same name (tests/test_provider.py checks).
DRIVER = "OFO_DRIVER"


@dataclass
class Draw:
    """One draw and what it suggests.

    Attributes:
        id: The draw's id, ``draw-<MMDDHHMMSS>``.
        drawn_at: When it was drawn, ISO 8601.
        seed: The seed that reproduces it.
        kind: "strategies", "portfolios" or "research".
        mode: "explore" or "revise". A research draw explores a ticker with no report, and
            revises a stale one.
        market: The market drawn, or the researched ticker's.
        horizon: The horizon drawn, or empty for a research draw.
        unit: The unit to revise, for a revise draw, or the ticker to research.
        notes: Each stage that changed, and why.
        redraws: Each stage drawn again, and why.
        suggestions: What an explore draw may use: datasets and tickers, or strategies and a
            weighting for a portfolio.
    """

    id: str
    drawn_at: str
    seed: int
    kind: str
    mode: str = "explore"
    market: str = ""
    horizon: str = ""
    unit: str | None = None
    notes: list[str] = field(default_factory=list)
    redraws: list[str] = field(default_factory=list)
    suggestions: dict[str, list[str]] = field(default_factory=dict)

    @property
    def branch(self) -> str:
        """The claim's branch.

        Returns:
            ``experiment/<id>``.
        """
        return f"experiment/{self.id}"


def priced(registry: Registry) -> dict[str, set[str]]:
    """The horizons at which each market can be priced by a registered dataset.

    A dataset prices a horizon when it has that frequency or a finer one: daily bars make
    weekly, monthly and quarterly ones.

    Args:
        registry: The registry.

    Returns:
        Each market's horizons, for the tickers that trade.
    """
    out: dict[str, set[str]] = {}
    for ticker in registry.tickers.values():
        if not ticker.tradable or ticker.market == ECONOMIC:
            continue
        for source in ticker.sources:
            finest = max(HORIZONS.index(f) for f in registry.datasets[source.dataset].frequencies)
            out.setdefault(ticker.market, set()).update(HORIZONS[: finest + 1])
    return out


def markets_of(registry: Registry, strategy: Strategy) -> set[str]:
    """The markets a strategy trades.

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        Its tickers' markets.
    """
    return {registry.tickers[t].market for t in strategy.tickers}


def _built(registry: Registry, kind: str) -> list[tuple[str, set[str], set[str]]]:
    """Each unit of a kind with its markets and horizons.

    Args:
        registry: The registry.
        kind: "strategies" or "portfolios".

    Returns:
        (id, markets, horizons) for each unit.
    """
    if kind == "strategies":
        return [(s.id, markets_of(registry, s), {s.horizon}) for s in registry.strategies.values()]
    out = []
    for p in registry.portfolios.values():
        held = [registry.strategies[h.strategy] for h in p.holdings]
        out.append((p.id, set().union(*(markets_of(registry, s) for s in held)),
                    {s.horizon for s in held}))  # fmt: skip
    return out


def _weights(options: Sequence[str], counts: Counter[str], held: set[str]) -> list[float]:
    """Each option's weight: less for one with many units, and less again for one held.

    Args:
        options: The options.
        counts: The units built for each option.
        held: The options that a recent draw holds.

    Returns:
        The weights, in the options' order.
    """
    return [(CLAIMED_WEIGHT if o in held else 1.0) / (1 + counts[o]) for o in options]


def _kind(rng: random.Random, registry: Registry, d: Draw) -> None:
    """Stage 1: the kind, which becomes a strategy when there are too few to hold.

    Args:
        rng: The draw's random generator.
        registry: The registry.
        d: The draw so far, which this sets.
    """
    d.kind = rng.choices([k for k, _ in KIND_ODDS], [w for _, w in KIND_ODDS])[0]
    if d.kind == "portfolios" and len(registry.strategies) < 2:
        d.kind = "strategies"
        d.notes.append("kind: a portfolio needs two strategies to hold, so this is a strategy")


def used(registry: Registry) -> set[str]:
    """The tickers that a strategy trades or reads, and so a portfolio holds.

    Args:
        registry: The registry.

    Returns:
        The tickers' ids.
    """
    read = {s for strategy in registry.strategies.values() for s in strategy.datasets}
    traded = {t for strategy in registry.strategies.values() for t in strategy.tickers}
    return traded | {t.id for t in registry.tickers.values() if read & set(t.sources)}


def _research(rng: random.Random, registry: Registry, d: Draw, reports: dict[str, Report],
              taken: set[str]) -> bool:  # fmt: skip
    """A research draw's ticker, in tiers (#1706).

    The tiers come in this order: no report; then a stale report, the oldest quarter
    first. Inside each, a ticker that a strategy or portfolio uses (:func:`used`) comes
    before others. Inside the first tier with a ticker the choice is random, and a ticker
    that a recent research draw holds weighs :data:`CLAIMED_WEIGHT`.

    Args:
        rng: The draw's random generator.
        registry: The registry.
        d: The draw so far, which this sets.
        reports: The research reports, by ticker.
        taken: The tickers that recent research draws hold (:func:`held_tickers`).

    Returns:
        False when every ticker has a fresh report, and the draw is unchanged.
    """
    now = datetime.fromisoformat(d.drawn_at)
    busy = used(registry)
    tiers: dict[tuple[int, str, bool], list[str]] = {}
    for ticker in sorted(registry.tickers):
        found = ticker_reports.state(ticker, reports, now)
        if found == MISSING:
            tiers.setdefault((0, "", ticker not in busy), []).append(ticker)
        elif found == ticker_reports.STALE:
            tiers.setdefault((1, reports[ticker].quarter, ticker not in busy), []).append(ticker)
    if not tiers:
        return False
    first = tiers[min(tiers)]
    d.unit = rng.choices(first, [CLAIMED_WEIGHT if t in taken else 1.0 for t in first])[0]
    d.mode = "explore" if d.unit not in reports else "revise"
    d.market = registry.tickers[d.unit].market
    return True


def _mode(rng: random.Random, built: Sequence[Any], d: Draw) -> None:
    """Stage 2: explore or revise, revise more likely as units of the kind grow.

    Args:
        rng: The draw's random generator.
        built: The units of the kind.
        d: The draw so far, which this sets.
    """
    n = len(built)
    chance = min(REVISE_CAP, n / (n + REVISE_HALF))
    d.mode = "revise" if rng.random() < chance else "explore"  # pragma: no mutate, equivalent: <=


def _market(rng: random.Random, registry: Registry, d: Draw, built: Sequence[Any],
            held: set[tuple[str, str]]) -> None:  # fmt: skip
    """Stage 3: the market, drawn again while no dataset prices it or no strategy is in it.

    Args:
        rng: The draw's random generator.
        registry: The registry.
        d: The draw so far, which this sets.
        built: The units of the kind, with their markets.
        held: The markets and horizons that recent draws hold.

    Raises:
        ValueError: No market can be drawn.
    """
    can = priced(registry)
    traded = {m for s in registry.strategies.values() for m in markets_of(registry, s)}
    counts = Counter(m for _, markets, _ in built for m in markets)
    options = list(TRADED)
    while options:
        market = rng.choices(options, _weights(options, counts, {m for m, _ in held}))[0]
        why = ("no registered dataset prices it" if market not in can else
               "a portfolio needs a strategy in it" if d.kind == "portfolios"
               and market not in traded else None)  # fmt: skip
        if why is None:
            d.market = market
            return
        d.redraws.append(f"market {market}: {why}")
        options.remove(market)
    raise ValueError("no market can be drawn: no registered dataset prices one")


def _horizon(rng: random.Random, registry: Registry, d: Draw, built: Sequence[Any],
             held: set[tuple[str, str]]) -> None:  # fmt: skip
    """Stage 4: the horizon, drawn again while no dataset prices the market at it.

    Some markets have no ticker with an hourly source (``Ticker.hourly``). An hourly draw in one
    gets a note: its backtest has only about two years of Yahoo's hourly bars (#1360).

    Args:
        rng: The draw's random generator.
        registry: The registry.
        d: The draw so far, which this sets.
        built: The units of the kind, with their horizons.
        held: The markets and horizons that recent draws hold.
    """
    can = priced(registry)[d.market]
    counts = Counter(h for _, _, horizons in built for h in horizons)
    options = list(HORIZONS)
    while True:  # the market has a priced horizon, so this ends
        mine = {h for m, h in held if m == d.market}
        horizon = rng.choices(options, _weights(options, counts, mine))[0]
        if horizon in can:
            d.horizon = horizon
            if horizon == HOURLY and not any(t.hourly for t in registry.tickers.values()
                                             if t.market == d.market):  # fmt: skip
                d.notes.append(f"horizon hourly: no ticker in {d.market} has a long hourly "
                               "source, so a backtest reads about 730 days of Yahoo's "
                               "hourly bars, too few to judge (#1360)")  # fmt: skip
            return
        d.redraws.append(f"horizon {horizon}: no registered dataset prices {d.market} at it")
        options.remove(horizon)


def _suggest(rng: random.Random, registry: Registry, d: Draw, built: Sequence[Any]) -> None:
    """What the draw may build on: the unit to revise, or what to explore with.

    Args:
        rng: The draw's random generator.
        registry: The registry.
        d: The draw so far, which this sets.
        built: The units of the kind, with their markets and horizons.
    """
    fits = sorted(u for u, markets, horizons in built
                  if d.market in markets and d.horizon in horizons)  # fmt: skip
    if d.mode == "revise" and not fits:
        d.mode = "explore"
        d.notes.append(f"mode: no {d.kind} in {d.market} at {d.horizon} to revise, so explore")
    if d.mode == "revise":
        d.unit = rng.choice(fits)
    elif d.kind == "portfolios":
        d.suggestions = _portfolio(rng, registry, d)
    else:
        d.suggestions = _ingredients(rng, registry, d)


def _ingredients(rng: random.Random, registry: Registry, d: Draw) -> dict[str, list[str]]:
    """An explore strategy's datasets and tickers, the least used first.

    Args:
        rng: The draw's random generator, which breaks ties.
        registry: The registry.
        d: The draw, with its market and horizon.

    Returns:
        The tickers and datasets that price the market at the horizon, and the other datasets
        a strategy may read as signals, :data:`SUGGESTIONS` of each.
    """
    level = HORIZONS.index(d.horizon)
    usage = Counter(t for s in registry.strategies.values() for t in s.tickers)
    tickers, datasets = [], set()
    for t in registry.tickers.values():
        fine = [
            s.dataset
            for s in t.sources
            if max(map(HORIZONS.index, registry.datasets[s.dataset].frequencies)) >= level
        ]
        if t.market == d.market and t.tradable and fine:
            tickers.append(t.id)
            datasets.update(fine)
    read = Counter({ds.id: len(ds.strategies) for ds in registry.datasets.values()})
    signals = set(registry.datasets) - datasets
    return {"tickers": _least(rng, tickers, usage), "datasets": _least(rng, datasets, read),
            "signals": _least(rng, signals, read)}  # fmt: skip


def _least(rng: random.Random, ids: Iterable[str], used: Counter[str]) -> list[str]:
    """The least used ids, ties broken at random.

    Args:
        rng: The draw's random generator.
        ids: The ids.
        used: How many strategies use each.

    Returns:
        Up to :data:`SUGGESTIONS` ids, the least used first.
    """
    keyed = sorted((used[i], rng.random(), i) for i in ids)
    return [i for _, _, i in keyed][:SUGGESTIONS]


def _portfolio(rng: random.Random, registry: Registry, d: Draw) -> dict[str, list[str]]:
    """An explore portfolio's strategies, one in the market at least, and its weighting.

    A portfolio that holds a strategy of a betting or prediction market never draws the shared
    pool (#1427), whatever the draw's market. Its members are sleeves, which have no targets
    for the pool to read (#1709).

    Args:
        rng: The draw's random generator.
        registry: The registry.
        d: The draw, with its market.

    Returns:
        The strategies and the weighting.
    """
    ids = sorted(registry.strategies)
    inside = [s for s in ids if d.market in markets_of(registry, registry.strategies[s])]
    first = rng.choice(inside)
    rest = [s for s in ids if s != first]
    held = [first, *rng.sample(rest, rng.randint(1, min(5, len(rest))))]
    # A betting or contract member makes the portfolio sleeves, not targets: no shared pool.
    replayed = {SPORTS_BETTING, PREDICTION}
    bets = any(markets_of(registry, registry.strategies[s]) & replayed for s in held)
    rules = [w for w in WEIGHTINGS if not (bets and w == SHARED_POOL)]
    return {"strategies": sorted(held), "weighting": [rng.choice(rules)]}


# The ledger


def entries(folder: Path) -> list[dict[str, Any]]:
    """Every draw in the ledger.

    Args:
        folder: The ledger's folder, of one ``<id>.json`` per draw.

    Returns:
        Each draw's entry, oldest first, none when there is no ledger yet.
    """
    found = [json.loads(p.read_text(encoding="utf-8"))  # pragma: no mutate, equivalent: UTF-8
             for p in folder.glob("*.json")]  # fmt: skip
    return sorted(found, key=lambda e: e["drawn_at"])


def held(drawn: Iterable[dict[str, Any]], now: datetime) -> set[tuple[str, str]]:
    """The markets and horizons that draws of the last :data:`CLAIM_DAYS` hold.

    Args:
        drawn: The ledger's entries.
        now: The time of the new draw.

    Returns:
        Each recent draw's (market, horizon).
    """
    since = now - timedelta(days=CLAIM_DAYS)
    return {(e["market"], e["horizon"]) for e in drawn
            if datetime.fromisoformat(e["drawn_at"]) >= since
            and e["kind"] != RESEARCH}  # fmt: skip


def held_tickers(drawn: Iterable[dict[str, Any]], now: datetime) -> set[str]:
    """The tickers that research draws of the last :data:`CLAIM_DAYS` hold (#1706).

    Args:
        drawn: The ledger's entries.
        now: The time of the new draw.

    Returns:
        Each recent research draw's ticker.
    """
    since = now - timedelta(days=CLAIM_DAYS)
    return {e["unit"] for e in drawn
            if datetime.fromisoformat(e["drawn_at"]) >= since
            and e["kind"] == RESEARCH}  # fmt: skip


def draw(registry: Registry, seed: int, now: datetime,
         recent: set[tuple[str, str]] | None = None,
         reports: dict[str, Report] | None = None,
         taken: set[str] | None = None) -> Draw:  # fmt: skip
    """One draw, in its four stages, and what it suggests.

    Args:
        registry: The registry.
        seed: The seed, which reproduces the draw.
        now: When it is drawn.
        recent: The markets and horizons that recent draws hold (:func:`held`).
        reports: The tickers' research reports (:func:`ticker_reports.load`). None means
            no ticker has one.
        taken: The tickers that recent research draws hold (:func:`held_tickers`).

    Returns:
        The draw.
    """
    rng = random.Random(seed)
    d = Draw(f"draw-{now:%m%d%H%M%S}", now.isoformat(), seed, "strategies")
    _kind(rng, registry, d)
    if d.kind == RESEARCH:
        if _research(rng, registry, d, reports or {}, taken or set()):
            return d
        d.kind = "strategies"
        d.notes.append("kind: every ticker has a research report of this quarter, so this "
                       "is a strategy")  # fmt: skip
    built = _built(registry, d.kind)
    _mode(rng, built, d)
    _market(rng, registry, d, built, recent or set())
    _horizon(rng, registry, d, built, recent or set())
    _suggest(rng, registry, d, built)
    return d


def path_of(folder: Path, d: Draw) -> Path:
    """A draw's own file in the ledger.

    Args:
        folder: The ledger's folder.
        d: The draw.

    Returns:
        ``<folder>/<id>.json``.
    """
    return folder / f"{d.id}.json"


def record(folder: Path, d: Draw, driver: str | None = None) -> Path:
    """Add a draw to the ledger as a new file, so two draws never touch one file (#1076).

    Args:
        folder: The ledger's folder.
        d: The draw.
        driver: The model that works the draw, as ``<provider>/<model>``, when it isn't
            Claude (``scripts/provider.py``). None records no driver.

    Returns:
        The draw's file. A draw whose id is in the ledger already makes ``open`` raise
        ``FileExistsError``, so a draw is never overwritten.
    """
    folder.mkdir(parents=True, exist_ok=True)
    path = path_of(folder, d)  # "x" below opens a new file only
    with path.open("x", encoding="utf-8") as ledger:  # pragma: no mutate, equivalent: UTF-8
        extra = {"branch": d.branch} | ({"driver": driver} if driver else {})
        ledger.write(json.dumps(asdict(d) | extra, indent=2) + "\n")
    return path


def _family_step(d: Draw) -> str:
    """What a revised strategy's spec adds, so that its DSR counts its family (#1217).

    Args:
        d: The draw.

    Returns:
        The words to add to the spec's step. They are empty for an explore draw, and for a
        portfolio, which has no ``family``.
    """
    if d.unit is None or d.kind != "strategies":
        return ""
    return (
        f" with `family:` naming the root of {d.unit}'s family: {d.unit}'s own `family`, "
        f"or {d.unit} when it has none"
    )


def _research_steps(d: Draw) -> list[str]:
    """A research draw's steps (#1706): claim it, read the numbers, write the report.

    Args:
        d: The research draw, with its ticker in ``unit``.

    Returns:
        The steps, in order.
    """
    report = ticker_reports.REPORTS / f"{d.unit}.md"
    read = (f"read {report}, the stale report: check each claim, and write each section again"
            if d.mode == "revise" else
            f"read registry/tickers/{d.unit}.yaml, its datasets, and each strategy and "
            "portfolio that uses it")  # fmt: skip
    return [
        f"git fetch origin && git switch -c {d.branch} origin/main",
        f"git add {path_of(LEDGER, d)} && git commit -m 'Claim {d.id}' && "
        f"git push -u origin {d.branch} && "
        f"gh pr create --draft --title '{d.id}: research report on {d.unit}'",
        f"run: uv run python scripts/ticker_profile.py {d.unit}, and read its numbers block: "
        "don't compute those numbers again",
        read,
        f"write {report} with the research-ticker skill: the front matter, the seven "
        "sections, and each idea with its data_through",
        "land it with the land-experiment skill",
    ]


def steps(d: Draw) -> list[str]:
    """The draw's steps, each an exact command or file, with its id and branch filled in.

    Args:
        d: The draw.

    Returns:
        The steps, in order.
    """
    if d.kind == RESEARCH:
        return _research_steps(d)
    # A revision is a new unit, so the old unit's result stays published (#1217).
    unit = "<id>"
    run = (f"uv run python scripts/backtest.py {unit}" if d.kind == "strategies" else
           f"uv run open-familyoffice evaluate-portfolio {unit} --store <folder>")  # fmt: skip
    read = (f"registry/{d.kind}/{d.unit}.yaml and registry/{d.kind}/{d.unit}.md: address "
            "what failed there, as a new trial in the same family" if d.unit else
            f"the suggestions: {json.dumps(d.suggestions)}")  # fmt: skip
    return [
        f"git fetch origin && git switch -c {d.branch} origin/main",
        f"read {read}",
        f"write the thesis in registry/{d.kind}/{unit}.md before any test: the claim, the "
        "mechanism, its sources, the exact rule, the result expected and what refutes it",
        f"git add {path_of(LEDGER, d)} registry/{d.kind}/{unit}.md && "
        f"git commit -m 'Claim {d.id}' && git push -u origin {d.branch} && "
        f"gh pr create --draft --title '{d.id}: <thesis>'",
        f"write registry/{d.kind}/{unit}.yaml as a spec{_family_step(d)}, then run: {run}",
        f"write up the result in registry/{d.kind}/{unit}.md, whatever it is, and open a "
        "literature issue for each new source",
        "land it with the land-experiment skill",
    ]
