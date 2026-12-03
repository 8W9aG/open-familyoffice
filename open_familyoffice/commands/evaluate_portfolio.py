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
    from datetime import UTC, datetime

    from open_familyoffice import units
    from open_familyoffice.betting_portfolios import holds_bets
    from open_familyoffice.costs import VENUES
    from open_familyoffice.harness import Settings
    from open_familyoffice.store import Store

    registry = units.load(registry_root) if registry_root else units.load()
    unit = registry.portfolios.get(portfolio)
    if unit is None:
        raise click.ClickException(f"no portfolio {portfolio!r} in the registry")
    store = Store(root)
    # A betting strategy has no prices, so a portfolio of them is replayed on match tables.
    try:
        bets = holds_bets(registry, unit)
    except ValueError as error:
        raise click.ClickException(str(error)) from error
    if bets:
        result = _betting(registry, unit, store, datetime.now(UTC))
    else:
        result = _prices(registry, unit, store, Settings(VENUES[venue], regime, graphs=store.graph))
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


def _betting(registry: Any, unit: Any, store: Any, now: Any) -> Any:
    """Evaluate a portfolio of betting strategies on the store's match tables (#1529).

    Args:
        registry: The registry.
        unit: The portfolio.
        store: The store, with ``matches/<division>.jsonl`` and the bill rate.
        now: When the evaluation is made.

    Returns:
        The evaluation.

    Raises:
        click.ClickException: A strategy has no ``step`` function, a division has no match file,
            or the store has no matches.
    """
    from open_familyoffice import betting, betting_portfolios
    from open_familyoffice.cash import RISK_FREE
    from open_familyoffice.schedule import finest

    held = [registry.strategies[h.strategy] for h in unit.holdings]
    steps = {s.id: betting.step_for(s) for s in held}
    missing = sorted(sid for sid, step in steps.items() if step is None)
    if missing:
        raise click.ClickException(f"no betting step() in strategies/ for {', '.join(missing)}")
    divisions = sorted({registry.tickers[t].sources[0].symbol for s in held for t in s.tickers})
    try:
        matches = betting.load_matches(store.root, divisions, now)
    except FileNotFoundError as e:
        raise click.ClickException(str(e)) from e
    if not matches:
        where = f"{store.root}/matches"
        raise click.ClickException(f"no match rows in {where} for {', '.join(divisions)}")
    bills = store.records(RISK_FREE)
    runs = betting_portfolios.replays(registry, unit, matches, steps, bills)  # type: ignore[arg-type]
    return betting_portfolios.evaluate(unit, runs, finest([s.horizon for s in held]), now,
                                       bill_records=bills)  # fmt: skip
