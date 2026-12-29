# The strongest UK property company at a 12% volatility target, out in a credit squeeze

Draw `draw-1229090539`: a revise draw for a quarterly strategy in real estate. This is trial 3 in the family of [`uk-reits-mortgage-easing-trend`](uk-reits-mortgage-easing-trend.md), and it revises [`uk-reits-credit-squeeze-exit-vol-target`](uk-reits-credit-squeeze-exit-vol-target.md). This thesis was written before any test of this rule.

## In brief

- **Claim:** A slow fall in property belongs to one kind of building, so the UK property company with the best last 12 months keeps doing better than the others.
- **Rule:** Each quarter, hold the strongest of Land Securities, British Land and Segro at 12% volatility, never one in a credit squeeze, else bills.
- **Result:** Sharpe +0.25 against the benchmark's +0.20 from 1995 to 2026, with a drawdown of 38% against 87%; rejected.

## What failed in `uk-reits-credit-squeeze-exit-vol-target`

The rule held Land Securities and British Land by default, left one only in a credit squeeze, and kept the book at 12% volatility. It was rejected for two reasons:

- **A slow fall.** The book lost 54% from May 2015 to July 2022, over the harness's cap of 50%. Volatility was low for much of that time, so the target held up to 88% of the book in the companies.
- **Nothing to earn after 2015.** Both companies own offices and shops, and both earned almost nothing after 2015. A rule that can hold only these two can't avoid a fall that belongs to their kind of building.

## The claim

A slow fall in property belongs to a kind of building, and it lasts for years. So a rule that holds the UK property company with the best last 12 months moves out of a weak kind and into a strong one. The rest of trial 2 stays as it was. The rule has a higher Sharpe ratio than the three companies held, and a drawdown under 50%.

## The mechanism

- **Rents and values move slowly.** Leases last for years and buildings are valued a few times a year. So news on one kind of building, such as shops that lose sales to the web, reaches earnings over many quarters.
- **Holders react late.** Those who judge a company by its reported asset value see a cheap share, and hold it or buy more while the values still fall. They lose to the holder who follows the price.
- **The squeeze exit still matters.** In a credit squeeze all three companies fall together, and choosing between them does not help. So the exit of trial 2 stays.

**The reasons for doubt.**

- **The change comes from the parent's results.** I read that the loss after 2015 was a slow one, so the change carries hindsight.
- **Segro carries hindsight too.** The first trial left it out because its rise as a warehouse company is known. Without a company that owns another kind of building, the claim can't be tested. The benchmark holds it as well, so the rule must gain from the choice, and not from the company.
- **Three companies are few.** One company is a third of the set, so one company's news can decide a quarter. The volatility target limits this risk, but does not remove it.
- **The best company can turn.** Momentum loses after a market's low, when the weakest companies rise most. 2009 is the danger here.
- **More trades.** Each change of company pays the stamp duty of 0.5%, the commission and the spread.

## The sources

