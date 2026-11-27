"""The site's pages of the units, and the build that adds them to labinacan's site.

Each kind of unit gets an index page, ``<kind>/index.html``, and one page for each unit,
``<kind>/<id>.html``. ``make build`` runs this module (``BUILD_COMMAND`` in the Makefile).
It passes :func:`units_section` to labinacan's build, which writes the rest of the site.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from labinacan.site import build

from open_familyoffice.units import KINDS, REGISTRY, load

# The headline of each kind's pages, and the template of its index page and its unit pages.
TITLES = {"datasets": "Datasets", "tickers": "Tickers", "strategies": "Strategies",
          "portfolios": "Portfolios"}  # fmt: skip
UNIT_TEMPLATE = {"datasets": "_dataset.html", "tickers": "_ticker.html",
                 "strategies": "_strategy.html", "portfolios": "_portfolio.html"}  # fmt: skip


def units_section(root: Path = REGISTRY) -> Callable[[Any], None]:
    """The section that writes every kind's index page and each unit's page.

    The registry is read when the section runs, so a bad unit stops the build.

    Args:
        root: The registry's folder.

    Returns:
        The section, which takes labinacan's renderer.
    """

    def section(render: Any) -> None:
        """Write the units' pages.

        Args:
            render: labinacan's renderer.
        """
        registry = load(root)
        for kind in KINDS:
            units = getattr(registry, kind)
            context = {"registry": registry, "kind": kind, "title": TITLES[kind]}
            render(f"{kind}/index.html", f"_{kind}.html", units=list(units.values()), **context)
            for unit in units.values():
                render(f"{kind}/{unit.id}.html", UNIT_TEMPLATE[kind], unit=unit, **context)

    return section


def main(argv: list[str] | None = None) -> None:
    """Build the site, with the units' pages, from the command line.

    Args:
        argv: The arguments of labinacan's build, or None for the command line's.
    """
    build.main(argv, sections=(units_section(),))


if __name__ == "__main__":
    main()
