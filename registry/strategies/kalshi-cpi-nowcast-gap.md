# Follow a week's large move in Kalshi's CPI markets while the price still trails the Cleveland Fed's nowcast

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1208232948`: a revise draw for a monthly strategy in the prediction markets market, on `kalshi-cpi-gasoline-momentum`. This thesis was written before any test. It is a new trial in the `kalshi-momentum` family.

`kalshi-cpi-gasoline-momentum` followed a 15c weekly move in Kalshi's CPI markets when retail gasoline moved the same way. It was rejected: its deflated Sharpe ratio was below the level of 0.95. `kalshi-cpi-nowcast-momentum` then used the direction of the Cleveland Fed's nowcast in place of gasoline. It was rejected too, and its filter earned less on each dollar than no filter. Both filters ask only which way the news moved. Neither asks whether the price has already taken the news in. A move on news that is fully in the price has nothing left to earn. This unit asks that second question. It compares the price with the chance that the nowcast's level gives.

This choice comes after five results on the same markets and years. CPI was chosen because its positions earned the most in `kalshi-momentum`. So this run is not a fresh sample, and the family's deflated Sharpe ratio counts it as one more trial.

## In brief

- **Claim:** A week's 15c move in Kalshi's CPI prices continues while the price trails the Cleveland Fed nowcast's chance.
- **Rule:** In a market's last 30 days, after a 15c move in a week, buy its side at up to 85c with 4% of the bankroll if the nowcast's chance is 5c above the price, and hold it.
- **Result:** Sharpe +0.13 and +4.2% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 8.6%; rejected.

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

## The test

`scripts/backtest.py kalshi-cpi-nowcast-gap --family` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `CPI` and `KXCPI` markets, from July 2021 to 8 December 2026. These are the stored markets that the family's other CPI rules read. The rule is `open_familyoffice/strategies/kalshi/kalshi_cpi_nowcast_gap.py`, with its tests in `tests/test_kalshi_cpi_nowcast_gap.py`. It ran with the parameters above and with no others. The family's other five trials ran again, so that each record counts six trials. No verdict changed. The gasoline filter's deflated Sharpe ratio falls from 0.924 to 0.918.

## The result

**Rejected.** The bankroll earned +4.4% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.16 and its drawdown 8.6% (`backtests/kalshi-cpi-nowcast-gap.json`). Three checks reject it:

- The deflated Sharpe ratio is 0.187 against the level of 0.95, over the family's six trials.
- StepM doesn't reject a mean excess of zero at a family-wise error of 10%.
- The mean gross exposure is 0.49%, under the harness's least of 1%. The larger stake did not prevent this, because an order fills only up to the size of later trades.

Of 287 orders, 82 filled at later taker trades. Fees were 1.23% of the starting capital. The whole span is after the source's publication in 2015, so the `after the source` check reads the same run: the mean excess is above 0, at +0.002% a day, but it is too small to tell from zero.

The thesis did not hold. The mean excess return is above 0, but the harness rejects the rule, and the gap filter is refuted by both tests that the thesis set. A separate replay of the same markets gives the table. As in the family's other write-ups, idle cash earns nothing in it. Returns are on the dollars staked, with fees. The second and third rows split the fourth by whether this rule also bought the market.

| Positions | Stake | Settled | Won | Return on each dollar | Yes side | No side |
| --- | --- | --- | --- | --- | --- | --- |
| This rule | 4% | 82 | 72.0% | +7.8% | −36.2% | +31.3% |
| No filter, markets that this rule also bought | 2% | 82 | 68.3% | +12.6% | −22.8% | +36.9% |
| No filter, markets that this rule did not buy | 2% | 71 | 67.6% | +33.7% | +23.2% | +48.3% |
| No filter (CPI only) | 2% | 153 | 68.0% | +24.9% | +7.9% | +42.6% |

- **The filter kept the worse positions.** The markets that it dropped earned +33.7% on each dollar, and the ones that it kept +12.6%. The stake is not the cause. With no filter and a stake of 4%, the same split is +33.2% against +5.4%. That replay was run only for this comparison.
- **The nowcast's chance was too high where it disagreed with the price.** At the decision, the mean chance of the 82 sides was 81.2%. They won 72.0%, at a mean cost of 63.3c with the fee. So the truth was about midway between the price and the nowcast. A rule that buys the largest disagreements also picks the nowcast's largest errors.
- **A few months decide the result.** The 82 positions come from 38 months, and 28 of the months made money. The largest loss was $4,481, on yes at a threshold of 0.2% for November 2025, the first CPI report after the government shutdown. The nowcast was 0.32%, and the market paid nothing. Without that month, the profit of $3,914 would be $8,395, or +18.3% on each dollar. That is still below the +24.9% with no filter. The next largest losses were for November and October 2022, when the nowcast was well above each threshold bought and yes paid nothing.

So three filters that read CPI news have now been tried on one price rule. The gasoline filter earned a little more on each dollar than no filter. The two nowcast filters earned less. The results don't support the idea that these moves continue because the price lags the public nowcast. The no side again earned more than the yes side, in each row of the table. A rule on falls alone would be fitted to these results.

## What it had to do without

- The forecasters' consensus. The nowcast is one model. A market that disagrees with it may follow the economists' consensus, which is out in the days before the release.
- The order book. Only trades are stored, so an order can fill only up to the size of later trades. The exposure was half of the least that the harness accepts.
- A changing error. The 0.14 points come from the calmer years before June 2021. If the nowcast's error was larger in the test, the chances were too far from one half. This run did not measure that.
- A long sample. It has no crisis, and 82 positions in 38 months.

## Literature

The thesis cites no new source.

- Issue #1682: a review of Ottaviani and Sørensen (2015).
- Issue #1991: a review of Knotek and Zaman (2014).
