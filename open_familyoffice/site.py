"""The site's pages of the units, and the build that adds them to labinacan's site.

Each kind of unit gets an index page, ``<kind>/index.html``, and one page for each unit,
``<kind>/<id>.html``. ``make build`` runs this module (``BUILD_COMMAND`` in the Makefile).
It passes :func:`units_section` to labinacan's build, which writes the rest of the site.
"""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path
from typing import Any

from labinacan.site import build

from open_familyoffice.climb import Climb, Climbs
from open_familyoffice.costs import VENUES
from open_familyoffice.store import Store
from open_familyoffice.tearsheet import backtest, paper
from open_familyoffice.units import KINDS, REGISTRY, load

STORE_ENV = "OPENFAMILYOFFICE_STORE"  # the store folder whose records the tearsheets show
# The file of a store copied from the Volume, with the time of the copy (#300).
STORE_READ_AT = "read_at.txt"
PAPER_VENUE = "ibkr-us-stocks"  # the cost model that the paper part charges, as the harness does

# The headline of each kind's pages, and the template of its index page and its unit pages.
TITLES = {"datasets": "Datasets", "tickers": "Tickers", "strategies": "Strategies",
          "portfolios": "Portfolios"}  # fmt: skip
UNIT_TEMPLATE = {"datasets": "_dataset.html", "tickers": "_ticker.html",
                 "strategies": "_strategy.html", "portfolios": "_portfolio.html"}  # fmt: skip


def units_section(root: Path = REGISTRY, store: Path | None = None) -> Callable[[Any], None]:
    """The section that writes every kind's index page and each unit's page.

    The registry is read when the section runs, so a bad unit stops the build. So does a
    malformed evaluation record or ledger in the store.

    Args:
        root: The registry's folder.
        store: The store folder with the evaluations and ledgers, or None when the build has
            none. Each tearsheet then says that it has no data yet.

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
            render(f"{kind}/index.html", f"_{kind}.html", units=list(units.values()),
                   facts=_facts(kind, list(units), store), **context)  # fmt: skip
            for unit in units.values():
                parts = _tearsheet(kind, unit.id, store)
                render(f"{kind}/{unit.id}.html", UNIT_TEMPLATE[kind], unit=unit, **parts,
                       climb=_climb(kind, unit.id, store), **context)  # fmt: skip

    return section


def _facts(kind: str, units: list[str], store: Path | None) -> dict[str, dict[str, Any]]:
    """Each strategy's verdict label, trial count and last pool score, for its index (#598).

    Every strategy is listed, whatever its label, so the failures show too.

    Args:
        kind: The units' kind.
        units: Their ids.
        store: The store folder, or None.

    Returns:
        For a strategy: ``label``, ``trials`` and ``score``, each None when missing. Empty
        for the other kinds, or with no store.
    """
    if kind != "strategies" or store is None:
        return {}
    s = Climbs(store)
    scores = s.scores()
    out = {}
    for unit in units:
        found = s.evaluations(kind, unit)
        record = found[-1] if found else None
        out[unit] = {"label": record.verdict if record else None,
                     "trials": record.trials if record else None,
                     "score": scores.get(unit)}  # fmt: skip
    return out


def _climb(kind: str, unit: str, store: Path | None) -> Climb | None:
    """A portfolio's latest climb, which its page shows in full (#598).

    Args:
        kind: The unit's kind.
        unit: Its id, which is the pool's name.
        store: The store folder, or None.

    Returns:
        The climb, or None for another kind, with no store, or before any climb.
    """
    if kind != "portfolios" or store is None:
        return None
    found = Climbs(store).climbs(unit)
    return found[-1] if found else None


def _tearsheet(kind: str, unit: str, store: Path | None) -> dict[str, Any]:
    """A strategy's or a portfolio's tearsheet parts, or nothing for the other kinds.

    Args:
        kind: The unit's kind.
        unit: Its id.
        store: The store folder, or None.

    Returns:
        ``record``, ``backtest``, ``paper`` and ``read_at`` for the template: each None
        when missing. ``read_at`` is when the store was copied from the Volume, from its
        :data:`STORE_READ_AT` file.
    """
    if kind not in ("strategies", "portfolios"):
        return {}
    if store is None:
        return {"record": None, "backtest": None, "paper": None, "read_at": None}
    s = Store(store)
    records = s.evaluations(kind, unit)
    record = records[-1] if records else None
    stamp = store / STORE_READ_AT
    # The stamp is an ISO 8601 time, in ASCII, so any encoding reads it the same.
    text = stamp.read_text(encoding="utf-8") if stamp.is_file() else None  # pragma: no mutate
    read_at = text.strip() if text is not None else None
    return {"record": record, "backtest": backtest(record), "read_at": read_at,
            "paper": paper(s.ledger(kind, unit), VENUES[PAPER_VENUE])}  # fmt: skip


def main(argv: list[str] | None = None) -> None:
    """Build the site, with the units' pages, from the command line.

    Args:
        argv: The arguments of labinacan's build, or None for the command line's.
    """
    store = os.environ.get(STORE_ENV)
    build.main(argv, sections=(units_section(store=Path(store) if store else None),))


if __name__ == "__main__":
    main()
