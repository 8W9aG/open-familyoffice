# Commodity trend filter and gold on VIX spikes, equal weights, daily

Draw `draw-1203051104`: an explore draw for a daily portfolio in the commodities market, with `equal` weighting suggested. This thesis is committed before any test.

## The claim

An equal-weight portfolio of the two daily commodity strategies in the registry has a higher net Sharpe ratio than each of the two strategies alone, and a smaller maximum drawdown than the trend filter alone:

- `commodity-etf-trend-filter`: Faber's (2007) trend filter on `DBA`, `DBB`, `DBE`, `GLD` and `SLV`, checked each day. Each ETF has a fifth of the book while its close is above its 210-day mean.
- `gold-vix-safe-haven`: long `GLD` while the z-score of FRED `VIXCLS` over 252 days is above 1, otherwise bills (Baur and Lucey 2010).

Each strategy has half of the capital at all times (`weighting: equal`). When a strategy holds cash, its half earns three-month bills.

## The mechanism

- **The two sleeves lose at different times.** A trend filter loses in a sharp reversal: it holds an ETF that is above its mean when the price falls, and it sells only after the fall. Sharp reversals in commodities come with equity stress, as in 2008, 2011 and March 2020. In the same stress, the VIX z-score is high, so the second sleeve holds `GLD`, which is the commodity most often bought as a safe haven (Baur and Lucey 2010). So the second sleeve should earn in some of the periods when the first one loses.
- **The second sleeve is mostly in bills.** Its mean gross exposure was 10.6%, so it adds little risk. Half of the capital in it cuts the portfolio's volatility to approximately half of the trend filter's.
- **Fixed weights read no variance.** A windowed weighting would give most of the capital to the sleeve that is in bills, because its spread is near 0. Fixed halves can't do that (DeMiguel, Garlappi and Uppal 2009).
- **Orders on `GLD` net out.** Both sleeves trade `GLD`, so some of their orders cancel before costs. Each sleeve alone paid more than 40% of its gross Sharpe ratio in costs.

Who loses: holders of a commodity trend book that is not hedged against a sudden fall, and holders of gold who keep it through the long periods when it falls slowly with no stress.

## The sources

- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? *Review of Financial Studies* 22(5), 1915–1953 (`docs/literature/optimal-versus-naive-diversification.md`). This is the reason for the fixed weights. It does not give a rule for these sleeves, so the spec has no `source` and the backtest has no split at a source's date.
- Faber, M. (2007). A quantitative approach to tactical asset allocation. The source of the first sleeve, in `registry/strategies/commodity-etf-trend-filter.md`.
- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? The source of the second sleeve, in `registry/strategies/gold-vix-safe-haven.md`.

**A selection to declare.** These are the only two strategies in the registry that are in the commodities market and act each day, so I did not choose them from a larger set. But I know their results on the same 2004–2026 sample: the trend filter is `candidate` (net Sharpe +0.41, drawdown −36.2%), and the VIX sleeve is `rejected` (net Sharpe +0.20, drawdown −27.0%). So this test is not out of sample.

## The exact rule

- Holdings: `commodity-etf-trend-filter` (`DBA`, `DBB`, `DBE`, `GLD`, `SLV`) and `gold-vix-safe-haven` (`GLD`, with FRED `VIXCLS`), each with the parameters of its registered spec.
- Weighting: `equal`, so each strategy has a share of 1/2. There is no window.
- Horizon: `daily`, the horizon of the two holdings.
- Venue and tax: Interactive Brokers US stocks (`ibkr-us-stocks`), UK tax regime, `DTB3` risk-free rate. Orders of the two strategies on `GLD` net out before costs.
- Benchmarks: the harness's buy-and-hold of the tickers, cash (`DTB3`), and each strategy alone.

## The result expected, and what refutes it

Expected: annual volatility between 5% and 7%; a net Sharpe ratio between +0.35 and +0.50; a maximum drawdown smaller than −20%; and a correlation of the two sleeves' daily net returns below +0.3. The VIX sleeve's mean return is low, so the portfolio's Sharpe ratio may be only near the trend filter's. Costs may still take more than a third of the gross Sharpe ratio, so `trading speed` may fail.

Refuted if the portfolio's net Sharpe ratio is not higher than that of `commodity-etf-trend-filter` alone in the same run, or if its maximum drawdown is not smaller than half of the trend filter's.
