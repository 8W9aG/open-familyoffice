"""The project's command line: ``open-familyoffice``, with labinacan's site commands.

The deploy workflow runs ``open-familyoffice deploy`` to sync the built site to Cloudflare R2, and
``open-familyoffice social`` to post new papers. Both come from ``labinacan.cli.site_commands``.
The project's own commands live in :mod:`open_familyoffice.commands`, one module per command
(#1088).
"""

import click
from labinacan.cli import site_commands
from labinacan.config import env, site_url

from open_familyoffice import commands


@click.group()
def main() -> None:
    """Open Family Office: the site's deploy and social commands."""


for _command in (*site_commands(env("SITE_URL"), site_url), *commands.load()):
    main.add_command(_command)


def __getattr__(name: str) -> click.Command:
    """Find a registered command by its Python name or ``<name>_command``.

    Args:
        name: The attribute name, such as ``sec_text`` or ``evaluate_command``.

    Returns:
        The registered Click command.

    Raises:
        AttributeError: No registered command matches ``name``.
    """
    stem = name.removesuffix("_command")
    command = main.commands.get(stem.replace("_", "-"))
    if command is not None:
        return command
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
