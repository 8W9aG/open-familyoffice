"""Run the experiments of the paper on OpenSkill ratings of trader skill (#3709).

Each part writes its own lines to ``papers/openskill-trader-skill/results.jsonl``, and keeps
the lines of the other parts:

    uv run python scripts/skill_rating_study.py simulation
    uv run python scripts/skill_rating_study.py polymarket
    uv run python scripts/skill_rating_study.py fund
    uv run python scripts/skill_rating_study.py football
    uv run python scripts/skill_rating_study.py "neutral simulation"
    uv run python scripts/skill_rating_study.py neutral

- ``simulation``: the checks on simulated traders (:mod:`skill_rating_simulation`).
- ``polymarket``: the wallets of ``papers/polymarket-wallet-wide-ranking``
  (:mod:`skill_rating_polymarket`). Copy the six series from the Volume first, as that paper's
  *Reproduce* appendix says.
- ``fund``: the 13F filers of ``papers/fund-copy`` (:mod:`skill_rating_fund`), from the shared
  store of ``scripts/backtest.py``.
- ``football``: the five divisions of ``football-pi-ratings`` (:mod:`skill_rating_football`),
  from the staged football-data matches.
- ``neutral simulation``: the second design's checks on simulated traders (#3761).
- ``neutral``: the second design on the same Polymarket wallets
  (:mod:`skill_rating_neutral_polymarket`, #3761).

No run here is a strategy, so none is a trial of the harness. The paper counts each ranking as
a diagnostic.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import skill_rating_simulation as ss  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SLUG = "openskill-trader-skill"
OUT = ROOT / "papers" / SLUG / "results.jsonl"
SEED = 3709  # the seed of the simulation
PRICES = (0.1, 0.5, 0.9)  # the prices of the traders with no skill
LENGTHS = (5, 25, 100)  # the record lengths of the planted skill
TRADERS = 1000  # the simulated traders of each price, and of each planted run
GAMES = 25  # the games of a trader with no skill: the earlier papers' least record
WIDE = ROOT / "papers" / "polymarket-wallet-wide-ranking" / "results.jsonl"
# The published rankings that the t-statistic rankings here must match.
PUBLISHED = {"t-statistic, same wallets": "wider, same wallets",
             "t-statistic, every wallet": "wider, every wallet"}  # fmt: skip


def simulation() -> list[dict[str, Any]]:
    """The lines of the simulation.

    Returns:
        The no-skill rows by price, and the planted-skill rows by record length.
    """
    out = [{"part": "simulation", "experiment": "no skill", **r}
           for r in ss.no_skill(SEED, TRADERS, GAMES, PRICES)]  # fmt: skip
    for n in LENGTHS:
        out += [{"part": "simulation", "experiment": "planted", **r}
                for r in ss.planted(SEED + n, TRADERS, n)]  # fmt: skip
    return out


def check_published(lines: list[dict[str, Any]], published: list[dict[str, Any]],
                    pairs: dict[str, str] | None = None) -> None:  # fmt: skip
    """Stop unless the t-statistic deciles are those of the wide-ranking paper.

    Args:
        lines: The Polymarket lines.
        published: The wide-ranking paper's lines.
        pairs: Each ranking here, with the published ranking that it must match. The default
            is :data:`PUBLISHED`.

    Raises:
        SystemExit: A decile's mean differs by more than ``1e-6``.
    """
    for mine, theirs in (PUBLISHED if pairs is None else pairs).items():
        got = next(x["rows"] for x in lines
                   if x.get("experiment") == "deciles" and x["ranking"] == mine)  # fmt: skip
        was = next(x["rows"] for x in published
                   if x.get("experiment") == "deciles" and x["ranking"] == theirs)  # fmt: skip
        for a, b in zip(got, was, strict=True):
            if abs(a["mean"] - b["mean"]) > 1e-6:
                raise SystemExit(f"{mine}, decile {a['decile']}: {a['mean']} is not {b['mean']}")


def polymarket_inputs() -> tuple[Any, Any, Any, Any]:  # pragma: no cover (reads the store)
    """The contracts, the cut-offs and the fees of the Polymarket parts.

    The run time and the cut-offs are those of the wide-ranking paper, so that its
    t-statistic deciles can be checked again here.

    Returns:
        The daily Bitcoin contracts, the other series' contracts, the cut-offs, and the fee
        of one share.
    """
    from datetime import datetime

    import wallet_copy_measures as wm
    import wallet_copy_study as study
    import wallet_rank_wide_study as wide

    from open_familyoffice import units
    from open_familyoffice.betting import event_replay as er
    from open_familyoffice.data.markets.polymarket_wallets import DATASET
    from open_familyoffice.store.store import Store
    from open_familyoffice.units import Source

    print("loading the contracts", flush=True)
    # Match the wide-ranking paper's run time so the t-statistic deciles reproduce exactly.
    registry = units.load()
    unit = registry.strategies[study.FAMILY]
    store = Store(study.STAGING)
    run = json.loads((ROOT / "backtests" / f"{study.FAMILY}.json").read_text())["run"]
    at = datetime.fromisoformat(run)
    contracts = er.load(store, er.series_of(registry, unit), at, er.venues_of(registry, [unit]))
    others = er.load(store, [Source(DATASET, s) for s in wide.WIDE], at)
    # Space cut-offs every 30 days from the first to the last settled Bitcoin market.
    markets = wm.settled_markets(contracts)
    first, last = markets[0].settled, markets[-1].settled
    cutoffs = [first + study.STEP * k for k in range(1, (last - first) // study.STEP + 1)]
    return contracts, others, cutoffs, study.fee_of


def published() -> list[dict[str, Any]]:
    """The wide-ranking paper's lines.

    Returns:
        The lines.
    """
    return [json.loads(x) for x in WIDE.read_text().splitlines()]


def polymarket() -> list[dict[str, Any]]:  # pragma: no cover (reads the local store)
    """The lines of the Polymarket part.

    Returns:
        The lines.
    """
    import skill_rating_polymarket as sp

    contracts, others, cutoffs, fee_of = polymarket_inputs()
    print("rating the wallets", flush=True)
    lines = sp.lines(contracts, others, cutoffs, fee_of)
    check_published(lines, published())
    return lines


FUND = ROOT / "papers" / "fund-copy" / "results.jsonl"


def check_fund(lines: list[dict[str, Any]], published: list[dict[str, Any]]) -> None:
    """Stop unless the events are those of the fund-copy paper.

    The closes in the shared store have been pulled again since that paper's run, so its
    spreads move a little. The events, which come from the filings, must not (#3709).

    Args:
        lines: The 13F lines.
        published: The fund-copy paper's lines.

    Raises:
        SystemExit: The count of events or filers differs.
    """
    was = next(x for x in published if x.get("experiment") == "sample")
    got = next(x for x in lines if x.get("experiment") == "sample")
    if (got["events"], got["filers"]) != (was["events"], was["filers"]):
        raise SystemExit(
            f"{got['events']} events of {got['filers']} filers are not the paper's "
            f"{was['events']} of {was['filers']}"
        )


def fund() -> list[dict[str, Any]]:  # pragma: no cover (reads the local store)
    """The lines of the 13F part.

    Returns:
        The lines.
    """
    import fund_copy_measures as fm
    import fund_copy_study as fs
    import skill_rating_fund as sf

    from open_familyoffice import units

    registry = units.load()
    unit = registry.strategies[fs.FAMILY]
    p = dict(unit.parameters)
    stocks, closes_by = fs.read_stocks(registry, unit)
    print("working out the events", flush=True)
    found = fm.events(stocks, int(p["hold"]), int(p["least"]), float(p["share"]))
    rows = fs.rows_of(found, closes_by)
    print(f"rating {len(rows)} events", flush=True)
    dates = {t: d for t, (d, _) in closes_by.items()}
    lines = sf.lines(rows, dates, p, fs.EXCESS)
    check_fund(lines, [json.loads(x) for x in FUND.read_text().splitlines()])
    return lines


NEUTRAL_SEED = 3761  # the seed of the second design's simulation
EVENTS = 25  # the events of each simulated trader in each half of the calibration test
EVENT_SIZE = 4  # the games of an event: the four daily crypto markets of one day
RHOS = (0.0, 0.8)  # the correlations of an event's results in the calibration test
SKILL_SD = 0.3  # the sd of simulated skill, in log-odds


def neutral_simulation() -> list[dict[str, Any]]:
    """The lines of the second design's simulation (#3761).

    Returns:
        The no-skill rows by price and record length, the planted-skill rows by record length,
        and the calibration rows by variant and correlation.
    """
    out = []
    for n in (GAMES, 100):
        out += [{"part": "neutral simulation", "experiment": "no skill", **r}
                for r in ss.neutral_no_skill(NEUTRAL_SEED + n, TRADERS, n, PRICES)]  # fmt: skip
    for n in LENGTHS:
        out += [{"part": "neutral simulation", "experiment": "planted", **r}
                for r in ss.neutral_planted(SEED + n, TRADERS, n)]  # fmt: skip
    for rho in RHOS:
        out += [{"part": "neutral simulation", "experiment": "calibration", **r}
                for r in ss.calibration_sim(NEUTRAL_SEED, TRADERS, EVENTS, EVENT_SIZE, rho,
                                            SKILL_SD)]  # fmt: skip
    return out


def neutral() -> list[dict[str, Any]]:  # pragma: no cover (reads the local store)
    """The lines of the second design's Polymarket test (#3761).

    Returns:
        The lines.
    """
    import skill_rating_neutral_polymarket as sn

    contracts, others, cutoffs, fee_of = polymarket_inputs()
    print("rating the wallets", flush=True)
    lines = sn.lines(contracts, others, cutoffs, fee_of)
    check_published(lines, published(), {sn.T_SAME: PUBLISHED["t-statistic, same wallets"]})
    return lines


MATCHES = Path.home() / ".cache" / "open-familyoffice" / "volume-staging" / "football-data"


def football() -> list[dict[str, Any]]:  # pragma: no cover (reads the local store)
    """The lines of the football part.

    Returns:
        The lines.
    """
    from datetime import datetime

    import skill_rating_football as sb

    from open_familyoffice.betting import betting

    run = json.loads((ROOT / "backtests" / "football-pi-ratings.json").read_text())["run"]
    matches = betting.load_matches(MATCHES, sb.DIVISIONS, datetime.fromisoformat(run))
    print(f"rating {len(matches)} matches", flush=True)
    return sb.lines(sb.forecasts(matches))


def write(part: str, lines: list[dict[str, Any]]) -> None:
    """Replace one part's lines in the results, and keep the others.

    Args:
        part: The part.
        lines: Its new lines.
    """
    import fcntl

    OUT.parent.mkdir(parents=True, exist_ok=True)
    (ROOT / "logs").mkdir(exist_ok=True)
    with (ROOT / "logs" / "skill-rating.lock").open("w") as lock:  # parts may run at once
        fcntl.flock(lock, fcntl.LOCK_EX)
        old = [json.loads(x) for x in OUT.read_text().splitlines()] if OUT.exists() else []
        keep = [x for x in old if x.get("part") != part]
        OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in [*keep, *lines]))
    print(f"wrote {len(lines)} {part} lines to {OUT.relative_to(ROOT)}")


def main(argv: list[str]) -> None:  # pragma: no cover (reads the local stores)
    """Run the named parts.

    Args:
        argv: The parts.
    """
    parts = {
        "simulation": simulation,
        "polymarket": polymarket,
        "fund": fund,
        "football": football,
        "neutral simulation": neutral_simulation,
        "neutral": neutral,
    }
    for part in argv or list(parts):
        write(part, parts[part]())


if __name__ == "__main__":
    main(sys.argv[1:])
