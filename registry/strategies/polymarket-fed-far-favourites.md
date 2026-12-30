# Buy the favourite side of Polymarket's Fed markets one to four months out

Draw `draw-1230154403`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, has prices with no size or side, so the contract replay can't fill it (`open_familyoffice/data/markets/polymarket_prices.py`). `KALSHI-GDP` has more than 15 units, and nearly all of their orders found no trade to fill at. So this unit registers a new ticker, `POLYMARKET-FED`, on a registered dataset: Polymarket's markets with the tag `fed-rates`, with every trade. This thesis was committed before any code was written or any test was run. Only the number of the markets, their opening and closing times and the size of the files were read first. No price or payout was read.

## In brief

- **Claim:** Far from the close, favourites in Polymarket's Fed markets win more often than their price says, by more than bills and the fee.
- **Rule:** From 120 to 30 days before the close, buy the side priced from 75c to 95c with 2% of the bankroll, as a taker, and hold it to its payout.
- **Result:** Sharpe +1.05 and +8.3% a year, against bills' +4.5% a year, from 2023 to 2026, with a drawdown of 4.0%; rejected.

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

## The test

`scripts/backtest.py polymarket-fed-far-favourites` replayed the rule on the 1,223 markets of `POLYMARKET-FED` from 8 December 2023 to 30 December 2026, 1,119 daily periods, with `open_familyoffice/betting/event_replay.py`. The step is `kalshi-fed-far-favourites`'s own (`open_familyoffice/strategies/polymarket/trading/polymarket_fed_far_favourites.py` imports it). It ran once. The series was refreshed on 30 December 2026 with the deployed task `pull-polymarket-wallets`.

The family now has seven trials, and the six Kalshi members ran again at their own dates to count the seventh. Their returns are the same, their deflated Sharpe ratios fell, and all six are still rejected.

## The result

**Rejected.** The rule made +8.3% a year net of costs and before UK tax, against bills' +4.5%. The Sharpe ratio was +1.05, the volatility 4.0% a year and the largest drawdown 4.0%. The mean excess over bills was +0.010% a day. Three checks failed:

- The deflated Sharpe ratio was 0.683 over the family's 7 trials, under the level of 0.95.
- StepM did not reject a zero alpha at a family-wise error of 10%.
- After UK tax, the monthly Sharpe ratio's gap over bills had a p-value of 0.105 over 37 months, above the level of 0.10.

By year, from the record's daily returns:

| Year | The rule | Bills |
| --- | --- | --- |
| 2024 | +3.7% | +5.2% |
| 2025 | +11.3% | +4.2% |
| 2026 | +10.1% | +3.9% |

The rule bought 474 markets. 376 have settled and 98 are open. The figures below weight each settled position by the dollars that it cost. The wait is the mean number of days from the decision to the payout.

| Group | Positions | Mean cost with fee | Won | Return on each dollar | Wait |
| --- | --- | --- | --- | --- | --- |
| All | 376 | 85.4c | 87.2% | +7.1% | 63 |
| Bought in 2024 | 48 | 82.1c | 79.2% | -1.1% | 66 |
| Bought in 2025 | 165 | 86.5c | 90.3% | +8.9% | 70 |
| Bought in 2026 | 162 | 85.1c | 86.4% | +9.9% | 55 |
| First outcome | 105 | 80.8c | 84.8% | +7.7% | 46 |
| Second outcome | 271 | 87.1c | 88.2% | +6.8% | 69 |

One position was bought in 2023, for 18 dollars. Bills paid about 0.8% over the mean wait, so the favourites paid far more than the wait cost. But the count and the dollars tell different stories. Counted market by market, the favourites won 87.2% of the time at a cost of 85.4c, a gap of 1.8 points. The return of 7.1% comes from the positions with the most money in them.

The outcomes of one meeting settle together, so the 376 positions are far fewer independent bets. They closed on 59 dates. A bootstrap over those dates gives a 90% interval of +1.9% to +11.9% for the return on each dollar. Markets on one path of rates can close on different dates, so the true interval is wider.

**The losses came when the Fed surprised.** The three worst closing dates were in 2024. The meeting of 18 September 2024 lost 3,353 dollars, when the Fed cut by 50 basis points. Markets that closed on 1 May and 12 June 2024 lost 3,984 dollars. On Kalshi, the favourites lost most in 2022, a year of fast hikes. So on both venues the losses came in clusters, when several favourites on the same path of rates were wrong together.

## Did the thesis hold?

**In sign, but not in proof.** The mean excess over bills was above 0, and the exposure was 13.3% on average, against 5.6% for the Kalshi unit. But the harness rejected the rule, and the thesis said that this refutes the claim. Three years hold about 24 meetings, one of the three years lost to bills, and this is the family's seventh trial.

**After the source.** Page and Clemen's data end in February 2007, so all 1,119 periods are after them. There the mean excess over bills was +0.010% a period, above 0.

**The thesis had one premise wrong.** It took from `kalshi-fed-long-dated-favourites` that 11,325 of 11,592 daily orders found no taker trade. That is not what the count means. The step orders a market again each day while its price stays in the band, and the replay counts the order even when it holds the market already. Counted by market, on this unit's store:

| Unit | Markets ordered | Markets filled | Median cost of a position | Money staked in all |
| --- | --- | --- | --- | --- |
| `kalshi-fed-long-dated-favourites`, 2021 to 2026 | 322 | 271 | 97 dollars | 123,634 dollars |
| This unit, 2023 to 2026 | 483 | 474 | 104 dollars | 236,568 dollars |

So Kalshi filled 84% of its markets too, and Polymarket filled 98%. On both venues, the limit is size. A full stake is about 2,000 dollars, and only 64 of the 474 positions here cost more than 1,900 dollars. An order takes only the trades of one day on its side, and then the market is closed to it. Polymarket put about twice the money to work in half the time, but its median position was no larger.

## What the unit had to do without

- **An order book.** The fills come from later trades, so a position is as small as one day's trades on its side. The ask and its size at the decision would show what a taker could really buy. There is no history of them, but the hourly tick keeps the books of each active contract strategy's markets, so it now records these from this unit's merge on.
- **A longer sample.** Polymarket's trades go back three years, to December 2023. That is about 24 meetings.
- **The tag's history.** The markets are those that have the tag `fed-rates` today. Polymarket can add a tag to a market later, and the data don't say when it did.
- **Exact fees in March 2026.** The fee model follows crypto's schedule, which starts on 5 March 2026 for new markets. Polymarket first named economics on 30 March 2026. So the test may charge a few weeks of fees that weren't due. All fees came to 110 dollars, or 0.11% of the starting capital.
- **Two payouts.** Two closed markets have no payout in the store.

## Literature

The three sources are reviewed in `docs/literature/`. No new source was read, so no literature issue was opened.
