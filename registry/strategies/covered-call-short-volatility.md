# The covered call's short volatility, with its stock beta sold

Draw `draw-1224161012`: an explore draw for a monthly strategy in the options market. I commit this thesis before any test.

## The claim

Each month, hold the copied Cboe covered call (`CBOE-BXM`) and sell short 0.62 dollars of `SPY` for each dollar of it. What is left is mostly the short option. It should earn more than Treasury bills after costs, because option buyers pay a premium for insurance against volatility.

## The mechanism

A covered call is long the S&P 500 and short a one-month at-the-money call on it. Israelov and Nielsen (2015) split its return into three parts:

- **Passive equity:** the average share of the index that the position holds. It earns the equity premium, and `SPY` sells that far more cheaply.
- **Short volatility:** the short call with its stock exposure hedged. In their sample it earned 1.9% a year over LIBOR, with a volatility of 1.9%.
- **Equity timing:** the change in the position's delta as the index moves. It earned 0.5% a year with a volatility of 4.8%, and its t-statistic is 0.4.

A short of `SPY` at the covered call's beta takes out the first part. The buyer of the call pays for the second part: it pays implied volatility, which is above realised volatility on average (Carr and Wu, 2009). The seller is paid to hold the risk of a jump.

The seven tests of the variance premium on Cboe's indices in this registry decide when to hold an option index. Each of them holds the stock exposure too, or an iron condor that pays four option spreads at each roll. This is the first to sell the stock exposure and keep the option.

**The case against the rule.**

- The hedge is fixed for a month, and the paper's is daily. So equity timing stays in the book. By the paper's figures, it is most of the risk that is left. A return of 2.4% on a volatility of about 5.2% gives a Sharpe ratio near 0.46 before costs, if the two parts are uncorrelated.
- The real BXM earned one point a year less than the paper's own covered call, 4.9% against 5.9%. The paper puts this down to the settlement at the opening quotation.
- The position loses in a fast rise, because the call is short, and in a fast fall, because the covered call's delta grows. Its downside beta in the paper is 0.86, well above 0.62.

## The sources

- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6), pp. 44–56. Reviewed in `docs/literature/covered-calls-uncovered.md`. Its sample ends on 31 December 2014 (`sample_end: 2014-12-31`), and it was published in November/December 2015 (`published: 2015`). It gives the beta of 0.62. All its returns are before costs.
- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. *Review of Financial Studies* 22(3), pp. 1311–1341. Reviewed in `docs/literature/variance-risk-premiums.md`. It measures the premium that the seller of index variance collects.

**Hindsight.** I read the results of the registry's other option strategies before this thesis. They say that the covered call trailed `SPY` in return for each unit of risk. The beta of 0.62 comes from the paper's sample, so the backtest up to 2014 is in sample for it. The span from 2015 is out of sample for the paper.

## What the dependency graph says

Neither `registry/graphs/all.json` nor `registry/graphs/suggested-edges.json` has a `CBOE-` ticker, and `CBOE-BXM` and `SPY` have no report in `docs/tickers/`. So this thesis uses no edge from the graph.

## The exact rule

- **Tickers:** `CBOE-BXM`, long, and `SPY`, short.
- **Benchmark:** cash, which is three-month Treasury bills. The book has little stock exposure by design, so a stock benchmark would not fit it.
- **Rebalance:** at the start of each month, on daily bars.
- **Shares:** 100% of capital in `CBOE-BXM`, and −62% in `SPY`. The gross exposure is 162%.
- **Parameters:** `beta: 0.62`, from the paper, and `gross: 2`, which gives each side 100% before the hedge ratio cuts the short. I tune neither.
- **Costs:** the monthly option roll and the spread of `CBOE-BXM`, `SPY`'s spread, the fees, and the borrow fee on the short.

## The result expected, and what refutes it

I expect a return of 1% to 2% a year over bills, a volatility near 5%, and a Sharpe ratio over bills of 0.2 to 0.4. That is probably too small to pass the deflated Sharpe ratio, so I expect `rejected` or `candidate`, and not `paper trade`.

The thesis is refuted if any of these is true:

- The mean return over bills after costs is zero or less, over the whole sample.
- The mean return over bills after costs is zero or less from 2015, after the paper's sample.
- The alpha after the Fama–French five factors and momentum is zero or less. The return would then be stock exposure that the hedge left in.
