# The yen carry rule and three cross-asset sleeves, daily, under inverse volatility

Draw `draw-1209051627`: an explore draw for a daily portfolio in the fx market, with the weighting `inverse_volatility`. This thesis was written before any test.

## In brief

- **Claim:** A yen carry rule and three cross-asset sleeves earn from separate premia, so an inverse-volatility mix beats its best sleeve.
- **Rule:** Hold `yen-stress-trend-exit`, `commodity-hedging-pressure`, `crypto-vix-calm` and `equity-premium-timing`, reweighted each day by inverse volatility over 252 daily returns.
- **Result:** Sharpe +0.25 against buy and hold's +0.55 from 1993 to 2026, with a drawdown of 39% against 84%; rejected.

## The claim

The yen carry rule `yen-stress-trend-exit` earns a risk premium that the VIX and the yen's own trend switch off. The draw's three other sleeves earn from other sources: the term spread in equities (`equity-premium-timing`), crypto beta in calm markets (`crypto-vix-calm`), and hedgers' pressure in commodity futures (`commodity-hedging-pressure`). Their daily returns are close to uncorrelated. So inverse-volatility weights on the four sleeves give a net Sharpe ratio above the best sleeve's, with a drawdown smaller than each sleeve's alone.

## The mechanism

- When sleeves' returns have low correlation, a mix keeps most of their mean and cancels much of their spread. With equal correlations, inverse volatility is the equal-risk-contribution portfolio (Maillard, Roncalli and Teïletche 2010), so no one sleeve sets the mix's risk.
- Each sleeve is paid by another group:
  - The yen carry rule is paid by those who fund in, or hedge with, the yen, as long as no stress spell unwinds the carry.
  - The equity sleeve is paid the equity premium in the quarters when the term spread forecasts it.
  - The crypto sleeve is paid by crypto's own buyers in calm markets.
  - The commodity sleeve is paid by hedgers who pay a premium to lay off price risk.
- Three of the four sleeves step out to bills in some regimes, so the active sleeves' weights move among them.

## The sources

- Maillard, Roncalli and Teïletche (2010), "The Properties of Equally Weighted Risk Contribution Portfolios", reviewed in `docs/literature/equal-risk-contribution.md`. With equal correlations, equal risk contribution is inverse volatility.
- The sleeves' own sources, as their write-ups give them: Moskowitz, Ooi and Pedersen (2012) and Ranaldo and Söderlind (2010) for the yen rule, Welch and Goyal (2008) for the equity sleeve, Iyer (2022) for the crypto sleeve, and Kang, Rouwenhorst and Tang (2020) and Basu and Miffre (2013) for the commodity sleeve.

A portfolio spec has no `source` field, so the harness gives no split at a source's date.

## The exact rule

- Sleeves:
  - `yen-stress-trend-exit`: daily. It holds USDJPY long while the 20-day mean of the VIX is less than one standard deviation above its mean of the last 252 days and USDJPY is above its level of 252 trading days before. It holds bills otherwise. Rejected alone.
  - `commodity-hedging-pressure`: daily. Long the two of eight commodity futures with the most hedging pressure and short the two with the least, 25% each. The draw suggested it. Rejected alone.
  - `crypto-vix-calm`: monthly. BTC-USD and ETH-USD in equal shares while the VIX is below its median of the last 252 days, bills otherwise. The draw suggested it. A candidate alone.
  - `equity-premium-timing`: quarterly. SPY when a term-spread regression forecasts the next quarter's return above bills, bills otherwise. The draw suggested it. A candidate alone.
- Left out:
  - `eurusd-us-hours` and `fomc-dollar-expected-move`, the draw's two other suggestions. Both are hourly. A portfolio acts at its finest sleeve's horizon, so they would make the portfolio hourly, not daily as drawn, and cut its sample to the two years of hourly currency bars that Yahoo keeps.
  - In their place is one daily currency rule, so that the portfolio is in the fx market. It is `yen-stress-trend-exit`, the newest revision of the `yen-calm-filter` family. No portfolio holds it yet. I chose it before any test of this mix. I did not compare it with the other daily currency rules.
- Weighting: `inverse_volatility`, the draw's weighting, over a trailing window of 252 daily returns. Orders are netted across sleeves before costs.
- Benchmark: the portfolio harness's default.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the best sleeve's, with a drawdown smaller than each sleeve's alone. The sleeves' pairwise daily correlations are below 0.2.

Refuted if:

- the net Sharpe ratio is at or below the best sleeve's,
- or the pairwise daily correlations are not below 0.2,
- or the deflated Sharpe ratio is below the harness's level.

