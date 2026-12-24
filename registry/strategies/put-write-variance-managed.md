# Put-writing on the S&P 500, scaled by the inverse of its variance

Draw `draw-1224083918`: an explore draw for a weekly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** Cutting a put-writing position when its variance is high earns more for each unit of risk than holding it.
- **Rule:** Each week, hold `CBOE-PUT` at min(1, 0.10² / σ²) on its last 21 daily returns, with bills for the rest.
- **Result:** Sharpe +0.57 against CBOE-PUT's +0.51 from 2007 to 2026, with a drawdown of 14% against 37%; candidate.

## The claim

Each week, hold `CBOE-PUT` (Treasury bills with a one-month at-the-money put on the S&P 500 sold each month) at the share c / σ², capped at 1. Here σ² is the annualised variance of its last 21 daily returns and c is 0.10². Hold three-month Treasury bills with the rest. This earns a higher net Sharpe ratio than `CBOE-PUT` bought and held, with a smaller maximum drawdown.

## The mechanism

The seller of a put is paid to carry the risk of a fall. The buyers want insurance, and pay more for it on average than it is worth. That is the variance risk premium.

The seller's risk is not constant. After a fall, the put is in the money and moves almost one for one with the index, while the index itself moves more. The premium of a put already sold is fixed until the next monthly roll, so the seller carries more risk for no more pay. Volatility persists for weeks, so last month's variance predicts next week's. If the pay does not rise as fast as the variance, a seller who cuts the position in turbulent weeks earns more for each unit of risk. The other side is the holder who keeps a fixed position through turbulence.

The case against it is also clear. Puts sold after a jump in volatility carry the richest premium, and stocks often rebound then. A rule that cuts the share after a crash can miss both.

## The sources

- Moreira, A. and Muir, T. (2017). Volatility-Managed Portfolios. *Journal of Finance* 72(4). Its review is `docs/literature/volatility-managed-portfolios.md`. The sample ends in 2015. It scales stock, factor and currency portfolios each month by the inverse of the last month's variance. It does not scale a portfolio that sells options, and it does not act weekly. Both are this thesis's own step.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium on the S&P 500 from 1996 to 2003.

**Hindsight.** I know that put-writing lost heavily in the autumn of 2008 and in March 2020, and that stocks rebounded fast after March 2020. I also read the results of the repo's other volatility-managed rules. `spy-variance-target-hourly` cut `SPY`'s drawdown from 56% to 37% and raised its Sharpe ratio from +0.39 to +0.45. So a smaller drawdown here is no surprise, and it is weak evidence.

## What the dependency graph says

`CBOE-PUT` has no report in `docs/tickers/`, and the suggested edges of the build as of 2020-01-01 name no `CBOE-` ticker. So the thesis uses no edge.

## The exact rule

- Ticker: `CBOE-PUT`. Benchmark: `CBOE-PUT` bought and held.
- Rebalance: weekly, on daily bars.
- Share: min(1, 0.01 / σ²), with σ² the annualised variance of the last 21 daily returns of `CBOE-PUT`. The rest is in three-month Treasury bills.
- Parameters: `window: 21` bars, the source's month. `target: 0.01` is a 10% annual volatility squared. It is a round number that I set without measuring `CBOE-PUT`. Neither is tuned, and this draw will try no other value.

## The result expected, and what refutes it

Expected: a share of 1 in most weeks and below 0.25 in crises. The return a year is below that of `CBOE-PUT` held, because the book holds bills part of the time and never levers up. So the check on the mean excess return over the benchmark will probably fail, even if the thesis holds.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held.
- The maximum drawdown is not smaller than that of `CBOE-PUT` held.
- The Sharpe ratio is at or below that of `CBOE-PUT` held in the years after 2015, the end of the source's sample.

## The test

`uv run python scripts/backtest.py put-write-variance-managed`, on 2026-12-24. It ran once, on daily bars from 2007-02-06 to 2026-12-23 (5,003 periods), with costs, the monthly roll cost and UK tax. It is one trial, and the only one of its family. No parameter changed after the thesis.

## The result

**Verdict: `candidate`.** The deflated Sharpe ratio passes, at 0.995 over 1 trial against the level of 0.95, and StepM rejects a zero alpha at a family-wise error of 10%. One check keeps it from `paper trade`: the excess over the benchmark after costs and tax fails. The rule's monthly Sharpe ratio over bills is 0.015 below that of `CBOE-PUT` held (one-sided p = 0.59), and its mean excess is −0.0098% a period.

