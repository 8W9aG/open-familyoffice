# Kalshi's hourly dip maker against its weekly momentum rule, with equal weights

Draw `draw-1213214208`: a revise draw for `kalshi-hourly-two-makers-equal`, an hourly portfolio in prediction markets. This thesis was written before any test of the portfolio.

## In brief

- **Claim:** Equal shares of Kalshi's hourly dip maker and its weekly momentum rule, opposite bets on the same moves, give a Sharpe ratio over cash above the better member's.
- **Rule:** Hold the quiet dip maker and the weekly momentum rule as sleeves of one bankroll, half each, set again each day.
- **Result:** Sharpe +0.15 and +4.4% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 6.0%; rejected.

## What failed in the revised unit

`kalshi-hourly-two-makers-equal` held `kalshi-quiet-dip-maker` and `kalshi-jump-fade-maker`, half each. It was rejected, with a Sharpe ratio over cash of −0.16 against its better member's +0.18. It repaired two faults of `kalshi-hourly-three-rules-hrp`: its mean gross exposure was 1.66%, and fixed weights removed the clock. Its write-up found what was left:

1. **The two sleeves were one bet.** Both bid for a side that other traders just sold, in the same Fed, CPI and payrolls markets. Their daily correlation was only 0.29, but their yearly excess returns over bills had the same sign in five of six years. Both lost in 2022 and 2024, when the sellers were right.
2. **One member had no edge.** `kalshi-jump-fade-maker` earned −0.1% a year, below bills. Half of the bankroll in it pulled the portfolio below the better member.

This revision keeps the hourly member and replaces the other with the opposite bet:

- It keeps `kalshi-quiet-dip-maker`, the newest revision of the hourly dip family. It is the only hourly Kalshi rule whose recorded return is above bills, and the draw is hourly, so the portfolio must hold an hourly rule.
- It replaces `kalshi-jump-fade-maker` with `kalshi-momentum`, the first rule of the momentum family. That rule follows a move: after a week's move of 15c or more, it buys the side that the move favours. The fade and dip rules bet that a move reverses. So the new sleeve gains in the years when the sellers are right, which are the years in which the dip sleeve loses.
- It keeps equal weights, so no weight depends on when a sleeve last bet.

**The new member is not chosen by its result.** The momentum family's revisions with filters on CPI news had the highest Sharpe ratios in it (`kalshi-cpi-gasoline-momentum` +1.17, `kalshi-cpi-gasoline-month-momentum` +1.15). The rule here is "the family's first rule", because it is the only one that trades the same markets (Fed, CPI and payrolls, in their last 30 days) as the dip and fade rules, with no outside filter. Its recorded Sharpe ratio is +0.02, about the lowest in the family.

## The claim

Equal shares of Kalshi's hourly quiet dip maker and its weekly momentum rule give a Sharpe ratio over cash above that of the better member alone, because the two sleeves bet on opposite outcomes of the same moves.

## The mechanism

- `kalshi-quiet-dip-maker` bids for a favourite (50c to 85c) at its five-day low, from 30 to 7 days before its market closes, as a maker, with 5% of its bankroll for up to 24 hours. It gains when a sale was not on news and the price comes back.
- `kalshi-momentum` buys, as a taker with 2% of its bankroll, the side that rose 15c or more in a week (to at most 85c), in a market's last 30 days. It gains when a move was on news that the market has not yet priced in full. Ottaviani and Sørensen (2015) show that a binary market underreacts to news when each trader can invest only a bounded amount.

Each rule loses when the other's story is true for a move. If the markets mix moves on news and moves on one order, and the share of each changes from year to year, then each sleeve's losing years are the other's winning years. The portfolio adds no edge. It can gain only from that negative correlation: with two sleeves whose returns move in opposite directions, equal weights lower the risk by more than they lower the mean.

Who loses, if there is an edge: the impatient sellers who push a thin market too far (to the dip sleeve), and the traders who are slow to price in news (to the momentum sleeve). The risk is that both sleeves pay costs on the same moves and the gains cancel: the maker pays a quarter of the taker's fee, and the momentum sleeve pays the full taker fee.

The two rules do not trade the same contracts at the same time in most cases. The dip rule needs a favourite at a five-day low, and the momentum rule needs a 15c rise in a week. A market can have both only after a rise and a later fall. So the risk that one bet cancels the other inside one contract is small.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N reads no estimate, so it can't make a clock. It was published long before the Kalshi data starts in July 2021.
- Bürgi, Deng and Whelan (2025), reviewed in `docs/literature/kalshi-makers-takers.md`, on makers and takers at Kalshi.
- The members' sources, as their write-ups give them: Dujava (2026) for the dip, and Ottaviani and Sørensen (2015) for the momentum.
- The members' own recorded runs (`backtests/<id>.json`), both rejected, from July 2021 to December 2026:
  - `kalshi-quiet-dip-maker`: Sharpe ratio over cash +0.19, +4.8% a year, volatility 7.4%, mean gross exposure 2.35%.
  - `kalshi-momentum`: Sharpe ratio over cash +0.02, +3.5% a year, volatility 8.9%, mean gross exposure 1.77%.

A portfolio spec has no `source` field, so there is no check after a source's date.

**The dependency graph.** The members trade Kalshi contracts (`KALSHI-FED`, `KALSHI-CPI`, `KALSHI-PAYROLLS`). The graph tests daily series of tickers, and these markets have no ticker report in `docs/tickers/`. The thesis uses no edge.

## The exact rule

