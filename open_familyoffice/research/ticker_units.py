"""The strategies and the portfolios on a ticker's page, by Sharpe ratio alone (#3121).

A ticker's page lists each strategy that trades or reads the ticker, and each portfolio that
holds a strategy that trades it. Each list is a table in the index pages' style
(:mod:`unit_index`), ranked by the net Sharpe ratio, highest first, whatever the verdict.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from typing import Any

from open_familyoffice.site import labels
from open_familyoffice.site.unit_index import Row, metric_text, shown


def by_sharpe(rows: list[Row]) -> list[Row]:
    """Every row by net Sharpe ratio, highest first, whatever its verdict (#3121).

    Args:
        rows: The rows.

    Returns:
        The rows in order. A row with no Sharpe ratio comes last, and ties go by id.
    """
    return sorted(rows, key=lambda r: (r.sharpe is None, -(r.sharpe or 0.0), r.unit.id))


def touches(strategy: Any, ticker: Any) -> bool:
    """Whether a strategy trades or reads a ticker (#2433).

    A strategy reads the ticker when its ``tickers`` or ``reads`` name the ticker. It also
    reads it when its ``datasets`` name one of the ticker's sources: a dataset and a symbol.

    Args:
        strategy: The strategy.
        ticker: The ticker.

    Returns:
        True when the strategy trades or reads the ticker.
    """
    return ticker.id in (*strategy.tickers, *strategy.reads) or bool(
        set(strategy.datasets) & set(ticker.sources)
    )


def on_ticker(ticker: Any, rows: Mapping[str, list[Row]]) -> dict[str, Any]:
    """The strategies and the portfolios on a ticker's page, by Sharpe ratio (#3121).

    Args:
        ticker: The ticker.
        rows: The index rows (:func:`unit_index.facts`) of "strategies" and "portfolios". A
            missing kind gives an empty table.

    Returns:
        "strategy_rows", each strategy that trades or reads the ticker, with its ``role``,
        and "portfolio_rows", each portfolio that holds a strategy that trades it. Both are
        in :func:`by_sharpe`'s order. Also the formats that the index table reads.
    """
    strategies = [replace(r, role="held" if ticker.id in r.unit.tickers else "signal")
                  for r in rows.get("strategies", ()) if touches(r.unit, ticker)]  # fmt: skip
    held = set(ticker.portfolios)
    portfolios = [r for r in rows.get("portfolios", ()) if r.unit.id in held]
    return {"strategy_rows": by_sharpe(strategies), "portfolio_rows": by_sharpe(portfolios),
            "shown": shown, "metric_label": labels.label, "metric_text": metric_text}  # fmt: skip
