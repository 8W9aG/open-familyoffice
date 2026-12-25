# BTC and ETH unless the real yield and the coin's six-month trend both turn against it

Draw `draw-1211145437`: a revise draw (`strategies`, `crypto`, `monthly`) of `crypto-real-yield-falling`. This thesis is committed before any test.

## In brief

- **Claim:** A rising real yield hurts crypto only when the coin's six-month trend confirms it, so step aside only then.
- **Rule:** At the start of each month, hold each of BTC-USD and ETH-USD unless the 10-year TIPS yield is above its value 126 days before and the coin is below its 182-day mean, else bills.
- **Result:** Sharpe +1.27 against 1/N's +0.98 from 2016 to 2026, with a drawdown of 65% against 89%; candidate.

## What failed in the family

- **`crypto-real-yield-falling`** held BTC-USD and ETH-USD only in months after the 10-year TIPS yield (`DFII10`) fell over 21 daily values. Its sign was wrong, the gate switched about every second month, and it missed most of 2017 and 2023. Rejected.
- **`crypto-real-yield-shock`** held the coins unless the real yield was more than 0.5 points above its value 126 daily values before. It kept the bull years, but it missed 2018 and held bills for most of 2023. Its excess over 1/N was about zero.
- **`crypto-real-yield-or-trend`** held each coin unless the real yield was higher than 126 daily values before and the coin's close was below its mean over 304 daily bars (Faber's 10 months). It left the coins for most of 2018 and 2022, and its Sharpe ratio was +1.04 against 1/N's +0.94. But its mean excess over 1/N was −0.03% a period. It held bills at the start of 2023, when the real yield was still rising and both coins were still below their 10-month means, and it earned +46% that year against 1/N's +108%.

So the best trial so far lost its return in recoveries. The 304-bar mean looks back about ten months, but the real-yield test looks back only six. After a bear market the slow mean stays above the price for months after the coins turn up, so the exit stays shut while the real yield keeps rising.

## The claim

The coin's trend confirms or denies a rise in the real yield only over the same span as that rise. So measure both over about six months: hold each coin unless the real yield is higher than 126 daily values before (about six calendar months of business days) and the coin's close is below its mean over the last 182 daily bars (about six calendar months, because coins trade every day). Hold bills for that coin's half of the book only then. The rule should still leave the coins for most of 2018 and 2022, and come back into them earlier in 2023 than `crypto-real-yield-or-trend` did.

## The mechanism

As in the family: crypto pays no cash flow, so a higher real discount rate makes its distant demand worth less today and raises what a holder gives up. Karau (2021) finds that a Fed tightening can raise bitcoin's price, so the real yield alone does not tell when the discount-rate effect wins. The coin's own trend tells whether sellers are winning. A shorter trend responds sooner when buyers return while rates are still rising, as in 2023. The losers are holders who keep crypto through a tightening cycle that drains demand, and, in recoveries, sellers who wait for a slow trend to confirm.

The cost of the shorter mean is more whipsaw: a six-month mean crosses the price more often than a ten-month mean. The real-yield condition limits that, because the exit needs both conditions.

## The sources

