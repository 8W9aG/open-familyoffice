"""The ``climb`` CLI command (#598)."""

from pathlib import Path

import click


@click.command("climb")
@click.argument("pool")
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
@click.option("--risk", type=float, required=True,
              help="The pool's risk target, per period, which the maintainer sets.")  # fmt: skip
@click.option("--cap", type=float, required=True,
              help="The pool's cap on capital use. The maintainer sets it (#596).")  # fmt: skip
@click.option("--start", multiple=True, help="A strategy in the pool at the start.")
@click.option("--venue", default="ibkr-us-stocks", show_default=True,
              help="The cost model's venue, a key of costs.VENUES.")  # fmt: skip
@click.option("--regime", default="uk", show_default=True, help="The tax regime's code.")
@click.option("--registry", "registry_root", type=click.Path(file_okay=False, path_type=Path),
              default=None, help="The registry's folder, by default the repository's.")  # fmt: skip
def command(pool: str, root: Path, risk: float, cap: float, start: tuple[str, ...],
            venue: str, regime: str, registry_root: Path | None) -> None:  # fmt: skip
    """Climb the pool score over every strategy with code, whatever its label (#598).

    It records each candidate at each step as a trial of the pool, and the climb itself,
    then prints each step.

    Args:
        pool: The pool's name.
        root: The store's root.
        risk: The risk target, per period.
        cap: The cap on capital use.
        start: The pool's members at the start.
        venue: The cost model's venue.
        regime: The tax regime.
        registry_root: The registry's folder, or None for the repository's.

    Raises:
        click.ClickException: No strategy has code, or a start member is not one of them.
    """
    from datetime import UTC, datetime

    from open_familyoffice import climb, units
    from open_familyoffice.costs.costs import VENUES
    from open_familyoffice.evaluation import pool_score
    from open_familyoffice.evaluation.harness import Settings
    from open_familyoffice.evaluation.trials import Ledger
    from open_familyoffice.strategies import implementation
    from open_familyoffice.strategies import records as stored

    registry = units.load(registry_root) if registry_root else units.load()
    codes = {s: implementation(s) for s in sorted(registry.strategies)}
    ready = {s: code for s, code in codes.items() if code is not None}
    if not ready:
        raise click.ClickException("no strategy has code in open_familyoffice/strategies")
    unknown = sorted(set(start) - set(ready))
    if unknown:
        raise click.ClickException(f"the start pool isn't among them: {', '.join(unknown)}")
    store = climb.Climbs(root)
    held = [registry.strategies[s] for s in ready]
    try:
        records = stored(registry, store, held)
    except ValueError as error:
        raise click.ClickException(str(error)) from error
    now = datetime.now(UTC)
    runs = climb.alone_runs(registry, records, list(ready), ready, now,
                            Settings(VENUES[venue], regime))  # fmt: skip
    result, steps = climb.run(climb.members(runs), pool, now, risk, cap,
                              climb.labels(store, list(ready), registry), start)  # fmt: skip
    pool_score.record(Ledger(root), pool, steps, now)
    store.save(result)
    for s in sorted(set(codes) - set(ready)):
        click.echo(f"skipped {s}: no code")
    for e in result.entries:
        mark = "joins" if e.chosen else "     "
        click.echo(f"step {e.step}  {mark}  {e.strategy} ({e.label}): {e.score:.6f}")
    click.echo(f"{pool}: {', '.join(result.members) or 'no member'}")
