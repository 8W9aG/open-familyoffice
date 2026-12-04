# Commodity sector momentum and commodity seasonality, equal weights, monthly

Draw `draw-1204135916`: an explore draw for a monthly portfolio in the commodities market, with `equal` weighting suggested. This thesis is committed before any test.

## The claim

An equal-weight portfolio of two monthly commodity strategies that rank on different information has a higher net Sharpe ratio than each strategy alone, and a smaller maximum drawdown than each strategy alone:

- `commodities-etf-momentum`: cross-sectional sector momentum on `GLD`, `SLV`, `DBA`, `DBB` and `DBE`. Each month it holds long up to the two ETFs with the highest 252-day return, if that return is above zero, weighted inversely by 63-day volatility and capped at 50% each. Unfilled slots earn bills.
- `commodity-futures-same-season`: cross-sectional return seasonality on eight CME commodity futures (`CL`, `GC`, `SI`, `HG`, `ZC`, `ZW`, `ZS`, `LE`). Each month it holds long the two with the highest return over the next three calendar months in the past five years, and short the two lowest.

Each strategy has half of the capital at all times (`weighting: equal`).

## The mechanism

- **The two sleeves rank on different information.** Momentum ranks on the last year's return. Seasonality ranks on returns in the same season of earlier years, and skips the last year. Keloharju, Linnainmaa and Nyberg report that return seasonalities are distinct from momentum and from the other known factors. So the two sleeves' returns should have a correlation near zero.
- **The two sleeves have different market exposure.** The momentum sleeve is long-only, so it loses when all commodities fall together, as in 2008, 2014 and 2015. The seasonal sleeve is long-short in equal shares, so a fall of all commodities together cancels in it. So the seasonal sleeve should not lose in the same months as the momentum sleeve.
- **Fixed weights read no variance.** Both sleeves have a volatility of approximately 15% to 17%, so equal weights give approximately equal risk. Fixed halves also avoid an estimated covariance, which on two sleeves adds error and no information (DeMiguel, Garlappi and Uppal 2009).

Who loses: holders of a long-only commodity book through a broad commodity fall, and traders who buy or sell commodity futures on a fixed calendar each year (hedgers and index rolls), whose flows the seasonal sleeve trades against.

## The sources

- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? *Review of Financial Studies* 22(5), 1915–1953 (`docs/literature/optimal-versus-naive-diversification.md`). This is the reason for the fixed weights. It does not give a rule for these sleeves, so the spec has no `source` and the backtest has no split at a source's date.
- Bakshi, G., Gao, X. and Rossi, A. G. (2019). Understanding the sources of risk underlying the cross section of commodity returns. The source of the momentum sleeve, in `registry/strategies/commodities-etf-momentum.md` (#1161).
- Keloharju, M., Linnainmaa, J. T. and Nyberg, P. (2016). Return seasonalities. The source of the seasonal sleeve, in `registry/strategies/commodity-futures-same-season.md` (#1651).

**A selection to declare.** The draw suggested `commodities-etf-momentum`. I chose the second sleeve from the six monthly commodity strategies in the registry that no portfolio holds. The other four (`commodities-breakeven-trend`, `commodities-breakeven-trend-confirmed`, `time-series-momentum-long-commodities` and `commodity-futures-same-month`) are long-only trend or inflation rules on the same five ETFs, or the costlier first member of the seasonal family. I chose the seasonal sleeve because it is the only one that ranks on different information and is market-neutral. I know both sleeves' results on the same 2005–2026 sample: momentum is `rejected` (net Sharpe +0.29, drawdown −53.6%), and seasonality is `rejected` (net Sharpe −0.10, return −0.8% a year, drawdown −62.6%, and costs take 258% of its Sharpe ratio before costs). So this test is not out of sample.

## The exact rule

- Holdings: `commodities-etf-momentum` (`GLD`, `SLV`, `DBA`, `DBB`, `DBE`) and `commodity-futures-same-season` (`CL`, `GC`, `SI`, `HG`, `ZC`, `ZW`, `ZS`, `LE`), each with the parameters of its registered spec.
- Weighting: `equal`, so each strategy has a share of 1/2. There is no window.
- Horizon: `monthly`, the horizon of the two holdings.
- Costs and tax: each sleeve's own venue costs, UK tax regime, `DTB3` risk-free rate.
- Benchmarks: the harness's buy-and-hold of the tickers, cash (`DTB3`), and each strategy alone.

## The result expected, and what refutes it

Expected: a correlation of the two sleeves' daily net returns between −0.2 and +0.2; annual volatility between 9% and 13%; a maximum drawdown between −25% and −40%. The seasonal sleeve loses money after costs, so the portfolio's mean return is approximately half of the momentum sleeve's excess over bills less half of the seasonal sleeve's loss against bills. I expect a net Sharpe ratio over cash between −0.05 and +0.20, so I expect the verdict `rejected`. The claim is about diversification, so it can hold on drawdown and fail on Sharpe.

Refuted if the portfolio's net Sharpe ratio is not higher than that of `commodities-etf-momentum` alone in the same run, or if its maximum drawdown is not smaller than that of each sleeve alone, or if the two sleeves' daily net returns have a correlation above +0.3.
