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
    from open_familyoffice.autoeval import evaluate_one
    from open_familyoffice.store import Store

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


@main.command("climb")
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
def climb_command(pool: str, root: Path, risk: float, cap: float, start: tuple[str, ...],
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

    from open_familyoffice import climb, pool_score, units
    from open_familyoffice.costs import VENUES
    from open_familyoffice.harness import Settings
    from open_familyoffice.strategies import implementation
    from open_familyoffice.strategies import records as stored
    from open_familyoffice.trials import Ledger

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
    result, steps = climb.run(runs, pool, now, risk, cap, climb.labels(store, list(ready)), start)
    pool_score.record(Ledger(root), pool, steps, now)
    store.save(result)
    for s in sorted(set(codes) - set(ready)):
        click.echo(f"skipped {s}: no code")
    for e in result.entries:
        mark = "joins" if e.chosen else "     "
        click.echo(f"step {e.step}  {mark}  {e.strategy} ({e.label}): {e.score:.6f}")
    click.echo(f"{pool}: {', '.join(result.members) or 'no member'}")


@main.command("graph")
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
@click.option("--as-of", "as_of", default=None,
              help="The build's time, ISO 8601 with a time zone. By default now.")  # fmt: skip
def graph_command(root: Path, as_of: str | None) -> None:
    """Build the dependency graph over every ticker, count its search and keep it (#427, #572).

    Args:
        root: The store's root.
        as_of: The build's time, or None for now.

    Raises:
        click.ClickException: The time has no time zone.
    """
    import logging
    from datetime import UTC, datetime

    from open_familyoffice import units
    from open_familyoffice.graphs import LOG_FORMAT, NAME, compare, graph, save
    from open_familyoffice.store import Store

    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)  # the build's progress
    name = NAME
    when = datetime.fromisoformat(as_of) if as_of else datetime.now(UTC)
    if when.tzinfo is None:
        raise click.ClickException(f"--as-of {as_of} needs a time zone")
    built = save(Store(root), graph(units.load()), when)
    usable = sum(e.usable for e in built.edges)
    click.echo(f"{name} as of {when.isoformat()}: {len(built.edges)} edges tested, "
               f"{usable} usable, {len(built.skipped)} pairs skipped")  # fmt: skip
    for line in built.skipped:
        click.echo(f"  skipped {line}")
    c = compare(*([e for e in built.edges if e.method == m] for m in ("granger", "pcmci")))
    click.echo(f"granger and pcmci: {len(c.both)} pairs found by both ({len(c.same_sign)} with "
               f"the same sign, {len(c.same_lag)} the same lag), {len(c.only_first)} by granger "
               f"alone, {len(c.only_second)} by pcmci alone")  # fmt: skip


@main.command("football-data")
@click.argument("division")
@click.argument("seasons", nargs=-1, required=True)
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
def football_data(division: str, seasons: tuple[str, ...], root: Path) -> None:
    """Pull football-data.co.uk's match rows for one division's seasons into the store (#726).

    Args:
        division: The site's division code, such as E0.
        seasons: The seasons, each four digits, such as 2324.
        root: The store's root.
    """
    from datetime import UTC, datetime

    from open_familyoffice.football import fetch, rows, save

    for season in seasons:
        found = rows(fetch(division, season), division, season)
        kept = save(root, division, found, datetime.now(UTC))
        click.echo(f"{division} {season}: {len(found)} matches, {kept} new or changed")


@main.command("sec-text")
@click.argument("ciks", nargs=-1, required=True, type=int)
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
@click.option(
    "--dictionary-url",
    default=None,
    type=str,
    help="HTTPS URL of the Loughran-McDonald Master Dictionary CSV for the Volume.",
)
@click.option(
    "--dictionary-version",
    default=None,
    type=str,
    help="Optional version label to record for the downloaded dictionary.",
)
def sec_text(
    ciks: tuple[int, ...],
    root: Path,
    dictionary_url: str | None = None,
    dictionary_version: str | None = None,
) -> None:
    """Keep the text of companies' 10-K, 10-Q and S-1 filings, and record its measures (#568).

    Args:
        ciks: The companies' central index keys, such as 320193.
        root: The store's root.
        dictionary_url: Optional HTTPS URL of the Loughran–McDonald Master Dictionary CSV.
        dictionary_version: Optional version label to record with the dictionary.
    """
    from datetime import UTC, datetime

    from open_familyoffice import fetchers, filings, spinoffs, tone
    from open_familyoffice.store import Store

    dictionary = None
    if dictionary_url is not None:
        dictionary = tone.load_dictionary(root, url=dictionary_url, version=dictionary_version)
        click.echo(f"dictionary: {dictionary.version}")
    get = spinoffs.retried(spinoffs.paced(fetchers._sec))  # a long pull meets server errors
    for cik in ciks:
        new, revised = filings.pull(Store(root), cik, get, datetime.now(UTC), dictionary=dictionary)
        click.echo(f"{cik}: {new} new and {revised} revised measures")


