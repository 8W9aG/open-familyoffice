# High-yield corporate bonds, half on a wide Baa spread and half on HYG's own momentum

Draw `draw-1213210601`: a revise draw for a quarterly strategy in the bonds market, on `hyg-baa-spread-value`. It is a new trial in the family `hyg-credit-spread-value`. This thesis is committed before any test.

## In brief

- **Claim:** Half on a wide Baa spread and half on HYG's own 12-month momentum beats either signal alone, because the two disagree in a credit fall.
- **Rule:** Each quarter, hold half of the book in HYG when the Baa spread is above its 5-year mean, and half when HYG's 12-1 month return is above zero, else bills.
- **Result:** Sharpe +0.43 against HYG's +0.30 from 2008 to 2026, with a drawdown of 20% against 31%; rejected.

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

## The result

The test: `scripts/backtest.py hyg-baa-value-momentum`, on Yahoo Finance daily `HYG` bars and FRED `BAA10Y` from 2008-07-02 to 2026-12-11 (4,641 periods). The test starts a year later than trials 2 and 3, because the momentum half needs 252 bars of `HYG`, which listed in April 2007. So the benchmark's numbers here aren't the same as in their write-ups. Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs. The returns are before UK tax. `scripts/backtest.py hyg-baa-value-momentum --family` then reran the three earlier trials with four trials counted. All three stay rejected.

**Verdict label: rejected.** Two checks that set the verdict fail. The deflated Sharpe ratio is 0.631 against the level 0.95, over 4 trials. The mean excess over `HYG` held always, after costs and tax, is −0.000005 a period, below zero. Over the market competitor `AGG` it is +0.000058. It doesn't qualify for the shared pool (exposure-null p-value 0.070 against 0.05).

| Metric | Strategy, net | Buy and hold (`HYG`) |
| --- | --- | --- |
| Total | +112.4% | +112.2% |
| A year | +4.2% | +4.2% |
| Volatility | 6.8% | 10.9% |
| Sharpe ratio | +0.43 | +0.30 |
| Max drawdown | −19.7% | −30.7% |

- Costs: 2.5% of the starting capital over the whole test.
- Exposure: mean gross exposure 56%, and time in market 96%. From the cached data, my own reconstruction of the two gates at each quarter's start gives this path, and it agrees with the harness's in-market spans. Both halves were on in the third quarter of 2008. Only the value half was on from the fourth quarter of 2008 to the third quarter of 2009, and from the fourth quarter of 2015 to the third quarter of 2016. Only the momentum half was on in most quarters from 2013 to 2014, 2017 to 2018, 2021 and 2023 to 2026. Neither was on in the second quarter of 2022 and the first half of 2023, the only quarters in bills.
- Beta: 0.58 to `HYG`, 0.21 to the market.
- Factors: the alpha after the Fama–French five factors and momentum is +0.6% a year (standard error 1.1%), not distinct from zero. The loading on momentum is −0.03 (standard error 0.008), against trial 2's −0.11.
- After the source: from 2011-07-31, the sample end of Asness, Moskowitz and Pedersen (2013), the Sharpe ratio is +0.79 against `HYG`'s +0.47 over 3,865 periods, with a mean excess over `HYG` of +0.000006 a period. Before it, +0.50 against +0.45, with a mean excess of −0.000112.

**The thesis is refuted.** Three clauses of the refutation are met:

- The mean excess over `HYG` after costs is below zero. The rule earned the same total return as `HYG` (+112% against +112%) with 56% of the exposure. So the Sharpe ratio is higher, but no return is added.
- The drawdown of 19.7% is more than half of `HYG`'s 30.7% (the line was 15.4%). The thesis expected the two signals to disagree in 2008, but they agreed at the start of July 2008: the spread was wide, and in my reconstruction `HYG`'s total return from July 2007 to May 2008 was still above zero. So the rule held all of `HYG` through the September fall, as trial 2 and trial 3 did. Momentum turned off only at the start of October, when most of the fall was over. A 12-month signal with a one-month skip is too slow for a credit fall that starts in one quarter.
- The deflated Sharpe ratio of 0.631 over four trials is below 0.95.

What did hold: the momentum loading moved from trial 2's −0.11 to −0.03, so the momentum half does offset the value half's purchase of a falling fund. The volatility fell from 10.9% to 6.8%, and the Sharpe ratio is above `HYG`'s in both halves of the source split. But most of that comes from holding half of `HYG` in most quarters, not from timing: the excess over a buy-and-hold at the same exposure is only +0.000031 a period, at the 93rd percentile of the exposure null, and not at the 95th. The momentum half was on in 60 of the 74 quarters, so it acts nearly as a constant half position in `HYG`.

## What it did without

- **A high-yield spread.** The value half reads the investment-grade Baa spread, which was below its five-year mean in most of the tight-spread years. The full ICE BofA high-yield history, recorded under `wanted`, would let the value half read the spread that `HYG` earns.
- **A faster momentum signal.** AMP's 12-1 signal is slow. A shorter lookback would be a new trial in this family, and the 2008 entry shows why it might help. But with four trials and a DSR of 0.631, another parameter is more likely to fit the one fall in 2008 than to find a premium.
- **A year of the sample.** The momentum half needs 252 bars, so the test starts in July 2008, not July 2007.
- **New sources.** `docs/literature/value-momentum-everywhere.md` already reviews Asness, Moskowitz and Pedersen (2013), and #1141, #1142 and #1143 cover the family's other sources. This draw opens no literature issue.
