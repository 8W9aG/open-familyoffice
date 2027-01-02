# The covered call's short volatility, with its stock beta sold

Draw `draw-1224161012`: an explore draw for a monthly strategy in the options market. I commit this thesis before any test.

## In brief

- **Claim:** A covered call with its stock beta sold keeps the premium that option buyers pay, and earns more than bills.
- **Rule:** Each month, hold `CBOE-BXM` at 100% of capital and sell `SPY` short at 62%.
- **Result:** Return of +0.6% a year against bills' +1.8% from 2002 to 2026, with a drawdown of 27%; rejected.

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

## The test

I ran `uv run python scripts/backtest.py covered-call-short-volatility` on 2026-12-24, on daily bars from 2002-04-02 to 2026-12-23 (6,224 periods, 297 months). `CBOE-BXM` starts on 2002-03-22, so the first rebalance is in April 2002. This was the only run, and it is trial 1 of its family. I changed no parameter after the thesis.

## The result

**Verdict: `rejected`, and the thesis is refuted.** The rule earned less than bills. It fails the deflated Sharpe ratio (0.19 against 0.95), StepM, and the excess after costs (one-sided p = 0.81).

| 2002 to 2026 | This rule | Bills |
| --- | --- | --- |
| Total | +20.0% | +55.0% |
| Return a year | +0.7% | +1.8% |
| Volatility | 5.7% | 0.2% |
| Sharpe ratio | −0.18 | none |
| Max drawdown | −25.2% | 0.0% |

The figures are net of costs and before UK tax. The harness's tax rules don't cover short positions, so the verdict's excess over bills is before tax too. Costs took 6.7% of capital over the whole run, and financing took 3.6%, which is all borrow fee.

**All three refutations came true:**

- **The whole sample:** the mean return over bills is −0.6% a year (standard error 1.2%).
- **After the paper's sample:** from 2015, it is −1.5% a year (standard error 1.6%).
- **Factors:** the alpha after the Fama–French five factors and momentum is −1.5% a year (standard error 1.1%).

None of these means is far enough from zero to show a loss. They show that there is no sign of the premium.

**Why it failed.** These are my own computations from the record and the stored prices, as mean daily returns over bills times 252. They chose nothing in the rule. "Before costs" holds the hedge at 62% each day.

| Span | CBOE-BXM | SPY, with dividends | Beta of BXM | Hedged, before costs | The rule, net |
| --- | --- | --- | --- | --- | --- |
| 2002 to 2007 | +4.6% | +4.7% | 0.63 | +1.7% | +2.0% |
| 2008 to 2009 | −3.0% | −6.2% | 0.68 | +0.9% | +0.9% |
| 2010 to 2014 | +7.6% | +15.7% | 0.67 | −2.2% | −1.9% |
| 2015 to 2019 | +6.3% | +11.0% | 0.69 | −0.5% | −0.2% |
| 2020 to 2022 | +2.3% | +9.9% | 0.68 | −3.8% | −3.4% |
| 2023 to 2026 | +8.0% | +14.6% | 0.60 | −1.1% | −1.8% |
| All | +5.2% | +9.5% | 0.66 | −0.7% | −0.6% |

- **The premium was absent before costs.** `CBOE-BXM` earned 5.2% a year over bills, and 62% of `SPY` earned 5.9%. So costs did not cause the rejection.
- **The hedge did its work.** The beta of the book to the market is 0.04. The realised beta of `CBOE-BXM`, 0.66, is close to the paper's 0.62. A hedge at 0.66 would have earned less, −1.1% a year before costs, because it sells more of a rising index.
- **The book lost in large moves, as a short option does.** In the 36 months when `SPY` fell by more than 4%, it lost 0.8% a month on average (standard error 0.4%). In the 57 months when it rose by more than 4%, it lost 0.5% (0.2%). It made 0.5% (0.1%) a month in the 65 months with a smaller fall. In the 139 months with a smaller rise, it made 0.05% (0.08%).
- **The paper's premium needs its daily hedge.** The paper's short volatility has a volatility of 1.9%. This book has 5.7%, close to the 5.2% that I expected for the two parts together. So most of its risk is the drift of the delta. A premium of 1% a year can't be seen through it in 25 years.

This test does not show that the variance premium is gone. It shows that a monthly hedge of the listed covered call does not collect it.

**Two simplifications favour the rule,** so they can't explain the rejection. The harness nets the withheld tax from `SPY`'s dividends on a short too, but a real short pays the full dividend. `CBOE-BXM` counts its stock dividends in full, but a UK holder of a copy loses the tax withheld on them.

## What it had to do without

- **A daily hedge at the option's own delta.** The index gives one close a day and no delta. Option chains at each day's close would give the delta, and so the paper's short-volatility part (`cboe-spx-option-chains-1990` under `wanted`).
- **A roll cost for each month.** `roll_bps` is one mean of 2008 to 2026, so it is too low in a crisis.

## Literature

Both sources have their reviews in `docs/literature/`, so this draw opens no literature issue.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from +0.74% to +0.57%, and the daily Sharpe ratio over bills went from -0.178 to -0.212. The figures above, other than those in the summary, are from earlier runs.
