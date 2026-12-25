"""The ``climb-pool`` CLI command: the climb over every kind of strategy, from records (#3483)."""

from pathlib import Path
from typing import Any

import click

SINCE = "2016-01-01"  # the first day: three in four records start by then (#3483)
CAPS = (1.0, 2.0, 3.0, 5.0, 10.0)  # the caps on capital use that the maintainer asked to see


@click.command("climb-pool")
@click.argument("pool")
@click.option("--risk", type=float, default=0.10, show_default=True,
              help="The pool's risk target, its volatility a year.")  # fmt: skip
@click.option("--cap", "caps", type=float, multiple=True,
              help="A cap on capital use, one climb each. By default: 1, 2, 3, 5, 10.")  # fmt: skip
@click.option("--since", default=SINCE, show_default=True,
              help="The first day of the window, YYYY-MM-DD.")  # fmt: skip
@click.option("--reps", type=int, default=200, show_default=True,
              help="The bootstrap's draws.")  # fmt: skip
@click.option("--seed", type=int, default=0, show_default=True, help="The bootstrap's seed.")
@click.option("--regimes/--no-regimes", default=True, show_default=True,
              help="Offer each strategy gated by each regime of the registry.")  # fmt: skip
@click.option("--store", "root", type=click.Path(file_okay=False, path_type=Path), default=None,
              help="A store whose ledger records each candidate as a trial.")  # fmt: skip
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), default=None,
              help="A JSON file for every step of every climb.")  # fmt: skip
def command(pool: str, risk: float, caps: tuple[float, ...], since: str, reps: int,
            seed: int, regimes: bool, root: Path | None, out: Path | None) -> None:  # fmt: skip
    """Climb the shared pool's achievable return over every strategy's record, at each cap.

    Args:
        pool: The pool's name.
        risk: The risk target, a year.
        caps: The caps on capital use.
        since: The window's first day.
        reps: The bootstrap's draws.
        seed: The bootstrap's seed.
        regimes: Whether to offer the gated variants (#3484).
        root: The store for the trial ledger, or None to record no trial.
        out: The JSON file, or None.

    Raises:
        click.ClickException: No record has exposures, or none spans the window.
    """
    from datetime import UTC, datetime

    from open_familyoffice import units
    from open_familyoffice.backtests import BACKTESTS
    from open_familyoffice.pooling import climb_report, sleeves

    ids = [s for s in sorted(units.load().strategies) if not sleeves.is_control(s)]
    found, left = sleeves.load(BACKTESTS, ids)
    if not found:
        raise click.ClickException("no record has exposures: rerun the backtests (#3483)")
    cut = {s: sleeves.since(v, since) for s, v in found.items()}
    last = max(v.days[-1] for v in found.values())
    kept = {s: v for s, v in cut.items() if v is not None and sleeves.covers(v, since, last)}
    click.echo(f"{len(kept)} strategies over {since} to {last}; {len(found) - len(kept)} span "
               f"too little of it, {len(left)} have no exposures in their records")  # fmt: skip
    if not kept:
        raise click.ClickException(f"no record spans the window from {since}")
    days = sleeves.calendar(kept.values())
    gated = _gated(kept) if regimes else {}
    report = climb_report.run(pool, kept, days, risk, caps or CAPS, reps, seed, click.echo,
                              gated)  # fmt: skip
    if root is not None:
        climb_report.record(root, pool, report, datetime.now(UTC))
    if out is not None:
        out.write_text(climb_report.dumps(report))


def _gated(kept: dict[str, Any]) -> dict[str, Any]:
    """Each kept strategy gated by each regime, from the series in the local shared cache.

    Args:
        kept: Each strategy's sleeve, by its id.

    Returns:
        Each gated variant, by its id.
    """
    from open_familyoffice.pooling import regimes
    from open_familyoffice.store.pullcache import CACHE, shared_store

    store, found = shared_store(CACHE), regimes.read()
    series = {r.source: regimes.points(store.bars(r.source)) for r in found}
    gated = regimes.variants(kept, found, series)
    click.echo(f"{len(gated)} gated variants over {len(found)} regimes: "
               f"{', '.join(r.id for r in found)}")  # fmt: skip
    return gated
