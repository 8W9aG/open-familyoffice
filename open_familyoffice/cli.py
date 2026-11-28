"""The project's command line: ``open-familyoffice``, with labinacan's site commands.

The deploy workflow runs ``open-familyoffice deploy`` to sync the built site to Cloudflare R2, and
``open-familyoffice social`` to post new papers. Both come from ``labinacan.cli.site_commands``.
Add the project's own commands to :func:`main`.
"""

from pathlib import Path

import click
from labinacan.cli import site_commands
from labinacan.config import env, site_url


@click.group()
def main() -> None:
    """Open Family Office: the site's deploy and social commands."""


for _command in site_commands(env("SITE_URL"), site_url):
    main.add_command(_command)


@main.command("import-optionsdx")
@click.argument("folder", type=click.Path(file_okay=False, path_type=Path))
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
def import_optionsdx(folder: Path, root: Path) -> None:
    """Record optionsDX's downloaded files into a private store (#240).

    Args:
        folder: The folder of downloaded files.
        root: The store's root.
    """
    from open_familyoffice.optionsdx import import_folder
    from open_familyoffice.store import Store

    new, revised = import_folder(Store(root), folder)
    click.echo(f"{new} new and {revised} revised values")


@main.command("evaluate")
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
def evaluate_command(strategy: str, root: Path, venue: str, regime: str,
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
    from open_familyoffice.cash import RISK_FREE
    from open_familyoffice.costs import VENUES
    from open_familyoffice.harness import Settings, evaluate
    from open_familyoffice.store import Store
    from open_familyoffice.strategies import implementation

    registry = units.load(registry_root) if registry_root else units.load()
    unit = registry.strategies.get(strategy)
    if unit is None:
        raise click.ClickException(f"no strategy {strategy!r} in the registry")
    code = implementation(strategy)
    if code is None:
        raise click.ClickException(f"{strategy} has no code in open_familyoffice/strategies")
    store = Store(root)
    sources = [*(registry.tickers[t].sources[0] for t in unit.tickers), *unit.datasets, RISK_FREE]
    records = {source: store.records(source) for source in sources}
    result = evaluate(registry, records, unit, code, datetime.now(UTC),
                      Settings(VENUES[venue], regime))  # fmt: skip
    store.evaluate(result)
    click.echo(f"{strategy}: {result.verdict}")
    for check in result.checks:
        click.echo(f"  {'pass' if check.passed else 'fail'}  {check.name}: {check.reason}")


@main.command("evaluate-portfolio")
@click.argument("portfolio")
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
@click.option("--venue", default="ibkr-us-stocks", show_default=True,
              help="The cost model's venue, a key of costs.VENUES.")  # fmt: skip
@click.option("--regime", default="uk", show_default=True, help="The tax regime's code.")
@click.option("--registry", "registry_root", type=click.Path(file_okay=False, path_type=Path),
              default=None, help="The registry's folder, by default the repository's.")  # fmt: skip
def evaluate_portfolio_command(portfolio: str, root: Path, venue: str, regime: str,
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
    from open_familyoffice.cash import RISK_FREE
    from open_familyoffice.costs import VENUES
    from open_familyoffice.harness import Settings
    from open_familyoffice.portfolios import evaluate_portfolio
    from open_familyoffice.store import Store
    from open_familyoffice.strategies import implementation

    registry = units.load(registry_root) if registry_root else units.load()
    unit = registry.portfolios.get(portfolio)
    if unit is None:
        raise click.ClickException(f"no portfolio {portfolio!r} in the registry")
    held = [registry.strategies[h.strategy] for h in unit.holdings]
    codes = {s.id: implementation(s.id) for s in held}
    missing = sorted(sid for sid, code in codes.items() if code is None)
    if missing:
        raise click.ClickException(
            f"no code in open_familyoffice/strategies for {', '.join(missing)}"
        )
    store = Store(root)
    sources = {src for s in held for src in (*(registry.tickers[t].sources[0] for t in s.tickers),
                                             *s.datasets)} | {RISK_FREE}  # fmt: skip
    records = {source: store.records(source) for source in sources}
    result = evaluate_portfolio(registry, records, unit, codes, datetime.now(UTC),  # type: ignore[arg-type]
                                Settings(VENUES[venue], regime))  # fmt: skip
    store.evaluate(result)
    click.echo(f"{portfolio}: {result.verdict}")
    for check in result.checks:
        click.echo(f"  {'pass' if check.passed else 'fail'}  {check.name}: {check.reason}")
