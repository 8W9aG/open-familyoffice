# Bid as a maker for a favourite Kalshi Fed, CPI or payrolls side at its five-day low, between releases

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1208034031`: a revise draw for an hourly strategy in the prediction markets market. It revises `kalshi-quiet-dip-buy` as a new trial (the fourth) in the `kalshi-hourly-dip-buy` family. This thesis was written before any test.

`kalshi-quiet-dip-buy` removed the final week before each release (`min_days` = 7) from `kalshi-hourly-dip-buy`. That moved in the direction its mechanism predicted: the loss per dollar staked narrowed from 9.9% to 3.2%, and settled positions won 53.6% of the time against a mean cost of 56.5c with the taker fee. Still, the unit was rejected. Three concrete failures drove that rejection:

1. **The taker fee erased a near-breakeven entry.** Crossing as a taker paid `0.07 × C × P × (1 − P)` per fill—about 3% of the stake near 55c and up to 5.95% at 15c. The third trial in the family (`kalshi-dip-bounce`) tried a maker bid, but it put the final release week back in and sold five days later as a taker, paying a taker exit fee and losing 15.7% per dollar on early sales against 2.4% on contracts held to payout. Neither trial tested a maker bid held to settlement between releases.
2. **Buying longshots (15c to 49c) fought both the favourite–longshot bias and Kalshi's fee curve.** Dujava (2026) bought only high-probability favourites (the "No" side of unlikely events). Bürgi, Deng and Whelan (2025) show that Kalshi's fitted profit crosses zero at 51c, with steep losses on cheap contracts and positive post-fee maker returns (+1.9%) only at 50c and over. Page and Clemen (2013) show that far from expiry, capital lock-up underprices favourites and overprices longshots. Kalshi's fee as a share of the stake is also proportional to `(1 − P)`, so cheap contracts pay far higher percentage fees than favourites.
3. **One-hour order expiry starved the strategy of fills and exposure.** In `kalshi-quiet-dip-buy`, 6,834 of 7,179 orders found no fill within one hour, leaving mean gross exposure at 0.75%, below the harness's 1% floor.

This revision keeps `kalshi-quiet-dip-buy`'s quiet window (7 to 30 days before close), its five-day low signal, its three macro series and its hold-to-settlement exit, and changes those three points: it restricts entries to the favourite side (50c to 85c), rests a maker bid at the dip price for up to 24 hours (never past seven days before close) and stakes 5% of the bankroll per market. It does not use the post-hoc CPI-yes split noted in `kalshi-quiet-dip-buy`'s write-up.

## In brief

- **Claim:** Resting a maker bid on a favourite Kalshi Fed, CPI or payrolls side at its five-day low between releases beats bills.
- **Rule:** Each hour, from 30 to 7 days before close, bid at a 50c to 85c side's five-day low for 24 hours with 5% of capital, held to payout.
- **Result:** Sharpe +0.20 and +4.9% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 12.1%; rejected.

## The claim

When the favourite side (50c to 85c) of a Kalshi Fed, CPI or payrolls market trades at its lowest price of the last five days, from 30 to 7 days before the market closes, resting a maker bid at that low for up to 24 hours and holding any fill to settlement earns more than the bill rate on the bankroll after Kalshi's maker fee.

## The mechanism

Between releases, little scheduled macro news arrives, so a dip in a thin contract's favourite side more often reflects an impatient seller paying for immediacy—or a buyer overpaying for the cheap longshot side—than a permanent shift in the event's probability. Two forces compound on the favourite side between 30 and 7 days out:

- **Liquidity provision at one-quarter the fee.** Resting a maker bid at the five-day low lets impatient sellers and longshot buyers cross into the bid instead of paying the spread and the full taker fee. Kalshi's maker fee (`0.0175 × C × P × (1 − P)`) is one-quarter of the taker fee, and at 50c to 85c it amounts to 0.26% to 0.88% of the stake rather than 1.05% to 5.95%.
- **Favourite–longshot calibration away from expiry.** Present-biased traders avoid locking up 50c to 85c per contract for one to four weeks, while longshot buyers overpay for cheap upside (Page and Clemen, 2013; Bürgi, Deng and Whelan, 2025). Taking the favourite side when it dips avoids the negative expected return on 15c to 49c longshots.

The losers are the sellers who dump a favourite into a thin book between releases and the takers who buy the corresponding 15c to 50c longshots. The main risk is adverse selection: in the contract replay, a maker bid fills only when a later taker sells strictly below the limit price, which selects for dips that continue falling. Holding to settlement between releases tests whether the lower maker fee and the favourite-only filter overcome that adverse selection.

## The sources

- Dujava, C. (2026), "Exploiting mean-reversion in decentralized prediction markets: evidence from Polymarket binary contracts", Quantpedia blog, reviewed in `docs/literature/polymarket-mean-reversion.md`. Sample end: 1 January 2026. Published: 17 April 2026. Buys high-probability "No" contracts at their X-day rolling minimum (with X of 5, 10 or 20 days).
- Bürgi, C., Deng, W. and Whelan, K. (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. Fitted Kalshi profit crosses zero at 51c; makers lose far less than takers and earned +1.9% after fees on contracts priced 50c and over.
- Page, L. and Clemen, R. T. (2013), "Do Prediction Markets Produce Well-Calibrated Probability Forecasts?", *The Economic Journal* 123(568), pp. 491–513, reviewed in `docs/literature/prediction-market-calibration.md`. Far from expiry, favourites are underpriced and longshots overpriced.
- Bixhili, C. (2026), "Contract-Level Informational Efficiency in Prediction Markets: Measurable Ex Post, Not Predictable Ex Ante", SSRN 7673098, reviewed in `docs/literature/kalshi-contract-efficiency.md`. Finds that naive contrarian rules lose on Kalshi after fees and spread; supplies the counter-expectation that price-dip rules fail even with lower costs.
- The family: `kalshi-hourly-dip-buy` (Sharpe −0.54, rejected), `kalshi-quiet-dip-buy` (Sharpe −0.25, exposure 0.75%, rejected) and `kalshi-dip-bounce` (Sharpe −0.95, exposure 0.30%, rejected).

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS` markets, with their earlier series (`KALSHI-FED`, `KALSHI-CPI`, `KALSHI-PAYROLLS`).
- Decision: once an hour, on the hour (UTC), for each open market that closes strictly more than `min_days` = 7 days and at most `days_to_close` = 30 days after the decision. Each market is bought at most once.
- Fresh: only a side that traded in the last `fresh` = 1 hour, at price `p` rounded to the cent.
- Low: `m` is the lowest price of that side in the market's trades from `lookback` = 5 days before the decision to strictly before `fresh` before it. With no such trade, the market is skipped. If `p ≤ m`, the side is at its five-day low.
- Price band: `p` from `low` = 0.50 to `high` = 0.85 (favourites only, staying below the 85c–97c deep-favourites band).
- Entry: a maker's limit bid for that side at `limit = p`, with `stake` = 5% of the bankroll, resting until `min(at + rest, closes − min_days)` where `rest` = 24 hours. The replay keeps the unfilled part of the order on the book across hours until that time (`Order.until`). It fills only at later trades in which a taker bought the other side at a price for this side strictly below `p`, at `p`, up to each trade's size, and pays Kalshi's maker fee.
- Exit: none. Each filled contract is held to its settlement. Idle cash earns the bill rate.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: filtering out longshots below 50c, switching from taker to resting maker fills (cutting the fee to one-quarter) and letting bids rest for 24 hours with a 5% stake lifts mean gross exposure above the harness's 1% floor and turns the parent's −3.2% return on stake positive, earning more than bills on the bankroll.

