# Follow a week's large move in Kalshi's CPI markets when retail gasoline moved the same way

Draw `draw-1204125924`: a revise draw for a monthly strategy in the prediction markets market, on `kalshi-momentum`. This thesis was written before any test. It is a new trial in the `kalshi-momentum` family.

`kalshi-momentum` followed every 15c weekly move in Kalshi's Fed, CPI and payrolls markets. It was rejected: Sharpe +0.07, with +4.0% a year against bills' +3.7%. Its write-up found that it could not tell a move on news from a move on one trader's order, because the rule read no news. Its `wanted` list asks first for an inflation nowcast. The CPI positions earned +25.2% on each dollar staked, and the payrolls and Fed positions lost. That write-up says that a CPI-only rule must be a new trial in the family. This unit is that trial, with a news filter added before the test. So the choice of CPI comes partly from the earlier result, and the family's deflated Sharpe ratio counts that.

## The claim

In Kalshi's CPI markets, a week's large move in the yes price continues when the news that drives month-on-month headline CPI moved the same way in the same week. The news here is the US retail gasoline price. So buy the side that the move favours only when the gasoline price moved the same way, and hold it to settlement. The return on the money staked, after Kalshi's taker fee, is above the bill rate.

## The mechanism

Ottaviani and Sørensen (2015) show that in a binary market with heterogeneous beliefs, the price underreacts to news when each trader can invest only a bounded amount of money. So a move on news continues. A move with no news, such as one large order in a thin market, has no reason to continue, and it can reverse. `kalshi-momentum` mixed the two kinds of move.

Gasoline is the largest source of month-to-month change in US headline CPI that is known before the release. Gasoline has a weight of about 3% to 4% in the CPI, but its price changes by several percent in a month. The Cleveland Fed's inflation nowcast reads oil and gasoline prices for this reason (Knotek and Zaman, 2014). The weekly retail gasoline price is public each Monday. A CPI market's move in the same direction as gasoline is probably a move on this news. The losers are the traders who sell into that news: those who hold on to their prior about the CPI print after gasoline has moved.

## The sources

- Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. This is the main source. It is a theoretical model with no data sample, so it states no sample end. It was published in 2015.
- Knotek, E. S. and Zaman, S. (2014), "Nowcasting U.S. Headline and Core Inflation", Federal Reserve Bank of Cleveland Working Paper 14-03, 20 May 2014. This is the Cleveland Fed's nowcast. Its methodology page states that the nowcast reads "daily oil prices, weekly gasoline prices, and monthly CPI and PCE inflation readings", and that the weekly gasoline prices are EIA's retail prices.
- `kalshi-momentum`'s write-up: the move rule, its parameters, and its result by series.

## The exact rule

- Series: Kalshi's `KXCPI` (US CPI, month on month), with its earlier series `CPI`. Each market's yes pays when the month's CPI change is above the market's threshold. The market's id names its reference month, such as `KXCPI-25MAR` for March 2025.
- Signal: FRED's `GASREGW`, the weekly US regular retail gasoline price (all formulations), from EIA, as each value was known at each decision.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Move: as in `kalshi-momentum`. p is the last traded yes price before the decision, and p0 is the last traded yes price at or before `lookback` = 7 days earlier. A market with no trade by then is skipped. A market whose last trade is more than `fresh` = 1 day old is skipped.
- Gasoline: g is the last `GASREGW` value dated in the reference month or before, as known at the decision. g0 is the same, as known at `lookback` days before the decision. The gasoline change is g − g0. It is 0 when no new value of the reference month or before became known in the week, for example after the month ends. Then the market is skipped.
- Side: if p − p0 ≥ `move` = 0.15, p ≤ `cap` = 0.85 and g − g0 > 0, buy yes. If p0 − p ≥ `move`, p ≥ 1 − `cap` = 0.15 and g − g0 < 0, buy no. Else buy nothing.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: fewer positions than `kalshi-momentum`'s 153 CPI positions, but a higher win rate and a higher return on each dollar staked than those positions' +25.2%. The bankroll's return is above bills, but by little, because the exposure is small.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. The news filter is refuted if the positions that it keeps earn less on each dollar than the CPI positions of `kalshi-momentum`.
