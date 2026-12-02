"""The ``evaluate-portfolio`` CLI command (#299)."""

from pathlib import Path

import click


@click.command("evaluate-portfolio")
@click.argument("portfolio")
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
@click.option("--venue", default="ibkr-us-stocks", show_default=True,
              help="The cost model's venue, a key of costs.VENUES.")  # fmt: skip
@click.option("--regime", default="uk", show_default=True, help="The tax regime's code.")
@click.option("--registry", "registry_root", type=click.Path(file_okay=False, path_type=Path),
              default=None, help="The registry's folder, by default the repository's.")  # fmt: skip
def command(portfolio: str, root: Path, venue: str, regime: str,
            registry_root: Path | None) -> None:  # fmt: skip
    """Put a portfolio of strategies through the harness, print its verdict and record it.

    Args:
        portfolio: The portfolio's id.
        root: The store's root.
        venue: The cost model's venue.
        regime: The tax regime.
        registry_root: The registry's folder, or None for the repository's.

    Raises:
        click.ClickException: The portfolio isn't in the registry, or a strategy has no code.
    """
    from datetime import UTC, datetime

    from open_familyoffice import units
    from open_familyoffice.costs import VENUES
    from open_familyoffice.harness import Settings
    from open_familyoffice.portfolios import evaluate_portfolio
    from open_familyoffice.store import Store
    from open_familyoffice.strategies import records as stored
    from open_familyoffice.strategies import targets_for

    registry = units.load(registry_root) if registry_root else units.load()
    unit = registry.portfolios.get(portfolio)
    if unit is None:
        raise click.ClickException(f"no portfolio {portfolio!r} in the registry")
    held = [registry.strategies[h.strategy] for h in unit.holdings]
    codes = {s.id: targets_for(s) for s in held}
    missing = sorted(sid for sid, code in codes.items() if code is None)
    if missing:
        raise click.ClickException(f"no rule, and no code in strategies/, for {', '.join(missing)}")
    store = Store(root)
    try:
        records = stored(registry, store, held)
    except ValueError as error:
        raise click.ClickException(str(error)) from error
    result = evaluate_portfolio(registry, records, unit, codes, datetime.now(UTC),  # type: ignore[arg-type]
                                Settings(VENUES[venue], regime, graphs=store.graph))  # fmt: skip
    store.evaluate(result)
    click.echo(f"{portfolio}: {result.verdict}")
    for check in result.checks:
        click.echo(f"  {'pass' if check.passed else 'fail'}  {check.name}: {check.reason}")
