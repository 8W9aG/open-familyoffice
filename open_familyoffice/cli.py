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
