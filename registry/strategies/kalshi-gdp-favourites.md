# Buy the favourite side of Kalshi's quarterly GDP markets in their last three weeks

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1203183316`: an explore draw for a quarterly strategy in the prediction markets market. This thesis was written before any test. The draw suggested Polymarket's daily Bitcoin markets first. The contract replay doesn't read Polymarket yet (#1752). Kalshi's CPI, payrolls and Fed series already have many units. So this draw registers Kalshi's GDP series, `KXGDP`, as the ticker `KALSHI-GDP`. Its markets settle once a quarter, on the BEA's advance estimate. The strategy decides once a day, but it buys each market at most once, in the market's last 21 days, and holds it to its payout.

## In brief

- **Claim:** Before the BEA's advance estimate, Kalshi's GDP favourite wins more often than its price says, because the data behind it are mostly public.
- **Rule:** In each GDP market's last 21 days, buy yes at 85c to 97c or no at 3c to 15c with 5% of the bankroll, as a taker, and hold it to its payout.
- **Result:** Sharpe −0.05 and +3.6% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 4.5%; rejected.

## The claim

In the last three weeks before the BEA's advance estimate of a quarter's GDP growth, the outcome that Kalshi's GDP markets favour wins more often than its price says. So buy the favourite side of each Kalshi GDP market in its last 21 days, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

The advance estimate of GDP is not a surprise in the way that a CPI or payrolls print is. It sums monthly data that are mostly public before it: retail sales, industrial production, trade, inventories, construction spending and the price indexes. Public nowcasts, such as the Atlanta Fed's GDPNow and the New York Fed's Staff Nowcast, turn those data into a forecast of the advance estimate, and they update after each release. In the last three weeks before the advance estimate, most of the quarter's third month is in. So the outcome is close to known for a threshold that is far from the nowcast.

Bürgi, Deng and Whelan find a favourite–longshot bias on Kalshi: cheap contracts win much less often than their price says, and dear contracts slightly more often. A GDP market in its last three weeks puts the two together. The buyers of the cheap side pay for a large miss of the nowcast, and the rule sells to them by buying the dear side. The losers are the buyers of the long shot.

The rule is in the same family of ideas as `kalshi-macro-favourites` (CPI and payrolls, rejected, Sharpe −0.63) and `kalshi-fed-final-week-favourites` (Fed, rejected, Sharpe +0.28, with too little exposure). It differs from each in its series and in one way of its rule:

- A CPI or payrolls print comes from a survey that is mostly unknown until its release. The advance estimate of GDP is built mostly from data that are public before it.
- The Fed unit held almost nothing: 43 of 420 orders filled, and its mean gross exposure was 0.17%. A GDP quarter has fewer markets than a year of Fed meetings. So this rule buys over a longer window, 21 days, and stakes more on each market, 5%, so that its exposure can pass the harness's least of 1%. These values are chosen here, before the test, and they are not searched.

So this unit is a new trial, not a revision of either, and its spec names no `family`.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. On Kalshi's contracts from 2021 to April 2025, the return falls with the price: contracts at 10c or less lost over 60%, and takers lost much more than makers. The source states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand.
- The Atlanta Fed's GDPNow and the New York Fed's Staff Nowcast: public nowcasts of the advance estimate. They are the mechanism's evidence that the outcome is mostly known before the release. Their page could not be read here, so this thesis states no number for their accuracy.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`: the bias in betting markets, and the warning that it isn't an edge by itself once the take is paid.

## The exact rule

- Series: Kalshi's `KXGDP` (the BEA's advance estimate of a quarter's real GDP growth, seasonally adjusted and annualised), with its earlier `GDP-` markets. Each market is one threshold for one quarter, such as "growth is above 2.0%".
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 21 days. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. If it is from `low` = 0.85 to `high` = 0.97, buy yes. If it is from 1 − `high` = 0.03 to 1 − `low` = 0.15, buy no. Else buy nothing. This is the band of `kalshi-macro-favourites`.
- Stake: `stake` = 5% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee, 0.07 × C × P × (1 − P) rounded up to the cent, is paid on each fill.
- Exit: none. Each contract is held to its settlement, and pays 1 or 0 (or the fraction that Kalshi pays) at the time of its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

