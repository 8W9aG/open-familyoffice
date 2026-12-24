"""The ``evaluate-portfolio`` CLI command (#299)."""

from pathlib import Path
from typing import Any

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
    from open_familyoffice import units
    from open_familyoffice.betting.betting_portfolios import MIXED, PRICES, held_kind
    from open_familyoffice.costs.costs import VENUES
    from open_familyoffice.evaluation.harness import Settings
    from open_familyoffice.store import Store

    registry = units.load(registry_root) if registry_root else units.load()
    unit = registry.portfolios.get(portfolio)
    if unit is None:
        raise click.ClickException(f"no portfolio {portfolio!r} in the registry")
    store = Store(root)
    # A betting or contract strategy has no prices, so a portfolio of them is replayed on
    # match tables or on contracts. A portfolio of mixed kinds holds each run as a sleeve.
    kind = held_kind(registry, unit)
    if kind == PRICES:
        result = _prices(registry, unit, store, Settings(VENUES[venue], regime, graphs=store.graph))
    elif kind == MIXED:
        result = _mixed(registry, unit, store, Settings(VENUES[venue], regime))
    else:
        result = _replayed(registry, unit, store, kind, regime)
    store.evaluate(result)
    click.echo(f"{portfolio}: {result.verdict}")
    for check in result.checks:
        click.echo(f"  {'pass' if check.passed else 'fail'}  {check.name}: {check.reason}")


def _prices(registry: Any, unit: Any, store: Any, settings: Any) -> Any:
    """Evaluate a portfolio of price strategies with :func:`portfolios.evaluate_portfolio`.

    Args:
        registry: The registry.
        unit: The portfolio.
        store: The store.
        settings: The venue, the tax regime and the graphs.

    Returns:
        The evaluation.

    Raises:
        click.ClickException: A strategy has no code, or its series can't be read.
    """
    from datetime import UTC, datetime

    from open_familyoffice.portfolios import evaluate_portfolio
    from open_familyoffice.strategies import records as stored
    from open_familyoffice.strategies import targets_for

    held = [registry.strategies[h.strategy] for h in unit.holdings]
    codes = {s.id: targets_for(s) for s in held}
    missing = sorted(sid for sid, code in codes.items() if code is None)
    if missing:
        raise click.ClickException(f"no rule, and no code in strategies/, for {', '.join(missing)}")
    try:
        records = stored(registry, store, held)
    except ValueError as error:
        raise click.ClickException(str(error)) from error
    return evaluate_portfolio(registry, records, unit, codes, datetime.now(UTC), settings)  # type: ignore[arg-type]


def _replayed(registry: Any, unit: Any, store: Any, kind: str, regime: str = "uk") -> Any:
    """Evaluate a portfolio of betting (#1529) or contract strategies, which are replayed.

    Args:
        registry: The registry.
        unit: The portfolio.
        store: The store, with the match tables or the contracts' series, and the bill rate.
        kind: ``betting_portfolios.BETS`` or ``betting_portfolios.CONTRACTS``.
        regime: The tax regime's code, for contract portfolios (#2916).

    Returns:
        The evaluation.

    Raises:
        click.ClickException: A strategy has no ``step`` function, or the store has no matches
            or no bars of a series.
    """
    from datetime import UTC, datetime

    from open_familyoffice.betting import betting_portfolios as bp

    now = datetime.now(UTC)
    try:
        if kind == bp.BETS:
            return bp.evaluate_bets(registry, unit, store, now)
        return bp.evaluate_contracts(registry, unit, store, now, regime=regime)
    except ValueError as error:
        raise click.ClickException(str(error)) from error


def _mixed(registry: Any, unit: Any, store: Any, settings: Any) -> Any:
    """Evaluate a portfolio of two or more kinds of strategy as sleeves (#1709).

    Args:
        registry: The registry.
        unit: The portfolio.
        store: The store, with the members' match tables, contracts and price series.
        settings: The venue and the tax regime of the price sleeves.

    Returns:
        The evaluation.

    Raises:
        click.ClickException: A strategy has no code or no ``step`` function, or the store
            lacks a member's data.
    """
    from datetime import UTC, datetime

    from open_familyoffice.mixed_portfolios import evaluate_mixed

    try:
        return evaluate_mixed(registry, unit, store, datetime.now(UTC), settings)
    except ValueError as error:
        raise click.ClickException(str(error)) from error
