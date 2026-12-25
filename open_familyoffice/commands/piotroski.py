"""The ``piotroski`` CLI command: Piotroski's F-score screen and size-tercile report (#811)."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import click


def _parse_time(text: str | None, default: datetime) -> datetime:
    """Parse an optional ISO 8601 cutoff time with timezone, else return ``default``.

    Args:
        text: ISO 8601 timestamp string, or None.
        default: Fallback timezone-aware UTC datetime.

    Returns:
        Timezone-aware UTC datetime.

    Raises:
        click.BadParameter: ``text`` is not valid ISO 8601 or lacks a time zone.
    """
    if text is None:
        return default
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as exc:
        raise click.BadParameter(f"not an ISO 8601 time: {text!r}") from exc
    if parsed.tzinfo is None:
        raise click.BadParameter(f"time must include a time zone: {text!r}")
    return parsed.astimezone(UTC)


@click.command("piotroski")
@click.argument("tickers", nargs=-1)
@click.option(
    "--store",
    "root",
    required=True,
    type=click.Path(file_okay=False, path_type=Path),
    help="The store's root holding sec-xbrl and price observations.",
)
@click.option(
    "--bm-quantile",
    default=0.80,
    show_default=True,
    type=float,
    help="Prior-year book-to-market quantile defining the cheap universe (0.80 = top quintile).",
)
@click.option(
    "--high-score",
    default=8,
    show_default=True,
    type=int,
    help="Minimum F-score for the high-score portfolio (Piotroski 2000: 8).",
)
@click.option(
    "--low-score",
    default=1,
    show_default=True,
    type=int,
    help="Maximum F-score for the low-score short portfolio (Piotroski 2000: 1).",
)
@click.option(
    "--as-of",
    "as_of",
    default=None,
    type=str,
    help="Point-in-time ISO 8601 cutoff (UTC). Defaults to now.",
)
@click.option(
    "--history",
    is_flag=True,
    default=False,
    help="Also run the historical quarterly net-of-costs report by size tercile.",
)
@click.option(
    "--start",
    "start_str",
    default="2012-01-01T00:00:00+00:00",
    show_default=True,
    type=str,
    help="Start timestamp (UTC ISO 8601) for --history.",
)
def command(
    tickers: tuple[str, ...],
    root: Path,
    bm_quantile: float = 0.80,
    high_score: int = 8,
    low_score: int = 1,
    as_of: str | None = None,
    history: bool = False,
    start_str: str = "2012-01-01T00:00:00+00:00",
) -> None:
    """Run Piotroski's point-in-time F-score screen on ``sec-xbrl`` (#811).

    Args:
        tickers: Optional ticker ids to screen; defaults to all registry tickers with sec-xbrl.
        root: Local store root containing ``observations/``.
        bm_quantile: Prior-year book-to-market quantile (0.80 for top quintile).
        high_score: Minimum F-score for the high portfolio.
        low_score: Maximum F-score for the low portfolio.
        as_of: Optional point-in-time ISO 8601 cutoff.
        history: Whether to append the historical size-tercile net-of-costs report.
        start_str: Start timestamp for the historical report.
    """
    # Defer heavy module imports until invocation so CLI startup stays fast.
    from open_familyoffice import units
    from open_familyoffice.rules import piotroski_reads, piotroski_report
    from open_familyoffice.store.store import Store

    now = datetime.now(UTC)
    at = _parse_time(as_of, now)
    registry = units.load()
    chosen = list(tickers) if tickers else sorted(registry.tickers)
    store = Store(root)
    rows, cutoff = piotroski_reads.screen(store, registry, chosen, at, bm_quantile=bm_quantile)
    click.echo(
        piotroski_report.format_screen_report(
            rows,
            cutoff,
            bm_quantile=bm_quantile,
            high_score=high_score,
            low_score=low_score,
        )
    )
    # Run the optional quarterly net-of-costs report by size tercile when requested.
    if history:
        start = _parse_time(start_str, datetime(2012, 1, 1, tzinfo=UTC))
        stats = piotroski_report.historical_report(
            store,
            registry,
            chosen,
            start=start,
            end=at,
            bm_quantile=bm_quantile,
            high_score=high_score,
            low_score=low_score,
        )
        click.echo("")
        click.echo(piotroski_report.format_historical_report(stats, start=start, end=at))