The step is the `step` of `kalshi-macro-favourites`, with this spec's parameters.

## The result expected, and what refutes it

Expected: a return on the money staked of a few percent after fees in each quarter, which gives the bankroll a small excess over bills, with rare losses of the full stake when the advance estimate misses the nowcast by much.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it.

## The test

`scripts/backtest.py kalshi-gdp-favourites` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on 225 Kalshi GDP markets, from July 2021 to 3 December 2026. `scripts/pull_series.py KALSHI-GDP` pulled them for this PR: 215 markets traded, with 121,873 trades. The step is the `step` of `kalshi-macro-favourites`, with this spec's parameters. It ran once.

## The result

**Rejected.** The bankroll earned +3.6% a year, against bills' +3.7% a year, with a Sharpe ratio of −0.05 and a drawdown of 4.5% (`backtests/kalshi-gdp-favourites.json`). The deflated Sharpe ratio is 0.45, against the level of 0.95, over one trial, and StepM doesn't reject. The mean excess over bills is below 0. The mean gross exposure was 0.49%, under the harness's least of 1%, even with the longer window and the larger stake. Fees were 0.64% of the starting capital.

The rule gave 1,742 orders, and 117 of them filled at later taker trades. A market that got no fill on one day was ordered again the next, so the orders count each market's days, not its markets. 117 positions settled. Their favourites won 105 times, 90%, and 11 lost the whole stake. The mean return on each dollar staked was −2.1% after the fee.

**The thesis did not hold.** At prices of 85c to 97c, a win rate of 90% is about what the price says, so the favourites were not underpriced, and the fee made the trade lose. The advance estimate missed the market's favourite by more than a threshold step often enough to cancel the gain. This matches `kalshi-macro-favourites` on CPI and payrolls, and not `kalshi-fed-final-week-favourites`, whose favourites won 95%. A GDP print is closer to a data surprise than to a guided Fed decision.

**After the source.** The main source's sample ends in April 2025. Without the bills, the bankroll's excess was −0.20% a year before May 2025, with a Sharpe ratio of the excess of −0.20, and +0.21% a year after it, with a Sharpe ratio of +0.05. The span after it has about 19 months and six GDP releases, so neither side is evidence of an edge. The spec gives no `source` dates, because the paper states months only, so the harness's split doesn't run.

## What it had to do without

- **No order book.** An order fills only at later trades in which a taker bought the same side. The replay recorded 117 fills from 1,742 requests. The other 1,625 requests could include skipped repeats. A quoted ask would fill more often, at a price that may be worse.
- **Taker fills only.** The paper's makers earned more than its takers. A maker version needs the order book to know when its limit would fill.
- **No independent nowcast.** The rule reads the favourite from Kalshi's own price. The Atlanta Fed's GDPNow nowcasts, kept as each was published, would let the rule buy only where the nowcast is far from the threshold and Kalshi's price is below the nowcast's probability.
- **A short sample.** About 22 quarters, with about ten thresholds each.

## Datasets wanted

Kalshi's historical order book, for fills at the quote and a maker version. The Atlanta Fed's GDPNow nowcasts as published, for an independent probability of each threshold. Both are under `wanted` in the spec.

## Literature

`docs/literature/kalshi-makers-takers.md` and `favourite-longshot-bias.md` cover the sources. Open issues already cover the Kalshi calibration studies (#943). #1769 asks for a review of GDPNow's model paper (Higgins, 2014), whose page could not be read here.

## Note, 3 December 2026

`kalshi-gdp-favourites-maker` (draw `draw-1203225111`) revised this unit as a maker, with the same parameters, and was rejected. With the family's 2 trials, this unit's deflated Sharpe ratio is 0.40, and its verdict stays rejected.

## Note, 4 December 2026

`kalshi-gdp-far-favourites` (draw `draw-1204051446`) revised the family to buy the favourites 21 to 100 days before the close, and was rejected. With the family's 3 trials, this unit's deflated Sharpe ratio is 0.26, and its verdict stays rejected.
