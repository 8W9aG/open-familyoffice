# Buy the favourite side of Kalshi's quarterly GDP markets 21 to 100 days before the close

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1204051446`: a revise draw for a quarterly strategy in the prediction markets market, of `kalshi-gdp-favourites`. This thesis was written before any test. This unit is a new trial in the family of `kalshi-gdp-favourites`. It does not replace that unit, or its maker revision `kalshi-gdp-favourites-maker`, whose results stay published.

## In brief

- **Claim:** Far from the close, Kalshi's GDP favourite wins more often than its price says, because buyers won't tie up money for months.
- **Rule:** From 100 to 21 days before each GDP market closes, buy yes at 80c to 95c or no at 5c to 20c with 5% of the bankroll, as a taker, and hold it to its payout.
- **Result:** Sharpe −0.33 and +3.0% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 3.8%; rejected.

## The claim

Far from the BEA's advance estimate, from 100 to 21 days before a Kalshi GDP market closes, the favourite side wins more often than its price says, by more than bills and Kalshi's taker fee. So buy the favourite side of each Kalshi GDP market once in that window, as a taker, and hold it to settlement. The bankroll's mean excess return over bills is above 0.

## What failed in the parent

`kalshi-gdp-favourites` bought the favourite side in each market's last 21 days, as a taker, and it was rejected: Sharpe −0.05, +3.6% a year against bills' +3.7%. Its maker revision, `kalshi-gdp-favourites-maker`, was also rejected: Sharpe −0.20. Two things failed in both:

- **The price.** In the last 21 days, the favourites at 85c to 97c won about 90% of the time, which is about what the price said. Near the close, the price was calibrated, so there was no gain to pay the fee.
- **The exposure.** Few orders filled (117 and 98 of 1,742), so the mean gross exposure was under 0.5%, below the harness's least of 1%.

This revision changes when the rule buys, not what it buys. It buys only before the parent's window, where the source below says that the favourite is underpriced. A position that is bought 21 to 100 days before the close is held for longer, so with the same stake the exposure is larger, and a market has more days in the window on which a taker trade can fill the order.

## The mechanism

A contract pays only at settlement, so a buyer gives up the interest on the price until then. Page and Clemen (2013) model traders who discount the future. Such traders pay less than the probability for a favourite far from expiry, because the favourite ties up nearly a dollar for each contract for a long time. So far from expiry, the favourite is underpriced and the long shot is overpriced, and the bias gets smaller as expiry comes near. That is the pattern that the parent found: near the close, its favourites were priced about right.

A GDP market suits this better than a Fed market. Kalshi lists a quarter's GDP markets months before the advance estimate, and until the last weeks, much of the quarter's data is not yet out. A buyer of the favourite then waits up to three months for the payout, and pays the interest on almost a dollar for that time. The buyers of the long shot pay a small price for a large miss and are the losers.

`kalshi-fed-far-favourites` tested this rule on Kalshi's Fed markets and was rejected, with a Sharpe ratio of +0.01. Its revision, `kalshi-fed-long-dated-favourites`, gave +0.35 and was also rejected. So the result on Fed markets is weak but not negative. A Fed decision is guided by the committee for weeks before it, so its market may be priced well far from the meeting. A GDP print is not guided. So this unit tests the same mechanism where it may be stronger.

## The sources

- Page and Clemen (2013), "Do Prediction Markets Produce Well-Calibrated Probability Forecasts?", *The Economic Journal* 123(568), reviewed in `docs/literature/prediction-market-calibration.md`. On Intrade contracts that started from August 2002 to February 2007, prices were biased toward 0.5, and more so far from expiry. The source gives its sample end as February 2007 and its publication as May 2013, with no day for either. So, as in `kalshi-fed-far-favourites`, the spec gives `sample_end: 2007-02-28` and `published: 2013-05-01`, the last day and the first day of those months. Kalshi's GDP markets start in 2021, so the whole test is after the source.
- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`: a favourite–longshot bias on Kalshi, with cheap contracts that win much less often than their price says.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`: the bias in betting markets, and the warning that it isn't an edge by itself once the take is paid.

## The exact rule

- Series: Kalshi's `KXGDP`, with its earlier `GDP-` markets (`KALSHI-GDP`). Each market is one threshold for one quarter.
- Decision: once a day at 00:00 UTC, for each market that is open and closes from `min_days_to_close` = 21 to `days_to_close` = 100 days later. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. If it is from `low` = 0.80 to `high` = 0.95, buy yes. If it is from 1 − `high` = 0.05 to 1 − `low` = 0.20, buy no. Else buy nothing. This is the band of `kalshi-fed-far-favourites`. Page and Clemen's model puts no buyer above about 95c when the expiry is far, because above it the gain doesn't pay for the wait.
- Stake: `stake` = 5% of the bankroll per market, at the time of the decision, as in the parent.
- Fill: as a taker, only at the prices of later trades in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

The step is the `step` of `kalshi-fed-far-favourites`, with this spec's parameters. The window and the band are taken from that unit and the stake from the parent, before the test. They are not searched.

## The result expected, and what refutes it

Expected: the favourites win more often than their mean price, by more than the fee and the interest over the wait. This gives the bankroll a small excess over bills, with a mean gross exposure above 1%.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it.

## The test

`scripts/backtest.py kalshi-gdp-far-favourites --family` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's GDP markets, from July 2021 to 4 December 2026, with the parent's stored `KALSHI-GDP` series. It ran once. The same command reran the parent and `kalshi-gdp-favourites-maker`, so that each record counts the family's 3 trials.

## The result

**Rejected.** The bankroll earned +2.8% a year, against bills' +3.7% a year, with a Sharpe ratio of −0.55 and a drawdown of 3.8% (`backtests/kalshi-gdp-far-favourites.json`). The deflated Sharpe ratio is 0.006, against the level of 0.95, over 3 trials, and StepM doesn't reject. The mean excess over bills is below 0. The mean gross exposure was 1.40%, which passes the harness's least of 1%. Fees were 0.42% of the starting capital.

The rule gave 4,988 orders, and 152 of them filled at later taker trades. A market that got no fill on one day was ordered again the next, so the orders count each market's days, not its markets. 147 positions settled. Their favourites won 122 times, 83%, and 25 lost the whole stake. The mean return on each dollar staked was −3.8% after the fee, against the parent's −2.1%.

**The thesis did not hold.** The revision fixed the exposure, but not the price. A loss of 3.8% on each dollar staked, of which the fee is a small part, means that the favourites won less often than the prices paid for them said. So far from the close the favourites were, if anything, overpriced. The interest over the wait did not make them cheap. One to three months before the advance estimate, much of the quarter's data is still to come, and a threshold that the market favoured was crossed in 25 of 147 positions. This matches the Fed version, `kalshi-fed-far-favourites`, whose result was also about zero.

**After the source.** Page and Clemen's sample ends in February 2007, and Kalshi's GDP markets start in 2021, so the whole test is after that source. The harness's check gives a Sharpe ratio of +1.62 against bills' +40.63, with a mean excess of −0.003% a day. Bürgi, Deng and Whelan's sample ends in April 2025. Before May 2025, the bankroll's excess over bills was −0.35% a year, with a Sharpe ratio of the excess of −0.46. After it, the excess was −2.30% a year, with a Sharpe ratio of the excess of −0.80, over about 19 months. So the edge did not hold on either side.

## What it had to do without

- **No order book.** An order fills only at later trades in which a taker bought the same side. The replay recorded 152 fills from 4,988 requests. The other 4,836 requests could include skipped repeats. A quoted ask would fill more often, at a price that may be worse.
- **No independent nowcast.** The rule reads the favourite from Kalshi's own price. Far from the close, a nowcast such as GDPNow, kept as each was published, would show which thresholds the data had settled and which were still open.
- **A short sample.** About 22 quarters, with about ten thresholds each.

## Datasets wanted

The parent's `wanted` entries cover both: Kalshi's historical order book, and the Atlanta Fed's GDPNow nowcasts as published. They are under `wanted` in the parent's spec, so this spec doesn't repeat them.

## Literature

`docs/literature/prediction-market-calibration.md`, `kalshi-makers-takers.md` and `favourite-longshot-bias.md` cover the sources. Open issues already cover the Kalshi calibration studies (#943) and GDPNow's model paper (#1769), so no new literature issue was opened.
