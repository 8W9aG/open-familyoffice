# Put-writing, with Treasuries while they hedge stocks, in one shared pool

Draw `draw-1229194759`: a revise draw for a daily portfolio in the options market. It revises [`options-daily-put-write-treasury-fear-pool`](options-daily-put-write-treasury-fear-pool.md), the parent. This thesis was written before any test.

## In brief

- **Claim:** Treasuries held while they hedge stocks are a better partner for put-writing than Treasuries bought after fear rises.
- **Rule:** Each day, share the capital between put-writing in an upward VIX curve and 7-10 year Treasuries while they move against stocks.
- **Result:** Sharpe +0.40 against buy and hold's +0.51 from 1993 to 2026, with a drawdown of 15% against 47%; candidate.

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

## The result

The test: `scripts/backtest_portfolios.py --only options-daily-put-write-treasury-hedge-pool`, once, so the ledger counts 1 trial. The data is as known at 2026-12-29T19:50:08Z. The record is `backtests/portfolios/options-daily-put-write-treasury-hedge-pool.json`.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.990 against the level 0.95, and StepM rejects a zero alpha. Two checks fail:

- **The excess after costs and tax.** The monthly Sharpe ratio over bills is 0.070 below the benchmark's after tax, with a one-sided p of 0.88 against the level 0.10.
- **The member selection.** No return ends after 2026-12-29, the date when I chose the member with its results known.

**The record starts in 1993, before either rule can trade.** The hedge rule lists `SPY` so that it can read its price. So the record starts at `SPY`'s first bar, and the benchmark holds `SPY` too, beside `CBOE-PUT` and `IEF`. The book sat in bills until 2003. The claim is therefore judged from 2007-12-07, as the thesis set.

**Did the thesis hold? No. Each of the three points failed on its Sharpe ratio, so the thesis is refuted.** Only the smaller drawdowns came true. The failures of points 1 and 2 rest on an estimated spread, as the paragraph on costs below shows.

| Point, from 2007-12-07 | Needed | Result |
| --- | --- | --- |
| 1. Sharpe ratio against the parent | above +0.59 | No, +0.57 |
| 1. Maximum drawdown against the parent | below 20.4% | Yes, 14.8% |
| 2. Sharpe ratio against the put rule alone | above +0.58 | No, +0.57 |
| 2. Maximum drawdown against the put rule | below 23.5% | Yes, 14.8% |
| 3. Sharpe ratio against fixed halves | above +0.67 | No, +0.57 |

The table is on the claim's span, from 2007-12-07 to 2026-12-28 (4,793 periods). Each book ran on the harness's simulator with the same data and time. All rows are net of costs and before UK tax. The other books explain the result, and I made no choice from them.

| From 2007-12-07 | Total | A year | Volatility | Sharpe over bills | Max drawdown | Costs a year |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **The pool** | **+147.0%** | **+4.9%** | **6.1%** | **+0.57** | **−14.8%** | **0.99%** |
| The two rules at a fixed half each | +137.1% | +4.6% | 4.7% | +0.67 | −14.0% | 0.40% |
| The parent | +275.8% | +7.2% | 10.1% | +0.59 | −20.4% | 0.49% |
| The put rule alone | +222.3% | +6.3% | 8.7% | +0.58 | −23.5% | |
| The hedge rule alone | +74.3% | +3.0% | 6.2% | +0.26 | −21.7% | |
| The benchmark, with `SPY` | +287.3% | +7.4% | 10.7% | +0.58 | −25.6% | |
| Bills (`DTB3`) | +32.4% | +1.5% | | | | |

**The data can't separate these books.** Each gap has a 95% interval from a circular block bootstrap, with 5,000 draws in blocks of 63 days:

| The pool's Sharpe ratio less that of | Gap | 95% interval |
| --- | ---: | ---: |
| The two rules at a fixed half each | −0.10 | −0.25 to +0.04 |
| The parent | −0.03 | −0.25 to +0.21 |
| The put rule alone | −0.01 | −0.33 to +0.32 |
| The hedge rule alone | +0.30 | −0.15 to +0.75 |

**Costs took most of the gap to fixed halves, and they are probably too high.** The pool paid 0.99% of capital a year, twice the parent's 0.49%.

- **Why the pool trades more than fixed halves.** Each time the VIX curve crosses while the hedge rule is in, the pool moves half of the book from one fund to the other. It traded `IEF` worth 6.6 times its capital a year, and fixed halves 0.4 times.
- **Why each trade costs so much.** `IEF` has no registered spread, so the harness estimates one from daily price ranges. The fills in `IEF` cost about 10 bp of the value traded. Those in `TLT`, which has a registered spread of 1 bp, cost the parent about 2 bp. Issue #1838 gives iShares' quoted spread for `IEF`, also 1 bp, and plans the reruns of every unit that holds the fund.

