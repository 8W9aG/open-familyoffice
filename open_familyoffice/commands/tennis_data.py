"""The ``tennis-data`` CLI command (#3930)."""

from pathlib import Path

import click


@click.command("tennis-data")
@click.argument("seasons")
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
def command(seasons: str, root: Path) -> None:
    """Put tennis-data.co.uk's prices in the store's ATP match rows (#3930).

    Args:
        seasons: A year, such as 2026, or a range, such as 2007-2026.
        root: The store's root.
    """
    from open_familyoffice.data import tennis_data
    from open_familyoffice.data.markets import afl

    for line in tennis_data.pull(root, afl.seasons(seasons)):
        click.echo(line)