The claim is refuted if the mean excess return over bills is at or below 0, if mean gross exposure remains below 1%, or if the harness rejects the strategy over the four-trial family. A negative return on stake even for 50c to 85c maker bids between releases would show that adverse selection—filling only when sellers trade through the five-day low—outweighs both the maker fee advantage and the favourite–longshot bias, consistent with `kalshi-dip-bounce` and Bixhili (2026).

## The test

`scripts/backtest.py kalshi-quiet-dip-maker --family` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets from 2 July 2021 to 8 December 2026, deciding each hour. Positions are marked and settled at 00:00 UTC, giving 1,986 daily periods. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_quiet_dip_maker.py`, which filters open markets to those closing strictly more than `min_days` days away, invokes `kalshi_hourly_dip_buy.step` with `low = 0.50` and `stake = 0.05`, and attaches a maker `limit` at the side's last traded price rounded to the cent and an `until` deadline at `min(at + rest, closes - min_days)`. Its unit tests are in `tests/test_kalshi_quiet_dip_maker.py`. The family now has four trials, and the records of `kalshi-hourly-dip-buy`, `kalshi-quiet-dip-buy` and `kalshi-dip-bounce` were rerun to count all four; none of their verdicts changed.

The position-level breakdown by series and side below came from replaying the same stored data and run timestamp after the test with a wrapper around `event_replay.fill`.

## The result

**Rejected.** The bankroll earned +4.8% a year (+29.2% total), against Treasury bills' +3.7% a year (+22.0% total), with an excess Sharpe ratio of +0.18, volatility of 7.5% and a maximum drawdown of 12.1% (`backtests/kalshi-quiet-dip-maker.json`). Every structural change moved in the direction the mechanism predicted:

- **Exposure and fills cleared the harness floor.** Of 3,137 resting maker bids, 318 filled (10.1%, against 4.8% in `kalshi-quiet-dip-buy`), lifting mean gross exposure from 0.75% to 2.35% (above the 1% floor) with 88.5% time in market.
- **Fees fell despite 2.5× larger stakes.** Maker fees totalled 1.27% of starting capital, down from 1.80% in `kalshi-quiet-dip-buy` and 2.25% in `kalshi-dip-bounce`.
- **Excess return over bills turned positive.** Mean daily excess over bills was +0.0036% (+1.1% a year), passing the `excess after costs and tax` check—the first trial in the four-trial family to beat bills.

The edge is far too small and noisy to survive testing, so the harness rejected it: the deflated Sharpe ratio is 0.225 against the 0.95 threshold over 4 trials, and StepM does not reject alpha against zero at 10% family-wise error. The lower tail exponent is 1.22 ± 0.12 (more than two standard errors below 4), reflecting skewed binary payouts where 5% stakes on 50c to 85c favourites earn modest gains when right and suffer full-stake losses when macro releases surprise.

After the sample end of Dujava (2026), 1 January 2026, the `after the source` check reads 341 periods with a Sharpe ratio of +0.68 and mean excess of +0.007% a period, compared with +0.003% a period over the 1,645 periods on or before that date. Eleven months of noisy data do not change the full-sample rejection.

Of the 318 filled positions, 312 settled by the run date. They won 64.7% of the time at a mean cost of 69.3c per contract including fees. Equal-weighted across settled positions, the mean return was −5.8%, showing that a typical maker fill at a five-day low still suffers adverse selection—filling only when sellers trade through the bid—that exceeds the fee reduction. Dollar-weighted across total money staked, the return was +4.5%, because larger fills (where heavier selling filled more of the 5% budget) won more often than thin partial fills. By series (dollar-weighted return on dollars staked, after maker fees):

| Series | Settled | Mean cost with fee | Won | Return per dollar |
| --- | --- | --- | --- | --- |
| CPI | 148 | 68.4c | 63.5% | −8.7% |
| Payrolls | 145 | 67.4c | 62.8% | +13.8% |
| Fed | 19 | 74.5c | 89.5% | +29.4% |

By side, yes favourites returned +8.9% per dollar (154 settled, 68.2% won at 67.8c) and no favourites returned −1.8% (158 settled, 61.4% won at 71.5c). Notably, the post-hoc CPI-yes gain observed in `kalshi-quiet-dip-buy` did not persist here: CPI lost on both sides (yes −5.1%, no −13.4%), while Payrolls yes (+25.5%) and the small Fed sample (+29.4% across 19 positions) drove the dollar-weighted gain. Across four trials—taker held to settlement, quiet-window taker, maker bounce, and quiet-window favourite maker—buying Kalshi macro five-day lows fails to produce a statistically reliable edge.

## What it had to do without

- **Historical order book.** Without bid–ask quotes and queue depth, the replay fills a resting maker bid only when a later taker trades strictly below the limit price, which drops 90% of bids and concentrates adverse selection.
- **Real economic release calendar.** The rule approximates the quiet span with a fixed seven-day cutoff before each market's close rather than actual CPI, payrolls, FOMC and leading-indicator (ADP, jobless claims) release dates.
- **Crisis coverage and Fed depth.** The 2021–2026 sample contains no financial crisis window and only 19 settled Fed positions.

## Literature

- Dujava (2026) is reviewed in `docs/literature/polymarket-mean-reversion.md`, Bürgi, Deng and Whelan (2025) in `docs/literature/kalshi-makers-takers.md`, Page and Clemen (2013) in `docs/literature/prediction-market-calibration.md`, and Bixhili (2026) in `docs/literature/kalshi-contract-efficiency.md`, so no new literature issue was opened.
