"""The ``football-data`` CLI command (#726)."""

from pathlib import Path

import click


@click.command("football-data")
@click.argument("division")
@click.argument("seasons", nargs=-1, required=True)
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
def command(division: str, seasons: tuple[str, ...], root: Path) -> None:
    """Pull football-data.co.uk's match rows for one division's seasons into the store (#726).

    Args:
        division: The site's division code, such as E0.
        seasons: The seasons, each four digits, such as 2324.
        root: The store's root.
    """
    from datetime import UTC, datetime

    from open_familyoffice.data.markets.football import fetch, rows, save

    for season in seasons:
        found = rows(fetch(division, season), division, season)
        kept = save(root, division, found, datetime.now(UTC))
        click.echo(f"{division} {season}: {len(found)} matches, {kept} new or changed")
