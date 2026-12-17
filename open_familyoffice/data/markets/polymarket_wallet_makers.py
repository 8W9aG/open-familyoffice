"""The maker's side of each of Polymarket's fills, with the maker's wallet (#3408).

The ``polymarket-wallets`` dataset gives each fill once, on its taker's side. A wallet that
mostly makes has a record there built from its few taker trades. ``/v2/trades`` gives the
maker rows too when it is asked with ``taker_only=false``. Each maker row has the maker's own
``proxy_wallet`` and the maker's own ``side``. This dataset keeps only those rows: the full
set of rows less the taker rows. So ``polymarket-wallets`` and this dataset together give
each fill from both sides.

A bar's values are those of :func:`polymarket_wallets.trade_values`. Its ``wallet`` is the
maker's wallet id, and its ``buy`` flag is 1 when the maker bought the outcome. A fill can
match one taker order against several maker orders. A maker can also hold the other outcome,
when the fill mints or merges shares. So a maker row is not linked to one taker row.

It is a dataset of its own so that the stored rows of ``polymarket-wallets`` stay as they
are. The pull reads a stored market again only from its last bar. So maker rows added to
that dataset would never reach its history. The dataset is not a venue of the contract
replay (``event_contracts.DATASETS``). Each fill is in it once more, so a replay would count
each fill twice.
"""

from __future__ import annotations

import functools
from collections import Counter
from datetime import datetime
from typing import Any

from open_familyoffice.data.markets import polymarket, polymarket_wallets

DATASET = "polymarket-wallet-makers"  # the dataset's registry id

Row = tuple[str, ...]  # the fields that tell one row of /v2/trades from another


def _row(trade: dict[str, Any]) -> Row:
    """The fields that tell one row of ``/v2/trades`` from another.

    Args:
        trade: One row.

    Returns:
        The transaction, the wallet, the token, the side, the shares and the price, each as
        the API wrote it. Both reads come from one API, so no case or rounding joins two rows.
    """
    return (str(trade.get("transaction_hash")), str(trade.get("proxy_wallet")),
            str(trade.get("token_id")), str(trade["side"]), str(trade["size"]),
            str(trade["price"]))  # fmt: skip


def maker_trades(condition: str, since: datetime | None,
                 read: polymarket.Get) -> list[dict[str, Any]]:  # fmt: skip
    """A market's maker rows: every row of its fills less its taker rows.

    The full set is read first and the taker rows second. A fill that comes between the two
    reads is then only in the taker rows, where it removes nothing. In the other order, the
    taker row of such a fill is only in the full set, so it stays as a maker row.

    Args:
        condition: The market's condition id.
        since: The earliest time to keep, or None for all.
        read: Reads a URL as JSON.

    Returns:
        The maker rows, newest first. When two rows are the same, as many are removed as the
        taker rows hold.
    """
    every = polymarket.trades(condition, since, read, taker_only=False)
    takers = Counter(_row(t) for t in polymarket.trades(condition, since, read))
    found = []
    for trade in every:
        key = _row(trade)
        if takers[key]:
            takers[key] -= 1
        else:
            found.append(trade)
    return found


# Pull a market or a series as ``polymarket.fetch`` does, into this dataset's folder.
fetch = functools.partial(polymarket.fetch, dataset=DATASET,
                          values=polymarket_wallets.trade_values, listed=maker_trades)  # fmt: skip
