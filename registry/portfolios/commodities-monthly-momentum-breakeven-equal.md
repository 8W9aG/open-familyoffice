# Commodity sector momentum and breakeven-inflation timing, equal weights, monthly

Draw `draw-1210175456`: a revise draw for a monthly portfolio in the commodities market. It revises `commodities-monthly-momentum-season-equal`, so it is a new trial in that portfolio's family. That portfolio stays published with its verdict, rejected. A portfolio spec has no `family` field yet (#1554), so the harness counts this run as 1 trial. The family has 2 trials: the momentum and seasonality portfolio, and this one. This thesis is committed before any test.

## In brief

- **Claim:** Commodity sector momentum and breakeven-inflation timing, each with half of the capital, beat momentum alone on Sharpe and each sleeve on drawdown.
- **Rule:** Hold `commodities-etf-momentum` and `commodities-breakeven-trend` at half of the capital each, rebalanced each month; idle cash earns bills.
- **Result:** Sharpe +0.27 against buy and hold's +0.32 from 2004 to 2026, with a drawdown of 42% against 55%; rejected.

## What failed, and what this revision changes

`commodities-monthly-momentum-season-equal` held `commodities-etf-momentum` and `commodity-futures-same-season` at half of the capital each. Its two sleeves had a correlation of +0.04, and its drawdown (−44.1%) was smaller than each sleeve's. But its Sharpe ratio over cash (+0.13) was half that of the momentum sleeve alone (+0.26), so the claim failed. The cause was the seasonal sleeve: it lost against bills (Sharpe over cash −0.09), and its costs took 258% of its Sharpe ratio before costs. A sleeve with no return above bills can't add return to the mix. It only takes capital from the sleeve that has one.

This revision changes one thing. It keeps `commodities-etf-momentum` and equal weights, and it replaces the seasonal sleeve with `commodities-breakeven-trend`. That rule earns more than bills on its own, it trades slowly, and it times the market on information that is not the funds' own prices.

## The claim

An equal-weight portfolio of `commodities-etf-momentum` and `commodities-breakeven-trend` has a higher net Sharpe ratio over cash than `commodities-etf-momentum` alone, and a smaller maximum drawdown than each sleeve alone.

- `commodities-etf-momentum`: cross-sectional sector momentum on `GLD`, `SLV`, `DBA`, `DBB` and `DBE`. Each month it holds long up to the two ETFs with the highest 252-day return, if that return is above zero, weighted inversely by 63-day volatility and capped at 50% each. Unfilled slots earn bills.
- `commodities-breakeven-trend`: each month it holds the same five ETFs in equal shares while FRED's 10-year breakeven inflation rate (`T10YIE`, as known then) has risen over its last 63 daily values, and bills while it has fallen.

## The mechanism

- **Each sleeve earns more than bills.** This is what the failed portfolio lacked. On the registry's records, from late 2005, the momentum sleeve has a Sharpe ratio over cash of +0.29 and the breakeven sleeve +0.20. Costs take 25% and 29% of their Sharpe ratios before costs, not 258%.
- **The two sleeves decide on different information.** Momentum ranks the five funds on their own last year's price, and holds at most two. The breakeven sleeve reads no price of the funds: it reads the bond market's three-month change in expected inflation, and holds all five or none. Gorton and Rouwenhorst (2006) report that commodity futures returns are positively correlated with unexpected inflation, so a rise in expected inflation should come with commodity gains. The breakeven rate turns in three months, and a 252-day rank turns in about a year, so the two sleeves should leave the market at different times: the breakeven sleeve early in a fall, momentum late.
- **The sleeves still share risk.** Both are long-only on the same five funds, so when both are in the market their returns move together. So the diversification is from timing, not from opposite exposures, and it is weaker than in the failed portfolio. Fixed halves read no variance, and with two sleeves an estimated covariance adds error and no information (DeMiguel, Garlappi and Uppal 2009).

Who loses: holders of a long-only commodity book who stay in through a fall that the bond market's inflation expectations announce before a year of prices does.

## The sources

