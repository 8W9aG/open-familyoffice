# Commodity sector momentum and breakeven-inflation timing, equal weights, monthly

Draw `draw-1210175456`: a revise draw for a monthly portfolio in the commodities market. It revises `commodities-monthly-momentum-season-equal`, so it is a new trial in that portfolio's family. That portfolio stays published with its verdict, rejected. A portfolio spec has no `family` field yet (#1554), so the harness counts this run as 1 trial. The family has 2 trials: the momentum and seasonality portfolio, and this one. This thesis is committed before any test.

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

- Gorton, G. and Rouwenhorst, K. G. (2006). Facts and fantasies about commodity futures. *Financial Analysts Journal* 62(2), 47–68. The source of the breakeven sleeve, in `registry/strategies/commodities-breakeven-trend.md`. Its spec gives a sample end of 2004 and publication in 2006.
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
