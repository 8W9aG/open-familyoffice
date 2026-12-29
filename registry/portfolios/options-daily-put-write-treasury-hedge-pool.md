# Put-writing, with Treasuries while they hedge stocks, in one shared pool

Draw `draw-1229194759`: a revise draw for a daily portfolio in the options market. It revises [`options-daily-put-write-treasury-fear-pool`](options-daily-put-write-treasury-fear-pool.md), the parent. This thesis was written before any test.

## What failed, and what this revision changes

The parent lends the put seller's idle capital to long Treasuries (`TLT`) in months that start with a high VIX. Its thesis was refuted, because its Sharpe ratio of +0.592 was below the +0.596 of the same two rules at a fixed half each. Its write-up names two causes:

- **Calm days held one risk only.** On 62% of the days only the put rule was in, so the pool was fully in put-writing. That state had a Sharpe ratio near 0.4, and it took most of the days.
- **Long Treasuries lost with stocks in 2022.** The VIX was high, so the pool held `TLT` while inflation drove both down. The pool lost 13.6% from 2022-01-04 to 2022-10-14, and the put rule 9.5%.

This revision makes one change. The registered rule `ief-stock-bond-hedge` replaces `tlt-vix-flight-to-quality`. It holds the 7-10 year Treasury fund (`IEF`) in each quarter that starts with a negative one-year correlation between `IEF` and `SPY`, and bills otherwise. The put rule, the shared pool and the budget stay as they are.

So the test of fear becomes a test of the hedge itself. The bond position is there before a crash starts, and not from the month after it. It has about half of the duration.

The parent's write-up proposed `TLT` with both tests, fear and the correlation. That rule would leave the calm days as they were, so it answers only the second cause. I use a registered rule that answers both, with no new parameter.

## The claim

Treasuries that are held while they hedge stocks make a better partner in the pool than Treasuries that are bought after fear rises. All points are judged from 2007-12-07, the first day that `put-write-vix-curve` holds `CBOE-PUT`, as for the parent. The Sharpe ratios are over bills and net of costs, before UK tax.

1. **Against the parent:** the portfolio has a higher Sharpe ratio and a smaller maximum drawdown, on the same data and span.
2. **Against the put rule alone:** the portfolio has a higher Sharpe ratio and a smaller maximum drawdown.
3. **Lending pays:** the portfolio has a higher Sharpe ratio than the same two rules at a fixed half each. The parent failed this point.

## The mechanism

- **The put seller is paid for insurance,** and loses when stocks fall fast (Carr and Wu, 2009).
- **Treasuries hedge stocks when growth news moves yields.** Then a fall in stocks comes with a fall in yields. When inflation news moves yields, both fall together. The sign of the correlation over a year says which news has been in charge. Campbell, Sunderam and Viceira (2017) show that this sign changes over decades.
- **The pool moves the capital.** When both rules are in, each gets half. When the VIX curve inverts, the put rule leaves, and the hedge gets everything. Investors who cut risk buy Treasuries on those days.

| Put rule | Hedge rule | The pool holds |
| --- | --- | --- |
| in | in | 50% `CBOE-PUT`, 50% `IEF` |
| in | out | 100% `CBOE-PUT` |
| out | in | 100% `IEF` |
| out | out | bills |

The ones who pay are the buyers of insurance, and the investors who sell bonds late to those who run to them.

**The case against it.**

- The hedge rule was rejected on its own, with a Sharpe ratio of +0.22. Its days in `IEF` were no better than days chosen at random.
- A one-year correlation turns slowly. The rule's write-up says that it held `IEF` through the first three quarters of 2022, and left near the low. So this revision does not avoid 2022. It only takes the loss at a shorter duration.
- If Treasuries hedge stocks, investors should pay for that, so their expected return is low. Then the half in `IEF` costs return in calm years.
- In 2008 and 2011 `TLT` gained more than `IEF`, so the crash days should earn less than the parent's.

## Hindsight

I read the parent's result and the hedge rule's result before I chose the member. I knew the spells of the hedge rule: in `IEF` from 2007Q3 to 2022Q3, out from 2022Q4 to 2025Q2, and in again from 2025Q3. I knew that the put rule did well from 2020. The change answers causes that were found on the same data. So the spec sets `chosen_by_results: 2026-12-29`, and a good result here is weak evidence. I have computed no return of the new pair.

## The sources

- Campbell, Sunderam and Viceira (2017), reviewed in `docs/literature/campbell-sunderam-viceira-bonds.md`. Its data ends in 2014Q4, and it was published on 2017-09-05. It tests no trading rule.
- Carr and Wu (2009), reviewed in `docs/literature/variance-risk-premiums.md`, for the put seller's pay.

A portfolio's spec has no `source` field, so there is no `after the source` split. The write-up gives the span from 2017-09-05 by hand.

## What the dependency graph says

`IEF` and `CBOE-PUT` have no report in `docs/tickers/`. The report on `TLT`, the nearest fund, says that the latest build has no usable edge into it. The portfolio uses no graph edge.

## The exact rule

- **Members:** `put-write-vix-curve` (daily) and `ief-stock-bond-hedge` (quarterly), each with the parameters of its registered spec.
- **Weighting:** `shared_pool`, with no cap and a budget of 1. No other weighting, cap or budget is tried for the verdict.
- **Horizon:** daily, the finest of the members' horizons.
- **Costs and defaults:** the harness's defaults for venue, tax regime and three-month Treasury bills (`DTB3`). Orders are netted across members before costs.

## The result expected, and what refutes it

I expect a Sharpe ratio between +0.50 and +0.75, a volatility between 5% and 8%, and a drawdown between 14% and 20%. The smaller drawdowns of points 1 and 2 are likely. The Sharpe ratios of points 1 and 3 are close to even.

Each point is refuted if any part of it fails, and the thesis is refuted if any point fails. The rule will not change after the test, whatever the result.
