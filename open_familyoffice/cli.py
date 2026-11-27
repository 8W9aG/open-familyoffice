"""The project's command line: ``open-familyoffice``, with labinacan's site commands.

The deploy workflow runs ``open-familyoffice deploy`` to sync the built site to Cloudflare R2, and
``open-familyoffice social`` to post new papers. Both come from ``labinacan.cli.site_commands``.
Add the project's own commands to :func:`main`.
"""

import click
from labinacan.cli import site_commands
from labinacan.config import env, site_url


@click.group()
def main() -> None:
    """Open Family Office: the site's deploy and social commands."""


for _command in site_commands(env("SITE_URL"), site_url):
    main.add_command(_command)
