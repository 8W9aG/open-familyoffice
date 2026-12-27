# Put-writing, with long Treasuries after fear rises, in one shared pool

Draw `draw-1227031133`: an explore draw for a daily portfolio in the options market. The draw suggests the `shared_pool` weighting, and this portfolio uses it. This thesis was written before any test.

## In brief

- **Claim:** Lending the put seller's idle capital to Treasuries after fear rises beats fixed halves and the put rule alone.
- **Rule:** Each day, share the capital between put-writing in an upward VIX curve and long Treasuries in months after fear rose.
- **Result:** Sharpe +0.59 against buy and hold's +0.43 from 2002 to 2026, with a drawdown of 20% against 23%; candidate.

## The claim

Two rules share one pool of capital. `put-write-vix-curve` sells S&P 500 puts, through `CBOE-PUT`, while the VIX curve slopes up. `tlt-vix-flight-to-quality` holds long Treasuries, through `TLT`, in the months that start with the VIX above its mean of the last year.

The put rule leaves the market when the curve inverts, which happens when the VIX is high. Those are mostly the times when the Treasury rule is in. So the pool can lend the put seller's idle capital to Treasuries when investors run to them. The claim is that this lending gives a higher Sharpe ratio over bills than the same two rules at a fixed half each, and than the put rule alone.

## The mechanism

- **The put seller is paid for insurance.** Buyers of S&P 500 puts pay more than the later moves are worth on average (Carr and Wu, 2009). The seller loses when stocks fall fast.
- **Treasuries are bought in the same falls.** Investors who cut risk buy government bonds, and the market expects lower policy rates. Holders who sell long bonds to them in calm months lose the gain.
- **The pool moves the capital.** Each rule asks for all of the capital when it is in the market. When only one asks, it gets everything. When both ask, each gets half. When neither asks, the book holds bills. A fixed half each would leave half of the book in bills whenever one rule is out.

So there are four states:

| Put rule | Treasury rule | The pool holds |
| --- | --- | --- |
| in | out | 100% `CBOE-PUT` |
| in | in | 50% `CBOE-PUT`, 50% `TLT` |
| out | in | 100% `TLT` |
| out | out | bills |

**The case against it.**

- The Treasury rule was rejected on its own. Its write-up found that a high VIX does not sort the good months of `TLT` from the bad.
- In 2022 stocks and bonds fell together, with the VIX high. The book is then half or fully in `TLT`, at a volatility near 14% a year.
- The pool holds more than fixed halves do. In calm months it is fully in put-writing, so a fall that starts in a calm month hits the whole book.
- The pool study (`docs/analyses/shared-pool.md`) found that a shared pool is a choice of size, and not a source of return. The Sharpe ratio rose in 6 of its 10 sets.
- The Treasury rule decides once a month. A crash in the middle of a calm month finds it in bills, so then the book holds bills and not Treasuries.

## The choice of the members

I chose the members for the mechanism: one sells insurance and stops when the curve inverts, and the other holds the asset that investors run to. I did not choose them by their results. The put rule has three later revisions with a higher recorded Sharpe ratio, and I use the first, plain rule. The Treasury rule was rejected.

**Hindsight.** I read both members' write-ups first. So I know that the put rule missed much of the falls of 2008, 2011 and 2020, and that `TLT` rose in 2008 and 2011 and fell 31% in 2022. That knowledge makes a good result in 2008 no surprise. I have computed no return of the two rules together. The spec does not set `chosen_by_results`, for the reason above.

The draw's three suggested strategies are not used. None of them has a claim that depends on when the others are idle, and none is daily.

## The sources

- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Reviewed in `docs/literature/variance-risk-premiums.md`. It is the ground for the put seller's pay.
- Connolly, R., Stivers, C. and Sun, L. (2005). Stock Market Uncertainty and the Stock-Bond Return Relation. The Treasury member's source. Its review is open as #1508, and I did not read the paper for this draw.
- Campbell, J., Sunderam, A. and Viceira, L., reviewed in `docs/literature/campbell-sunderam-viceira-bonds.md`, for the changing sign of the link between stocks and bonds.

