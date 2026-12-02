"""Project CLI commands, one module per command (#1088).

Add a command by placing a module in this package that exposes a Click
:data:`command`. :func:`load` finds each module here and loads its command for
:func:`open_familyoffice.cli.main`.
"""

import importlib
import pkgutil
from typing import Any

import click


def module_names() -> tuple[str, ...]:
    """The sorted names of the command modules in this package.

    Returns:
        The module names, without private modules.
    """
    return tuple(
        sorted(
            info.name for info in pkgutil.iter_modules(__path__) if not info.name.startswith("_")
        )
    )


def load() -> tuple[click.Command, ...]:
    """Import each command module in this package and return its command.

    Returns:
        One Click command per module, ordered by module name.

    Raises:
        TypeError: A command module's ``command`` attribute is not a Click command.
    """
    loaded: list[click.Command] = []
    for name in module_names():
        module: Any = importlib.import_module(f"{__name__}.{name}")
        command = module.command
        if not isinstance(command, click.Command):
            raise TypeError(f"{module.__name__}.command must be a click.Command")
        loaded.append(command)
    return tuple(loaded)
