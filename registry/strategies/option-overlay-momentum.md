# Momentum between sellers and buyers of S&P 500 options

Draw `draw-1224092136`: an explore draw for a monthly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** The option trade that paid best over the last year, selling or buying, keeps paying best.
- **Rule:** Each month, hold the two of four Cboe option indices with the highest 12-month return, without the last month.
- **Result:** Sharpe +0.43 against +0.49 for the four bought and held from 1987 to 2026, with a drawdown of 49% against 43%; candidate.

## The claim

Four Cboe indices hold the S&P 500 and add one option trade each month. Two sell calls: `CBOE-BXM` (at the money) and `CBOE-BXMD` (30-delta). Two buy protection: `CBOE-PPUT` (a 95% put) and `CBOE-VXTH` (30-delta VIX calls). Each month, hold the two with the highest 12-month return, with the last month left out. This earns more, after costs, than the four held in equal shares, and with a higher Sharpe ratio.

## The mechanism

All four hold the same stocks. So most of the gap between their returns is the pay of the option trade, and a rank of their returns is a rank of the option trades.

That pay should persist for months, for two reasons.

- **The size of moves persists.** When the index makes large moves, up or down, the option buyer gains and the seller loses. When it drifts, the seller keeps the premium. Volatility clusters, so one state tends to follow itself.
- **Premiums adjust late.** Funds that sell calls or buy puts on a fixed schedule do so whatever the price. A run of large moves raises the premium only after the sellers have lost. The losers are these funds, which pay for the option trade that the state doesn't reward.

The case against it is strong too. Option premiums are set each day by dealers who watch volatility, so past pay may already be in the price. After a crash the buyers lead the rank, and that is when protection costs most and volatility falls back.

## The sources

- Asness, C., Moskowitz, T. and Pedersen, L. (2013). Value and Momentum Everywhere. *Journal of Finance* 68(3). Its review is `docs/literature/value-momentum-everywhere.md`. The sample ends in July 2011. It gives the signal: the past 12 months' return without the most recent month. It finds momentum within eight markets and asset classes. It tests no option strategy, so the step to option overlays is this thesis's own.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. Sellers of index variance earned a premium on average from 1996 to 2003. So the sellers should lead more often than the buyers.

**Hindsight.** I know that stocks rose strongly in most years from 2009, which hurts a seller of calls, and that VIX calls paid in March 2020. I have also read the write-ups of the repo's five other tests on Cboe indices, all from this week. One of them, `sell-calls-uptrend-buy-puts-downtrend`, moves between `CBOE-BXMD` and `CBOE-PPUT` on the trend of `SPY`. This rule ranks the option trades on their own returns, and it doesn't read `SPY`. I have not computed any return of the four indices for this thesis.

## What the dependency graph says

None of the four tickers has a report in `docs/tickers/`, and the suggested edges of the build as of 2020-01-01 name no `CBOE-` ticker. So the thesis uses no edge.

## The exact rule

- Tickers: `CBOE-BXM`, `CBOE-BXMD`, `CBOE-PPUT` and `CBOE-VXTH`.
- Rebalance: monthly, on daily bars.
- Score: the return over 231 bars, read 21 bars back. That is 12 months without the last one.
- Holding: the two highest scores, half the book each. The book is always fully invested.
- Benchmark: the harness's default, which is the four held in equal shares.
- Parameters: `lookback: 231` and `skip: 21` are the source's. `holdings: 2` is half of the universe. None is tuned, and this draw will try no other value.

`CBOE-CLL` is left out for two reasons. It both buys and sells, so it has no side. Its history also starts in October 2009, and it has moves that its rule doesn't explain (`registry/datasets/cboe-indices.yaml`). `CBOE-PUT` is left out because put-call parity makes it nearly the same trade as `CBOE-BXM`.

## The result expected, and what refutes it

Expected: a small gain over the equal shares, because all four move with the same stocks. `CBOE-VXTH` starts in March 2006, so the test has about 19 years. That is short for a small gap, and a failed check on the excess return is likely even if the thesis is true.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the four in equal shares.
- The mean excess return over the equal shares is zero or below, after costs and tax.
- The rule does no better than random choices with the same exposure.

## The test