No source tests this combination, and a portfolio's spec has no `source` field. So there is no `after the source` split.

## What the dependency graph says

Section 4 of `docs/tickers/TLT.md` says that the latest build has no usable edge into `TLT`. `CBOE-PUT` has no report in `docs/tickers/`. The portfolio uses no graph edge.

## The exact rule

- **Members:** `put-write-vix-curve` (daily) and `tlt-vix-flight-to-quality` (monthly), each with the parameters of its registered spec.
- **Weighting:** `shared_pool`, with no cap and a budget of 1. No other cap or budget is tried for the verdict.
- **Horizon:** daily, the finest of the members' horizons.
- **Costs and defaults:** the harness's defaults for venue, tax regime and three-month Treasury bills (`DTB3`). Orders are netted across members before costs.

## The result expected, and what refutes it

All points are judged from the first day that `put-write-vix-curve` holds `CBOE-PUT`, in December 2007. Before that only the Treasury rule can trade. The Sharpe ratios are over bills and net of costs, before UK tax.

1. **Lending pays:** the pool's Sharpe ratio is above that of the same two rules at a fixed half each.
2. **Treasuries earn their place:** the pool's Sharpe ratio is above that of the put rule alone, and its maximum drawdown is smaller than the put rule's.
3. **The lent capital earns:** on the days when the put rule is out and the Treasury rule is in, the book's mean return is above bills'.

I expect a Sharpe ratio between +0.45 and +0.70, and a drawdown between 20% and 30%. Point 3 is likely, because of 2008. Points 1 and 2 are close to even.

