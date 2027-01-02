# Kalshi's hourly dip maker against its volume-weighted momentum rule, with equal weights

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1223232924`: a revise draw for `kalshi-hourly-dip-maker-momentum-equal`, a portfolio in prediction markets that holds a monthly rule. This thesis was written before any test of the portfolio.

## In brief

- **Claim:** Equal shares of Kalshi's hourly dip maker and its volume-weighted weekly momentum rule give a Sharpe ratio over cash above the better member's.
- **Rule:** Hold the quiet dip maker and the volume-weighted momentum rule as sleeves of one bankroll, half each, set again each day.
- **Result:** Sharpe +0.20 and +4.5% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 4.6%; rejected.

## What failed in the revised unit

`kalshi-hourly-dip-maker-momentum-equal` held `kalshi-quiet-dip-maker` and `kalshi-momentum`, half each. It was rejected, with a Sharpe ratio over cash of +0.15 against its better member's +0.19. The hedge worked: the two sleeves' daily excess returns had a correlation of −0.25. Its write-up found two faults, and both are in the momentum sleeve:

1. **The hedge earned about nothing.** `kalshi-momentum` earned about the bill rate, so half of the bankroll in it halved the dip sleeve's mean.
2. **The hedge was the noisier half.** Its volatility was 8.9% a year against the dip sleeve's 7.4%, and it carried 61% of the portfolio's risk. It reads a week's move from two single trades, so one small order can start a bet.

This revision makes one change. It replaces `kalshi-momentum` with `kalshi-weekly-vwap-momentum`, the next trial in the same family. That rule makes the same bet on the same markets, but it reads each week's price as a volume-weighted mean, and only when each week traded 100 contracts or more. The dip sleeve and the equal weights stay, so any change in the result comes from how the move is read.

**The new member was chosen with its result known.** `kalshi-weekly-vwap-momentum` is recorded, and rejected. Its Sharpe ratio over cash is a little above that of `kalshi-momentum`. The choice answers a fault that the revised unit's write-up named before this draw, and it does not take the family's best member: the revisions with a filter on CPI news have much higher Sharpe ratios. They trade CPI alone, so they are not the opposite bet in the dip rule's three markets. But the choice still carries hindsight, and a good result here would be weaker evidence for that reason.

## The claim

Equal shares of Kalshi's hourly quiet dip maker and its volume-weighted weekly momentum rule give a Sharpe ratio over cash above that of the better member alone.

## The mechanism

- `kalshi-quiet-dip-maker` bids for a favourite (50c to 85c) at its five-day low, from 30 to 7 days before its market closes, as a maker, with 5% of its bankroll for up to 24 hours. It gains when a sale was not on news and the price comes back.
- `kalshi-weekly-vwap-momentum` buys, as a taker with 2% of its bankroll, the side that rose 15c or more between two weeks' volume-weighted prices (to at most 85c), in a market's last 30 days. It gains when a move was on news that the market has not yet priced in full. Ottaviani and Sørensen (2015) show that a binary market underreacts to news when each trader can invest only a bounded amount.

The first rule bets that a move was one impatient order. The second bets that a move was news. When the share of moves on news changes from year to year, one sleeve's bad years are the other's good years. A move on 100 contracts or more in each week is less likely to be one order. So the new sleeve should make fewer bets on noise, which are the bets that add risk to the pair and no return. A sleeve with less risk also takes less of the portfolio's risk from the dip sleeve.

Who loses, if there is an edge: the impatient sellers who push a thin market too far (to the dip sleeve), and the traders who are slow to price in news (to the momentum sleeve).

The danger is that the volume filter also removes the hedge. The moves that the dip rule loses on may be the thin ones that the new sleeve now skips. Then the correlation goes up to 0 or above, and the change gains less than it seems to.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N reads no estimate, so there is no weight to fit.
- Bürgi, Deng and Whelan (2025), reviewed in `docs/literature/kalshi-makers-takers.md`, on makers and takers at Kalshi.
- Ottaviani and Sørensen (2015), the source of the momentum rule, as its write-up gives it (issue #1682).
- The members' own recorded runs (`backtests/<id>.json`), both rejected, from July 2021 to December 2026. The volatilities are computed from the records' daily figures:
  - `kalshi-quiet-dip-maker`: a daily Sharpe ratio over cash of 0.0093 (+0.18 a year), volatility 7.4%, mean gross exposure 2.4%.
  - `kalshi-weekly-vwap-momentum`: a daily Sharpe ratio over cash of 0.0038 (+0.07 a year), volatility about 5.2%, mean gross exposure 1.2%.

A portfolio spec has no `source` field, so there is no check after a source's date.

**The dependency graph.** The members trade Kalshi contracts (`KALSHI-FED`, `KALSHI-CPI`, `KALSHI-PAYROLLS`). These markets have no ticker report in `docs/tickers/`, and the graph tests daily series of tickers. The thesis uses no edge.

## The exact rule

- Strategies: `kalshi-quiet-dip-maker` and `kalshi-weekly-vwap-momentum`, each run alone with its own parameters through the contract replay, into its bankroll's daily returns.
- Weighting: `equal`, half of the bankroll each, with no window.
- Rebalance: at the first date of each period of the finest member horizon, hourly. The contract sleeves' returns are daily, so this is each date. Money moved between contract sleeves is cash, so it costs nothing.
- Costs: each member pays Kalshi's fee on its own fills, the maker fee for the dip sleeve and the taker fee for the momentum sleeve. Idle cash earns the three-month bill rate (`DTB3`).
- Benchmark: cash, as for every contract portfolio.

## The result expected, and what refutes it

Expected: rejected by the harness, but close to the claim. Half of each member gives about 0.8% a year over bills. With a correlation of 0 the volatility is about 4.5%, and the Sharpe ratio over cash about +0.19, against the better member's +0.18. So the claim needs a correlation at or below about 0. With the revised unit's −0.25, the Sharpe ratio would be about +0.21. The mean gross exposure should be about 1.8%, above the position check's least of 1%.

The claim is refuted if the portfolio's Sharpe ratio over cash is at or below that of its better member on the same dates. The mechanism is refuted if the two sleeves' daily excess returns have a correlation at or above 0, or if their yearly excess returns over bills have the same sign in most years. The change is refuted as a repair if the Sharpe ratio over cash is not above the revised unit's on the same dates. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0.

## The result

The test: `scripts/backtest_portfolios.py --betting kalshi-hourly-dip-maker-vwap-momentum-equal --store <folder>`, one run, through the contract-portfolio harness (`betting_portfolios.evaluate_contracts`). The store held the stored Kalshi pull that the members read, their release calendar, and FRED's three-month bill rate (`DTB3`). Each sleeve's daily returns equal its member's own record on every shared date. The run has 2,001 daily periods, from 2 July 2021 to 23 December 2026, and 492 filled orders.

| (net, 2021-07-02 to 2026-12-23) | Sharpe | A year | Volatility | Max drawdown | Share of the portfolio's risk |
| --- | --- | --- | --- | --- | --- |
| **The portfolio** | **+0.20** | **+4.5%** | **4.3%** | **−4.6%** | |
| `kalshi-quiet-dip-maker` (recorded) | +0.19 | +4.8% | 7.4% | −12.1% | 69% |
| `kalshi-weekly-vwap-momentum` (recorded) | +0.07 | +4.0% | 5.2% | −4.7% | 31% |
| Bills | | +3.7% | | | |

Its verdict is **rejected** (`backtests/portfolios/kalshi-hourly-dip-maker-vwap-momentum-equal.json`):

- The look-ahead oracle was caught.
- The deflated Sharpe ratio is 0.68, below the level of 0.95, over 1 trial.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- The excess check fails. The mean excess over cash after costs and tax is above 0, at +0.000020 a day, but the gap in the monthly Sharpe ratio has a one-sided p-value of 0.33, and the check needs 0.10 or less.

**The claim held, by a margin too small to be evidence.** The harness's daily Sharpe ratio over cash is 0.0103 for the portfolio, against 0.0093 for `kalshi-quiet-dip-maker` and 0.0038 for `kalshi-weekly-vwap-momentum`. The gap over the better member is about 0.02 a year. A paired bootstrap of the daily returns, with 2,000 draws of 21-day blocks, puts that gap at or below 0 in 49% of the draws, with 90% of them between −0.41 and +0.47 a year. So the data cannot tell the portfolio from its better member.

**The mechanism was not refuted, but the hedge is weaker.** The two tests that the thesis set:

- The daily excess returns of the two sleeves have a correlation of −0.11, below 0. The revised unit's pair had −0.25.
- Their yearly excess returns have opposite signs in three of six years. The thesis set the limit at the same sign in most years, so this is on the edge of it:

| Sum of daily excess over bills | 2021 (from July) | 2022 | 2023 | 2024 | 2025 | 2026 (to 23 December) |
| --- | --- | --- | --- | --- | --- | --- |
| The portfolio | −0.8% | −3.2% | +0.3% | −6.1% | +10.0% | +4.4% |
| `kalshi-quiet-dip-maker` | −1.7% | −7.9% | +5.3% | −8.0% | +17.7% | +1.8% |
| `kalshi-weekly-vwap-momentum` | +0.0% | +1.5% | −4.7% | −4.2% | +2.3% | +7.1% |
| `kalshi-momentum`, the sleeve replaced (to 16 December) | +0.2% | +3.1% | +6.0% | +0.2% | −8.9% | +0.2% |

The danger that the thesis named is partly there. In 2024, the dip sleeve's worst year, the new sleeve lost too, and the two had a positive daily correlation (+0.28). In 2022 it gained half of what the old sleeve gained. The volume filter dropped some of the bets that paid when the dip sleeve lost.

**Against the revised unit.** The change is a repair on the test that the thesis set. On the 1,994 dates that both records share, the daily Sharpe ratio over cash is 0.0103 against 0.0076. The drawdown is 4.6% against 6.0%. The gain comes from the sleeve's lower volatility (5.2% against 8.9%) and its slightly higher mean, and not from a better hedge. The new sleeve is also not a cleaner copy of the old one: their daily excess returns have a correlation of only +0.41, and their yearly returns differ in sign in 2023, 2024 and 2025.

The new member's own result was known when it was chosen, and half of this result is that member's return. So the small gain is weaker evidence than a member chosen blind would give.

## What it had to do without

- **Its family's trials.** A portfolio spec has no `family` field, so the deflated Sharpe ratio counts 1 trial, and not the three earlier portfolios in this line or the members' own (#1554). With more trials it would be lower, so the verdict would not change.
- **The order book.** The dip sleeve's bid fills only at a later trade below its limit, because the queue at the limit is unknown. In its own backtest, 822 of the momentum rule's 999 orders found no later taker trade on their side within a day. See `wanted` in the spec.
- **One shared bankroll's fills.** Each sleeve's orders were filled in its own run, at its own stake of its own bankroll. The harness scales those returns by a half.
- **Newer trades.** The run ends on 23 December 2026, but the last trade in the stored Kalshi pull is from 3 December 2026. After that date no new trade can start or mark a position.
- **A crisis in the sample.** The data starts in July 2021.

## Literature issues

None opened. DeMiguel, Garlappi and Uppal (2009) and Bürgi, Deng and Whelan (2025) are reviewed in `docs/literature/`, and Ottaviani and Sørensen (2015) is issue #1682.