`uv run python scripts/backtest.py option-overlay-momentum`, on 2026-12-24. It ran once, on daily bars from 1987-07-02 to 2026-12-23 (9,940 periods), with costs, the monthly roll cost and UK tax. It is one trial, and the only one of its family. No parameter changed after the thesis.

**The test is longer than the thesis said.** I expected it to start in 2007, when all four tickers have a score. The harness starts when the first two do. So the rule had no choice to make before March 2003, because only `CBOE-BXMD` and `CBOE-PPUT` had a score, and it held both. `CBOE-BXM` joined then, and `CBOE-VXTH` in April 2007. Only the span from April 2007 tests the thesis as written, so the tables below show it on its own.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The label rests on the deflated Sharpe ratio, 0.996 over 1 trial against the level of 0.95. That check asks only whether the rule beats bills, and any book of these four does so because it holds stocks. The checks on what the rule adds all fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over bills is 0.045 below the benchmark's (one-sided p = 0.99). Its mean excess in the daily returns is −0.0026% a day.
- **StepM:** it does not reject a zero alpha at a family-wise error of 10%.
- **Random choices with the same exposure:** the rule is at percentile 0 (p = 1.00). So it does not qualify for the shared pool.

| 1987 to 2026 | The rule, net | The four, bought and held |
| --- | --- | --- |
| Total | +2,087% | +2,861% |
| Return a year | +8.1% | +9.0% |
| Volatility | 14.3% | 13.6% |
| Sharpe ratio | +0.43 | +0.49 |
| Max drawdown | −49.2% | −42.9% |

The four rebalanced to equal shares give a Sharpe ratio of +0.48. The rule's alpha after the Fama–French five factors and momentum is −1.2% a year (standard error 0.6%). After the source's sample ends in July 2011, the harness gives a Sharpe ratio of +0.83 against +0.84. That split does not subtract the bill rate.

**By span.** These are my own computations from the record's daily returns, over bills, times √252. So their level differs from the table above. The standard error is of the gap, from a bootstrap of the paired returns in blocks of 63 days.

| Span | Sharpe, the rule | Sharpe, bought and held | Standard error of the gap |
| --- | --- | --- | --- |
| 1987 to February 2003, no choice | +0.32 | +0.36 | 0.02 |
| March 2003 to March 2007, two of three | +0.95 | +0.98 | 0.08 |
| April 2007 to 2026, two of four | +0.41 | +0.50 | 0.07 |

From April 2007, the rule returned 6.9% a year against 8.0%, with a drawdown of 49% against 43%.

**Did the thesis hold?** No. All three refutations came true. But the data show no gain from the choice, not a proven loss. I also compared the two indices held with the two left out, before costs, in each of the 236 months from May 2007. The two held returned 1.4% a year less, with a standard error of 2.0%.

- **The rule arrived late.** It changed its holdings in 55 of those months. In October 2008 it held both call sellers, and they lost 18 points to the two buyers. It still held them in November, and lost 9 more. It moved to both buyers in December.
- **One month decides most of the gap.** In March 2020 the rule held `CBOE-BXMD` and `CBOE-PPUT`, without `CBOE-VXTH`. The two held lost 20 points to the two left out. Without that month, the gap is about −0.4% a year, close to zero.
- **The mechanism is wrong where it matters.** The buyers earn their pay in the first weeks of a crash that follows a calm year. That calm year is what puts the sellers high in the rank. In the thesis, I named the opposite danger: buying protection after a crash. December 2008 and April 2020 did not bear that out, because the two buyers led by 6 points in each.

## What it had to do without

- **Live history.** `CBOE-VXTH` launched in 2011, and Cboe back-tested its values before then. So October 2008 is in the back-tested part.
- **Roll costs in a crisis.** `roll_bps` is a mean of 2008 to 2026, and the cost of `CBOE-VXTH` is an estimate, because the repo holds no VIX option chain. This hardly matters here: the rule loses to the benchmark before costs too.
- **More option trades.** With four tickers and two held, one pair of call sellers with a correlation of 0.98 fills much of the rank. No other registered index holds the S&P 500 and takes one clear side in options.

## Literature

Both sources have their reviews in `docs/literature/`. So this draw opens no literature issue.