@main.command("spinco-prices")
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
def spinco_prices(root: Path) -> None:
    """Keep Yahoo's daily bars for each spun-off company, keyed by its CIK (#889).

    Args:
        root: The store's root, which holds ``sec-edgar/spin-offs``.
    """
    from datetime import UTC, datetime

    from open_familyoffice import fetchers, spincos, spinoffs
    from open_familyoffice.store import Store
    from open_familyoffice.units import Source

    store, now = Store(root), datetime.now(UTC)
    events = Source("sec-edgar", spinoffs.SYMBOL)
    if not store.bars(events):
        new, _ = store.record(events, fetchers.sec_edgar(spinoffs.SYMBOL, "daily", None), now)
        click.echo(f"spin-offs: {new} new filings")
    get = spinoffs.paced(fetchers._sec)
    outcomes = spincos.pull(store, get, lambda t: fetchers.yahoo(t, "daily", None), now)
    for outcome, count in sorted(outcomes.items()):
        click.echo(f"{outcome}: {count}")


@main.command("congress-trades")
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
@click.option("--since", type=int, required=True, help="The first year of filings, such as 2025.")
def congress_trades(root: Path, since: int) -> None:
    """Keep the trades that members of Congress disclose, and record each ticker's (#814).

    Args:
        root: The store's root.
        since: The first year of filings.
    """
    from datetime import UTC, datetime

    from open_familyoffice import congress
    from open_familyoffice.store import Store

    found = congress.pull(Store(root), since, congress.fetch, congress.Session(),
                          datetime.now(UTC))  # fmt: skip
    for outcome, count in sorted(found.items()):
        click.echo(f"{outcome}: {count}")


@main.command("draw")
@click.option("--seed", type=int, default=None, help="Reproduce a draw. By default, the clock's.")
@click.option("--steps", is_flag=True, help="Print each step as an exact command.")
@click.option("--dry-run", is_flag=True, help="Draw, but don't add it to the ledger.")
@click.option("--registry", "registry_root", type=click.Path(file_okay=False, path_type=Path),
              default=Path("registry"), show_default=True, help="The registry folder.")  # fmt: skip
def draw_command(seed: int | None, steps: bool, dry_run: bool, registry_root: Path) -> None:
    """Draw the next strategy or portfolio to build, and add it to the draw ledger (#610).

    Accept the draw: drawing again for a better one is cherry-picking.

    Args:
        seed: The seed, or None for the clock's.
        steps: Whether to print the steps.
        dry_run: Whether to leave the ledger as it is.
        registry_root: The registry folder.
    """
    import json
    from dataclasses import asdict
    from datetime import UTC, datetime

    from open_familyoffice import draw, units

    now = datetime.now(UTC)
    ledger = registry_root / draw.LEDGER.name  # registry/draws/, one file per draw (#1076)
    chosen = draw.draw(units.load(registry_root), now.microsecond if seed is None else seed, now,
                       draw.held(draw.entries(ledger), now))  # fmt: skip
    if not dry_run:
        draw.record(ledger, chosen)
    click.echo(json.dumps(asdict(chosen) | {"branch": chosen.branch}, indent=2))
    for n, step in enumerate(draw.steps(chosen) if steps else [], 1):
        click.echo(f"{n}. {step}")


@main.command("gdelt")
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
def gdelt_command(root: Path) -> None:
    """Keep the news emotion counts per ticker of GDELT's batches since the last run (#963).

    Args:
        root: The store's root.
    """
    from datetime import UTC, datetime

    from open_familyoffice import gdelt, units
    from open_familyoffice.store import Store

    found = gdelt.pull(Store(root), units.load(), gdelt.fetch, datetime.now(UTC))
    for outcome, count in sorted(found.items()):
        click.echo(f"{outcome}: {count}")
