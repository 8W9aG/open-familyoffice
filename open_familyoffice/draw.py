"""The draw: a seeded choice of the next unit to build or ticker to research (#610, #1706).

A draw has four stages, in the order the maintainer set on 2026-11-29:

1. **Kind:** a strategy, a portfolio or a research report, 10 to 1 to 2 (:data:`KIND_ODDS`,
   the maintainer's odds of 2026-12-03, #1706). With fewer than two strategies a portfolio
   can't be built, so the draw becomes a strategy, with a note. A research draw chooses one
   ticker (:func:`research.draws.choose`) and has no other stage. With no ticker missing or
   stale, it becomes a strategy, with a note.
2. **Mode:** explore a new idea, or revise a unit already built. Revise grows more likely as
   units of the kind grow, up to :data:`REVISE_CAP`. With nothing to revise in the drawn
   market and horizon, the draw explores, with a note.
3. **Market:** a market that trades (not ``economic``), weighted towards markets with few units.
   For a strategy, the weight is also multiplied by the market's need: a market with few
   strategies that can add a new source to the live portfolio needs more (``research/needs.py``,
   #4438). A portfolio adds no new source, so no need weighs its market.
4. **Horizon:** weighted the same way.

When no registered dataset can price the drawn market at the drawn horizon, that stage alone is
drawn again, and the draw records why. A portfolio's market must also have a strategy in it. Its
horizon must be one that a strategy in the market has (#1725). A market and horizon that a recent
draw holds weigh less, so agents spread out. The agent must accept the draw: drawing again for a
better one is cherry-picking. Each draw is a file of its own in the draw ledger (:data:`LEDGER`).
The claim commits it, so a draw that comes to nothing still counts. A shared file would make two
claims conflict (#1076).

A passive strategy tests no idea, so no draw revises, counts or suggests one (#3933).
"""

from __future__ import annotations

import json
import random
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from open_familyoffice.research import draws as research_draws
from open_familyoffice.research import needs as research_needs
from open_familyoffice.research import suggested_edges
from open_familyoffice.research.draws import RESEARCH as RESEARCH
from open_familyoffice.research.markets import markets_of, priced, strategy_horizons
from open_familyoffice.research.reports import Report
from open_familyoffice.sizing.passive import researched
from open_familyoffice.switching.regime import REGIME
from open_familyoffice.units import (
    ECONOMIC,
    HORIZONS,
    HOURLY,
    MARKETS,
    WEIGHTINGS,
    Registry,
)

LEDGER = Path("registry/draws")  # one file per draw, <id>.json, so no two draws touch one file
PREFIX = "draw-"  # the start of each draw's id, so its file is told from the needs' (#4438)
KIND_ODDS = (("strategies", 10), ("portfolios", 1), (RESEARCH, 2))  # 10:1:2 (#1706)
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
        mode: "explore" or "revise". Research draws explore missing reports and revise stale ones.
        market: The market drawn, or the researched ticker's.
        horizon: The horizon drawn, or empty for a research draw.
        unit: The unit to revise, or the ticker to research.
        notes: Each stage that changed, and why.
        redraws: Each stage drawn again, and why.
        suggestions: What an explore draw may use: datasets, tickers and graph edges, or
            strategies and a weighting for a portfolio.
        need: The live portfolio's need of the market, which weighed it (#4438), or None when
            no need did.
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
    need: float | None = None

    @property
    def branch(self) -> str:
        """The claim's branch.

        Returns:
            ``experiment/<id>``.
        """
        return f"experiment/{self.id}"


