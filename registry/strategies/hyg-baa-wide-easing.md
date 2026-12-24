# High-yield corporate bonds when the Baa spread is wide and no longer widening

Draw `draw-1209101058`: a revise draw for a quarterly strategy in the bonds market, on `hyg-credit-spread-value`. This thesis is committed before any test.

## In brief

- **Claim:** A wide Baa spread that has stopped widening marks a time when HYG pays for its risk without the fall.
- **Rule:** Each quarter, hold HYG when the Baa spread is above its 5-year mean and no wider than a quarter ago, else bills.
- **Result:** Sharpe +0.51 against HYG's +0.26 from 2007 to 2026, with a drawdown of 15% against 35%; rejected.

## What failed in the family

- `hyg-credit-spread-value` (trial 1) read the ICE BofA high-yield spread. FRED serves only three years of it, so its five-year mean never filled and the rule never held `HYG` (#1895).
- `hyg-baa-spread-value` (trial 2) read the Baa spread (`fred/BAA10Y`) in its place. It held `HYG` in 31% of the periods, with a Sharpe ratio of +0.37 against `HYG`'s +0.26, but its drawdown was 34.7% against `HYG`'s 35.2%, and its deflated Sharpe ratio was 0.737 over two trials: rejected. The Baa spread was already above its five-year mean when `HYG` fell in late 2008, so the rule held `HYG` through the fall. Its write-up names the fix: a change filter, as in `crypto-baa-calm`, so that the rule doesn't buy while spreads still widen.

## The claim

Hold `HYG` only when the Baa spread is wide (above its trailing five-year mean) **and** it is at or below its level one quarter earlier. This keeps the premium that a wide spread pays, and stays out of the quarters in which the spread still widens. It should earn a higher Sharpe ratio than `HYG` held always, with a drawdown much smaller than `HYG`'s.

## The mechanism

As in the parent. A wide credit spread is mostly a time-varying risk and liquidity premium, not a forecast of default loss (Fama and French, 1989; Asvanunt and Richardson, 2017). Holders who supply liquidity to forced sellers earn it. But the premium is paid as spreads narrow again. While they still widen, the forced selling has not ended, and a holder takes the price loss before the carry. A spread that has stopped widening marks that the forced selling has slowed. That a spread which has started to narrow tends to keep narrowing for a while is this thesis's own assumption, not a finding of the sources above. So the rule waits for the turn, and gives up the first part of each recovery in exchange for missing the fall.

## The sources

- Fama, E. F. and French, K. R. (1989). Business conditions and expected returns on stocks and bonds. *Journal of Financial Economics* 25(1).
- Greenwood, R. and Hanson, S. G. (2013). Issuer quality and corporate bond returns. *The Review of Financial Studies* 26(6). The spec's `source`, as in the parent and trial 2, with its published year 2013. The paper's sample end is not given here, so it isn't stated.
- Asvanunt, A. and Richardson, S. (2017). The credit risk premium. *The Journal of Fixed Income* 26(3).
- `hyg-baa-spread-value` (trial 2), whose write-up proposes this change filter, and `crypto-baa-calm`, which uses the same change filter on crypto.

Issues #1141, #1142 and #1143 already ask for full reviews of the three papers, so this draw opens no new literature issue.

## The exact rule

- Tickers: `HYG` (iShares iBoxx $ High Yield Corporate Bond ETF), from Yahoo Finance.
- Datasets: `fred` / `BAA10Y`, read as known then through ALFRED's vintages.
- Horizon: `quarterly`.
- Parameters: `spread_window: 1260` (about five years of daily values), as in trials 1 and 2. `quarter: 63` (one quarter of daily values), chosen to match the horizon, not tuned.
- Condition (`when`): `series(fred.BAA10Y) > mean(series(fred.BAA10Y), spread_window) and series(fred.BAA10Y) <= lag(series(fred.BAA10Y), quarter)`.
- Sizing: `weights: equal`, `side: long`: all in `HYG` when the condition holds, all in bills otherwise.
- Benchmark: the default, `HYG` bought and held.
- Family: `hyg-credit-spread-value`, so this is trial 3 of the family.

## The result expected, and what refutes it

Expected: the rule holds bills in late 2008 and in March 2020, while the spread widens, and holds `HYG` from 2009 and from mid-2020 as the spread narrows. Its time in market is below trial 2's 31%. Its maximum drawdown is less than half of `HYG`'s 35%, and its Sharpe ratio is higher than both `HYG`'s and trial 2's +0.37.

Refuted if the net Sharpe ratio is at or below `HYG`'s, if the maximum drawdown is not clearly smaller than `HYG`'s (more than half of it), if the mean excess return over `HYG` after costs is at or below zero, or if the deflated Sharpe ratio over the family's three trials is below the harness's 0.95 level.

## The result

The test: `scripts/backtest.py hyg-baa-wide-easing`, on Yahoo Finance daily `HYG` bars and FRED `BAA10Y` from 2007-07-03 to 2026-12-08 (4,890 periods). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs. The returns are before UK tax. `scripts/backtest.py hyg-baa-wide-easing --family` then reran the two earlier trials with three trials counted. Both stay rejected.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.835 against the level 0.95, over 3 trials. All other checks that set the verdict pass. StepM rejects zero alpha at a family-wise error of 10%. The mean excess over `HYG` held always, after costs and tax, is +0.000021 a period, and over the market competitor `AGG` it is +0.000065. It qualifies for the shared pool (700 in-market periods, exposure-null p-value 0.006).

| Metric | Strategy, net | Buy and hold (`HYG`) |
| --- | --- | --- |
| Total | +117.9% | +107.3% |
| A year | +4.1% | +3.8% |
| Volatility | 5.1% | 10.8% |
| Sharpe ratio | +0.51 | +0.26 |
| Max drawdown | −14.7% | −35.2% |

- Costs: 3.2% of the starting capital over the whole test, 3% of the Sharpe ratio before costs, well within Carver's limit of a third.
- Time in market: 14%, against trial 2's 31%. It held `HYG` in the quarters from July 2008, from April 2009 to early January 2010, from October 2010, January 2012, April to October 2016, July 2020 to early January 2021, and October 2022.
- Beta: 0.22 to `HYG`, 0.07 to the market.
- Factors: the alpha after the Fama–French five factors and momentum is +2.3% a year (standard error 1.0%), about 2.4 standard errors from zero. The loading on momentum is −0.04 (standard error 0.010).
- After the source: from 2014, after Greenwood and Hanson (2013), the harness gives a Sharpe ratio of +1.32 against `HYG`'s +0.42 over 3,253 periods, and before it +0.67 against +0.43. The mean excess over `HYG` is −0.000040 a period before and +0.000008 after.
- Crisis windows: it covers the financial crisis and the Covid crash, but not LTCM and Russia.

**The thesis held in part.** The change filter did what it was for. The rule held bills in March 2020 and from October 2008 to March 2009, and its drawdown is 14.7%, less than half of `HYG`'s 35.2% (the refutation line was 17.6%) and of trial 2's 34.7%. Its Sharpe ratio is higher than both `HYG`'s and trial 2's, and its excess after costs is above zero. But one clause of the refutation is met: the deflated Sharpe ratio of 0.835 over three trials is below 0.95. The filter did not miss all of 2008: at the start of July 2008 the spread was wide and lower than in April, so the rule held `HYG` through the September fall and left only at the start of October. Most of the drawdown is that one quarter. With 14% time in market and about a dozen quarters in `HYG` over 19 years, the sample of entries is small, and a large part of the gain comes from 2009 and from mid-2020.

## What it did without

- **A high-yield spread.** The Baa spread is investment grade. The full ICE BofA high-yield history (#1895, option 2) would test the family's rule on the spread that `HYG` earns.
- **A check more often than each quarter.** The rule looks at the spread once a quarter, so it can't leave in the middle of a quarter such as the third quarter of 2008. A monthly check of the same rule would be a new trial in this family.
- **The full papers.** #1141, #1142 and #1143 ask for full reviews of the three sources. This draw cites no new source, so it opens no literature issue.
