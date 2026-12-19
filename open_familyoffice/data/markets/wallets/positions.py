"""Every closed or settled position of one Polymarket wallet, in every category (#3539).

``polymarket-wallets`` gives the trades of a series of markets, with each trade's wallet. A
wallet's record there has only the series that were pulled. The Data API's ``/v2/positions``
gives the other view: one wallet's positions in every market, from sports to politics. This
dataset's symbol is a wallet's address, and each bar is one position, in one outcome of one
market. A position in both outcomes of a market is two bars with one ``market`` id.

A bar's time is the position's last event. For a position that was held to the end, this is
the market's settlement or the redemption after it. For one that was sold, it is the last
sale. The position's profit is final then, so a ranking at a time reads only the bars up to
it. Two positions with one last event are a microsecond apart (``polymarket.ordered``). A
wallet that trades a closed position again gives it a later bar, with the lifetime sums. So a
reader keeps the last bar of each (``market``, ``outcome``).

A position that can still change is left out: its market is open, and the wallet holds it.
"""

from __future__ import annotations

import hashlib
import re
import urllib.parse
from datetime import UTC, datetime
from typing import Any

from open_familyoffice.data.markets import polymarket, web
from open_familyoffice.store import Bar

DATASET = "polymarket-wallet-positions"  # the dataset's registry id
# The fields of a bar. ``cost`` is the dollars paid for the shares bought, over the position's
# life. ``profit`` is after the fees paid to enter, and ``fees`` is those fees. ``crypto`` is 1
# for a market on a crypto asset.
MARKET, COST, PROFIT, FEES, CRYPTO = "market", "cost", "profit", "fees", "crypto"
PAGE = 1000  # the positions a page asks for, the API's most
ADDRESS = re.compile(r"0x[0-9a-f]{40}")
# The two statuses of a final position. A settled position that its wallet has not redeemed
# is REDEEMABLE, and most of these lost. Without them, a record would miss its losses. The
# API takes ``include_archived`` only with REDEEMABLE.
STATUSES = ({"status": "CLOSED"}, {"status": "REDEEMABLE", "include_archived": "true"})
# The words of a crypto market's title. The positions have no category.
CRYPTO_WORDS = re.compile(
    r"\b(bitcoin|btc|ethereum|eth|ether|solana|sol|xrp|ripple|dogecoin|doge|bnb|hyperliquid|"
    r"hype|crypto\w*|cardano|litecoin|chainlink|avalanche|sui|monero|zcash|stablecoins?|usdt|"
    r"usdc|tether|memecoins?|altcoins?|microstrategy|coinbase|binance|airdrop|fdv|token)\b",
    re.IGNORECASE,
)


def market_id(condition: str) -> float:
    """A market's id: the first 52 bits of a hash of its condition id, as a float.

    The condition ids of one event's markets can share their first digits, so the id is not
    the first digits of the condition id itself.

    Args:
        condition: The market's condition id.

    Returns:
        The id, an integer that a float holds exactly.
    """
    return float(int(hashlib.sha256(condition.lower().encode()).hexdigest()[:13], 16))


def values(position: dict[str, Any]) -> dict[str, float]:
    """A position's values, as a bar holds them.

    Args:
        position: One position from ``/v2/positions``.

    Returns:
        The market, the outcome's index, the cost, the profit, the fees and the crypto flag.
    """
    return {MARKET: market_id(position["condition_id"]),
            polymarket.OUTCOME: float(position["outcome_index"]),
            COST: float(position["total_size"]) * float(position["avg_price"]),
            PROFIT: float(position["total_pnl"]), FEES: float(position["entry_fees_usdc"]),
            CRYPTO: float(bool(CRYPTO_WORDS.search(position["title"])))}  # fmt: skip


def positions(wallet: str, last: str | None, read: polymarket.Get) -> list[dict[str, Any]]:
    """A wallet's final positions, from those whose last event is after ``last``.

    Args:
        wallet: The wallet's address, in lower case.
        last: The time of the last bar, or None for all.
        read: Reads a URL as JSON.

    Returns:
        The positions. The API can add those of another wallet of the same account, and a
        position with no event. Both are left out.

    Raises:
        RuntimeError: There were still pages after :data:`web.MAX_PAGES`.
    """
    found: list[dict[str, Any]] = []
    for status in STATUSES:
        query: dict[str, Any] = {"user": wallet, "limit": PAGE, **status}
        if last:
            query["start"] = int(datetime.fromisoformat(last).timestamp()) + 1
        for _ in range(web.MAX_PAGES):
            page = read(f"{polymarket.DATA_URL}/positions?" + urllib.parse.urlencode(query))
            found += [p for p in page["data"]
                      if p["proxy_wallet"].lower() == wallet and p["last_event_at"]]  # fmt: skip
            more = page.get("pagination", {})
            if not more.get("has_more"):
                break
            query["cursor"] = more["next_cursor"]
        else:
            raise RuntimeError(web.too_many_pages(f"Polymarket {wallet} positions"))
    return found


def fetch(symbol: str, horizon: str, last: str | None,
          read: polymarket.Get = polymarket.get) -> list[Bar]:  # fmt: skip
    """Pull one wallet's final positions, each as a bar at its last event.

    Args:
        symbol: The wallet's address.
        horizon: Unused: a position is an event.
        last: The time of the last bar, or None for all.
        read: Reads a URL as JSON.

    Returns:
        The bars, in time order.

    Raises:
        ValueError: ``symbol`` is not a wallet's address.
    """
    del horizon
    wallet = symbol.lower()
    if not ADDRESS.fullmatch(wallet):
        raise ValueError(f"{symbol!r} is not a wallet's address")
    return polymarket.ordered([(datetime.fromtimestamp(p["last_event_at"], UTC), values(p))
                               for p in positions(wallet, last, read)])  # fmt: skip
