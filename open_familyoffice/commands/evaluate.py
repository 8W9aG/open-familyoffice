"""The ``evaluate`` CLI command (#87)."""

from pathlib import Path

import click


@click.command("evaluate")
@click.argument("strategy")
@click.option(
    "--store",
    "root",
    required=True,
    type=click.Path(file_okay=False, path_type=Path),
    help="The store's root: the Volume's mount, or a local folder.",
)
@click.option(
    "--venue",
    default="ibkr-us-stocks",
    show_default=True,
    help="The cost model's venue, a key of costs.VENUES.",
)
@click.option("--regime", default="uk", show_default=True, help="The tax regime's code.")
@click.option("--registry", "registry_root", type=click.Path(file_okay=False, path_type=Path),
              default=None, help="The registry's folder, by default the repository's.")  # fmt: skip
def command(strategy: str, root: Path, venue: str, regime: str,
            registry_root: Path | None) -> None:  # fmt: skip
    """Put a strategy through the harness, print its verdict and record it (#87).

    Args:
        strategy: The strategy's id.
        root: The store's root.
        venue: The cost model's venue.
        regime: The tax regime.
        registry_root: The registry's folder, or None for the repository's.

    Raises:
        click.ClickException: The strategy isn't in the registry, or has no code.
    """
    from datetime import UTC, datetime

    from open_familyoffice import units
    from open_familyoffice.autoeval import evaluate_one
    from open_familyoffice.store.store import Store

    registry = units.load(registry_root) if registry_root else units.load()
    unit = registry.strategies.get(strategy)
    if unit is None:
        raise click.ClickException(f"no strategy {strategy!r} in the registry")
    try:
        result = evaluate_one(registry, Store(root), unit, datetime.now(UTC), venue, regime)
    except ValueError as error:
        raise click.ClickException(str(error)) from error
    click.echo(f"{strategy}: {result.verdict}")
    for check in result.checks:
        click.echo(f"  {'pass' if check.passed else 'fail'}  {check.name}: {check.reason}")
