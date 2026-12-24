"""The ``gdelt`` CLI command (#963)."""

from pathlib import Path

import click


@click.command("gdelt")
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
def command(root: Path) -> None:
    """Keep the news emotion counts per ticker of GDELT's batches since the last run (#963).

    Args:
        root: The store's root.
    """
    from datetime import UTC, datetime

    from open_familyoffice import units
    from open_familyoffice.data.macro import gdelt
    from open_familyoffice.store.store import Store

    found = gdelt.pull(Store(root), units.load(), gdelt.fetch, datetime.now(UTC))
    for outcome, count in sorted(found.items()):
        click.echo(f"{outcome}: {count}")