def _built(registry: Registry, kind: str) -> list[tuple[str, set[str], set[str]]]:
    """Each unit of a kind with its markets and horizons.

    Args:
        registry: The registry.
        kind: "strategies" or "portfolios".

    Returns:
        (id, markets, horizons) for each unit.
    """
    if kind == "strategies":
        return [(s.id, markets_of(registry, s), {s.horizon}) for s in researched(registry)]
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
    if d.kind == "portfolios" and len(researched(registry)) < 2:
        d.kind = "strategies"
        d.notes.append("kind: a portfolio needs two strategies to hold, so this is a strategy")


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
            held: set[tuple[str, str]],
            needs: research_needs.Needs | None = None) -> None:  # fmt: skip
    """Stage 3: the market, drawn again while no dataset prices it or no strategy is in it.

    Args:
        rng: The draw's random generator.
        registry: The registry.
        d: The draw so far, which this sets.
        built: The units of the kind, with their markets.
        held: The markets and horizons that recent draws hold.
        needs: What the live portfolio needs from each market, or None to leave it out.

    Raises:
        ValueError: No market can be drawn.
    """
    can = priced(registry)
    traded = {m for s in researched(registry) for m in markets_of(registry, s)}
    counts = Counter(m for _, markets, _ in built for m in markets)
    options = list(TRADED)
    while options:
        weights = _weights(options, counts, {m for m, _ in held})
        if needs is not None:
            weights = [w * needs.of(o) for o, w in zip(options, weights, strict=True)]
        market = rng.choices(options, weights)[0]
        why = ("no registered dataset prices it" if market not in can else
               "a portfolio needs a strategy in it" if d.kind == "portfolios"
               and market not in traded else None)  # fmt: skip
        if why is None:
            d.market = market
            d.need = None if needs is None else needs.of(market)
            return
        d.redraws.append(f"market {market}: {why}")
        options.remove(market)
    raise ValueError("no market can be drawn: no registered dataset prices one")


def _horizon(rng: random.Random, registry: Registry, d: Draw, built: Sequence[Any],
             held: set[tuple[str, str]]) -> None:  # fmt: skip
    """Stage 4: the horizon, drawn again while no unit of the kind can have it in the market.

    A strategy needs a dataset that prices the market at the horizon. A portfolio has no horizon
    of its own, only its members' (``schedule.finest``), so it needs a strategy in the market at
    the horizon (#1725).

    Some markets have no ticker with an hourly source (``Ticker.hourly``). An hourly draw in one
    gets a note: its backtest has only about two years of Yahoo's hourly bars (#1360).

    Args:
        rng: The draw's random generator.
        registry: The registry.
        d: The draw so far, which this sets.
        built: The units of the kind, with their horizons.
        held: The markets and horizons that recent draws hold.
    """
    if d.kind == "portfolios":
        can = strategy_horizons(registry, d.market)
        why = f"a portfolio needs a strategy in {d.market} at it"
    else:
        can = priced(registry)[d.market]
        why = f"no registered dataset prices {d.market} at it"
    counts = Counter(h for _, _, horizons in built for h in horizons)
    options = list(HORIZONS)
    while True:  # the market stage leaves at least one horizon in can, so this ends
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
        d.redraws.append(f"horizon {horizon}: {why}")
        options.remove(horizon)


