"""The ``draw`` CLI command (#610)."""

from pathlib import Path

import click


@click.command("draw")
@click.option("--seed", type=int, default=None, help="Reproduce a draw. By default, the clock's.")
@click.option("--steps", is_flag=True, help="Print each step as an exact command.")
@click.option("--dry-run", is_flag=True, help="Draw, but don't add it to the ledger.")
@click.option("--registry", "registry_root", type=click.Path(file_okay=False, path_type=Path),
              default=Path("registry"), show_default=True, help="The registry folder.")  # fmt: skip
def command(seed: int | None, steps: bool, dry_run: bool, registry_root: Path) -> None:
    """Draw the next strategy, portfolio or ticker to research, and add it to the ledger (#610).

    Accept the draw: drawing again for a better one is cherry-picking. The research reports
    are read from ``docs/tickers/`` beside the registry folder (#1706). The candidate graph edges
    are read from ``graphs/suggested-edges.json`` in the registry folder (#2456). What the live
    portfolio needs from each market is read from ``draws/needs.json`` there (#4438).

    Args:
        seed: The seed, or None for the clock's.
        steps: Whether to print the steps.
        dry_run: Whether to leave the ledger as it is.
        registry_root: The registry folder.
    """
    import json
    import os
    from dataclasses import asdict
    from datetime import UTC, datetime

    from open_familyoffice import draw, units
    from open_familyoffice.research import needs, suggested_edges
    from open_familyoffice.research import reports as ticker_reports

    now = datetime.now(UTC)
    ledger = registry_root / draw.LEDGER.name  # registry/draws/, one file per draw (#1076)
    drawn = draw.entries(ledger)
    reports = ticker_reports.load(registry_root.parent / ticker_reports.REPORTS)
    edges = suggested_edges.load(registry_root / suggested_edges.IN_REGISTRY)  # (#2456)
    chosen = draw.draw(units.load(registry_root), now.microsecond if seed is None else seed, now,
                       draw.held(drawn, now), reports, draw.held_tickers(drawn, now),
                       edges, needs.read(registry_root / needs.IN_REGISTRY))  # fmt: skip
    if not dry_run:  # scripts/provider.py sets draw.DRIVER for a model that isn't Claude
        draw.record(ledger, chosen, os.environ.get(draw.DRIVER) or None)
    click.echo(json.dumps(asdict(chosen) | {"branch": chosen.branch}, indent=2))
    for n, step in enumerate(draw.steps(chosen) if steps else [], 1):
        click.echo(f"{n}. {step}")
