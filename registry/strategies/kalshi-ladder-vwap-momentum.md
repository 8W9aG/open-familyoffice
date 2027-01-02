# Follow a week's volume-weighted move in a Kalshi Fed, CPI or payrolls market when the rest of its ladder moved the same way

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1216233811`: a revise draw for a monthly strategy in the prediction markets market. It revises `kalshi-weekly-vwap-momentum`, as a new trial in the `kalshi-momentum` family. This thesis was written before any test.

## In brief

- **Claim:** A week's 15c volume-weighted move in a Kalshi Fed, CPI or payrolls threshold continues when the rest of its ladder moved the same way.
- **Rule:** In a market's last 30 days, after such a move that its ladder shares, buy the side it favours at up to 85c with 2% of the bankroll, and hold it.
- **Result:** Sharpe -0.11 and +3.1% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 4.9%; rejected.

## The claim

A week's 15c move in the volume-weighted yes price of one threshold of a Kalshi Fed, CPI or payrolls ladder continues when the other thresholds of the same ladder moved the same way in that week. Then the side that the move favours wins more often than its price says, by more than Kalshi's taker fee, and the return on the bankroll is above the bill rate.

## What failed in kalshi-weekly-vwap-momentum

- Its result was Sharpe +0.04 and +3.8% a year against bills' +3.7%, rejected. Its positions earned +0.3% on each dollar staked, less than `kalshi-momentum`'s +1.0%.
- The volume rule kept the payrolls moves that continued (+40.4% on each dollar), but the 18 Fed positions lost 64.8% on each dollar, and CPI fell to +10.4%.
- Its write-up said: "The rule still can't tell a week's move on news ... from a week of one-sided order flow." Volume alone doesn't make that split: one trader with a view can trade 100 contracts a week in one market.

This revision adds one test of news to that rule, from data that the unit already reads. It keeps all three series, the 30-day window, the 100-contract least, the 15c move, the 85c cap and the 2% stake. It doesn't drop the Fed series, because that choice would be fitted to the earlier result.

## The mechanism

Each event of these series is a ladder of markets, one for each threshold: "above 4.25%", "above 4.50%", and so on. One number settles them all. News about that number moves its whole distribution, so it moves the yes price of every threshold near the centre the same way: higher CPI news raises each "above" price. One-sided order flow, such as one trader who spends a bounded amount on one threshold, moves only that threshold. Ottaviani and Sørensen (2015) show that a binary market underreacts to news when each trader can invest only a bounded amount. So the move that continues is the move on news. A move that the rest of the ladder shares is more likely to be news than a move in one threshold alone, which the earlier results suggest is noise that reverses. The losers are the traders who keep betting against the news.

## The sources

- Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. It is a theoretical model with no data sample, so it states no sample end. It was published in 2015.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, so any edge here must pay a taker's fee.
- `kalshi-ladder-arbitrage` reads the same ladders, by the threshold in each market's id.

## What the dependency graph says

`docs/tickers/KALSHI-FED.md` has no numbers block and no edges in its section 4. No report exists for KALSHI-CPI or KALSHI-PAYROLLS. The thesis uses no graph edge.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS`, with their earlier series, as their tickers name them.
- Ladder: the markets whose ids are the same once the threshold at the end (`-T4.25`, `-TN0.1`) is taken off. A market whose id ends in no threshold is not bought.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Move: p is the volume-weighted mean yes price of the market's trades in the last `lookback` = 7 days, and p0 is that price for the 7 days before them. A trade at the start of a span is not in it; a trade at its end is. A market is skipped when either span traded fewer than `min_contracts` = 100 contracts.
- Side: if p − p0 ≥ `move` = 0.15 and p ≤ `cap` = 0.85, the move is a rise. If p0 − p ≥ `move` and p ≥ 1 − `cap` = 0.15, the move is a fall. Else buy nothing.
- Ladder test: take every other open market of the same ladder for which both spans traded at least `min_contracts` contracts, and the mean of their changes p − p0. Buy yes after a rise only when that mean is above 0, and buy no after a fall only when it is below 0. A market with no such other market in its ladder is not bought.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: a mean excess return over bills above 0, with a higher return on each dollar staked than `kalshi-weekly-vwap-momentum`'s +0.3% and `kalshi-momentum`'s +1.0%, and a smaller loss on the Fed positions.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. It is also refuted as a revision if the return on each dollar staked is not above `kalshi-weekly-vwap-momentum`'s +0.3%: then the ladder test did not separate news from order flow.

## The test

`scripts/backtest.py kalshi-ladder-vwap-momentum --family` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets, from July 2021 to 16 December 2026. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_ladder_vwap_momentum.py`. It uses `kalshi-daily-vwap-reversal`'s volume-weighted price, `kalshi-momentum`'s side and `kalshi-ladder-arbitrage`'s threshold pattern. Its tests are in `tests/test_kalshi_ladder_vwap_momentum.py`. `--family` also ran the family's eight other members again, so that each record counts the family's 9 trials. No member's verdict changed: each is still rejected.

## The result

**Rejected.** The bankroll earned +3.2% a year, against bills' +3.7% a year. Its Sharpe ratio was -0.09, its drawdown 4.9%, and its mean gross exposure 1.1% (`backtests/kalshi-ladder-vwap-momentum.json`). The deflated Sharpe ratio is 0.02 over the family's 9 trials, against the level of 0.95, and StepM doesn't reject. The mean excess over bills is below 0. Fees were 2.8% of the starting capital. The whole span is after the source's publication in 2015, so the `after the source` check reads the same run: the mean excess is below 0 there too.

The thesis did not hold. The ladder test removed only 122 of the 999 orders, and 9 of the 174 filled positions. The positions that it removed had earned money. The return on each dollar staked fell from +1.2% to -2.6%, so the revision is refuted by its own test. The table comes from a separate replay of each series alone, with the same data and on the same day, for this unit and for `kalshi-weekly-vwap-momentum`. Wins are positions that paid anything. The return is the net result over the dollars staked, with fees.

| Series | Positions | Won | Return on each dollar | `kalshi-weekly-vwap-momentum` |
| --- | --- | --- | --- | --- |
| CPI | 112 | 74.1% | +7.8% | +11.7% on 118 |
| Payrolls | 32 | 68.8% | +39.6% | +39.5% on 33 |
| Fed | 17 | 35.3% | -71.1% | -63.9% on 18 |

These figures differ a little from the earlier write-up's table, because this run reads trades up to 16 December 2026. Almost every week with a 15c move on 100 contracts was a week in which the rest of the ladder moved the same way. So the ladder test can't separate those moves: a volume move in one threshold alone is rare. The ladder test kept 17 of the 18 Fed positions, and they lost 71.1% of each dollar. So the Fed moves that reverse are moves of the whole ladder: news that the price takes in at once, or overshoots, in a market's last month, not one-sided order flow. That disagrees with the mechanism of this thesis. A rule that drops the Fed series, or that fades its moves, would be a new trial in this family, and the counts here are small.

## What it had to do without

- Trades alone, not the order book. The replay recorded 165 fills from 877 requests. The other 712 requests could include skipped repeats.
- No news. The ladder is a test of news from the market's own prices, not from an outside source such as a CPI nowcast or an FOMC speech.
- A short sample with no crisis, and only 17 Fed positions.

## Literature

- Issue #1682 (open): a review of Ottaviani and Sørensen (2015). No new source was read for this revision.
