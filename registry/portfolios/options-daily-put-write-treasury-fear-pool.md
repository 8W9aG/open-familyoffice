# Put-writing, with long Treasuries after fear rises, in one shared pool

Draw `draw-1227031133`: an explore draw for a daily portfolio in the options market. The draw suggests the `shared_pool` weighting, and this portfolio uses it. This thesis was written before any test.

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
