# Finding alpha in prediction markets

**Citation.** Diego Domenig (independent researcher). "Finding alpha in prediction markets". [Project page](https://www.diegodomenig.com/projects/prediction-markets/), data retrieved 14 December 2026. Its sports numbers come from the author's working paper, "Efficient Prices, Costly Trades: Pricing and Liquidity Provision in Sports Prediction Markets", December 2026, 30 pages. The paper, the code and the result tables are in [diegomdomenig/PredictionMarkets](https://github.com/diegomdomenig/PredictionMarkets), which has no licence file. The raw data are not released.

It has no venue and no peer review. The paper states no funding. It says that Anthropic's Claude assisted with the data collection, the analysis and the drafting.

**Status.** **Planned.** #3643 would stop a Kalshi series whose close time depends on the result, which is the source's most useful finding here. #3641 and #3642 hold reviews of the author's two other papers.

**Read.** Read on 19 December 2026 by a model (Claude), from the project page and the repository at commit `61b39e3`. I have the page and the paper's main sections in their own words, from the PDF's text layer. I did not read every appendix table, and I did not see the figures as images. I read the result tables that I cite, and parts of the repository's notes and referee report. I read the short paper on resting bids in full, and use it here only for the close time. I did not run the code. #3636 says that the project has no paper or code, which is wrong.

## Summary

**Claim.** Kalshi's game-winner markets are efficient at the mid price. Takers lose, and most of their loss is the fee. Several apparent edges came from errors of measurement.

**Method.**

- **The data.** Every trade in Kalshi's game-winner markets in 15 leagues, from April 2025 to December 2026. That is 299 million trades, $28 billion of taker volume and 23,142 games.
- **The matching.** Each game is matched to ESPN's play-by-play. For 631 games of December 2026, it is also matched to Polymarket's prices.
- **The returns.** Dollars won or lost per dollar paid, held to settlement, after Kalshi's fee. The fee is 0.07·p(1 − p) for a taker and a quarter of that for a maker.
- **The split of a taker's return.** Half the spread, the price's drift to the start, the closing price's error, and the fee.
- **The periods.** Games before 2026, and games in 2026. The intervals come from a bootstrap over games.

**Findings, as the source reports them.** The brackets are 95% intervals. Returns are for 2026 and weighted by dollar, unless the row says otherwise.

| Setting | Result |
| --- | --- |
| Takers before games, and in play, both periods | −4.2% and −2.7% |
| The same, before fees | −1.2% and −0.4% |
| The fee's share of the takers' loss: all trades, and before games | 82% and 71% |
| Takers before games, price 1c to 20c | −21.3% [−39.1, −0.1] |
| Price 20c to 50c | +1.5% [−6.8, +10.2] |
| Price 50c to 80c | −6.8% [−10.2, −3.5] |
| Price 80c to 99c | −0.9% [−4.9, +2.4] |
| Closing price's part of the loss at 50c to 80c | −3.4% [−6.5, −0.2] |
| The same part, with each game weighted equally | −0.9% [−2.1, +0.3] |
| Slope of outcomes on the closing price, US games | 1.00 [0.96, 1.05] |
| Matched minutes where Kalshi and Polymarket differ by over 3c | 0.09% |
| A new maker's order on the underdog, 6 hours before, optimistic fill | +1.3% [−1.4, +3.8] |
| The same, with the fee rounded up to a cent an order | −0.3% [−2.7, +2.3] |

The 50c to 80c loss has four parts, which sum to −6.76%. They are the closing price −3.44, the fee −2.72, half the spread −0.99 and the drift +0.39.

**The close time.** Kalshi closes a game's market 2 to 26 minutes after the last play, by league median. The delay and the game's length depend on how the game ends. The same trade, buying a favourite at 80c to 97c late in a 2026 game, gives three answers:

| Clock | Return |
| --- | --- |
| 10 minutes before the recorded close | +3.2% [+2.1, +4.3] |
| 10 minutes before the scheduled end | −1.2% [−3.6, +0.9] |
| After 90% of regulation time | −1.8% [−2.8, −0.8] |

## Where the claims go beyond the evidence

**The 82% is not the share before games.** The page puts the 4.2% loss beside "82% of takers' losses went to fees". The 82% covers all trades, and most of the money trades in play. Before games the share is 71%.

**The page shows dollar weights in its price table, and game weights change the picture.** The page gives the game-weighted figure only for favourites. The paper's tables have the rest:

| Price, before games, 2026 | By dollar | By game |
| --- | --- | --- |
| 20c to 50c, after fees | +1.4% (+1.5% above, on slightly more trades) | −7.4% [−9.5, −5.3] |
| 50c to 80c, after fees | −6.8% | −3.7% [−4.9, −2.4] |
| 80c to 99c, before fees | 0.0% | −10.9% [−12.1, −9.9] |

So the page's small gain on underdogs comes from a few large games. The top 1% of games hold 18% of the 2026 money on favourites. I found no discussion of the last row in the paper's main text. It is hard to square with closing prices that are right on average, so treat it as open.

**The second period is not a test.** The page says that an effect "has to show up in both" periods. The author had explored both periods before choosing the price bands. The paper says so, and calls the split a check of stability.

**The adjusted p-values count only part of the search.** The paper adjusts over four price bands. Its log has 22 hypotheses on these markets, and a scan of ten other categories. At four bands, the 2026 loss before fees has a p-value of 0.040 for favourites. No other band is under 0.36.

**The holdout plans came just before the results.** The plan for the baseball model was committed 94 seconds before its result. The paper gives both times.

**The maker result is a simulation.** It has no queue position, and each order is one contract. Rounding the fee matters only because the order is so small.

**The cross-venue result is 13 days long.** Most of its games are college basketball.

**Nobody can rerun it from the repository alone.** The scripts read data that the author doesn't release. The data are public, so a full rerun must download them again.

**Credit.** The author publishes the failures, the result tables and a critical referee report, whose author the file doesn't name. The paper corrected its claims after that report. The numbers that I checked on the page agree with the paper's tables. I trust them as careful descriptions of one sample, not as evidence of an edge.

## Use in this repo

**Our Kalshi units don't have this leak today.** `open_familyoffice/data/markets/kalshi.py` reads `close_time`, and each unit counts its `days_to_close` from it. The short paper shows that this is dangerous outside sports too. In politics, 35% of the markets that paid yes closed early, against 6% of those that paid no.

So I read the records of our four series from Kalshi's API on 19 December 2026:

| Series | Events | Settled contracts | Closed over a minute from the event's usual time |
| --- | --- | --- | --- |
| KXCPI | 66 | 543 | 1 |
| KXFED | 43 | 435 | 0 |
| KXGDP | 22 | 192 | 2 |
| KXPAYROLLS | 45 | 428 | 0 |

An event is one release or one meeting, and its contracts close together whatever they pay. The three exceptions are 5 hours and 4 minutes apart from the rest. They are `CPI-21NOV-T0.3`, and two contracts of July 2025's GDP. Most events close 1 to 5 minutes before the release. Four events, three of GDP and one of payrolls, closed 2 minutes to 3 hours after it. Two of those closed about a day before their scheduled end. The whole event moved, so the move doesn't favour one side.

**Nothing stops the next series from having it.** #3643 adds a check, and chooses a clock for a series that fails it. The scheduled end isn't a ready answer. For nine Fed events from 2021 to 2023, Kalshi's `expected_expiration_time` is over a day after the close, and up to a week.

**The close time belongs in `docs/soundness.md`.** Its prediction-market list asks for returns by time to resolution, but doesn't say which clock to use. #3643 adds that line, and a line on weights.

**The weights change how to state the bias.** `kalshi-makers-takers.md` gives −31.46% for takers. That is a mean over contract prices, where a 1c contract counts as much as a 99c one. Domenig's −4.2% is per dollar, on sports only. The two don't conflict, and neither is the loss of a typical game. A report should give the return by dollar and by event.

**The sign of the favourite's bias depends on the market.** Bürgi, Deng and Whelan find small gains for makers on contracts over 50c, over all categories to April 2025. Here moderate favourites lose, in sports. Our Kalshi favourites units trade Fed, CPI and GDP contracts, so this result doesn't count against them. It does say not to carry their rule into game markets. The harness has already rejected them:

| Unit | DSR, against 0.95 |
| --- | --- |
| `kalshi-fed-blackout-resting-favourites` | 0.443 |
| `kalshi-gdp-favourites-maker` | 0.281 |
| `kalshi-fed-resting-far-favourites` | 0.167 |
| `kalshi-fed-final-week-maker` | 0.151 |

**The cost model already covers the fee.** `open_familyoffice/fees/rules.py` charges 0.07 or 0.0175, rounded up to the cent on each fill. Kalshi's API shows maker fees and a multiplier of 1 for all four series today. Our orders are a share of the bankroll, so the rounding costs them far less than it costs one contract. The lesson is for a paper trade with tiny orders, where the rounding can be the whole edge.

**Makers earn what they hold, not what they are.** At one price, the gap between makers and takers is about the fee and the spread. So a maker unit must first show that its side is underpriced. A resting order then saves the cost, and gives part of it back, because it fills more often when the price falls.

**How to make it testable.** The favourite premium is already a formula: sell the favourite at 50c to 80c in the largest games. We hold no Kalshi sports series. The premium by game is −0.9% with an interval that includes zero, and the fee and the spread cost more. So I open no issue for a unit.

**A negative result worth keeping.** Public-data models for basketball and baseball did not beat the price. This agrees with `polymarket-efficiency.md`, and it sets a high bar for a sports model here.
