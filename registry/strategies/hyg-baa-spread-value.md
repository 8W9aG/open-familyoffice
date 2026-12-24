# High-yield corporate bond timing on a wide Baa credit spread

Issue #1895: a revision of `hyg-credit-spread-value`, for a quarterly strategy in the bonds market. It changes only the spread series. This thesis was written before any test.

## In brief

- **Claim:** Wide credit spreads mark a time when HYG pays more for its risk.
- **Rule:** Each quarter, hold HYG when the Baa spread is above its 5-year mean, else bills.
- **Result:** Sharpe +0.37 against HYG's +0.26 from 2007 to 2026, with a drawdown of 35% against 35%; rejected.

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

The test: `scripts/backtest.py hyg-baa-spread-value`, on Yahoo Finance daily `HYG` bars and FRED `BAA10Y` from 2007-07-03 to 2026-12-03 (4,887 periods). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs. The returns are before UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.737 against the level 0.95, over 2 trials (this unit and its parent). StepM doesn't reject zero alpha at a family-wise error of 10%. The mean excess over `HYG` held always, after costs and tax, is +0.000040 a period, and over the market competitor `AGG` it is +0.000085.

| Metric | Strategy, net | Buy and hold (`HYG`) |
| --- | --- | --- |
| Total | +135.8% | +107.7% |
| A year | +4.5% | +3.8% |
| Volatility | 8.8% | 10.8% |
| Sharpe ratio | +0.37 | +0.26 |
| Max drawdown | −34.7% | −35.2% |

- Costs: 3.2% of the starting capital over the whole test, 2% of the Sharpe ratio before costs, well within Carver's limit of a third.
- Turnover: 0.33% of the book a period. Mean gross exposure and time in market: 31%. Capital efficiency: 0.11.
- Beta: 0.66 to `HYG`, 0.20 to the market.
- Factors: the alpha after the Fama–French five factors and momentum is +1.9% a year (standard error 1.7%), so it is not distinct from zero. The loading on momentum is −0.11 (standard error 0.015): the rule buys `HYG` after it has fallen.
- After the source: from 2014, after Greenwood and Hanson (2013), the Sharpe ratio is +0.88 against `HYG`'s +0.42 over 3,250 periods. Before it, +0.43 against +0.43.
- Crisis windows: it covers the financial crisis and the Covid crash, but not LTCM and Russia.

**The thesis held in direction, but not with enough strength.** With a series that has its full history, the gate opens: the rule held `HYG` in 31% of the periods, a little below the third that the thesis expected, where the parent held it in none. Its Sharpe ratio is higher than `HYG`'s and its excess after costs is above zero, as expected. But its drawdown is almost the same as `HYG`'s: the Baa spread was already above its five-year mean when `HYG` fell in late 2008, so the rule held it through the fall. That is how a value rule acts in a crisis: it buys when spreads are wide, and they can widen more. A deflated Sharpe ratio of 0.737 over two trials is too low for a candidate. The gain is all after 2014, so the result can be one good spell, not a premium.

## What it did without

- **A high-yield spread.** The Baa spread is investment grade. It moves with the high-yield spread, but by less, so it can mark a high-yield spell as tight when high-yield spreads are wide. The full ICE BofA history (#1895, option 2) would test the parent's rule as specified.
- **A crisis exit.** The rule buys when spreads are wide and doesn't sell while they widen more. A change filter, as in `crypto-baa-calm`, would be a new trial in this family.
- **The full papers.** #1141, #1142 and #1143 ask for full reviews of the three sources.
