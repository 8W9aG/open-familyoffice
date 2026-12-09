# Piotroski's F-score long-short (5–9 vs 0–4) among cheap S&P 100 stocks

A revision of `piotroski-f-score-long-short-sp100`, for draw `draw-1209152201`, in the `piotroski-f-score-sp100` family (3 trials with this one). The thesis was written before any test of this rule.

## Thesis

### What failed before

`piotroski-f-score-long-short-sp100` held cheap S&P 100 members with an F-score of 8–9 long and those with 0–1 short. It was in the market 0.0% of the time: in 59 quarters from 2012, no cheap S&P 100 member scored 0–1, so the short leg was always empty and the book sat in bills. The long-only member, `piotroski-f-score-sp100`, held the 8–9 firms and had a Sharpe ratio of −0.01 against buy-and-hold's +0.87.

The extreme thresholds come from a small-cap sample. In Piotroski's sample, only 396 of 14,043 cheap firm-years scored 0–1. Large firms seldom score that low. So the S&P 100 can't fill the short leg, and the revision must use a split that large firms fill.

### Claim

Among cheap S&P 100 members, those with an F-score of 5 or more beat those with 4 or less. A dollar-neutral book that is long the first group and short the second earns more than Treasury bills after costs.

### Mechanism

The F-score adds nine binary signals from the last annual report: profitability, its change, cash flow against earnings, leverage, liquidity, share issues, margin and asset turnover. A cheap stock is often cheap because the business is in distress. The market is slow to tell the cheap firms that recover from the cheap firms that keep falling, so the information in the report goes into prices over the next year. The long side earns that slow correction. Those who lose to it are investors who buy or hold weak cheap firms for their low price, and those who sell strong cheap firms at a low price.

### Source

Piotroski, J. D. (2000), "Value Investing: The Use of Historical Financial Statement Information to Separate Winners from Losers", *Journal of Accounting Research* 38 (Supplement), pp. 1–41 (`docs/literature/piotroski-f-score.md`). The sample is the top book-to-market quintile of Compustat firms from 1976 to 1996, so the sample end is 1996, and the paper was published in 2000.

The paper fixes this split itself. Beside 8–9 against 0–1, it reports a score of 5 or more against 4 or less, year by year: a mean market-adjusted return of 0.097 a year (t = 5.059), positive in 18 of 21 years. So this rule takes no threshold from our data. It is one more trial in the family, which the DSR counts.

### The rule

- **Universe:** the 157 S&P 100 tickers of `graham-defensive`, as the earlier members use, gated by point-in-time `member(sp100) > 0`.
- **Cheap filter:** `piotroski(cheap, bm_quantile)` with `bm_quantile = 0.80`, the prior year's top book-to-market quintile, the same as the earlier members.
- **Score:** the nine `sec-xbrl` signals, as filed, summed from 0 to 9.
- **Book:** each quarter, long every cheap member with a score of 5 or more, at equal weights that add up to +50%. Short every cheap member with a score of 4 or less, at equal weights that add up to −50%. When either leg is empty, hold three-month Treasury bills.
- **Parameters:** `high_score = 5`, `low_score = 4`, `bm_quantile = 0.80`.
- **Benchmark:** cash (`DTB3`), because the book is dollar-neutral.

### Expected result, and what refutes it

The 5-vs-4 split has two legs that both have members, so the book trades in most quarters. But I expect little edge. The paper finds the gain mostly in small firms, and its high-minus-low return among large firms (0.152) isn't significant. The test starts in about 2012, after publication, and published predictors lose about half their edge after publication (`post-publication-decay.md`). The survivor-biased universe removes the delisted weak firms that would make the short leg earn. And a 5-vs-4 split mixes middle scores into both legs, which makes the spread smaller than 8–9 against 0–1.

So I expect a Sharpe ratio between −0.3 and +0.3 against cash, and the verdict `rejected`. The thesis holds if the book is in the market most of the time and its return beats bills with a Sharpe ratio above about +0.3 after costs. The thesis is refuted if the book's return is at or below bills' return.
