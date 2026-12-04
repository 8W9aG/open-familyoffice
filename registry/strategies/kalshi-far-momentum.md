# Follow a month's large price move in Kalshi's GDP and Fed markets, one to three months before the close

Draw `draw-1204073825`: an explore draw for a quarterly strategy in the prediction markets market. This thesis was written before any test. It tests the mechanism of `kalshi-momentum` (Ottaviani and Sørensen, 2015) on other contracts and another horizon: Kalshi's quarterly GDP markets and its Fed decision markets, from 100 to 30 days before the close, with a move read over four weeks, not one. So it is a new trial in the `kalshi-momentum` family, and its spec names that family. `kalshi-momentum` read moves in a market's last month only, where its Fed moves reversed. This unit buys only before a market's last month.

## The claim

When a Kalshi GDP or Fed market that closes one to three months later moves far over four weeks, its price has not moved far enough. So buy the side that the move favours, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

Two causes add up far from the close.

- **The news comes in steps.** The BEA's advance estimate of a quarter's GDP sums monthly data (retail sales, industrial production, trade, inventories) that are released one by one through the quarter, and public nowcasts such as the Atlanta Fed's GDPNow update after each release. The FOMC's next decision is shaped by the data and by the speeches and minutes between meetings. So the news about one outcome arrives over months, in many small parts.
- **The price takes only part of each step.** Ottaviani and Sørensen (2015) show that in a binary market whose traders disagree, the price underreacts to news when each trader can invest only a bounded amount. The traders who disagree with the news stay in, so the price moves part of the way at first and then keeps moving the same way. Far from the close, the bound binds harder: Page and Clemen (2013) find that traders won't tie up money for months, so few traders correct a price that is wrong by a few cents.

The losers are the traders who hold on to an old prior about the quarter while the monthly data move against it, and the makers who quote to them.

## The sources

- Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. It is a theoretical model with no data sample, so it states no sample end. It was published in 2015. This is the main source, as for `kalshi-momentum`. Literature issue #1682 covers it.
- Page, L. and Clemen, R. T. (2013), "Do Prediction Markets Produce Well-Calibrated Probability Forecasts?", *The Economic Journal* 123(568), 491–513 (`docs/literature/prediction-market-calibration.md`): prices far from expiry are pulled toward 50c, because traders discount the future.
- `kalshi-momentum` (this repo): a week's 15c move in a market's last 30 days earned +1.0% on each dollar staked, about the fee's cost of the edge; Fed moves there reversed (21 positions).

## The exact rule

- Series: Kalshi's `KXGDP` (US real GDP growth, each quarter's advance estimate) and `KXFED` (the Fed's target rate after each FOMC meeting), with the earlier Fed series, as the tickers `KALSHI-GDP` and `KALSHI-FED` name them.
- Decision: once a day at 00:00 UTC, for each market that is open and closes from `min_days_to_close` = 30 to `days_to_close` = 100 days later. Each market is bought at most once.
- Move: p is the last traded yes price before the decision, and p0 is the last traded yes price at or before `lookback` = 28 days earlier. A market with no trade by then is skipped. A market whose last trade is more than `fresh` = 3 days old is skipped, so a stale price is not read as a move. Three days, not one, because markets far from the close trade less often.
- Side: if p − p0 ≥ `move` = 0.15 and p ≤ `cap` = 0.85, buy yes. If p0 − p ≥ `move` and p ≥ 1 − `cap` = 0.15, buy no. Else buy nothing.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: the side that a four-week move favours wins more often than its price says, by enough to pay the taker's fee, so the bankroll earns a little more than bills, and the settled positions earn more than 0 on each dollar staked.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. A loss on each dollar staked would point the other way: to overreaction, or to the reversal that the model also predicts.