- The family's three runs and their write-ups, which this revision addresses.
- Karau, S. (2021). Monetary policy and Bitcoin. Deutsche Bundesbank Discussion Paper No 41/2021 (#1735). It tests no trading rule.
- Faber, M. (2013). A Quantitative Approach to Tactical Asset Allocation (#1185), for the moving-average filter. This rule shortens Faber's window to match the real-yield window, which Faber does not test.
- No source tests this combined rule, so the spec gets no `source`, and the backtest is not split at a source's date.
- The 126-value window and the limit of 0 are `crypto-real-yield-or-trend`'s. The 182-bar mean is half of 365 calendar days, fixed before the test to match the 126 business days of the real-yield window. No other window is tried.

## What the dependency graph says

No ticker research report covers BTC-USD or ETH-USD (`docs/tickers/` has no page for either), and the committed graph, `registry/graphs/all.json`, holds only the counts of its edges, not the edges. So this thesis uses no edge from the graph, and it neither agrees nor disagrees with one.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Coinbase Exchange.
- Dataset: `fred` / `DFII10`, read at each bar as its last value visible then.
- Horizon: `monthly`.
- Parameters: `lookback: 126`, `zero: 0`, `window: 182`, `half: 0.5`.
- Score: `price`.
- When: `DFII10 − lag(DFII10, lookback) ≤ zero` or `price > mean(price, window)`, for each coin.
- Sizing: `weights: equal`, `side: long`, `cap: half`, so each coin has half the book when its gate is open, and that half is in bills when it is closed.
- Benchmark: `1/N` buy-and-hold of the two coins (the default).
- `family: crypto-real-yield-falling`. It is the fourth trial in the family.

## The result expected, and what refutes it

- **Expected:** the rule leaves the coins for most of 2018 and 2022, and holds them for most of 2023. A net Sharpe ratio above `crypto-real-yield-or-trend`'s +1.04 and above 1/N's, a maximum drawdown smaller than 1/N's, and a mean excess over 1/N above `crypto-real-yield-or-trend`'s −0.03% a period.
- **Refuted:** a net Sharpe ratio at or below `crypto-real-yield-or-trend`'s, or a mean excess over 1/N no better than its, or a verdict of `rejected`. If the rule earns more in 2023 but loses as much in whipsaws in other years, the shorter mean adds nothing, and the write-up reports it.

## The test

`uv run python scripts/backtest.py crypto-real-yield-or-trend-6m`, on Coinbase Exchange's daily bars from 2016-02-02 to 2026-12-10 (3,965 periods), after the harness's estimated costs and before UK tax. The real yield is read as known at each bar. It is the fourth trial in the family, so the deflated Sharpe ratio counts four trials. The test starts four months earlier than `crypto-real-yield-or-trend`'s, because the 182-bar mean needs less history than the 304-bar mean.

## The result

| | Strategy, net | Buy and hold of the two coins | 1/N of BTC and ETH |
| --- | --- | --- | --- |
| Return a year | +78.7% | +65.4% | +55.5% |
| Sharpe ratio | +1.22 | +1.02 | +0.94 |
| Maximum drawdown | −64.7% | −87.6% | −88.7% |

The verdict is **candidate**. The deflated Sharpe ratio is 0.998, over the level of 0.95, over four trials. StepM rejects a zero alpha at a family-wise error of 10%, the first trial in the family to pass it. The rule qualifies for the shared pool (null p = 0.042). But the mean excess over the benchmark after costs and tax is −0.0086% a period, below zero, so it is not a paper trade. The rule holds a coin 77% of the time, with a mean gross exposure of 69%. Estimated costs take 4% of the Sharpe ratio before costs, within Carver's limit of a third.

**The thesis held by its numbers, but not by its mechanism.** The net Sharpe ratio, +1.22, is above `crypto-real-yield-or-trend`'s +1.04, and the mean excess, −0.0086% a period, is above its −0.03%. So no refutation clause applies. But the gain does not come from 2023, the year that the thesis named. Year by year, with the net return of each rule against buy and hold of the two coins:

| Year | This rule | `crypto-real-yield-or-trend` | Buy and hold |
| --- | --- | --- | --- |
| 2017 | +3828% | +1441% | +4468% |
| 2018 | −46% | −61% | −76% |
| 2022 | −29% | −36% | −65% |
| 2023 | +23% | +46% | +122% |
| 2024 | +102% | +80% | +80% |
| 2025 | −17% | −11% | −6% |

- **2017 is most of the gain, and it is a warm-up effect.** Coinbase's ETH-USD series starts on 2016-05-18. The 182-bar mean exists from 2016-11-15, the 304-bar mean only from 2017-03-17. So this rule holds ETH from December 2016, when it closed near $8, and `crypto-real-yield-or-trend` only from April 2017, when it closed near $51. From 2017-04-01, when both rules can hold both coins, the Sharpe ratio is +1.11 against `crypto-real-yield-or-trend`'s +1.06. That is a small gain.
- **2023 is worse, not better.** A reconstruction of the gate from the run's observations (with the real yield's final values, not its vintages, so it is approximate) shows the rule back in both coins from February 2023, as expected. But it held bills in January 2023, when the coins rose sharply, and again in September and October 2023, when a dip took both coins below their six-month means while the real yield still rose. It missed the start of the rally in the last quarter. The shorter mean came back sooner, and it also left sooner.
- **The bear markets are better.** The shorter mean left both coins from April 2018 and from February 2022, earlier than the 10-month mean did, so the rule lost less in 2018 and 2022.

So the shorter mean helps in the falls, and it does not help in the recovery that it was chosen for. The excess over 1/N stays below zero. Like the family's other trials, this rule earns its Sharpe ratio from less risk, not from more return than the benchmark.

The spec has no `source`, so there is no `after the source` check.

The family's fourth trial does not change an earlier verdict. Over four trials, `crypto-real-yield-or-trend` and `crypto-real-yield-shock` stay candidates and `crypto-real-yield-falling` stays rejected.

## What it had to do without

- Two coins, both survivors. The test has only three tightening cycles (2018, 2022, 2023).
- A warm-up that differs between the trials, because the windows differ. This makes the comparison with `crypto-real-yield-or-trend` over the whole test unfair to that rule. The comparison from 2017-04-01 is the fair one.
- Spreads estimated from each bar's range (#1175), not quoted spreads. They take only 4% of the Sharpe ratio here.
- One window of 126 values, one limit of 0 and one mean of 182 bars, fixed before the test, with no sweep.

## Datasets that would make it better

Quoted bid-ask spreads for BTC and ETH (`coinbase-crypto-orderbook`, under `wanted`), at low impact, because costs take little of this rule's Sharpe ratio.

## Literature issues opened

None. Karau (2021) is #1735 already. Faber (2013) is #1185 already. This revision cites no new source.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, after costs and tax, less the benchmark's. It read the mean excess return before. On the rerun, the rule's Sharpe ratio beats its benchmark's by 0.0075 a period, and its mean excess is -0.000088 a period. The returns are the same as before, apart from new data at the end. The verdict moves from "candidate" to "paper trade".
