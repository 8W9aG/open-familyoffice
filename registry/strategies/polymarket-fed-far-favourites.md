# Buy the favourite side of Polymarket's Fed markets one to four months out

Draw `draw-1230154403`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, has prices with no size or side, so the contract replay can't fill it (`open_familyoffice/data/markets/polymarket_prices.py`). `KALSHI-GDP` has more than 15 units, and nearly all of their orders found no trade to fill at. So this unit registers a new ticker, `POLYMARKET-FED`, on a registered dataset: Polymarket's markets with the tag `fed-rates`, with every trade. This thesis was committed before any code was written or any test was run. Only the number of the markets, their opening and closing times and the size of the files were read first. No price or payout was read.

## The claim

In Polymarket's markets on the Federal Reserve, a side priced from 75c to 95c one to four months before the close wins more often than its price says, by more than the bill rate over the wait and Polymarket's taker fee. So buy the favourite side of each such market and hold it to its payout. The bankroll's mean excess return over bills is above 0.

## The mechanism

A contract pays only when it settles, so its buyer gives up the interest on the price until then. Page and Clemen (2013) model traders who discount the future. They won't pay the full chance of a favourite far from expiry, because it ties up nearly a dollar a contract. So far from expiry, favourites are too cheap and long shots too dear, and the bias shrinks as expiry nears. The buyer of the favourite is paid for the wait. The losers are the buyers of long shots, who pay for a surprise that the Fed seldom delivers, and the holders of favourites who sell early to free their money.

Polymarket should show this bias at least as well as Kalshi. Its balances earn nothing by default, and its traders have crypto uses for their dollars, so their discount rate is likely higher.

**Why a new venue.** `kalshi-fed-far-favourites` and `kalshi-fed-long-dated-favourites` tested the same claim on Kalshi. The favourites won a little more often than their price in both, and the harness rejected both. In the second, 11,325 of 11,592 daily orders found no taker trade on their side, so little money was at stake. Polymarket's Fed markets have 5.4 million trades in 1,144 markets (`papers/polymarket-wallet-wide-ranking/`), so an order should fill far more often. The test asks whether the lack of fills hid the edge, or whether there was no edge.

## The sources

- Page and Clemen (2013), "Do Prediction Markets Produce Well-Calibrated Probability Forecasts?", *The Economic Journal* 123(568), reviewed in `docs/literature/prediction-market-calibration.md`. Its Intrade contracts started from August 2002 to February 2007. It was published in May 2013. The spec gives the last day of the first month and the first day of the second. Polymarket's markets here start in December 2023, so the whole test is after the source.
- Le (2026), "Decomposing Crowd Wisdom", reviewed in `docs/literature/crowd-wisdom-calibration.md`: prices are more compressed toward 50c the further off the close is, and political prices most of all, on Kalshi and Polymarket. It tests no trading rule.
- Kampakis, Sun and Firoozye (2026), reviewed in `docs/literature/polymarket-efficiency.md`, speaks against a simple test of this: weighted by count, Polymarket's favourites were too dear 7 days out, and weighted by volume they were too cheap. The replay fills only against real trades, so it is nearer to the volume weighting.

## What the dependency graph says

The graph holds price series and macro series, not event contracts, so no edge points at this ticker, and it has no research report yet. The rule uses no edge.

## The exact rule

The parameters are those of `kalshi-fed-long-dated-favourites`, with no change, so nothing was chosen for this venue.

- Series: `POLYMARKET-FED`, every Polymarket market in an event with the tag `fed-rates`. Most are one outcome of one meeting, such as a cut of 25 basis points. Some are on the number of cuts in a year, or on who will lead the Fed.
- Decision: once a day at 00:00 UTC, for each open market that is scheduled to close from `min_days_to_close` = 30 to `days_to_close` = 120 days later. Each market is bought at most once.
- Side: the last traded price of the first outcome. From `low` = 0.75 to `high` = 0.95, buy the first outcome. From 0.05 to 0.25, buy the second. Else buy nothing.
- Stake: `stake` = 2% of the bankroll for each market.
- Fill: as a taker, at the prices of later trades on the same side within a day, up to each trade's size less the replay's haircut of 8.5%. Each fill pays the fee of `polymarket-economics` on its date.
- Exit: none. Each contract is held to its payout.
- Idle cash earns the bill rate, and open positions earn nothing. The benchmark is cash.

## The family

This is the same idea on a new venue, not a new idea. So the spec names the family `kalshi-fed-far-favourites`, and the deflated Sharpe ratio counts every trial of that family.

## The result expected, and what refutes it

Expected: most orders fill within a few days, so the mean gross exposure is well above the 5.6% of the Kalshi unit. The favourites return a few percent on each dollar after fees, and the Sharpe ratio over bills is above 0. The outcomes of one meeting settle together, so losses come in clusters.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects the rule. If the orders fill and the edge is still not there, the lack of fills did not hide it on Kalshi either.
