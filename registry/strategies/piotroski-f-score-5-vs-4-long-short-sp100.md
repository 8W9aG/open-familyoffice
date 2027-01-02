# Piotroski's F-score long-short (5–9 vs 0–4) among cheap S&P 100 stocks

A revision of `piotroski-f-score-long-short-sp100`, for draw `draw-1209152201`, in the `piotroski-f-score-sp100` family (3 trials with this one). The thesis was written before any test of this rule.

## In brief

- **Claim:** Among cheap S&P 100 stocks, those with an F-score of 5–9 beat those with 0–4.
- **Rule:** Each quarter, hold +50% long in cheap S&P 100 members with F-score 5–9 and −50% short in 0–4, else Treasury bills.
- **Result:** Sharpe −0.11 and −3.1% a year, against bills' +1.6% a year, from 2010 to 2026, with a drawdown of 69%; rejected.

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

## Backtest result

`uv run python scripts/backtest.py piotroski-f-score-5-vs-4-long-short-sp100 --family`, from 2010-10-04 to 2026-12-08 (4,070 periods, 3 trials in the family): **`rejected`**.

| Metric | Strategy, net | Bills (benchmark) |
| --- | ---: | ---: |
| Total | −55.4% | +29.6% |
| A year | −4.9% | +1.6% |
| Volatility | 16.0% | 0.2% |
| Sharpe ratio | −0.33 | — |
| Sortino ratio | −0.44 | — |
| Max drawdown | −75.6% | −0.0% |

- **Key metrics:** costs 0.6% of the starting capital, time in market 26.2% (1,065 of 4,070 days), mean gross exposure 27.9%. The in-market return is −0.08% a day, with an in-market PSR of 0.09. The DSR is 0.000 over 3 trials.
- **Factors:** on Fama–French five factors and momentum, the alpha is −4.7% a year (standard error 3.6%), so it isn't significant. The book loads on profitability (RMW +0.12, standard error 0.05) and investment (CMA +0.09), as a quality screen should, and against value (HML −0.13, standard error 0.05). The market beta is −0.09.
- **Checks:** passed `look-ahead oracle`, `position`, `risk-free rate`, `regulated venues` and `crisis windows`. Failed `deflated Sharpe ratio`, `StepM`, `excess after costs and tax` and `pool candidate`. Warnings: `survivorship`, `borrow fee` (a default 0.20% a year for each short), `tax` (shorts are reported before tax), `trading speed`, `tail exponent` and `competitor`.
- **After the source:** all 4,070 periods follow Piotroski's 1996 sample end, and the Sharpe ratio there is −0.23. So the paper's 0.097 a year for 5–9 against 0–4 isn't found here.

### By year

The book is in the market only when both legs have a member. The table gives the year's return, bills included.

| Year | Days in the market | Return |
| --- | ---: | ---: |
| 2010–2012 | 0 of 565 | +0.2% |
| 2013 | 61 of 252 | +8.2% |
| 2014 | 63 of 252 | +7.2% |
| 2015 | 252 of 252 | +9.7% |
| 2016 | 63 of 252 | −30.1% |
| 2017–2019 | 0 of 754 | +5.1% |
| 2020 | 190 of 253 | −18.2% |
| 2021 | 63 of 252 | −10.5% |
| 2022 | 0 of 251 | +2.0% |
| 2023 | 126 of 250 | −17.9% |
| 2024 | 0 of 252 | +5.2% |
| 2025 | 189 of 250 | −24.0% |
| 2026 | 63 of 235 | −3.1% |

The book earned in 2013 to 2015, and then lost in each year that it traded.

### Did the thesis hold?

No. The revision fixed what failed before: the short leg now has members, and the book traded 26% of the time, against 0%. But when it traded, it lost. Its return is below bills, which the thesis named as the refutation. The result is worse than the expected Sharpe ratio between −0.3 and +0.3.

## Limits and caveats

- **A small, concentrated book.** `open-familyoffice piotroski --high-score 5 --low-score 4 --as-of <date>` finds 2 to 11 cheap stocks on each of ten dates from 2013 to 2025. The short leg had 0 to 4 of them. That screen reads today's tickers and not the point-in-time membership that the backtest applies, so the backtest's legs can be smaller still. With one to four shorts, one stock's move sets the quarter's return. This explains the large drawdown of a book that is dollar-neutral.
- **Often out of the market.** For most quarters, one leg was empty, so the book held bills for 74% of the days. A rule that holds the long leg alone in those quarters is the family's first member, `piotroski-f-score-sp100`.
- **Survivorship bias.** Yahoo Finance omits delisted stocks. Low-score firms are more than five times as likely to delist (Piotroski, 2000), so the universe removes the weak firms whose losses the short leg needs (#830).
- **Large firms only.** The paper finds its gain mostly in small firms. Its high-minus-low return among large firms is 0.152 and isn't significant. The S&P 100 is the largest of the large.
- **Borrow fees.** Each short pays a default 0.20% a year, not its own fee.
- **No parameter search.** The split of 5 or more against 4 or less is the paper's. The trial adds one to the family's count, which the DSR uses.

## Literature

The source is reviewed in `docs/literature/piotroski-f-score.md`, so no literature issue was opened.

**Note, 2026-12-31 (#2723): rerun with the share counts of companies with several classes, still rejected.** SEC's company-facts file omits a cover count that has a share class. So `shares_outstanding` had stopped or was missing for about 14 members, such as Alphabet, Meta, Mastercard, Nike and Charter. It now comes from the filings' cover pages. The return goes from −4.6% to −5.0% a year, the Sharpe ratio from −0.32 to −0.27, and the drawdown from 75% to 76%.

**Note, 2027-01-01 (#5132): rerun with the debt of companies that changed their tag, still rejected.** More companies have a score, because `sec-xbrl` had lost the long-term debt of 40 of them. The return goes from −5.0% to −2.9% a year, and the Sharpe ratio from −0.27 to −0.13.

**Note, 2027-01-01 (#5138): rerun with each company's own equity, still rejected.** Last year's cutoff of book-to-market now uses the right balance more often (see `piotroski-f-score-sp100`). The return goes from −2.9% to −2.4% a year, and the Sharpe ratio from −0.13 to −0.11.

**Note, 2027-01-01 (#5155): rerun with last year's values as a reader had them then, still rejected.** The cutoff of last year's book-to-market no longer drops a period that was restated since (see `piotroski-f-score-sp100`). One quarter changes: from January to March 2024 both legs now have a member, so the book trades, and it loses about 3%. The return goes from −2.4% to −2.7% a year, and the Sharpe ratio from −0.11 to −0.12.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from -4.38% to -3.05%, and the daily Sharpe ratio over bills went from -0.186 to -0.110. Most of that change is from the data. The earlier run had 4,083 days, and this run has 4,147. Without the correction, this run's data gives a Sharpe ratio of -0.107. So the correction lowers the ratio by 0.003. The figures above, other than those in the summary, are from earlier runs.
