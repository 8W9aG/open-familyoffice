# High-yield corporate bond timing on a wide Baa credit spread

Issue #1895: a revision of `hyg-credit-spread-value`, for a quarterly strategy in the bonds market. It changes only the spread series. This thesis was written before any test.

## In brief

- **Claim:** Wide credit spreads mark a time when HYG pays more for its risk.
- **Rule:** Each quarter, hold HYG when the Baa spread is above its 5-year mean, else bills.
- **Result:** RESULT_PENDING

## What failed in `hyg-credit-spread-value`

It read the ICE BofA US High Yield option-adjusted spread (`fred/BAMLH0A0HYM2`). FRED now serves only the last three years of that series, 784 daily values from December 2023. The rule compares the spread with its mean over 1,260 values, so the mean never filled, and the rule never held HYG from 2007 to 2026. Its "rejected" verdict measures bills, not the rule (#1895). The maintainer chose to switch to a free spread with full history.

## The claim

At the start of each quarter, hold `HYG` when Moody's Baa corporate bond yield less the 10-year Treasury yield (`fred/BAA10Y`) is above its trailing five-year mean (`spread_window: 1260` daily values), and hold three-month Treasury bills otherwise. Holding high-yield credit only when spreads are wide against their recent cycle earns a higher net Sharpe ratio and a smaller maximum drawdown than holding `HYG` always.

## The mechanism

As in the parent. Expected returns on corporate bonds are countercyclical: spreads move much more than the default losses that follow, so a wide spread is mostly a time-varying risk and liquidity premium (Fama and French, 1989; Asvanunt and Richardson, 2017). When spreads are tight, weak issuers borrow cheaply and later returns are low (Greenwood and Hanson, 2013). When spreads are wide, forced sellers pay the holders who supply liquidity.

The Baa spread is an investment-grade spread, not a high-yield one. It moves with the high-yield spread in each credit cycle, but less. It is the default spread that Fama and French (1989) used, and FRED serves it daily from 1986, so the five-year mean has filled long before HYG's first bar in 2007.

## The sources

- Fama, E. F. and French, K. R. (1989). Business conditions and expected returns on stocks and bonds. *Journal of Financial Economics* 25(1). Their default spread is the Baa yield less the Aaa yield. This rule uses the Baa yield less the 10-year Treasury yield, which also holds the Aaa-Treasury spread.
- Greenwood, R. and Hanson, S. G. (2013). Issuer quality and corporate bond returns. *The Review of Financial Studies* 26(6). The spec's `source`, as in the parent.
- Asvanunt, A. and Richardson, S. (2017). The credit risk premium. *The Journal of Fixed Income* 26(3).
- `hyg-credit-spread-value`: the parent, and the data fault that it found.

## The exact rule

- Tickers: `HYG` (iShares iBoxx $ High Yield Corporate Bond ETF), from Yahoo Finance.
- Datasets: `fred` / `BAA10Y`, read as known then through ALFRED's vintages.
- Horizon: `quarterly`.
- Parameters: `spread_window: 1260` (about five years of daily values), as in the parent.
- Condition (`when`): `gt(series(fred, BAA10Y), mean(series(fred, BAA10Y), spread_window))`.
- Sizing: `weights: equal`, `side: long`: all in `HYG` when the condition holds, all in bills otherwise.
- Benchmark: the default, `HYG` bought and held.
- Family: `hyg-credit-spread-value`, so this is trial 2 of the family.

## The result expected, and what refutes it

Expected: the rule holds `HYG` after the spread widens in 2008, 2011, 2015 to 2016 and 2020, and holds bills in the tight-spread spells of 2007, 2014, 2017 to 2019 and 2021, so its time in market is between a third and two thirds. Its Sharpe ratio is higher, and its drawdown smaller, than `HYG` held always. The total return can lag.

Refuted if the net Sharpe ratio is at or below `HYG`'s, if the mean excess return over `HYG` after costs is at or below zero, or if the deflated Sharpe ratio is below the harness's 0.95 level. A time in market of 0, as in the parent, would mean that the data fault is still there, not that the thesis failed.

## The result

RESULT_PENDING
