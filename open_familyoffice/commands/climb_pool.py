"""The ``climb-pool`` CLI command: the climb over every kind of strategy, from records (#3483)."""

from pathlib import Path

import click

CAPS = (1.0, 2.0, 3.0, 5.0, 10.0)  # the caps on capital use that the maintainer asked to see


@click.command("climb-pool")
@click.argument("pool")
@click.option("--risk", type=float, default=0.10, show_default=True,
              help="The pool's risk target, its volatility a year.")  # fmt: skip
@click.option("--cap", "caps", type=float, multiple=True,
              help="A cap on capital use, one climb each. By default 1, 2, 3, 5 and 10.")  # fmt: skip
@click.option("--since", default=None, help="The first day of the calendar, YYYY-MM-DD.")
@click.option("--reps", type=int, default=200, show_default=True,
              help="The bootstrap's draws.")  # fmt: skip
@click.option("--seed", type=int, default=0, show_default=True, help="The bootstrap's seed.")
@click.option("--store", "root", type=click.Path(file_okay=False, path_type=Path), default=None,
              help="A store whose ledger records each candidate as a trial.")  # fmt: skip
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), default=None,
              help="A JSON file for every step of every climb.")  # fmt: skip
def command(pool: str, risk: float, caps: tuple[float, ...], since: str | None, reps: int,
            seed: int, root: Path | None, out: Path | None) -> None:  # fmt: skip
    """Climb the shared pool's achievable return over every strategy's record, at each cap.

    Args:
        pool: The pool's name.
        risk: The risk target, a year.
        caps: The caps on capital use.
        since: The calendar's first day, or None for every day.
        reps: The bootstrap's draws.
        seed: The bootstrap's seed.
        root: The store for the trial ledger, or None to record no trial.
        out: The JSON file, or None.

    Raises:
        click.ClickException: No record has exposures.
    """
    from datetime import UTC, datetime

    from open_familyoffice import units
    from open_familyoffice.backtests import BACKTESTS
    from open_familyoffice.pooling import climb_report, sleeves

    found, left = sleeves.load(BACKTESTS, sorted(units.load().strategies))
    if since is not None:
        cut = {s: sleeves.since(v, since) for s, v in found.items()}
        found = {s: v for s, v in cut.items() if v is not None}
    if not found:
        raise click.ClickException("no record has exposures: rerun the backtests (#3483)")
    click.echo(f"{len(found)} strategies, {len(left)} without exposures in their records")
    days = sleeves.calendar(found.values())
    report = climb_report.run(pool, found, days, risk, caps or CAPS, reps, seed, click.echo)
    if root is not None:
        climb_report.record(root, pool, report, datetime.now(UTC))
    if out is not None:
        out.write_text(climb_report.dumps(report))
