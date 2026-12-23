"""The ``afl-fixtures`` CLI command (#3509)."""

from datetime import UTC, datetime
from pathlib import Path

import click


@click.command("afl-fixtures")
@click.argument("season", type=int)
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root, which keeps Squiggle's reply for 12 hours.")  # fmt: skip
def command(season: int, root: Path) -> None:
    """Print the AFL matches of a season that have not started, from Squiggle (#3509).

    Args:
        season: The season's year, such as 2027.
        root: The store's root.

    Raises:
        click.ClickException: The User-Agent has no contact address (``squiggle.agent``).
    """
    from open_familyoffice.data import squiggle
    from open_familyoffice.data.markets.fetchers import FetchSkipped

    now = datetime.now(UTC)
    try:
        found = squiggle.games(root, season, now)
    except FetchSkipped as skipped:
        raise click.ClickException(str(skipped)) from skipped
    rows = squiggle.upcoming(found, now)
    for row in rows:
        click.echo(f"{row['kickoff']} {row['home']} v {row['away']}, {row['venue']}")
    click.echo(f"{len(rows)} upcoming matches with a set time")
