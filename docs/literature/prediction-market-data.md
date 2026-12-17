# Kalshi and Polymarket Historical Data

**Citation.** Kalshi, [historical data](https://docs.kalshi.com/getting_started/historical_data) and API reference, docs.kalshi.com. Polymarket, [developer documentation](https://docs.polymarket.com/), docs.polymarket.com: the CLOB, Data and Gamma APIs, and the pages on resolution and blockchain data. Data sources, not papers. Read on 2026-11-29. Both are the venues' own documentation of their own data.

**Status.** **Used.** `open_familyoffice/data/markets/kalshi.py` and `open_familyoffice/data/markets/polymarket.py` read each venue's trades, rules and results (#686), and the cost model prices both (`costs.py`). Polymarket's Data API v1 has since been retired, and its resolutions give `resolved_at` or `last_update_timestamp`, not always `resolved_at`.

**Read.** Read on 2026-11-29 through a `web-fetch` subagent, which read these pages verbatim:

- Kalshi's historical-data, cutoff, trades, markets, candlesticks, settlement and rate-limit pages.
- Polymarket's index, resolution, blockchain-data, prices-history, trades, resolutions and rate-limit pages.

I then checked two facts myself: Kalshi's live and historical split, and Polymarket's three-year trade window. Not read: Kalshi's market-lifecycle page, Polymarket's Gamma market pages, its contracts page and its clarifications endpoint.

## Summary

**Kalshi.**

- **Access.** Public market data needs no key. Unauthenticated requests have their own rate limits, with no number given.
- **Two tiers.** "Kalshi partitions exchange data into live and historical tiers." A cutoff endpoint gives the times, which "will be regularly updated, advancing forward over time". Settled markets older than the cutoff move to `GET /historical/markets`, and the live `GET /markets` stops returning them.
- **Trades.** `GET /historical/trades` returns each public trade: its price, size, `taker_book_side`, `taker_outcome_side` and `created_time`. It gives no order IDs and no trader identity.
- **Markets.** Each market has its open, close and settlement times, `status`, `result`, `settlement_value_dollars`, and its rules (`rules_primary`, `rules_secondary`), with `updated_time` for "the last non-trading metadata update". The status can be `disputed` or `amended`.
- **Candlesticks.** 1-minute, 1-hour or 1-day bars of bids, asks and trade prices, at most 5,000 periods a request.
- **Order book.** Only the current book, "yes bids and no bids only". No historical order book.

**Polymarket.**

- **Access.** For the Data API, "all data routes are public", and "no API key or token is required". The CLOB's own trades endpoint needs a key.
- **Trades.** `/v2/trades` by market serves "a fixed three-year window". Each trade has the wallet, side, token, size, price, block time and transaction hash.
- **Prices.** `/prices-history` gives price over time, at a chosen interval.
- **Order book.** Only the current book. No historical order book.
- **Resolution.** Through UMA's oracle for most markets, and Chainlink for up-down markets. A proposal has a "2-hour challenge period", and a dispute takes 4 to 6 days. A market can resolve 50/50. `/v2/resolutions` gives the status, payouts, `resolved_at` and `was_disputed`.
- **Rule changes.** Polymarket "may issue an 'Additional context' update", which "cannot change the fundamental intent of the question", and is published on chain.
- **Full history.** Beyond the three-year window, the documented route is the chain itself, through indexers such as Goldsky, Dune and Allium.

**Findings, as the sources report them.**

| Setting | Number | Value |
| --- | --- | --- |
| Kalshi, public market data | key needed | no |
| Kalshi, historical candlesticks | intervals | 1 min, 1 h, 1 day |
| The same | most periods a request | 5,000 |
| Kalshi, historical order book | available | no |
| Polymarket, Data API | key needed | no |
| Polymarket, trades by market | window | fixed three years |
| Polymarket, Data API trades | rate limit | 300 requests per 10 s |
| Polymarket, UMA challenge period | length | 2 hours |
| Polymarket, a disputed resolution | length | 4 to 6 days |
| Either venue, historical order book | available | no |

## Where the claims go beyond the evidence

**Kalshi's docs disagree on trades.** The main page says older trades are "only available via GET /historical/trades". The cutoff page says they "must be accessed via GET /historical/fills", which is scoped to the user's own fills. The first reading is the one that makes sense, but a fetcher should check it.

**No earliest date is given.** Neither venue states how far back its history goes. Kalshi gives only a moving cutoff between tiers, and Polymarket a three-year window for trades by market.

**Neither keeps an order book.** Both give only the current book. A backtest that needs the depth behind a quote, for fills or for market impact, can't get it from either API.

**Credit.** Both venues document their fields, limits and resolution process openly. Polymarket documents its dispute process and the 50/50 outcome.

## Use in this repo

**Each venue's history (points 1 and 2, #686).** Kalshi gives every public trade and every settled market, with no key. Polymarket gives trades by market for three years, price histories, and resolutions, with no key. Neither gives a historical order book. So a backtest here can price trades and settle markets, but not model the depth of the book.

**A market as it was known (point 3).** A market's question, rules and close time can change. Kalshi gives the rules and an `updated_time`, but not a history of earlier versions. Polymarket publishes clarifications on chain. So a fetcher should store each market's rules with the time it read them, and treat any change as a new vintage. A backtest would then use only the rules known at each time. That is my design, not the venues'.

**Settlements (point 4, #109).** Kalshi's market record gives `result` and `settlement_ts`. Polymarket's `/v2/resolutions` gives the payouts and `resolved_at`. The known time of a result is its settlement or resolution time, not the market's close. A disputed Polymarket market can take 4 to 6 days. A 50/50 resolution needs its own score, since neither outcome won.

**A fetcher and a registry entry (point 5, #686).** Both APIs are cursor-paginated JSON over HTTPS, so a fetcher fits the pattern in `open_familyoffice/data/markets/fetchers.py`. That is a function of the symbol, the horizon and the last known time, returning bars. The symbol is a Kalshi ticker or a Polymarket condition id. #686 holds the work.

**Storage.** Data that the project pulls stays private on the Modal Volume, as for the other datasets, and the site shows only derived results (#330). So the venues' data needs no new decision.
