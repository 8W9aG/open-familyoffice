"""The ``afl-tables`` CLI command (#1504)."""

from pathlib import Path

import click


@click.command("afl-tables")
@click.argument("seasons")
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
def command(seasons: str, root: Path) -> None:
    """Pull AFL Tables' match rows for a season or a range of seasons into the store (#1504).

    Args:
        seasons: A year, such as 2026, or a range, such as 1897-2026.
        root: The store's root.
    """
    from open_familyoffice.data.markets import afl

    for line in afl.pull(root, afl.seasons(seasons)):
        click.echo(line)
