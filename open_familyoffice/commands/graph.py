"""The ``graph`` CLI command (#427, #572)."""

from pathlib import Path

import click

from open_familyoffice.graph.graph import DEFAULT_SCORES, SCORES


@click.command("graph")
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
@click.option("--as-of", "as_of", default=None,
              help="The build's time, ISO 8601 with a time zone. By default now.")  # fmt: skip
@click.option("--record", "record", default=None, type=click.Path(dir_okay=False, path_type=Path),
              help="Optional JSON file for the build record.")  # fmt: skip
@click.option("--pcmci-scores", "scores", default=DEFAULT_SCORES, type=click.Choice(SCORES),
              help="Transform changes before PCMCI: none, normal or winsorized.",
              show_default=True)  # fmt: skip
def command(root: Path, as_of: str | None, record: Path | None, scores: str) -> None:
    """Build the dependency graph over every ticker, count its search and keep it (#427, #572).

    Args:
        root: The store's root.
        as_of: The build's time, or None for now.
        record: Optional JSON path to record the build summary (#1512).
        scores: How PCMCI transforms each series' changes, one of :data:`SCORES` (#2990).

    Raises:
        click.ClickException: The time has no time zone.
    """
    import logging
    from datetime import UTC, datetime

    from open_familyoffice import units
    from open_familyoffice.graph.graphs import LOG_FORMAT, NAME, compare, graph, save
    from open_familyoffice.store.store import Store

    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)  # the build's progress
    name = NAME
    when = datetime.fromisoformat(as_of) if as_of else datetime.now(UTC)
    if when.tzinfo is None:
        raise click.ClickException(f"--as-of {as_of} needs a time zone")
    built = save(Store(root), graph(units.load()), when, record=record, scores=scores)
    usable = sum(e.usable for e in built.edges)
    click.echo(f"{name} as of {when.isoformat()}: {len(built.edges)} edges tested, "
               f"{usable} usable, {len(built.skipped)} pairs skipped")  # fmt: skip
    for line in built.skipped:
        click.echo(f"  skipped {line}")
    c = compare(*([e for e in built.edges if e.method == m] for m in ("granger", "pcmci")))
    click.echo(f"granger and pcmci: {len(c.both)} pairs found by both ({len(c.same_sign)} with "
               f"the same sign, {len(c.same_lag)} the same lag), {len(c.only_first)} by granger "
               f"alone, {len(c.only_second)} by pcmci alone")  # fmt: skip
