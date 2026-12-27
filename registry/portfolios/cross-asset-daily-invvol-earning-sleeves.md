# The yen carry rule, crypto and equity timing, daily, under inverse volatility, without the commodity sleeve

Draw `draw-1212231533`: a revise draw for a daily portfolio in the equities market. It drew `fx-daily-cross-asset-invvol`. This unit is a new trial in that family. A portfolio spec has no `family` field, so the description names the family, as `kalshi-weekly-favourites-invvol` does. The old unit and its result stay published. This thesis was written before any test of this unit.

## In brief

- **Claim:** Without its losing commodity sleeve, the parent's inverse-volatility mix of a yen rule, crypto and equity timing beats its best sleeve.
- **Rule:** Hold `yen-stress-trend-exit`, `crypto-vix-calm` and `equity-premium-timing`, reweighted each day by inverse volatility over 252 daily returns.
- **Result:** Sharpe +0.70 against buy and hold's +0.62 from 1993 to 2026, with a drawdown of 44% against 89%; candidate.

## The claim

`fx-daily-cross-asset-invvol` was rejected because inverse volatility gave the largest weight (41%) to `commodity-hedging-pressure`, a long-short sleeve with low volatility and a negative Sharpe ratio (−0.36 from 1993). The sleeves' diversification held: their pairwise daily correlations were below 0.09. So with the losing sleeve removed, the same inverse-volatility rule on the three other sleeves gives a net Sharpe ratio above the best sleeve's.

## The mechanism

