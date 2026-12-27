# Hedged put-writing with gold and a credit switch, under shrunk minimum variance

Draw `draw-1227194929`: an explore draw for a monthly portfolio in the options market. The draw suggests the `shrunk_min_variance` weighting, and this portfolio uses it. This thesis was written before any test.

## In brief

- **Claim:** Minimum-variance weights beat equal shares when hedged put-writing, gold and a credit switch are almost always invested.
- **Rule:** Each month, weigh the three rules for the lowest variance, from their last 252 daily returns.
- **Result:** Sharpe +0.65 against buy and hold's +0.66 from 2002 to 2026, with a drawdown of 22% against 21%; candidate.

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

## The result

The test: `scripts/backtest_portfolios.py --only options-monthly-hedged-put-write-gold-credit-minvar`, once, so the ledger counts 1 trial. The data is as known at 2026-12-27T19:51:08Z, from 2002-07-31 to 2026-12-24 (6,141 daily periods). The benchmark is the five tickers bought and held. The record is `backtests/portfolios/options-monthly-hedged-put-write-gold-credit-minvar.json`.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.999 against the level 0.95, and StepM rejects a zero alpha. Two checks hold the label back:

- **The excess after costs and tax.** The book's monthly Sharpe ratio over bills is 0.078 below the benchmark's after UK tax, with a one-sided p of 0.96 against the level 0.10.
- **The choice of members.** No period follows 2026-12-27, the date on which results chose the members.

**Did the thesis hold? No. Points 1 and 3 failed, so the thesis is refuted.** Point 1 failed by a very small margin.

| Point, from 2007-11-01 | Needed | Result |
| --- | --- | --- |
| 1. Sharpe ratio against equal shares | above +0.732 | No, +0.725 |
| 2. Sharpe ratio against the best member alone | above +0.543 | Yes, +0.725 |
| 3. Maximum drawdown against equal shares | below 17.2% | No, 21.6% |

The table is on the shared span, from 2007-11-01 to 2026-12-24 (4,817 periods). I ran each book on the harness's simulator with the same data and time, so each pays its own costs. The run of this portfolio gives the recorded returns. All rows are net of costs and before UK tax. The other books explain the result, and I made no choice from them.

| From 2007-11-01 | Total | A year | Volatility | Sharpe over bills | Max drawdown | Costs a year |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **This portfolio** | **+216.5%** | **+6.2%** | **6.6%** | **+0.73** | **−21.6%** | **0.41%** |
| Equal shares | +310.0% | +7.7% | 8.6% | +0.73 | −17.2% | 0.24% |
| Inverse volatility, 252 days | +296.8% | +7.5% | 7.1% | +0.84 | −19.7% | 0.30% |
| The hedged put rule alone | +356.5% | +8.3% | 13.6% | +0.54 | −38.7% | 0.14% |
| The gold rule alone | +344.1% | +8.1% | 18.1% | +0.44 | −45.6% | 0.12% |
| The bond switch alone | +162.7% | +5.2% | 7.2% | +0.53 | −25.7% | 0.35% |
| The benchmark | +237.4% | +6.6% | 8.6% | +0.61 | −21.2% | |
| Bills (`DTB3`) | +32.8% | +1.5% | | | | |

**The data can't separate these books.** Each gap in Sharpe ratio has a 95% interval from a circular block bootstrap, with 5,000 draws in blocks of 63 days:

| This portfolio's Sharpe ratio less that of | Gap | 95% interval |
| --- | ---: | ---: |
| Equal shares | −0.01 | −0.27 to +0.27 |
| Inverse volatility | −0.11 | −0.25 to +0.03 |
| The hedged put rule alone | +0.18 | −0.23 to +0.60 |
| The bond switch alone | +0.19 | −0.06 to +0.44 |

So the test does not show that minimum variance is worse than equal shares. It shows no gain from it. Point 2 holds only as an estimate too.

## Why it failed

**The weights did what they are for, and that was the problem.** The mean weights were 21% on the option rule, 12% on gold and 68% on the bond switch. The book had the lowest volatility of all, but it moved the bet and did not spread it. The bond switch carried 54% of the variance. In equal shares, gold carried 56%.

**2022 made the drawdown.** The book fell from 2021-09-15 to 2022-10-20. In 2022 it held 80% in the bond switch on average, and 6% in the option rule. The bond switch lost 20.8% that year, and the book lost 15.0%. Equal shares lost 10.8%.

**The lead was early, and it went away.**

| Sharpe over bills | November 2007 to 2009 | 2010 to 2019 | From 2020 |
| --- | ---: | ---: | ---: |
| **This portfolio** | **+1.42** | **+1.03** | **+0.15** |
| Equal shares | +0.75 | +0.78 | +0.71 |
| Inverse volatility | +1.32 | +0.98 | +0.54 |
| The hedged put rule alone | −0.04 | +0.75 | +0.76 |
| The gold rule alone | +0.54 | +0.23 | +0.67 |
| The bond switch alone | +1.44 | +0.84 | −0.27 |

To the end of 2023 the book led equal shares, with +0.81 against +0.72. Then gold rose 63.7% in 2025, while the book held 5% in it. So the comparison with equal shares rests on two events: the fall in bonds in 2022, and the rise in gold after it. Neither is evidence about the weighting in general.

**The bond switch did change what it is, as the case against said.** It held `HYG` on 63% of the days, and it changed fund 38 times.

| The bond switch holds | Share of days | Its correlation with the option rule | This portfolio's Sharpe | Equal shares' Sharpe |
| --- | ---: | ---: | ---: | ---: |
| `HYG` | 63% | +0.66 | +0.52 | +0.67 |
| `IEF` | 37% | −0.42 | +1.16 | +0.82 |

Over the whole span the correlation is only +0.09, which hides both states. The weight on the bond switch was almost the same in each: 67% in `HYG` and 69% in `IEF`. A covariance over one year mixes the two funds. This fits the thesis's point against, but I did not test a book that uses the covariance of the fund held now.

**The members were not idle, and the weighting still added nothing.** The gold rule was out of the market on 3% of the days. So idle members do not explain this failure, as they did in `options-weekly-covered-call-gold-trend-minvar`. The weighting itself set the option rule to zero on 17% of the days, and gold on 15%.

**What I expected and what came.** The Sharpe ratio, the drawdown and the mean weight on the bond switch were all in the ranges that I gave.

**What could come next.** Inverse volatility had the highest Sharpe ratio of the books above. A portfolio that uses it now would be chosen by this result, so it would be a second trial in this line, and only returns after today could test it. I did not register it.

## What it had to do without

- **A period after the choice of members.** Only returns after 2026-12-27 can test the choice.
- **High yield before April 2007.** `HYG` lists then, so the shared span has one long credit crisis. `hyg-ief-relative-momentum` lists a longer index under `wanted`.
- **Measured costs of VIX calls.** The roll cost of `CBOE-VXTH` is an estimate. `put-write-with-vix-calls` lists the quotes under `wanted`.

The portfolio adds no `wanted` entry of its own.

## Literature

Each of the four sources has a review in `docs/literature/`. So I opened no literature issue. This was an unattended run, and I read no new source.
