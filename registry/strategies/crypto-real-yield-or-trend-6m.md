# BTC and ETH unless the real yield and the coin's six-month trend both turn against it

Draw `draw-1211145437`: a revise draw (`strategies`, `crypto`, `monthly`) of `crypto-real-yield-falling`. This thesis is committed before any test.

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