- With near-zero correlations, inverse volatility gives each sleeve about an equal share of risk. Then the mix's Sharpe ratio is about the sum of the sleeves' Sharpe ratios divided by the square root of their number. A sleeve with a negative Sharpe ratio and an equal share of risk lowers the mix. A sleeve with a positive Sharpe ratio raises the mix above the best sleeve only when its Sharpe ratio is large enough. With the old record's Sharpe ratios over bills from 1993, `crypto-vix-calm` +0.63, `equity-premium-timing` +0.42 and `yen-stress-trend-exit` +0.13, this arithmetic gives (0.63 + 0.42 + 0.13) / √3 ≈ 0.68, against the best sleeve's 0.63. The four-sleeve mix gave 0.41 by the same arithmetic.
- Each sleeve is paid by another group, as the old write-up says: the yen carry rule by those who fund in or hedge with the yen, the equity sleeve by the equity premium when the term spread forecasts it, and the crypto sleeve by crypto's buyers in calm markets.
- Removing the commodity sleeve also removes eight futures from the daily reweighting. So the cost of the reweighting should fall, because fewer small orders pay a minimum commission (#1640).

## The sources

- Maillard, Roncalli and Teïletche (2010), "The Properties of Equally Weighted Risk Contribution Portfolios", reviewed in `docs/literature/equal-risk-contribution.md`. With equal correlations, equal risk contribution is inverse volatility.
- The sleeves' own sources, as their write-ups give them.
- The parent unit's result in `registry/portfolios/fx-daily-cross-asset-invvol.md`. This revision is chosen after that result was known. The choice to remove the sleeve with the negative Sharpe ratio uses the whole sample, so it carries hindsight. This trial counts in the family with the parent.

A portfolio spec has no `source` field, so the harness gives no split at a source's date.

## What the dependency graph says

No report in `docs/tickers/` covers SPY, BTC-USD, ETH-USD or USDJPY. The portfolio rests on no edge of the dependency graph. The sleeves' own rules use the VIX, the term spread and their own prices, as their write-ups say.

## The exact rule

- Sleeves, unchanged from the parent:
  - `yen-stress-trend-exit`: daily. USDJPY long while the VIX is calm and USDJPY is above its level of 252 trading days before, bills otherwise.
  - `crypto-vix-calm`: monthly. BTC-USD and ETH-USD in equal shares while the VIX is below its median of the last 252 days, bills otherwise.
  - `equity-premium-timing`: quarterly. SPY when a term-spread regression forecasts the next quarter's return above bills, bills otherwise.
- Removed: `commodity-hedging-pressure`. No sleeve replaces it. The yen rule keeps the portfolio daily, as drawn.
- Weighting: `inverse_volatility` over a trailing window of 252 daily returns, as in the parent. Orders are netted across sleeves before costs.
- Benchmark: the portfolio harness's default.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the best sleeve's Sharpe ratio over bills on the same span, and above the parent's +0.05. The cost share of the Sharpe ratio before costs falls below the parent's 62%.

Refuted if:

- the net Sharpe ratio is at or below the best sleeve's on the same span,
- or the deflated Sharpe ratio is below the harness's level.

The arithmetic above gives a small margin (0.68 against 0.63) before costs and before the daily reweighting. From August 2015, when all sleeves trade, the same arithmetic gives (0.98 + 0.54 − 0.11) / √3 ≈ 0.81, below `crypto-vix-calm`'s 0.98. So the claim is likely to fail on the recent span, and it may fail on the full span after costs. A failure would show that the yen sleeve is too weak to add to the mix at an equal share of risk.

## The result

The harness says **candidate**. The run covers 1993-02-01 to 2026-12-11, 10,244 daily periods. Before a sleeve's data start, it holds bills. Each order pays its venue's costs.

| Metric | Portfolio, net | Buy and hold |
| --- | --- | --- |
| A year | +9.8% | +18.6% |
| Volatility | 12.7% | 41.1% |
| Sharpe ratio | +0.65 | +0.59 |
| Max drawdown | −35.4% | −88.7% |

- The deflated Sharpe ratio is 1.000, above the level of 0.95, and StepM rejects zero alpha. The harness counted 1 trial: a portfolio has no `family` field, so its DSR doesn't count the parent. With 2 trials, a DSR this close to 1 stays above the level. The mean excess over buy and hold is −0.059% a day, so that check fails. Buy and hold earns more, at more than three times the volatility. Costs take 17% of the Sharpe ratio before costs, within Carver's limit of a third. The parent's costs, in its current record, take 57%. Turnover is 4.2% a day.
- **The revision fixed what failed in the parent.** The net Sharpe ratio rose from the parent's +0.09 (its current record, on the same span) to +0.65. The drawdown fell from 44% to 35%. The cost share fell from 57% to 17%.
- **But the claim is refuted: the mix does not beat its best sleeve.** The Sharpe ratios over bills come from the record's member series, with the harness's own `labels.summary`. The mixes assume no reweighting and no costs:

  | From | Portfolio, net | Mix, final weights | Equal mix | `crypto-vix-calm` | `equity-premium-timing` | `yen-stress-trend-exit` |
  | --- | --- | --- | --- | --- | --- | --- |
  | 1993 | +0.65 | +0.77 | +0.83 | +0.69 | +0.50 | +0.24 |
  | 2015-08 | +0.89 | +1.19 | +1.32 | +1.20 | +0.70 | +0.09 |

  The net portfolio is below `crypto-vix-calm` on both spans: +0.65 against +0.69 from 1993, and +0.89 against +1.20 from August 2015. The thesis's arithmetic predicted the full span's margin as small (0.68 against 0.63) and the recent span's failure. The fixed-weight mixes before costs do beat the best sleeve on the full span. So the daily reweighting and its costs, about 0.12 of Sharpe ratio, take the margin away.
- **The drawdown is the gain.** The portfolio's drawdown of 35% is less than `crypto-vix-calm`'s 53% and `equity-premium-timing`'s 40%, but more than the yen rule's 14%. With a Sharpe ratio close to crypto's and two thirds of its drawdown, the mix is the better holding for most investors, but not by the measure that the thesis set.
- **Inverse volatility still starves the best sleeve.** The final weights are 55% `equity-premium-timing`, 33% `yen-stress-trend-exit` and 11% `crypto-vix-calm`. The sleeves' pairwise daily correlations from August 2015 are between −0.045 and +0.086, so each sleeve has about an equal share of risk. The yen rule's Sharpe ratio is only +0.09 from 2015. At an equal share of risk, it lowers the mix, as the thesis's arithmetic said.

## What it did without

- A portfolio spec has no `family` field, so the harness counts this unit's trials alone. The description names the family, as `kalshi-weekly-favourites-invvol` does.
- The portfolio grammar has no no-trade band and no rebalance calendar, so a daily inverse-volatility portfolio trades each day (#1640). The gap from the fixed-weight mix (+0.77) to the net portfolio (+0.65) comes from the daily reweighting and its costs.
- A portfolio spec has no `source` field, so the run has no split at the sources' sample ends.
- The run had no carry rate for USDJPY in 468 of its 3,950 held periods (#1081).

## Literature

No new issue. Maillard, Roncalli and Teïletche (2010) is reviewed in `docs/literature/equal-risk-contribution.md`. The sleeves' own sources are covered by their write-ups.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.64 to +0.70, the maximum drawdown from 35% to 44%, and the turnover from 4.24% to 2.75% a period. The verdict stays "candidate". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +10.21% | +10.20% |
| Sharpe ratio, net | +0.702 | +0.701 |
| Maximum drawdown | -44.5% | -44.5% |
| Costs, of capital | 352.9% | 354.1% |
| Deflated Sharpe ratio | 1.000 | 1.000 |

The verdict does not change.