So I ran the pool and fixed halves again with `TLT`'s registered spread on `IEF`. I did this after I saw the result, and it changes no record and no verdict:

| From 2007-12-07 | Sharpe, as recorded | Sharpe with 1 bp on `IEF` | Sharpe before trading costs |
| --- | ---: | ---: | ---: |
| **The pool** | **+0.57** | **+0.65** | **+0.73** |
| Fixed halves | +0.67 | +0.68 | +0.76 |
| The parent, which holds no `IEF` | +0.59 | +0.59 | +0.64 |
| The put rule alone, which holds no `IEF` | +0.58 | +0.58 | |

With that spread, the pool's costs are 0.48% a year and its drawdown is 14.1%. Then points 1 and 2 would hold as estimates, by gaps far inside the error. Point 3 would still fail, by 0.03, with a 95% interval from −0.18 to +0.12. It fails before all trading costs too. So the thesis is refuted at each spread, but the failures of points 1 and 2 rest on the estimated spread.

**What each state earned.** The returns are over bills, as a mean times 252 days, with standard errors that treat each day as independent.

| State | Share of days | The pool, a year | Its volatility |
| --- | ---: | ---: | ---: |
| Only the put rule is in | 16% | +4.2% ± 4.6% | 8.2% |
| Both are in | 76% | +2.2% ± 1.3% | 4.9% |
| Only the hedge rule is in | 7% | +16.3% ± 9.3% | 10.6% |
| Neither is in | 1% | about 0 | |

- **The first cause was answered, but it gave no better ratio.** The pool held put-writing alone on 16% of the days, against the parent's 62%. The days with both in had a Sharpe ratio near 0.45, about the same as put-writing alone in the parent.
- **The crash days still paid, but less.** The 332 days with only `IEF` gave 33% of the pool's sum of daily returns over bills. Most of that came from 2008 (+9.3%), 2020 (+5.6%) and 2011 (+4.7%). The parent held `TLT` on many of these days and gained more, as the thesis said.
- **The hedge test did not avoid 2022.** The hedge rule was in `IEF` until 2022-10-05, as its write-up says. From 2022-01-04 to 2022-10-14 the pool lost 12.2%, the parent 13.6% and the put rule 9.5%. The pool's worst drawdown ran from 2021-11-09 to 2022-10-12.

**By span.**

| Sharpe over bills | December 2007 to 2009 | 2010 to 2019 | From 2020 | From 2017-09-05 |
| --- | ---: | ---: | ---: | ---: |
| **The pool** | **+0.18** | **+0.88** | **+0.46** | **+0.41** |
| Fixed halves | +0.24 | +1.04 | +0.42 | +0.40 |
| The parent | +0.46 | +0.78 | +0.46 | +0.37 |
| The put rule alone | −0.04 | +0.66 | +0.72 | +0.61 |
| The hedge rule alone | +0.40 | +0.61 | −0.36 | −0.23 |

After the source was published, on 2017-09-05, the hedge rule earned less than bills, and the put rule alone beat each mix. So a Treasury partner paid in the years when yields fell, and not after them.

The expectations came true in size: a Sharpe ratio between +0.50 and +0.75, a volatility between 5% and 8%, and a drawdown between 14% and 20%. This is the second pool in this line in which lending did not beat fixed halves. That agrees with `docs/analyses/shared-pool.md`: a shared pool is a choice of size, and not a source of return.

**What could come next.** Rerun this portfolio when #1838 registers the spread of `IEF`. The two results point away from the shared pool for these two risks. A trading buffer would cut the costs, but the ratio before costs is not above fixed halves either. I did not run one.

## What it had to do without

- **A quoted spread for `IEF` (#1838).** The recorded costs use an estimate that is several times the fund's quoted spread.
- **The VIX curve before December 2007.** The three-month index starts then on FRED, so the span has three crashes and one inflation shock. `put-write-vix-curve` lists the longer data under `wanted`.
- **More changes of the correlation's sign.** `IEF` starts in 2002, and the hedge rule had few spells out of the market. `ief-stock-bond-hedge` lists the older Treasury returns under `wanted`.
- **A family for portfolios (#1554).** The deflated Sharpe ratio counts 1 trial. This is the second of its line, so the true count is 2.

The portfolio adds no `wanted` entry of its own.

## Literature

Reviews in `docs/literature/` cover both sources, so I opened no literature issue. This was an unattended run, and I read no new source.
