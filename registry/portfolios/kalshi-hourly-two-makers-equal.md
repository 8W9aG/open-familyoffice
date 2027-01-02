# Kalshi's two hourly maker rules, with equal weights

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1208212942`: a revise draw for `kalshi-hourly-three-rules-hrp`, an hourly portfolio in prediction markets. This thesis was written before any test of the portfolio.

## In brief

- **Claim:** Equal shares of Kalshi's two hourly maker rules give a Sharpe ratio over cash above that of the better member alone, with a mean exposure above 1%.
- **Rule:** Hold the quiet dip maker and the jump-fade maker as sleeves of one bankroll, half each, set again each day.
- **Result:** Sharpe −0.16 and +2.5% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 10.7%; rejected.

## What failed in the revised unit

`kalshi-hourly-three-rules-hrp` held `kalshi-hourly-dip-buy`, `kalshi-quiet-dip-buy` and `kalshi-hourly-jump-fade` under hierarchical risk parity (HRP) over 250 days. It was rejected, with a Sharpe ratio over cash of +0.28. Its write-up found three faults:

1. **Too little money at work.** The mean gross exposure was 0.62%, under the harness's least of 1%. Each member is a taker whose order lives for one hour, and most orders found no fill.
2. **Weights that act as a clock.** HRP gave an idle sleeve most of the bankroll, because a sleeve that seldom bets has a small variance. The jump fade had about 94% of the bankroll on 7 May 2022, when it earned 2.4% over bills. At fixed equal weights, the same three members had a Sharpe ratio over cash of −0.31. No fill was checked at the size that those weights ask for.
3. **Two sleeves that are one bet.** The two dip-buy sleeves' excess returns had a correlation of 0.91.

This revision changes the members and the weighting:

- It holds one rule from each of the two families, so no idea is held twice.
- It takes the newest revision in each family. Both are makers that stake 5% and rest a bid for up to 24 hours, where the old members were takers that staked 2% for one hour.
- It gives each sleeve a fixed half of the bankroll, so no weight depends on when a sleeve last bet.

**The members are not chosen by their results.** The rule is "the newest revision in each family". By results, the jump fade's first trial (Sharpe ratio +0.02) would be the choice over its maker revision (−0.39). Dropping the weaker trial would be a choice that the trial count doesn't see.

## The claim

Equal shares of Kalshi's two hourly maker rules give a Sharpe ratio over cash above that of the better member alone, with a mean gross exposure above 1%.

## The mechanism

Both members bid for a side that other traders just sold, in Kalshi's Fed, CPI and payrolls markets:

- `kalshi-quiet-dip-maker` bids for a favourite (50c to 85c) at its five-day low, from 30 to 7 days before its market closes.
- `kalshi-jump-fade-maker` bids for a side (15c to 85c) that fell 10c or more in one hour, in a market's last 30 days.

A maker is paid to take the other side of an impatient seller, and it pays a quarter of the taker's fee. Bürgi, Deng and Whelan (2025) find that Kalshi's makers lose less than its takers. Who loses, if there is an edge: the sellers who push a thin market too far. The risk is adverse selection: a bid fills when the seller is right.

The portfolio adds no edge. It can only gain from diversification. The two rules differ in signal, in price range and, for part of the time, in distance to the close. So their bets may be on different markets and may pay at different times. With two sleeves of unequal volatility and a correlation near 0, equal weights lower the risk by more than they lower the mean, if both means are above 0.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N reads no estimate, so it can't make a clock. It was published long before the Kalshi data starts in July 2021.
- Bürgi, Deng and Whelan (2025), reviewed in `docs/literature/kalshi-makers-takers.md`, on makers and takers at Kalshi.
- The members' sources, as their write-ups give them: Dujava (2026) for the dip and Sung et al. (2019) for the jump.
- The members' own recorded runs, both rejected, from July 2021 to December 2026, against bills' +3.7% a year:
  - `kalshi-quiet-dip-maker`: Sharpe ratio +0.18, +4.8% a year, mean gross exposure 2.35%.
  - `kalshi-jump-fade-maker`: Sharpe ratio −0.39, −0.1% a year, mean gross exposure 0.96%.

A portfolio spec has no `source` field, so there is no check after a source's date.

## The exact rule

- Strategies: `kalshi-quiet-dip-maker` and `kalshi-jump-fade-maker`, each run alone with its own parameters through the contract replay, into its bankroll's daily returns.
- Weighting: `equal`, half of the bankroll each, with no window.
- Rebalance: at the first date of each period of the finest member horizon, hourly. The contract sleeves' returns are daily, so this is each date. Money moved between contract sleeves is cash, so it costs nothing.
- Costs: each member pays Kalshi's maker fee on its own fills. Idle cash earns the three-month bill rate (`DTB3`).
- Benchmark: cash, as for every contract portfolio.

## The result expected, and what refutes it

Expected: rejected. The members' excess returns over bills are about +1.1% and −3.8% a year, so half of each gives about −1.3% a year over bills. The Sharpe ratio over cash should be between the members', near −0.2. The mean gross exposure should be about 1.7%, the mean of the members', so the position check should pass. If so, the two faults that the revision can repair, the exposure and the clock, are repaired, and what is left is that the members have no edge.

The claim is refuted if the portfolio's Sharpe ratio over cash is at or below that of its better member on the same dates, or if its mean gross exposure is under 1%. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0.

## The result

The test: `scripts/backtest_portfolios.py --betting kalshi-hourly-two-makers-equal --store <folder>`, one run, through the contract-portfolio harness (`betting_portfolios.evaluate_contracts`). The store held the stored Kalshi pull that the members read and FRED's three-month bill rate (`DTB3`). The run has 1,986 daily periods, from 2 July 2021 to 8 December 2026, and 493 filled orders.

| (net, 2021-07-02 to 2026-12-08) | Sharpe over cash | A year | Volatility | Max drawdown | Share of the portfolio's risk |
| --- | --- | --- | --- | --- | --- |
| **The portfolio** | **−0.16** | **+2.4%** | **6.5%** | **−10.7%** | |
| `kalshi-quiet-dip-maker` | +0.18 | +4.8% | 7.5% | −12.1% | 44% |
| `kalshi-jump-fade-maker` | −0.39 | −0.1% | 8.8% | −19.6% | 56% |
| Bills | | +3.7% | | | |

Its verdict is **rejected** (`backtests/portfolios/kalshi-hourly-two-makers-equal.json`):

- The look-ahead oracle was caught.
- The deflated Sharpe ratio is 0.36, below the level of 0.95, over 1 trial.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- The mean excess over cash after costs and tax is below 0, at −0.000028 a day.
- The position check passes: the mean gross exposure is 1.66%, above the least of 1%.

**The claim is refuted.** The portfolio's Sharpe ratio over cash, −0.16, is below the better member's +0.18. The second part of the claim held: the exposure is 1.66%, against 0.62% in the revised unit. The result is the one that the thesis expected, about 1.3% a year below bills.

**The three faults, after the revision:**

- **Exposure:** repaired. The larger stakes of the maker rules are the main cause, as `kalshi-jump-fade-maker`'s write-up found for its own exposure.
- **The clock:** removed. Each sleeve has half of the bankroll at each date, so no gain or loss comes from the time at which the weights move. The revised unit's +0.28 came from that movement, and its own members at equal weights had −0.31. So −0.16 is a fairer figure to compare with −0.31 than with +0.28. The members differ too, so the comparison does not show what the weighting alone did.
- **One bet held twice:** reduced. The two sleeves' daily excess returns have a correlation of 0.29, against 0.91 for the old pair. The portfolio's volatility is 6.5%, below each member's. But diversification lowers the risk and not the loss, and the mean of the two members' excess returns is below 0.

**The years do not agree.** The sum of the daily excess returns over bills was:

| | 2021 (from July) | 2022 | 2023 | 2024 | 2025 | 2026 (to 8 December) |
| --- | --- | --- | --- | --- | --- | --- |
| The portfolio | −0.9% | −9.0% | +4.4% | −5.9% | +14.6% | −8.9% |
| `kalshi-quiet-dip-maker` | −1.7% | −7.9% | +5.3% | −8.0% | +17.7% | +1.8% |
| `kalshi-jump-fade-maker` | −0.1% | −10.1% | +3.6% | −3.8% | +11.4% | −19.6% |

The two sleeves had the same sign in each year but 2026. So they are less different than a daily correlation of 0.29 suggests: both buy what others just sold in the same markets, and both lose when the sellers are right for a year.

## What it had to do without

- **Its family's trials.** A portfolio spec has no `family` field, so the deflated Sharpe ratio counts 1 trial, and not the revised unit's or the members' own (#1554). With more trials it would be lower, so the verdict would not change.
- **The order book.** A bid fills only at a later trade below its limit, because the queue at the limit is unknown. So both sleeves get the fills with the most adverse selection. See `wanted` in the spec.
- **One shared bankroll's fills.** Each sleeve's orders were filled in its own run, at 5% of its own bankroll. The harness scales those returns by a half. The two sleeves can bid in the same market at the same time, and no run checked that one market's trades could fill both.
- **A crisis in the sample.** The data starts in July 2021.

## Literature issues

None opened. DeMiguel, Garlappi and Uppal (2009), Bürgi, Deng and Whelan (2025) and Dujava (2026) are reviewed in `docs/literature/`, and Sung et al. (2019) is issue #1743.