| 2007 to 2026 | The rule, net | CBOE-PUT held |
| --- | --- | --- |
| Total | +202.4% | +270.3% |
| Return a year | +5.7% | +6.8% |
| Volatility | 8.2% | 13.8% |
| Sharpe ratio | +0.57 | +0.51 |
| Max drawdown | −14.1% | −37.2% |

- **Exposure:** the mean share was 82%. It was at the cap on 66% of days, and below a quarter on 8% of them. The lowest was 1.3%, in April 2020.
- **The timing did not pay in return.** Against `CBOE-PUT` held at random times with the same exposure, the rule is at the 23.5th percentile (p = 0.77). So it does not qualify for the shared pool.
- **Factors:** the alpha after the Fama–French five factors and momentum is +1.0% a year (standard error 1.2%).
- **After the source's sample:** from 2016, the harness gives a Sharpe ratio of +1.04 against +0.86. Before it, +0.51 against +0.48. These split figures don't subtract the bill rate.

**By span.** These are my own computations from the record's daily returns, over bills, times √252. So their level differs from the table above. They chose nothing in the rule.

| Span | Sharpe, the rule | Sharpe, CBOE-PUT | Drawdown, the rule | Drawdown, CBOE-PUT |
| --- | --- | --- | --- | --- |
| 2007 to 2009 | +0.14 | +0.06 | −13.9% | −37.2% |
| 2010 to 2015 | +0.52 | +0.74 | −14.1% | −14.7% |
| 2016 to 2019 | +0.46 | +0.55 | −11.0% | −15.6% |
| 2020 to 2026 | +0.76 | +0.47 | −10.4% | −28.9% |
| All | +0.53 | +0.43 | −14.1% | −37.2% |

The gap over the whole span is 0.10, with a standard error of 0.15 (a bootstrap of the paired returns in blocks of 63 days). After 2015 it is 0.18, with a standard error of 0.16. Neither is separated from zero.

**Where the rule cut, `CBOE-PUT` often did well.** The table groups the days by the rule's share.

| The rule's share | Days | CBOE-PUT over bills, a year | Standard error |
| --- | --- | --- | --- |
| Below 0.25 | 423 | −13% | 25% |
| 0.25 to 0.5 | 552 | +23% | 11% |
| 0.5 to 1 | 743 | +19% | 7% |
| At the cap | 3,285 | +3% | 3% |

**Did the thesis hold?** On its own terms, yes: none of the three refutations came true. But the evidence for it is weak.

- **The Sharpe ratio is higher in daily returns only.** In monthly returns it is slightly lower.
- **The gain comes from the two spans with a crash,** 2007 to 2009 and 2020 to 2026. The rule was worse in the ten years between them. The thesis says that I knew of both crashes before the test.
- **The mechanism is only half right.** Variance did persist, so the rule cut the risk. But the pay rose too: `CBOE-PUT` earned most in the days of moderate turbulence, when the rule had cut its share but still held a quarter or more. This is the case against the rule that the thesis names.
- **The smaller drawdown is not only from a smaller share.** A constant 59% in `CBOE-PUT` has the rule's volatility and a drawdown of 22.8%, against the rule's 14.1%. That figure leaves out costs of rebalancing. So the timing cut the depth of the falls, and this is the rule's clearest benefit.

## What it had to do without

- **Prices before 2007.** Cboe's file has only 7 rows of `CBOE-PUT` before then. So the sample has two large crashes, and the result rests on them.
- **A roll cost for each month.** `roll_bps` is a mean of 2008 to 2026, so it is too low in a crisis. The rule holds little then, so this favours the benchmark more than the rule.
- **The variance that options imply.** The rule reads only the variance realised in the last 21 days, so it reacts after the first fall. It does not read whether the premium is rich.

## Literature

Both sources have their reviews in `docs/literature/`, so this draw opens no literature issue. The result also fits Cederburg, O'Doherty, Wang and Yan (2020), reviewed in `docs/literature/volatility-managed-portfolios-reply.md`. They find that scaling alone helps a strategy about as often as it hurts. I read that review's claim after the test, and the thesis should have named it.
