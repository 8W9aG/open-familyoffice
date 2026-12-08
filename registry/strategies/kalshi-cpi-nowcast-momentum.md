# Follow a week's large move in Kalshi's CPI markets when the Cleveland Fed's nowcast moved the same way

Draw `draw-1208223629`: a revise draw for a monthly strategy in the prediction markets market, on `kalshi-cpi-gasoline-momentum`. This thesis was written before any test. It is a new trial in the `kalshi-momentum` family.

`kalshi-cpi-gasoline-momentum` followed a 15c weekly move in Kalshi's CPI markets when the newest weekly change of retail gasoline had the same sign. It was rejected. Its Sharpe ratio was +1.10, but its deflated Sharpe ratio was 0.935 against the level of 0.95, over four trials. Its filter was weak. It kept 119 of the 153 CPI positions, and the return on each dollar rose only from +24.9% to +27.4%. The write-up's `wanted` list asks first for the Cleveland Fed's inflation nowcast. Gasoline is one of the nowcast's inputs. This unit adds that dataset and puts the nowcast in place of gasoline. Nothing else in the rule changes.

This choice comes after the earlier results on the same markets and the same years. CPI was chosen because its positions earned the most in `kalshi-momentum`. So this run is not a fresh sample, and the family's deflated Sharpe ratio counts it as one more trial.

## The claim

In Kalshi's CPI markets, a week's large move in the yes price continues when the Cleveland Fed's nowcast of the same month's CPI change moved the same way in the same week. So buy the side that the move favours only then, and hold it to settlement. The return on the money staked, after Kalshi's taker fee, is above the bill rate.

## The mechanism

Ottaviani and Sørensen (2015) show that the price of a binary market underreacts to news when traders have heterogeneous beliefs and each can invest only a bounded amount. So a move on news continues. A move on one large order has no such reason to continue.

The nowcast measures the news directly. It is a forecast of the number that the market settles on, in the same unit. It reads daily oil prices, weekly gasoline prices, and the monthly CPI and PCE readings. The sign of one week's gasoline change is a poor measure of that news, for two reasons. The CPI compares a month's average price with the average of the month before, so a small rise late in a month can add almost nothing. It also treats a change of a tenth of a cent like a change of 20 cents. The nowcast weighs each input by its effect on the month's CPI.

The losers are the traders who sell into the move: those who hold on to their prior about the CPI print after the public data have changed.

## The sources

- Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. This is the main source, as in the rest of the family. It is a theoretical model with no data sample, so it states no sample end. It was published in 2015.
- Knotek, E. S. and Zaman, S. (2014), "Nowcasting U.S. Headline and Core Inflation", Federal Reserve Bank of Cleveland Working Paper 14-03. This is the nowcast's model.
- Knotek, E. S. and Zaman, S. (2023), "A Real-Time Assessment of Inflation Nowcasting at the Cleveland Fed", *Economic Commentary* 2023-06. Its footnote 3 says that the nowcasts from 2013:Q3 onward are those "generated and published to the Cleveland Fed website in real time".
- The write-ups of `kalshi-momentum` and `kalshi-cpi-gasoline-momentum`: the move rule, its parameters, and the results.

## The exact rule

- Series: Kalshi's `KXCPI` (US CPI, month on month), with its earlier series `CPI`. The market's id names its reference month, such as `KXCPI-25MAR` for March 2025.
- Signal: the Cleveland Fed's daily nowcast of the month-on-month CPI change, in percent, for the market's reference month. It is published each business day at about 10:00 New York time. A day's nowcast counts as known from 00:00 UTC on the next day.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Move: as in `kalshi-momentum`. p is the last traded yes price before the decision, and p0 is the last traded yes price at or before `lookback` = 7 days earlier. A market with no trade by then is skipped. A market whose last trade is more than `fresh` = 1 day old is skipped.
- Nowcast: n is the newest nowcast of the reference month known at the decision. n0 is the newest one that was known `lookback` = 7 days earlier. A market with no n or no n0 is skipped.
- Side: if p − p0 ≥ `move` = 0.15, p ≤ `cap` = 0.85 and n − n0 ≥ `news` = 0.01, buy yes. If p0 − p ≥ `move`, p ≥ 1 − `cap` = 0.15 and n0 − n ≥ `news`, buy no. Else buy nothing. `news` is 0.01 percentage points, a tenth of the 0.1-point unit in which the CPI change is published. It drops weeks in which the nowcast did not change, or changed only by rounding.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

Every parameter except `news` is the parent's. No other value of `news` will be tried.

## The result expected, and what refutes it

Expected: fewer positions than the gasoline filter's 119, and a higher return on each dollar staked than its +27.4%.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. The nowcast filter is refuted if the positions that it keeps earn no more on each dollar than the +27.4% of the gasoline filter, or than the +24.9% of the CPI positions with no filter.