A known risk: `fx-daily-risk-regime-invvol` lost all its capital to costs, because a daily inverse-volatility portfolio reweights each day and pays a minimum commission on each small order (#1640). This mix trades eight futures and two coins too, so costs may ruin it in the same way. If they do, the thesis is judged on the sleeves' returns before the reweighting costs, and the run is evidence for #1640.

## The result

The harness says **rejected**. The run covers 1993-02-01 to 2026-12-08, 9,990 daily periods. Before a sleeve's data start, it holds bills. Each order pays its venue's costs, the futures' unadjusted rolls are in the returns, and the shorts pay a default borrow fee.

| Metric | Portfolio, net | Buy and hold |
| --- | --- | --- |
| A year | +2.6% | +10.3% |
| Volatility | 9.8% | 18.5% |
| Sharpe ratio | +0.05 | +0.48 |
| Max drawdown | −44.4% | −55.4% |

- The deflated Sharpe ratio is 0.619, below the level of 0.95. StepM does not reject zero alpha. The mean excess over the benchmark is −0.029% a day. Costs take 62% of the Sharpe ratio before costs, over Carver's limit of a third. Turnover is 3.9% a day. This is much less than in `fx-daily-risk-regime-invvol`, and the run kept its capital.
- **The sleeves are close to uncorrelated, as claimed.** From August 2015, when all four sleeves trade, their pairwise daily correlations are between −0.003 and +0.086. All six are below 0.2.
- **The mix does not beat its best sleeve, even with no costs.** The Sharpe ratios over bills come from the record's member series. The mixes assume no reweighting and no costs:

  | From | Portfolio, net | Mix, final weights | Equal mix | `commodity-hedging-pressure` | `crypto-vix-calm` | `equity-premium-timing` | `yen-stress-trend-exit` |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | 1993 | +0.05 | +0.15 | +0.56 | −0.36 | +0.63 | +0.42 | +0.13 |
  | 2015-08 | +0.27 | +0.47 | +0.94 | −0.25 | +0.98 | +0.54 | −0.11 |

  So the claim is refuted. Even the equal mix stays below `crypto-vix-calm` alone. The drawdown claim is refuted too. The portfolio's −44% is deeper than the drawdowns of `yen-stress-trend-exit` (−24%) and `equity-premium-timing` (−40%).
- **Inverse volatility put the most weight on the losing sleeve.** Its final weights are 41% `commodity-hedging-pressure`, 29% `equity-premium-timing`, 23% `yen-stress-trend-exit` and 6% `crypto-vix-calm`. The commodity sleeve is long-short, so its volatility is low, but it loses 2.8% a year, with a drawdown of 86%. Crypto has the highest Sharpe ratio, but its volatility is about 53%, so it got the smallest share. Inverse volatility equalises risk, not risk-adjusted return. With low correlations, the mix's Sharpe ratio is set by its sleeves' Sharpe ratios at those risk shares. So a sleeve with a negative Sharpe ratio and an equal share of risk drags the mix down. The equal mix does better because it gives crypto, the strongest sleeve, most of the risk.
- **The thesis needed sleeves that each earn.** The diversification held. Only `crypto-vix-calm` and `equity-premium-timing` earn clearly over bills. The yen rule's Sharpe ratio is +0.13 from 1993 and −0.11 from 2015.

## What it did without

- The draw's two hourly suggestions, `eurusd-us-hours` and `fomc-dollar-expected-move`, are left out, as the thesis says. They would make the portfolio hourly, with two years of data.
- The portfolio grammar has no no-trade band and no rebalance calendar, so a daily inverse-volatility portfolio trades each day (#1640). The gap from the fixed-weight mix (+0.15) to the net portfolio (+0.05) comes from the daily reweighting and its costs.
- A portfolio spec has no `source` field, so the run has no split at the sources' sample ends.
- The commodity sleeve's futures roll unadjusted (#464). The run had no carry rate for USDJPY in 467 of its 3,807 held periods (#1081).

## Literature

No new issue. Maillard, Roncalli and Teïletche (2010) is reviewed in `docs/literature/equal-risk-contribution.md`. The sleeves' own sources are covered by their write-ups.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.18 to +0.26, the maximum drawdown from 37% to 39%, and the turnover from 3.82% to 2.76% a period. The verdict stays "rejected". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Note, 2026-12-20: each member's book drifts between its decisions

Before 2026-12-20, the portfolio rebalanced each member to its last target weights each time the portfolio acted, also between the member's own decisions (#2068). Now the member's book drifts with its tickers' prices between its decisions, as it does when the member runs alone. On the rerun at the same date, the Sharpe ratio goes from +0.26 to +0.26, the maximum drawdown from 39% to 39%, and the turnover from 2.76% to 2.77% a period. The verdict stays "rejected". The line "Result" above gives the new numbers.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +4.57% | +4.56% |
| Sharpe ratio, net | +0.250 | +0.249 |
| Maximum drawdown | -39.1% | -39.1% |
| Costs, of capital | 229.4% | 229.7% |
| Deflated Sharpe ratio | 0.927 | 0.926 |

The verdict does not change.

## Note, 2026-12-29: the yen sleeve is back (#4821)

The record from protocol 18's rerun (#4517) had the yen sleeve in bills on days when `yen-stress-trend-exit` holds USDJPY, such as 26 January 1998. The strategy's own record holds the pair on those days, as did this portfolio's record before #4517. The rerun for #4821 holds it again. The sleeve's mean weight goes from 8% to 23%, and the Sharpe ratio from +0.23 to +0.25. The verdict stays "rejected".
