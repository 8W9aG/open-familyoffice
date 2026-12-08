# Follow a week's large move in Kalshi's CPI markets while the price still trails the Cleveland Fed's nowcast

Draw `draw-1208232948`: a revise draw for a monthly strategy in the prediction markets market, on `kalshi-cpi-gasoline-momentum`. This thesis was written before any test. It is a new trial in the `kalshi-momentum` family.

`kalshi-cpi-gasoline-momentum` followed a 15c weekly move in Kalshi's CPI markets when retail gasoline moved the same way. It was rejected: its deflated Sharpe ratio was below the level of 0.95. `kalshi-cpi-nowcast-momentum` then used the direction of the Cleveland Fed's nowcast in place of gasoline. It was rejected too, and its filter earned less on each dollar than no filter. Both filters ask only which way the news moved. Neither asks whether the price has already taken the news in. A move on news that is fully in the price has nothing left to earn. This unit asks that second question. It compares the price with the chance that the nowcast's level gives.

This choice comes after five results on the same markets and years. CPI was chosen because its positions earned the most in `kalshi-momentum`. So this run is not a fresh sample, and the family's deflated Sharpe ratio counts it as one more trial.

## The claim

In Kalshi's CPI markets, a week's large move continues when the price, after the move, is still below the chance that the Cleveland Fed's nowcast gives to the side that the move favours. So buy that side only then, and hold it to settlement. The return on the money staked, after Kalshi's taker fee, is above the bill rate.

## The mechanism

Ottaviani and Sørensen (2015) show that the price of a binary market underreacts to news when traders have heterogeneous beliefs and each can invest only a bounded amount. Underreaction has a size: the gap between the price and the chance that the news supports. The move shows that traders have started to act on something. The gap shows that they have not finished.

The nowcast forecasts the number that the market settles on, in the same unit. With its usual error, it gives a chance for each threshold. The losers are the traders who sell the favoured side below that chance: those who hold on to their prior about the CPI print.

It may fail for two reasons. The nowcast is free and public, so a gap may mean that the market knows something that the nowcast does not. `kalshi-gdp-nowcast` found this kind of loss in the GDP markets. Also, the markets of one month settle on one number, so a month in which the nowcast misses can lose several positions at once.

## The sources

- Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. This is the main source, as in the rest of the family. It is a theoretical model with no data sample, so it states no sample end. It was published in 2015.
- Knotek, E. S. and Zaman, S. (2014), "Nowcasting U.S. Headline and Core Inflation", Federal Reserve Bank of Cleveland Working Paper 14-03. This is the nowcast's model.
- The write-ups of `kalshi-momentum`, `kalshi-cpi-gasoline-momentum` and `kalshi-cpi-nowcast-momentum`: the move rule, its parameters, and the results.

## The exact rule

- Series: Kalshi's `KXCPI` (US CPI, month on month), with its earlier series `CPI`. The market's id names its reference month and its threshold T, such as `KXCPI-25MAR-T0.3`. Yes pays when the published change, which has one decimal, is above T.
- Signal: the Cleveland Fed's daily nowcast of the month-on-month CPI change, in percent, for the market's reference month. A day's nowcast counts as known from 00:00 UTC on the next day.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Move: as in `kalshi-momentum`. p is the last traded yes price before the decision, and p0 is the last traded yes price at or before `lookback` = 7 days earlier. A market with no trade by then is skipped. A market whose last trade is more than `fresh` = 1 day old is skipped. If p − p0 ≥ `move` = 0.15 and p ≤ `cap` = 0.85, the side is yes. If p0 − p ≥ `move` and p ≥ 1 − `cap`, the side is no. Else buy nothing.
- Chance: n is the newest nowcast of the reference month known at the decision. The chance of yes is Φ((n − T − 0.05) / `error`), where Φ is the normal distribution function. The 0.05 is there because the published change is rounded: it is above T only when the change before rounding is at least T + 0.05. The chance of no is 1 less that. A market with no n or no T is skipped.
- Gap: buy the side when its chance less its last traded price is at least `gap` = 0.05. Else buy nothing.
- `error` = 0.14 percentage points. It comes only from CPI releases before the first Kalshi CPI market of the test. For the months from August 2013 to May 2021, the first published change less the nowcast had a root mean square of 0.130 a day before the release, 0.133 two weeks before, 0.137 three weeks before and 0.155 a month before (94 releases, or 93 a month before). One value serves all the days, because the error hardly changes in the last three weeks.
- `gap` is 5c. Kalshi's taker fee is at most about 1.75c a contract, and the fill is at a later trade than the one that the rule reads.
- Stake: `stake` = 4% of the bankroll per market, at the time of the decision. The parent's stake was 2%. The harness needs a mean gross exposure of at least 1%. The parent's was 1.1% and the nowcast filter's was 0.97%, and this filter will keep fewer markets than no filter does.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

No other value of `error`, `gap` or `stake` will be tried.

## The result expected, and what refutes it

Expected: fewer positions than the 153 with no filter, and a higher return on each dollar staked than the gasoline filter's +27.4%.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. The gap filter is refuted if the positions that it keeps earn no more on each dollar than the +24.9% of the CPI positions with no filter, or no more than the positions that it drops.
