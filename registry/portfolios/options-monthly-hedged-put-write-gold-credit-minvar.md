# Hedged put-writing with gold and a credit switch, under shrunk minimum variance

Draw `draw-1227194929`: an explore draw for a monthly portfolio in the options market. The draw suggests the `shrunk_min_variance` weighting, and this portfolio uses it. This thesis was written before any test.

## The claim

Three monthly rules share one book:

- `put-write-with-vix-calls` holds half `CBOE-PUT` and half `CBOE-VXTH`. It sells S&P 500 puts, and holds the index with VIX calls against a crash.
- `gold-two-year-yield-shock-exit` holds `GLD`, except in a month after the 2-year Treasury yield jumped by more than 0.5 point.
- `hyg-ief-relative-momentum` holds high-yield bonds (`HYG`) or 7–10 year Treasuries (`IEF`), whichever had the better six months.

The claim is that minimum-variance weights work when every member is almost always invested. The book should then have a higher Sharpe ratio over bills than the same three rules in equal shares, and than its best member alone.

## The mechanism

**Three different payers.** Buyers of insurance on stocks pay the put seller (Carr and Wu, 2009). Lenders to weak companies earn the credit spread, and the switch leaves them for Treasuries when the spread has widened for months. Gold pays no premium of that kind. It moved little with stocks, and it can gain when real yields fall.

**Why this weighting, and why now.** `options-weekly-covered-call-gold-trend-minvar` tried the same weighting on a covered call and a gold trend rule. Its thesis failed, and its write-up gives the cause: each member was often out of the market. Then the weighting gave the other member all of the capital, so the book held its largest risk when nothing offset it. Here two members are always invested, and the gold rule is out only after a rare shock. So the weights should come from the covariances and not from who is idle.

**What the weights should do.** The bond switch has about half the volatility of the option rule and less than half of gold's. So minimum variance should give it the most capital, and equal shares would let gold and stocks carry most of the risk.

**The case against it.**

- Minimum variance ignores the returns. Equal shares usually beat optimised weights out of sample (`docs/literature/optimal-versus-naive-diversification.md`). The members with less weight, options and gold, had the higher returns.
- The bond switch changes what it is. In `HYG` it moves with stocks, and in `IEF` it moved against them for most of this sample. The trailing covariance describes the fund that it held over the last year, not the one that it holds now.
- In 2022 stocks and both bond funds fell together. The bond switch lost about 21% that year. A book with most of its capital there falls too.
- With three members the covariance matrix is small, so shrinkage has little error to remove.

## The choice of the members

**Hindsight.** I read the members' write-ups and Sharpe ratios first. I listed the monthly rules outside options with the rejected ones left out. So the choice of the gold rule and of the bond switch used their results, and the spec sets `chosen_by_results: 2026-12-27`. The gold rule also comes from a research report that had read `GLD` to 2026-12-10. I have computed no return of the three together.

The draw suggests `iron-butterfly-when-wings-are-wide`, which is monthly. I left it out: it holds bills in volatile months, so it brings back the fault that this portfolio is meant to avoid, and it lost against bills. The other suggestions are not monthly, except `emotion-anticipation-jump-21d`, which acts daily and holds for a month.

## The sources

- Ledoit, O. and Wolf, M. (2004). Honey, I Shrunk the Sample Covariance Matrix. Reviewed in `docs/literature/honey-shrunk-covariance.md`. Its data ends in December 2002. It is the source of the covariance estimate.
- Jagannathan, R. and Ma, T. (2003). Risk Reduction in Large Portfolios. Reviewed in `docs/literature/jagannathan-ma-constraints.md`. It is the ground for long-only weights.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Reviewed in `docs/literature/variance-risk-premiums.md`. It is the ground for the put seller's pay.
- Moskowitz, T., Ooi, Y. H. and Pedersen, L. H. (2012). Time Series Momentum. Reviewed in `docs/literature/time-series-momentum.md`. It is the source of the bond switch.

No source tests this combination, and a portfolio's spec has no `source` field. So there is no `after the source` split.

## What the dependency graph says

Section 4 of `docs/tickers/GLD.md` says that the latest build has no usable edge into `GLD`. `CBOE-PUT`, `CBOE-VXTH`, `HYG` and `IEF` have no report in `docs/tickers/`. The portfolio uses no graph edge.

## The exact rule

- **Members:** the three above, each with the parameters of its registered spec.
- **Weighting:** `shrunk_min_variance`, long only, on the members' last 252 daily book returns. One window, chosen as one year and as the earlier portfolio used. No other is tried for the verdict.
- **Horizon:** monthly, the horizon of every member.
- **Costs and defaults:** the harness's defaults for venue, tax regime and three-month Treasury bills (`DTB3`). Orders are netted across members before costs.

## The result expected, and what refutes it

All points are judged on the **shared span**, from 2007-11-01. `HYG` listed in April 2007, so from then on the bond switch can read six months of it. The Sharpe ratios are over bills and net of costs, before UK tax. Equal shares means the same three rules at a fixed third each, on the harness's simulator.

1. **The weighting pays:** the book's Sharpe ratio is above that of the three rules in equal shares.
2. **The mix pays:** the book's Sharpe ratio is above that of its best member alone.
3. **The risk is lower:** the book's maximum drawdown is smaller than that of equal shares.

I expect a Sharpe ratio between +0.55 and +0.85, a drawdown between 15% and 25%, and a mean weight on the bond switch between 50% and 75%. Point 2 is likely. Points 1 and 3 are close to even, because of 2022.

Each point is refuted if its figure is not on the stated side. The thesis is refuted if point 1 or point 2 fails. The rule will not change after the test, whatever the result.
