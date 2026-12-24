"""The ``import-optionsdx`` CLI command (#240)."""

from pathlib import Path

import click


@click.command("import-optionsdx")
@click.argument("folder", type=click.Path(file_okay=False, path_type=Path))
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
def command(folder: Path, root: Path) -> None:
    """Record optionsDX's downloaded files into a private store (#240).

    Args:
        folder: The folder of downloaded files.
        root: The store's root.
    """
    from open_familyoffice.data.markets.optionsdx import import_folder
    from open_familyoffice.store.store import Store

    new, revised = import_folder(Store(root), folder)
    click.echo(f"{new} new and {revised} revised values")