- [Chui, Titman and Wei (2003)](https://ideas.repec.org/a/bla/reesec/v31y2003i3p451-479.html), *The Cross Section of Expected REIT Returns*, is the main source. Its abstract says that momentum is the dominant predictor of US REIT returns after 1990. It was published in September 2003. I read the abstract only. It doesn't state the last day of the data, so none is given here.
- [Moskowitz and Grinblatt (1999)](../../docs/literature/industry-momentum.md): much of the momentum in single shares is momentum in their industries. Here the kind of building takes the place of the industry.
- [Moreira and Muir (2017)](../../docs/literature/volatility-managed-portfolios.md) is the source of the volatility target, as in trial 2. [Cederburg et al. (2020)](../../docs/literature/volatility-managed-portfolios-reply.md) is the evidence against it.

No source here tests UK companies. The step from an industry to a kind of building is my own reasoning.

## What the dependency graph says

`LAND.L`, `BLND.L` and `SGRO.L` have no research report, and the draw suggests no edge. The rule uses no graph edge, so it names no `edges`.

## The exact rule

- **Tickers:** `LAND.L`, `BLND.L` and `SGRO.L`. They are all the registered UK property companies with prices from the 1990s. `BBOX.L` is left out because it listed only in 2013. All were chosen in 2026, so the set is survivor-biased.
- **Horizon:** quarterly, on daily bars.
- **Score:** each company's return over the last 252 daily bars, with dividends reinvested. Hold the one company with the highest score.
- **Condition, for each company:** as in trial 2. It can be held, unless its `return(price, 252)` is at or below 0 and the two-year mortgage rate (`IUMBV34`, as known then) is above its value 6 months before. A company that fails leaves the ranking, so the best of the others is held.
- **Sizing:** one company, long only, scaled down to 12% annual volatility over the last 63 daily bars, and never up. The rest is in bills.
- **Benchmark:** the three companies in equal shares, bought and held, and `1/N`.

The 252 days are also the parent's own lookback. One company of three is the top third. No other value is tried.

## The result expected, and what refutes it

Expected: a position in about 85% of quarters, with about 45% of the capital in the company when invested, and a Sharpe ratio near +0.35. I expect a drawdown of 35% to 50%. The deflated Sharpe ratio will probably stay below 0.95, because this is the third trial.

The thesis is refuted if one of these is true:

- The net Sharpe ratio is at or below that of the three companies held.
- The maximum drawdown is over 50%.
- From 2004, after the source was published, the company with the best 12 months earned no more in the next quarter than the mean of the three.

One more check does not refute the thesis, but limits it: whether the better of Land Securities and British Land also beat the other. If only Segro makes the choice pay, the result rests on one company that was picked in 2026.

## The result

The harness says **rejected**. It ran on 1995-10-02 to 2026-12-24, 7,977 daily periods, as the third trial of its family. The figures are in US dollars, net of costs and before UK tax. The payouts are net of the 20% that a REIT withholds.

| Metric | Strategy, net | The three companies, held | Trial 2, net |
| --- | --- | --- | --- |
| A year | +5.1% | +4.5% | +4.7% |
| Volatility | 13.6% | 27.3% | 13.3% |
| Sharpe ratio | +0.25 | +0.20 | +0.23 |
| Max drawdown | -37.9% | -86.8% | -54.1% |

Three deciding checks failed:

- **Deflated Sharpe ratio:** 0.777 over 3 trials, against the level of 0.95.
- **StepM:** it does not reject zero alpha at a family-wise error of 10%.
- **Excess after costs and tax:** its monthly Sharpe ratio over bills is 0.006 above the benchmark's, with a one-sided p of 0.44.

The drawdown now passes the cap of 50%, which trial 2 failed. But the return is no better than chance for this much exposure: the harness's null gives a p of 0.37. The rule had a position for 90% of the time, with a mean of 54% of the capital in the company. The costs sum to 88% of the starting capital over the 31 years.

### Where the money went

- **The slow fall after 2015 is gone.** Trial 2 lost 15% in 2016 and 23% in 2018. This rule lost 7% and 6%, and gained 39% in 2017 and in 2019. It held Segro in 26 of the 47 quarters from 2015.
- **The largest fall is now an older one.** The book fell 38% from January 2007 to May 2010. It lost 17% in 2007 and 7% in 2008, when the benchmark lost 37% and 55%. It then missed the recovery: the target left 14% of the book in the company in 2009, and the rule lost 8% while the benchmark gained 5%.
- **It gave up much of the early gains.** To the end of 2003, its Sharpe ratio before bills was +0.38, against +0.57 for the benchmark.

### Did the choice pay?

A scratch script took each quarter's return over bills, in pounds, with payouts and before costs. It compared the company with the best 12 months to the mean of the three, and the better of Land Securities and British Land to the other. The exit and the volatility target are left out. The error is one standard error.

| Quarters | The best less the mean of three | The better of the two less the other |
| --- | --- | --- |
| All 124 | -0.1% ± 0.5% | -1.3% ± 0.6% |
| To 2003 (33) | -1.1% ± 0.8% | -1.5% ± 1.2% |
| From 2004 (91) | +0.3% ± 0.6% | -1.2% ± 0.6% |
| From 2015 (47) | +1.0% ± 1.0% | -0.9% ± 0.9% |

- **Over the whole test, the choice earned nothing.** The best company did as well as the mean of the three.
- **It paid only from 2015,** in the years when Segro rose, and by one standard error.
- **Between the two companies of the same kind, it lost.** The one with the better year did worse in the next quarter, in every span. So the gain needs Segro. That pattern is a reversal, found after the test, and not a result.

### After the source

The backtest is split at the end of 2003, the year in which Chui, Titman and Wei (2003) was published. These ratios do not subtract the bill return. After it, the ratio is +0.43 against +0.23 for the benchmark, but the mean excess is -0.004% a day. So the rule kept a better ratio by taking less risk, and it did not earn more.

### Whether the thesis held

**None of the three conditions refutes the thesis, but the evidence for it is weak:**

- **The Sharpe ratio** is above that of the companies held, by 0.05. That is too small a gap to tell from luck.
- **The drawdown** is 38%, inside the 35% to 50% that I expected.
- **From 2004,** the best company earned 0.3 points a quarter more than the mean, which is half of its standard error.

The limiting check failed. The choice paid only through Segro, a company that was picked in 2026 with its rise known. So the lower drawdown is the return of one well-chosen company, and no evidence that momentum tells one kind of building from another. A fair test needs many companies of each kind, with those that failed or were bought.

## What it had to do without

- **A universe as it was then.** Three companies that are alive in 2026 can't show whether the choice works. Hammerson and Intu, which own shops, are not registered, and Intu failed in 2020.
- **The asset values.** The mechanism says that reported values lag, but no registered dataset has them. They are under `wanted`.
- **A rate for property companies.** The mortgage rate is what a household pays, as in trials 1 and 2.
- **Known release times.** To June 2026, the time at which each month's mortgage rate became public is an estimate, the 10th of the next month.
- **The full text of the main source.** I read only its abstract. The paper by Moss, Clare, Thomas and Seaton (2015) on trends in global REITs refuses automated reads, so this thesis doesn't use it.

## Literature issues

- [#4847](https://github.com/8W9aG/open-familyoffice/issues/4847): Chui, Titman and Wei (2003).
- [#4748](https://github.com/8W9aG/open-familyoffice/issues/4748), already open: Moss, Clare, Thomas and Seaton (2015).