- Strategies: `kalshi-quiet-dip-maker` and `kalshi-momentum`, each run alone with its own parameters through the contract replay, into its bankroll's daily returns.
- Weighting: `equal`, half of the bankroll each, with no window.
- Rebalance: at the first date of each period of the finest member horizon, hourly. The contract sleeves' returns are daily, so this is each date. Money moved between contract sleeves is cash, so it costs nothing.
- Costs: each member pays Kalshi's fee on its own fills, the maker fee for the dip sleeve and the taker fee for the momentum sleeve. Idle cash earns the three-month bill rate (`DTB3`).
- Benchmark: cash, as for every contract portfolio.

## The result expected, and what refutes it

Expected: rejected. Half of each member gives about +4.2% a year, about 0.5% a year over bills. With a correlation of 0 the volatility is about 5.8%, and the Sharpe ratio over cash about +0.1. To be above the dip sleeve's +0.19, the two sleeves' daily excess returns need a correlation near −0.7 or lower. The mean gross exposure should be about 2%, so the position check should pass.

The claim is refuted if the portfolio's Sharpe ratio over cash is at or below that of its better member on the same dates. The mechanism is refuted if the two sleeves' daily excess returns have a correlation at or above 0, or if their yearly excess returns over bills have the same sign in most years. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0.

## The result

The test: `scripts/backtest_portfolios.py --betting kalshi-hourly-dip-maker-momentum-equal --store <folder>`, one run, through the contract-portfolio harness (`betting_portfolios.evaluate_contracts`). The store held the stored Kalshi pull that the members read and FRED's three-month bill rate (`DTB3`). The run has 1,991 daily periods, from 2 July 2021 to 13 December 2026, and 605 filled orders.

| (net, 2021-07-02 to 2026-12-13) | Sharpe | A year | Volatility | Max drawdown | Share of the portfolio's risk |
| --- | --- | --- | --- | --- | --- |
| **The portfolio** | **+0.15** | **+4.4%** | **5.0%** | **−6.0%** | |
| `kalshi-quiet-dip-maker` (recorded) | +0.19 | +4.8% | 7.4% | −12.1% | 39% |
| `kalshi-momentum` (recorded) | +0.02 | +3.5% | 8.9% | −20.5% | 61% |
| Bills | | +3.7% | | | |

The harness's daily Sharpe ratio over cash on the same dates is 0.0076 for the portfolio, 0.0093 for `kalshi-quiet-dip-maker` and 0.0009 for `kalshi-momentum`.

Its verdict is **rejected** (`backtests/portfolios/kalshi-hourly-dip-maker-momentum-equal.json`):

- The look-ahead oracle was caught.
- The deflated Sharpe ratio is 0.64, below the level of 0.95, over 1 trial.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- The mean excess over cash after costs and tax is above 0, at +0.000020 a day.
- The position check passes: the mean gross exposure is 2.07%, above the least of 1%.

**The claim is refuted.** The portfolio's Sharpe ratio over cash is below the better member's on the same dates: 0.0076 a day against 0.0093 for `kalshi-quiet-dip-maker`. The thesis expected this. It is the first Kalshi hourly portfolio with an excess over cash above 0. Its predecessor had −0.000028 a day.

**The mechanism held.** The two sleeves bet against each other as the thesis said:

- Their daily excess returns over bills have a correlation of −0.25, against +0.29 for the dip and fade pair of the revised unit.
- The portfolio's volatility, 5.0%, is below each member's, and its drawdown, 6.0%, is half the dip sleeve's 12.1%.
- Their yearly excess returns have opposite signs in four of six years:

| Sum of daily excess over bills | 2021 (from July) | 2022 | 2023 | 2024 | 2025 | 2026 (to 13 December) |
| --- | --- | --- | --- | --- | --- | --- |
| The portfolio | −0.8% | −2.4% | +5.6% | −3.9% | +4.4% | +1.0% |
| `kalshi-quiet-dip-maker` | −1.7% | −7.9% | +5.3% | −8.0% | +17.7% | +1.8% |
| `kalshi-momentum` | +0.2% | +3.1% | +6.0% | +0.2% | −8.9% | +0.2% |

The momentum sleeve gained in 2022, the dip sleeve's worst year, and lost in 2025, the dip sleeve's best year. That is the hedge that the thesis expected. But the hedge has a cost: the momentum sleeve earns about nothing over bills, so half of the bankroll in it halves the dip sleeve's mean. The volatility falls by less than half, because the correlation is −0.25 and not near −1. So the Sharpe ratio falls a little. A correlation near −0.7, as the thesis computed, would have been necessary.

**Against the revised unit.** The Sharpe ratio is +0.15 against −0.16, with the same dip sleeve. All of the change comes from the second sleeve: the jump-fade maker made the same bet as the dip sleeve and lost money, and the momentum rule makes the opposite bet and loses nothing.

## What it had to do without

- **Its family's trials.** A portfolio spec has no `family` field, so the deflated Sharpe ratio counts 1 trial, and not the revised unit's or the members' own (#1554). With more trials it would be lower, so the verdict would not change.
- **The order book.** The dip sleeve's bid fills only at a later trade below its limit, because the queue at the limit is unknown. The momentum sleeve reads a week's move from two single trades. See `wanted` in the spec.
- **One shared bankroll's fills.** Each sleeve's orders were filled in its own run, at its own stake of its own bankroll. The harness scales those returns by a half. The two rules seldom trade one contract at the same time, but no run checked it.
- **A crisis in the sample.** The data starts in July 2021.

## Literature issues

None opened. DeMiguel, Garlappi and Uppal (2009), Bürgi, Deng and Whelan (2025) and Dujava (2026) are reviewed in `docs/literature/`, and Ottaviani and Sørensen (2015) is issue #1682.
