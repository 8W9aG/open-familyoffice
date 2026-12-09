# High-yield corporate bonds when the Baa spread is wide and no longer widening

Draw `draw-1209101058`: a revise draw for a quarterly strategy in the bonds market, on `hyg-credit-spread-value`. This thesis is committed before any test.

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

#1141, #1142 and #1143 already ask for full reviews of the three papers, so this draw opens no new literature issue.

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
