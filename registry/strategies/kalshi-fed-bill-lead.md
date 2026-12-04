# Buy the side of Kalshi's far Fed markets that a month's move in Treasury bill yields favours

Draw `draw-1204142747`: an explore draw for a quarterly strategy in the prediction markets market. This thesis was written before any test. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads the `polymarket-prices` dataset. That dataset has prices with no size and no side, so "it can mark a position but not fill one", and the contract replay reads only `kalshi` and `polymarket` (`event_contracts.DATASETS`). A fill model for it is the maintainer's decision, so this unit uses another of the draw's tickers, `KALSHI-FED`, with a signal that no prediction-market strategy reads yet: the 3-month Treasury bill yield (FRED's `DTB3`).

## The claim

When the 3-month Treasury bill yield moves 15 basis points or more over four weeks, Kalshi's Fed decision markets that close one to three months later have not moved far enough. So buy the side of each such market that the bill move favours: yes ("the upper bound is above the threshold") after a rise, no after a fall. Do this as a taker who pays the fee, and hold the contract to the decision. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

- **The bill market prices the policy path first.** A 3-month bill yield is close to the mean policy rate expected over the next three months. Dealers, money funds and banks trade bills in billions each day, and they reprice them within minutes of each data release and Fed speech.
- **A far Kalshi Fed market trades little.** Its traders are mostly retail, and few will tie up money for months (Page and Clemen, 2013). `kalshi-fed-far-favourites` found 6,939 of 7,162 daily orders with no later taker trade on the favourite side. So a far market's last trade can be days old, and it may not show the news that moved bills.
- **Who loses:** the Kalshi traders who post or keep a quote at a price set before the news, and the takers who trade at it.

`kalshi-far-momentum` made +33.5% a dollar on its Fed positions when it followed Kalshi's own four-week moves. This unit asks whether a move that starts in the bill market, not in Kalshi, also continues in Kalshi.

## The sources

- **Diercks, Katz and Wright (2026), "Kalshi and the Rise of Macro Markets",** FEDS 2026-010, dated February 12, 2026 (NBER Working Paper 34702, January 2026). It studies Kalshi's Fed, CPI and other markets "during the 2022-2025 period", and gives no exact last day of its sample, so the spec gives no `sample_end`. It finds that Kalshi's Fed forecasts "are an improvement over fed funds futures", with "slight improvement with about 60 days to go". This argues against the claim here: if Kalshi's far prices are as good as the futures', a bill move tells nothing that Kalshi doesn't already price. The backtest splits at the publication date (#1342).
- **Page and Clemen (2013),** "Do prediction markets produce well-calibrated probability forecasts?": far from expiry, few traders correct a price.

## The rule

Each day at 00:00 UTC, read DTB3 as known then. Let Δ be its last value less its last value 28 days or more before that.

- If Δ ≥ +0.15 points, the side is yes. If Δ ≤ −0.15 points, the side is no. Otherwise buy nothing.
- For each Kalshi Fed decision market (`KALSHI-FED`) with a threshold in its id, that closes from 30 to 100 days later, and whose side's last traded price is from 15c to 85c, buy that side with 2% of the bankroll, as a taker who pays Kalshi's fee.
- Hold each contract to its payout. The replay buys a market at most once.

Parameters: `min_days_to_close: 30`, `days_to_close: 100`, `lookback: 28`, `move: 0.15`, `low: 0.15`, `high: 0.85`, `stake: 0.02`. The window and stake are those of `kalshi-far-momentum` and `kalshi-fed-far-favourites`, so the three compare.

## The result expected, and what refutes it

Expected: a return a year above bills' after fees, with most of the orders in 2022 and 2023, when bills moved most, and in the 2024–2025 cutting cycle. A verdict of `candidate` or better holds the claim. Any of these refutes it: a return a year at or below bills', a `rejected` verdict, or a loss in the span after February 12, 2026, which the source didn't see.
