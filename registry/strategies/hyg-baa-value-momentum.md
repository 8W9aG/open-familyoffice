# High-yield corporate bonds, half on a wide Baa spread and half on HYG's own momentum

Draw `draw-1213210601`: a revise draw for a quarterly strategy in the bonds market, on `hyg-baa-spread-value`. It is a new trial in the family `hyg-credit-spread-value`. This thesis is committed before any test.

## What failed in `hyg-baa-spread-value`

`hyg-baa-spread-value` (trial 2) held `HYG` each quarter when the Baa spread (`fred/BAA10Y`) was above its five-year mean, and bills otherwise. Its Sharpe ratio was +0.37 against `HYG`'s +0.26, but its drawdown was 34.7% against `HYG`'s 35.2%, and its deflated Sharpe ratio was 0.737: rejected. Two things in its record show why:

- The Baa spread was already above its five-year mean when `HYG` fell in late 2008, so the rule held `HYG` all the way through the fall.
- Its loading on momentum was −0.11 (standard error 0.015). It is a pure value bet: it buys `HYG` after `HYG` has fallen, and it holds it while it falls more.

`hyg-baa-wide-easing` (trial 3) put a second gate on the same spread: hold only when the spread is also no wider than a quarter ago. Its drawdown fell to 14.7%, but its time in market fell to 14%, about a dozen quarters in 19 years, and its deflated Sharpe ratio was 0.835 over three trials: rejected. An AND of two gates holds only when both agree, so it gives few entries.

This trial addresses trial 2's failure in a different way. It doesn't gate the value signal with a second condition. It adds a second, independent signal with half of the book, as the value-and-momentum combination does.

## The claim

Each quarter, put half of the book in `HYG` when the Baa spread is above its trailing five-year mean (value, as in trial 2), and half of the book in `HYG` when `HYG`'s own total return over the 12 months before the last month is above zero (momentum). Each half that is off holds three-month bills. So the strategy holds 0%, 50% or 100% `HYG`. This combination earns a higher net Sharpe ratio than `HYG` held always and than trial 2, with a maximum drawdown much smaller than `HYG`'s.

## The mechanism

- **Value.** As in trial 2. Expected returns on corporate bonds are countercyclical. A wide spread is mostly a time-varying risk and liquidity premium, and forced sellers pay the holders who supply liquidity (Fama and French, 1989; Greenwood and Hanson, 2013).
- **Momentum.** High-yield bonds trade seldom, and credit losses come in cycles, so a fall in a high-yield fund goes on for months (`hyg-200-day-trend`, `time-series-momentum`). A negative 12-month return marks the part of a credit cycle in which spreads still widen.
- **Why half and half.** Asness, Moskowitz and Pedersen (2013) find that value and momentum earn premia in each asset class and correlate at about −0.6 with each other. So a 50/50 combination has a much higher Sharpe ratio than either part. Here the two signals disagree just when trial 2 lost: in 2008 the spread was wide (value on) while `HYG`'s 12-month return was negative (momentum off), so the rule held only half of `HYG`. Late in a recovery, the spread is tight (value off) while momentum is still on, so the rule keeps half of `HYG` in the spells that trial 2 and trial 3 spent all in bills. Who loses: the forced sellers in a credit fall, to the value half, and the slow holders who react to credit news late, to the momentum half.

## What the dependency graph says

`HYG` has no ticker report in `docs/tickers/`. The build as of 2020-01-01 (`registry/graphs/suggested-edges.json`) suggests three edges into `HYG`: the UK and the euro area three-month rates (monthly, lags 5 and 4, sign −1) and `VWEHX` (daily, lag 5, sign +1). The rule uses none of them. It uses no edge from the graph, so it sets no `edges`.

## The sources

- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3). `docs/literature/value-momentum-everywhere.md`. The sample ends in July 2011, and the paper was published in June 2013. The spec's `source` gives `sample_end: 2011-07-31` and `published: 2013-06-01`, so the harness splits the test at 2011-07-31. That page says that their bond value measure (the five-year change in the 10-year yield) earned a Sharpe ratio of only 0.07. This rule uses a credit spread for value, not a yield change, and one asset over time, not a cross-section. So it borrows their combination, and their 12-1 momentum signal, not their bond result.
- Fama, E. F. and French, K. R. (1989), and Greenwood, R. and Hanson, S. G. (2013), for the value half, as in trial 2.
- `hyg-baa-spread-value` and `hyg-baa-wide-easing`: the earlier trials in this family, and what failed in them.

## The exact rule

- Tickers: `HYG` (iShares iBoxx $ High Yield Corporate Bond ETF), from Yahoo Finance.
- Datasets: `fred` / `BAA10Y`, read as known then through ALFRED's vintages.
- Horizon: `quarterly`.
- Parameters: `spread_window: 1260` (about five years of daily values), as in trial 2. `lookback: 231` and `skip: 21`: the total return from 252 to 21 trading days back, AMP's 12-month return with the last month skipped. `two: 2`, `one: 1` and `zero: 0` for the arithmetic.
- Value gate: `v = gt(series(fred.BAA10Y), mean(series(fred.BAA10Y), spread_window))`.
- Momentum gate: `m = gt(lag(return(price with dividends reinvested, lookback), skip), zero)`. `HYG` pays its return as coupons, so the gate reads the total-return level, not the close.
- Size: `scale = v / 2 − (not(m) − 1) / 2 = (v + m) / 2`, so 0, ½ or 1 of the book in `HYG`, with the rest in bills. The grammar has `difference` and `ratio` but no sum, so the sum is written as a difference.
- Sizing: `weights: equal`, `side: long`.
- Benchmark: the default, `HYG` bought and held.
- Family: `hyg-credit-spread-value`, so this is trial 4 of the family.

## The result expected, and what refutes it

Expected: the rule holds half of `HYG` from the third quarter of 2008 into 2009, then all of it when momentum turns up in late 2009 while the spread is still wide. It holds half in the tight-spread years of 2013 to 2014, 2017 to 2019 and 2021 while momentum is on, and none in quarters such as the start of 2016 and of 2023 when the spread is tight and momentum is off. Its mean exposure is near one half. Its maximum drawdown is less than half of `HYG`'s 35%. Its Sharpe ratio is higher than `HYG`'s +0.26 and trial 2's +0.37.

Refuted if the net Sharpe ratio is at or below `HYG`'s, if the maximum drawdown is more than half of `HYG`'s, if the mean excess return over `HYG` after costs is at or below zero, or if the deflated Sharpe ratio over the family's four trials is below the harness's 0.95 level. Not better than trial 2's Sharpe ratio would mean that the momentum half adds nothing to the value half.