def _suggest(rng: random.Random, registry: Registry, d: Draw, built: Sequence[Any],
             reports: Mapping[str, Report] | None = None,
             edges: Mapping[str, Any] | None = None) -> None:  # fmt: skip
    """What the draw may build on: the unit to revise, or what to explore with.

    Args:
        rng: The draw's random generator.
        registry: The registry.
        d: The draw so far, which this sets.
        built: The units of the kind, with their markets and horizons.
        reports: Ticker research reports, whose section 8 ideas feed explore suggestions.
        edges: The candidate graph edges (:func:`research.suggested_edges.load`).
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
        d.suggestions = _ingredients(rng, registry, d, reports or {}, edges or {})


def _ingredients(rng: random.Random, registry: Registry, d: Draw,
                 reports: Mapping[str, Report] | None = None,
                 edges: Mapping[str, Any] | None = None) -> dict[str, list[str]]:  # fmt: skip
    """An explore strategy's datasets and tickers, the least used first.

    Args:
        rng: The draw's random generator, which breaks ties.
        registry: The registry.
        d: The draw, with its market and horizon.
        reports: Ticker research reports, whose ideas on ``d.market`` are added if present.
        edges: The candidate graph edges (:func:`research.suggested_edges.load`).

    Returns:
        The tickers and datasets that price the market at the horizon, plus signal datasets
        (:data:`SUGGESTIONS` of each). Adds ``ideas`` when any report on the market lists them,
        and ``edges``, the least used target first, when any candidate graph edge predicts one
        of the tickers (:func:`research.suggested_edges.onto`).
    """
    level = HORIZONS.index(d.horizon)
    usage = Counter(t for s in researched(registry) for t in s.tickers)
    tickers, datasets, keys = list[str](), set[str](), dict[str, str]()
    for t in registry.tickers.values():
        fine = [
            s.dataset
            for s in t.sources
            if max(map(HORIZONS.index, registry.datasets[s.dataset].frequencies)) >= level
        ]
        if t.market == d.market and t.tradable and fine:
            tickers.append(t.id)
            datasets.update(fine)
            keys |= {f"{s.dataset}/{s.symbol}": t.id for s in t.sources}
    read = Counter({ds.id: len(ds.strategies) for ds in registry.datasets.values()})
    signals = set(registry.datasets) - datasets
    out = {"tickers": _least(rng, tickers, usage), "datasets": _least(rng, datasets, read),
           "signals": _least(rng, signals, read)}  # fmt: skip
    found_ideas = research_draws.market_ideas(registry, d.market, reports or {}, SUGGESTIONS)
    if found_ideas:
        out["ideas"] = found_ideas
    lines = suggested_edges.onto(edges or {}, keys)  # each line to its ticker (#2456)
    found_edges = _least(rng, lines, Counter({line: usage[t] for line, t in lines.items()}))
    if found_edges:
        out["edges"] = found_edges
    return out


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

    Any weighting but a regime can be drawn. A portfolio of betting or contract sleeves can
    draw the shared pool too, which weighs sleeves by their runs (#3482, #1747).

    Args:
        rng: The draw's random generator.
        registry: The registry.
        d: The draw, with its market.

    Returns:
        The strategies and the weighting.
    """
    ids = sorted(s.id for s in researched(registry))
    inside = [s for s in ids if d.market in markets_of(registry, registry.strategies[s])]
    first = rng.choice(inside)
    rest = [s for s in ids if s != first]
    held = [first, *rng.sample(rest, rng.randint(1, min(5, len(rest))))]
    # A regime needs a condition that the draw can't write, so the draw never gives it (#3126).
    rules = [w for w in WEIGHTINGS if w != REGIME]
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
             for p in folder.glob(f"{PREFIX}*.json")]  # fmt: skip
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
    return research_draws.held_tickers(drawn, now, CLAIM_DAYS)


def draw(registry: Registry, seed: int, now: datetime,
         recent: set[tuple[str, str]] | None = None,
         reports: Mapping[str, Report] | None = None,
         taken: set[str] | None = None,
         edges: Mapping[str, Any] | None = None,
         needs: research_needs.Needs | None = None) -> Draw:  # fmt: skip
    """One draw, in its four stages, and what it suggests.

    Args:
        registry: The registry.
        seed: The seed, which reproduces the draw.
        now: When it is drawn.
        recent: The markets and horizons that recent draws hold (:func:`held`).
        reports: The tickers' research reports (:func:`research.reports.load`).
        taken: The tickers that recent research draws hold (:func:`held_tickers`).
        edges: The candidate graph edges (:func:`research.suggested_edges.load`), or None.
        needs: What the live portfolio needs from each market (:func:`research.needs.read`),
            or None.

    Returns:
        The draw.
    """
    rng = random.Random(seed)
    d = Draw(f"{PREFIX}{now:%m%d%H%M%S}", now.isoformat(), seed, "strategies")
    _kind(rng, registry, d)
    if d.kind == RESEARCH:
        picked = research_draws.choose(rng, registry, now, reports or {}, taken or set(),
                                       CLAIMED_WEIGHT)  # fmt: skip
        if picked is not None:
            d.unit, d.mode, d.market = picked
            return d
        d.kind = "strategies"
        d.notes.append("kind: every ticker has a research report of this quarter, so this "
                       "is a strategy")  # fmt: skip
    built = _built(registry, d.kind)
    _mode(rng, built, d)
    needed, note = (research_needs.usable(needs, registry, now) if d.kind == "strategies"
                    else (None, ""))  # fmt: skip
    if note:
        d.notes.append(note)
    _market(rng, registry, d, built, recent or set(), needed)
    _horizon(rng, registry, d, built, recent or set())
    _suggest(rng, registry, d, built, reports, edges)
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


def steps(d: Draw) -> list[str]:
    """The draw's steps, each an exact command or file, with its id and branch filled in.

    Args:
        d: The draw.

    Returns:
        The steps, in order.
    """
    ledger_file = path_of(LEDGER, d)
    if d.kind == RESEARCH:
        return research_draws.steps(d.id, d.branch, ledger_file, d.mode, d.unit or "")
    return research_draws.unit_steps(d.id, d.branch, ledger_file, d.kind, d.unit, d.suggestions)