Each point is refuted if any part of it fails, and the thesis is refuted if point 1 or point 2 fails. The rule will not change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --only options-daily-put-write-treasury-fear-pool`, once, so the ledger counts 1 trial. The data is as known at 2026-12-27T03:13:07Z, from 2002-07-31 to 2026-12-24 (6,141 daily periods). The benchmark is `CBOE-PUT` and `TLT` bought and held. The record is `backtests/portfolios/options-daily-put-write-treasury-fear-pool.json`.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.998 against the level 0.95, and StepM rejects a zero alpha. One check fails, the excess after costs and tax. The pool's monthly Sharpe ratio over bills is 0.001 below the benchmark's after tax, with a one-sided p of 0.51 against the level 0.10.

**Did the thesis hold? No. Point 1 failed by a small margin, 0.592 against 0.596, so the thesis is refuted.** The lending added return and risk in the same proportion.

| Point, from 2007-12-07 | Needed | Result |
| --- | --- | --- |
| 1. Sharpe ratio against fixed halves | above +0.60 | No, +0.59 |
| 2. Sharpe ratio against the put rule alone | above +0.58 | Yes, +0.59 |
| 2. Maximum drawdown | below 23.5% | Yes, 20.4% |
| 3. Return over bills on the days with only Treasuries | above 0 | Yes, but within two standard errors of 0 |

The table is on the claim's span, from 2007-12-07 to 2026-12-24 (4,792 periods). I ran each book on the harness's simulator with the same data and time, so each pays its own costs. The run of the pool gives the recorded return on every day. All rows are net of costs and before UK tax. The other books explain the result, and I made no choice from them.

| From 2007-12-07 | Total | A year | Volatility | Sharpe over bills | Max drawdown | Costs a year |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **The pool** | **+275.7%** | **+7.2%** | **10.1%** | **+0.59** | **−20.4%** | **0.49%** |
| The two rules at a fixed half each | +159.8% | +5.1% | 6.3% | +0.60 | −16.0% | 0.37% |
| The put rule alone | +221.9% | +6.3% | 8.7% | +0.58 | −23.5% | 0.43% |
| The Treasury rule alone | +98.4% | +3.7% | 10.5% | +0.25 | −29.3% | 0.05% |
| The benchmark | +147.5% | +4.9% | 8.6% | +0.43 | −23.3% | |
| Bills (`DTB3`) | +32.4% | +1.5% | | | | |

**The data can't separate the pool from fixed halves or from the put rule.** Each gap in Sharpe ratio has a 95% interval from a circular block bootstrap, with 5,000 draws in blocks of 63 days:

| The pool's Sharpe ratio less that of | Gap | 95% interval |
| --- | ---: | ---: |
| The two rules at a fixed half each | −0.00 | −0.14 to +0.12 |
| The put rule alone | +0.01 | −0.29 to +0.32 |
| The Treasury rule alone | +0.34 | −0.01 to +0.69 |

So point 2 holds only as an estimate too: a gap of 0.01 is no evidence that Treasuries earn their place.

**What each state earned.** The returns are over bills, as a mean times 252 days, with standard errors.

| State | Share of days | The pool, a year | Its volatility |
| --- | ---: | ---: | ---: |
| Only the put rule is in | 62% | +3.3% ± 2.3% | 8.0% |
| Both are in | 28% | +5.6% ± 3.5% | 8.1% |
| Only the Treasury rule is in | 8% | +31.8% ± 19.7% | 23.9% |
| Neither is in | 2% | −2.1% ± 0.2% | 0.1% |

- **The mechanism worked in the crashes.** The Treasury rule was in on 370 of the 488 days that the put rule was out. Those days gave 41% of the pool's sum of daily returns over bills. Almost all of that came from 2008 (+15.3%), 2011 (+17.1%) and 2020 (+11.8%). I knew before the test that `TLT` rose in 2008 and 2011.
- **The loss with neither rule in is a cost.** The book holds bills then, and the days include the cost of the last exit.
- **The crash gain is three events.** The standard error of 19.7% treats each day as independent. The real evidence is thinner.
- **The other 62% of days cancelled it.** With only the put rule in, the pool is fully in put-writing. That state has a low Sharpe ratio, near 0.4, and the pool doubles its size. Fixed halves hold less of it.

**By span.**

| Sharpe over bills | December 2007 to 2009 | 2010 to 2019 | From 2020 |
| --- | ---: | ---: | ---: |
| **The pool** | **+0.46** | **+0.78** | **+0.46** |
| Fixed halves | +0.12 | +0.93 | +0.44 |
| The put rule alone | −0.04 | +0.65 | +0.72 |
| The Treasury rule alone | +0.20 | +0.51 | +0.01 |

- **Before 2010 the pool led.** From 2010 it trails both: +0.62, against +0.67 for fixed halves and +0.68 for the put rule.
- **2022 was the hard case, as the thesis said.** From 2022-01-04 to 2022-10-14 the pool lost 13.6%, the put rule 9.5% and fixed halves 10.9%. The pool's worst drawdown runs from 2021-11-24 to 2022-10-24.
- **The fall of spring 2025 went the same way.** From 2025-02-20 to 2025-04-08 the pool lost 9.0%, more than either rule alone.

The expectations came true: a Sharpe ratio between +0.45 and +0.70, and a drawdown between 20% and 30%. The result agrees with `docs/analyses/shared-pool.md`: a shared pool is a choice of size, and not a source of return.

**What could come next.** The Treasury leg fails when inflation drives both stocks and bonds. A revision could hold it only while bonds have moved against stocks. That idea comes from this result and from the report on `TLT`, so it would be a new trial in this line. I did not run it.

## What it had to do without

- **The VIX curve before December 2007.** The three-month index starts then on FRED. So the span has three crashes in which the two rules changed places, and one inflation shock. `put-write-vix-curve` lists the longer curve data under `wanted`.
- **Faster entry into Treasuries.** The Treasury rule decides monthly. On 118 days neither rule was in, and the book held bills.
- **A family for portfolios (#1554).** This is the first trial of its line, so the count of 1 is right.

The portfolio adds no `wanted` entry of its own.

## Literature

Reviews in `docs/literature/` cover two of the three sources, and the open issue #1508 covers Connolly, Stivers and Sun (2005). So I opened no literature issue. This was an unattended run, and I read no new source.