- Gorton, G. and Rouwenhorst, K. G. (2006). Facts and fantasies about commodity futures. *Financial Analysts Journal* 62(2), 47–68. The source of the breakeven sleeve, in `registry/strategies/commodities-breakeven-trend.md`. Its spec gives a sample end of 2004 and publication in 2006 (`docs/literature/commodity-futures-facts.md`).
- Bakshi, G., Gao, X. and Rossi, A. G. (2019). Understanding the sources of risk underlying the cross section of commodity returns. The source of the momentum sleeve, in `registry/strategies/commodities-etf-momentum.md` (#1161).
- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification (`docs/literature/optimal-versus-naive-diversification.md`). The reason for the fixed weights.

No source gives a rule for this mix, so the spec has no `source` and the backtest has no split at a source's date.

## What the dependency graph says

The thesis uses no edge of the dependency graph. The breakeven sleeve's signal, `T10YIE`, was registered for the Gorton and Rouwenhorst rule, not chosen from the graph.

## A selection to declare

The revision uses hindsight. The sleeve to drop comes from the earlier run, and I chose its replacement from the monthly commodity strategies in the registry with their results known. Of the ten monthly commodity strategies other than the momentum sleeve, three have a Sharpe ratio over cash above +0.2: `commodities-breakeven-or-trend` (+0.27), `time-series-momentum-long-commodities` (+0.26) and `commodities-breakeven-trend` (+0.20). I did not choose the best of them. `time-series-momentum-long-commodities` ranks on the same 252-day return as the momentum sleeve, so it is the same information. `commodities-breakeven-or-trend` holds a fund also on its own 63-day trend, so it is partly a price rule, and it is the third trial of its family. `commodities-breakeven-trend` is the first member of its family and the only one that reads no price of the funds. I did not compute the correlation of any pair of sleeves before I wrote this thesis. This test is not out of sample.

## The exact rule

- Holdings: `commodities-etf-momentum` (`GLD`, `SLV`, `DBA`, `DBB`, `DBE`) and `commodities-breakeven-trend` (the same five, and FRED `T10YIE`), each with the parameters of its registered spec.
- Weighting: `equal`, so each strategy has a share of 1/2. There is no window.
- Horizon: `monthly`, the horizon of the two holdings.
- Costs and tax: Interactive Brokers costs and the quoted spreads, UK tax regime, `DTB3` risk-free rate. Both sleeves are long-only, so the run can include tax, which the failed portfolio's shorts did not allow.
- Benchmarks: the harness's buy-and-hold of the tickers, cash (`DTB3`), and each strategy alone.

## The result expected, and what refutes it

Expected: a correlation of the two sleeves' daily net returns between +0.4 and +0.7, because both are long the same funds; annual volatility between 11% and 14%; a maximum drawdown between −35% and −50%. The mean return should be about the mean of the two sleeves'. With a correlation near +0.55, the volatility falls by about 12%, so I expect a net Sharpe ratio over cash between +0.22 and +0.33, about that of the momentum sleeve alone. I expect the verdict `rejected`, because neither sleeve passes the deflated Sharpe ratio and the excess over buy-and-hold alone.

Refuted if the portfolio's net Sharpe ratio over cash is not higher than that of `commodities-etf-momentum` alone in the same run, or if its maximum drawdown is not smaller than that of each sleeve alone. The mechanism is refuted if the two sleeves' daily net returns have a correlation above +0.8, because then they don't time the market differently.

## The result

The test: `open-familyoffice evaluate-portfolio commodities-monthly-momentum-breakeven-equal`, then `scripts/backtest_portfolios.py --only commodities-monthly-momentum-breakeven-equal`, which wrote the record `backtests/portfolios/commodities-monthly-momentum-breakeven-equal.json`. Each ran once, in its own scratch store, so the ledger counts 1 trial. They run `portfolios.evaluate_portfolio` on Yahoo Finance daily bars of `GLD`, `SLV`, `DBA`, `DBB` and `DBE`, with FRED `T10YIE` and `DTB3`, from 2004-11-19 to 2026-12-08 (5,547 periods, 22.0 years). Idle cash earns `DTB3`. Fills pay Interactive Brokers costs and the quoted spreads. The returns are before UK tax. The DB funds start in 2007, so until then both sleeves hold only `GLD` and `SLV`. The harness's benchmark is buy-and-hold of the five funds.

**Verdict label: rejected.** The look-ahead oracle, position (60.5% mean gross exposure) and tax passed. The **deflated Sharpe ratio** failed (**DSR 0.904** against 0.95, over 1 trial). **StepM** does not reject zero alpha at a family-wise error of 10%. **Excess after costs and tax** failed: the mean excess over the benchmark is **−0.000241** a period. It is not a pool candidate (null p = 0.987). Warnings: a lower tail exponent of 2.23 ± 0.13 (#455). The run covers the financial crisis and the Covid crash, but not LTCM and Russia (#557). Costs take 13% of the Sharpe ratio before costs, within Carver's limit of a third.

| Net, 2004-11-19 to 2026-12-08 | Total | A year | Volatility | Raw Sharpe | Sharpe over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| **`commodities-monthly-momentum-breakeven-equal`** | **+176.9%** | **+4.7%** | **12.9%** | **+0.42** | **+0.28** | **−41.3%** |
| `commodities-etf-momentum` alone | +205.2% | +5.2% | 16.8% | +0.39 | +0.28 | −53.6% |
| `commodities-breakeven-trend` alone | +117.4% | +3.6% | 12.4% | +0.35 | +0.20 | −42.7% |
| Buy-and-hold of the five funds | +676.4% | +9.8% | 18.4% | +0.60 | +0.50 | −45.6% |
| Cash (`DTB3`) | +49.6% | +1.8% | — | — | — | 0.0% |

To three places, the Sharpe ratios over cash are +0.281 for the portfolio and +0.277 for the momentum sleeve. From 2005-12-02, when the momentum sleeve first trades, they are +0.286 and +0.284. From 2007-01-05, when the DB funds trade, they are +0.277 and +0.270. I computed the rows from the record: its daily net returns, each holding's returns alone on the same days, the benchmark and the bill rate. The Sharpe ratios are annualised with √252.

By calendar year:

| Year | Portfolio | Momentum alone | Breakeven alone | Buy-and-hold | Cash |
| --- | --- | --- | --- | --- | --- |
| 2004 (from 19 November) | −1.6% | +0.3% | −3.4% | −1.3% | +0.3% |
| 2005 | +6.6% | +4.4% | +8.3% | +17.8% | +3.2% |
| 2006 | +11.1% | +13.7% | +8.3% | +22.5% | +4.9% |
| 2007 | +13.4% | +14.0% | +12.4% | +30.5% | +4.6% |
| 2008 | −18.4% | −20.0% | −19.6% | +4.9% | +1.5% |
| 2009 | +27.1% | +19.2% | +34.3% | +24.0% | +0.2% |
| 2010 | +14.9% | +20.1% | +9.3% | +29.3% | +0.1% |
| 2011 | −0.7% | −9.3% | +7.4% | +9.6% | +0.1% |
| 2012 | −9.1% | −5.8% | −12.8% | +6.6% | +0.1% |
| 2013 | −4.9% | +2.5% | −12.0% | −28.3% | +0.1% |
| 2014 | −7.6% | −13.1% | −2.0% | −2.2% | +0.0% |
| 2015 | −11.2% | −10.7% | −11.8% | −10.7% | +0.1% |
| 2016 | +1.5% | −7.9% | +11.3% | +8.0% | +0.3% |
| 2017 | +10.2% | +13.4% | +6.9% | +12.8% | +0.9% |
| 2018 | −6.3% | −12.4% | −0.2% | −1.9% | +2.0% |
| 2019 | +6.0% | +10.0% | +1.6% | +17.9% | +2.1% |
| 2020 | +17.7% | +21.2% | +13.5% | +24.8% | +0.4% |
| 2021 | +14.6% | +13.2% | +15.7% | −4.1% | +0.0% |
| 2022 | +7.1% | +12.6% | +1.4% | −0.8% | +2.0% |
| 2023 | −0.1% | −5.8% | +5.4% | +12.7% | +5.2% |
| 2024 | +16.2% | +17.9% | +14.3% | +26.7% | +5.2% |
| 2025 | +46.6% | +78.4% | +19.7% | +63.7% | +4.2% |
| 2026 (to 8 December) | −8.6% | −6.3% | −12.2% | −13.0% | +3.6% |

The two sleeves' daily net returns have a correlation of +0.55. Each has a fixed weight of 0.5. The momentum sleeve gives 59% of the portfolio's mean return and 60% of its risk; the breakeven sleeve gives 39% of the return and 40% of its risk. The rest of the return is the rebalancing.

**Did the thesis hold? Yes, but by a margin too small to matter.** Neither of its two refutations happened:

- The portfolio's net Sharpe ratio over cash (+0.281) is higher than that of `commodities-etf-momentum` alone (+0.277). The difference, 0.004, is about 2% of the standard error of one Sharpe ratio over 22 years (about 0.21), so the test can't tell the two apart.
- Its maximum drawdown (−41.3%) is smaller than that of each sleeve alone (−53.6% and −42.7%). Against the breakeven sleeve the margin is small too.
- The sleeves' correlation (+0.55) is below +0.8, so the mechanism's refutation did not happen either.

Every other expectation was in its range: the correlation (+0.4 to +0.7), the volatility (11% to 14%), the drawdown (−35% to −50%), the Sharpe ratio over cash (+0.22 to +0.33) and the verdict `rejected`.

The revision fixed what failed. The failed portfolio's second sleeve lost against bills, and halved the mix's Sharpe ratio, from +0.26 to +0.13. This sleeve earns more than bills, so the mix keeps the momentum sleeve's Sharpe ratio with 23% less volatility. Costs take 13% of the Sharpe ratio before costs, against 52%. But the mix adds no Sharpe ratio either: the breakeven sleeve's Sharpe ratio (+0.20) is lower than momentum's, and the correlation of +0.55 removes most of the gain from diversification. The two sleeves did leave the market at different times in some years: in 2011, 2016 and 2018 the breakeven sleeve lost little or gained when momentum lost 8% to 12%, and in 2013 momentum gained when the breakeven sleeve lost 12%. But in 2008 both lost about 20%, and in 2015 both lost about 11%, so the breakeven sleeve did not leave early in the two broad falls that the thesis named. The portfolio's drawdown runs from April 2011 to March 2020.

The verdict is `rejected` mainly because of the benchmark. Buy-and-hold of the five funds has a Sharpe ratio over cash of +0.50 on this run, much of it from gold and silver in 2025, and each sleeve and the mix are out of the market part of the time. There is no `source` in the spec, so the harness has no `after the source` check.

## What it did without

- **A longer sample.** The five funds start from 2004 to 2007, and the DB funds trade only from 2007, so the sample has about one and a half commodity cycles. Back-adjusted futures (wanted below) would give the 1990s too.
- **An out-of-sample choice of sleeve.** I chose the breakeven sleeve with each sleeve's result alone known, so the test is not out of sample.
- **A family for portfolios.** A portfolio spec can't name its family yet (#1554), so the deflated Sharpe ratio counts 1 trial, not 2.

## Literature issues opened

None. Gorton and Rouwenhorst (2006) is in `docs/literature/commodity-futures-facts.md` (#413), and Bakshi, Gao and Rossi (2019) is #1161. DeMiguel, Garlappi and Uppal (2009) is in `docs/literature/optimal-versus-naive-diversification.md`.

## Rerun with a registered spread (2026-12-27, #4485)

This portfolio holds, through its members, `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +4.53% | +4.59% |
| Sharpe ratio, net | +0.262 | +0.266 |
| Maximum drawdown | -41.7% | -41.7% |
| Costs, of capital | 28.8% | 26.0% |
| Deflated Sharpe ratio | 0.891 | 0.894 |

The verdict does not change.
