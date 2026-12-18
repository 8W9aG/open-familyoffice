"""The ``aussportsbetting`` CLI command (#3507)."""

from datetime import UTC, datetime
from pathlib import Path

import click


@click.command("aussportsbetting")
@click.argument("path", type=click.Path(dir_okay=False, exists=True, path_type=Path))
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
def command(path: Path, root: Path) -> None:
    """Keep the prices of aussportsbetting's AFL spreadsheet in the store's AFL match rows.

    Args:
        path: The spreadsheet, ``afl.xlsx``, as the maintainer downloaded it.
        root: The store's root, which has AFL Tables' match rows.
    """
    from open_familyoffice.data.markets import aussportsbetting

    found, kept, missing = aussportsbetting.import_file(root, path, datetime.now(UTC))
    click.echo(f"{found} matches in the sheet, {kept} rows new or changed")
    for line in missing:
        click.echo(f"no AFL Tables row: {line}")
