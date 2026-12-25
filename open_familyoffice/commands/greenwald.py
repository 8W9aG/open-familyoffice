"""The ``greenwald`` CLI command: Greenwald's EPV vs asset value screen (#806)."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import click


def _parse_as_of(text: str | None) -> datetime:
    """Parse an optional ISO 8601 cutoff time, defaulting to current UTC.

    Args:
        text: ISO 8601 timestamp string, or None.

    Returns:
        Timezone-aware UTC datetime.

    Raises:
        click.BadParameter: ``text`` is not valid ISO 8601 or lacks a time zone.
    """
    if text is None:
        return datetime.now(UTC)
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as exc:
        raise click.BadParameter(f"not an ISO 8601 time: {text!r}") from exc
    if parsed.tzinfo is None:
        raise click.BadParameter(f"time must include a time zone: {text!r}")
    return parsed.astimezone(UTC)


@click.command("greenwald")
@click.argument("tickers", nargs=-1)
@click.option(
    "--store",
    "root",
    required=True,
    type=click.Path(file_okay=False, path_type=Path),
    help="The store's root holding sec-xbrl and price observations.",
)
@click.option(
    "--cost-of-capital",
    default=0.08,
    show_default=True,
    type=float,
    help="Required return R for EPV and the franchise ROC check.",
)
@click.option(
    "--years",
    default=5,
    show_default=True,
    type=int,
    help="Trailing annual filings averaged for EPV and checked for ROC.",
)
@click.option(
    "--near",
    default=0.15,
    show_default=True,
    type=float,
    help="Relative band around book value counted as the 'near' case.",
)
@click.option(
    "--as-of",
    "as_of",
    default=None,
    type=str,
    help="Point-in-time ISO 8601 cutoff (UTC). Defaults to now.",
)
def command(
    tickers: tuple[str, ...],
    root: Path,
    cost_of_capital: float = 0.08,
    years: int = 5,
    near: float = 0.15,
    as_of: str | None = None,
) -> None:
    """Run Greenwald's point-in-time EPV against asset value screen on ``sec-xbrl`` (#806).

    Args:
        tickers: Optional ticker ids to screen; defaults to all registry tickers with sec-xbrl.
        root: Local store root containing ``observations/``.
        cost_of_capital: Required return R.
        years: Trailing annual filings for EPV averaging and the franchise check.
        near: Relative band around book value counted as ``near``.
        as_of: Optional point-in-time ISO 8601 cutoff.
    """
    from open_familyoffice import units
    from open_familyoffice.rules import greenwald
    from open_familyoffice.store.store import Store

    at = _parse_as_of(as_of)
    registry = units.load()
    chosen = list(tickers) if tickers else sorted(registry.tickers)
    rows = greenwald.screen(
        Store(root), registry, chosen, at, cost_of_capital=cost_of_capital, years=years, near=near
    )
    report = greenwald.format_report(rows, cost_of_capital=cost_of_capital, years=years, near=near)
    click.echo(report)
