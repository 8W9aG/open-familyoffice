# Count all eight of Graham's defensive tests, with his price-to-book test, on the S&P 100

Draw `draw-1204165347`: a revise draw for a quarterly strategy in the equities market, of `graham-defensive`. This thesis was written before any test. It is a new trial in that unit's family (`family: graham-defensive`), the third after `graham-defensive` and `graham-defensive-count`.

## In brief

- **Claim:** Counting all eight of Graham's defensive tests, with his price-to-book test, picks S&P 100 stocks that beat the universe.
- **Rule:** Each quarter, hold the ten members that pass the most of eight tests, in equal shares, with ties broken by earnings yield.
- **Result:** Sharpe +0.73 against buy-and-hold's +0.94 from 2016 to 2026, with a drawdown of 34% against 36%; rejected.

## What failed before

- `graham-defensive` held only the S&P 100 members that passed all seven of its tests. Almost none did, so it held cash about 98% of the time. It is `rejected`.
- `graham-defensive-count` held the ten members that passed the most of the seven tests. It was in the market all the time, but its Sharpe ratio was +0.81, below 1/N's, and it is `rejected`. The cause it gave: from 2016, large growth companies, which fail most of the tests, beat the steady and cheap companies that pass them.
- Both units left out one of Graham's tests: "Moderate ratio of price to assets". It needs book value per share, so it waited for shares outstanding (#589). Both units name that gap under `wanted`.
- Both units also have a hole in the P/E test. The test is "price / mean EPS ≤ 15". When the 3-year mean EPS is below 0, the ratio is below 0, so the test passes. A company with losses got a point for a "moderate price". In the count, that point is real: it can lift a loss-making company into the top ten.

## The claim

Score each S&P 100 member by the count of eight tests that it passes: the seven of `graham-defensive-count`, with the P/E test passed only when the mean EPS is above 0, plus Graham's price-to-assets test. Hold the ten highest counts, in equal shares, and rebalance each quarter. Break ties by earnings yield, as `graham-defensive-count` does. This book has a Sharpe ratio above that of 1/N of the universe.

## The mechanism

Graham's two price tests ask that a company is cheap against its earnings and against its assets. A company that is cheap against its earnings but dear against its book has a high return on equity, so Graham lets one test pay for the other: P/E × P/B at most 22.5. The P/B test gives a point to companies whose price rests on their assets, which is Graham's margin of safety. Investors who lose to it are those who pay for earnings that a thin asset base can't protect. Closing the P/E hole removes points that loss-making companies got for no reason. If the count lagged 1/N because of noise in its price tests, the complete and corrected tests should close part of the gap.

## The sources

- Graham, *The Intelligent Investor*, 4th revised edition, Chapter 14, "Stock Selection for the Defensive Investor". The seven criteria and the 22.5 rule are quoted in `docs/literature/intelligent-investor.md` (#160). The rule for test 7: "Current price should not be more than 1½ times the book value last reported", or "the product of the multiplier times the ratio of price to book value should not exceed 22.5". Published: 1973, the year of the edition in which Graham fixed the rules, as the literature page gives it. The book states no sample end, so none is given. The whole backtest, from 2016, is after the publication.
- Piotroski (2000), for the method of summing pass/fail tests into a count, as in `graham-defensive-count` (`docs/literature/piotroski-f-score.md`).

## The exact rule

- Universe: the 140 tickers of `graham-defensive`. A ticker can be held only while it is a member of the S&P 100 as known then.
- Eight tests, each 1 when it passes and 0 when it fails, all on XBRL filings as filed by then:
  1. Revenue of at least 1 billion dollars.
  2. A current ratio of at least 2.
  3. Long-term debt no more than net current assets.
  4. Diluted EPS above 0 in each of the last 10 filed values.
  5. Dividends per share above 0 in each of the last 10 filed values.
  6. The 3-value mean of diluted EPS at least 4/3 of that mean 7 values before.
  7. The 3-value mean of diluted EPS (E) above 0, and the price no more than 15 times E.
  8. Book value per share (B, stockholders' equity over the shares outstanding on the filing's cover page) above 0, E above 0, and (price / E) × (price / B) no more than 22.5.
- The score is the count, plus half the ticker's percentile of earnings yield (E over the price) across the tickers. The half breaks ties within a count and never lifts a ticker past a higher count.
- Hold the 10 highest scores, long, in equal shares. Rebalance each quarter.
- A ticker that has no value for any input has no score and isn't held. This now includes equity and shares outstanding.

## The result expected, and what refutes it

Expected: a book in the market all the time, with a Sharpe ratio above 1/N's and a verdict better than `rejected`.

Refuted: a Sharpe ratio at or below 1/N's, or a verdict of `rejected`. The P/B test favours companies with large books, such as banks, insurers and old industrials. Buybacks have shrunk the books of many of today's large companies, so the new test may add to the value tilt that made `graham-defensive-count` lag. That would also refute the claim.

## The result

**Note, 2027-01-01 (#5136): rerun without the values that a company stopped filing, still rejected.** The rule input `filed` gives no value once a field is more than 456 days older than the company's newest balance sheet. Most of the change is F, whose long-term debt ended in 2020. The debt test passed on that old number. At the same date, the Sharpe ratio is +0.733, against +0.705 before. The return a year is +14.6%, against +14.1%, and the largest fall is 34.4%, against 34.1%. The DSR is 0.875, against 0.855. The numbers below are from the earlier runs.

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still rejected.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 1.2% of the starting capital, against 18.2% before. The Sharpe ratio is +0.68, against +0.65, and the return a year is 15.8%, against 15.0%. Buy-and-hold has a Sharpe ratio of +0.82. The DSR is 0.944 over 4 trials, against 0.936. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

`uv run python scripts/backtest.py graham-defensive-eight`, from 2016-04-04 to 2026-12-03 (2,684 periods): **`rejected`**. The deflated Sharpe ratio is 0.690 over the family's 3 trials, against the level of 0.95.

| | a year | Sharpe | max drawdown |
| --- | --- | --- | --- |
| graham-defensive-eight, net | +15.0% | +0.68 | −31.3% |
| graham-defensive-count, net | +12.5% | +0.59 | −27.3% |
| buy and hold of the universe | +20.4% | +0.84 | −34.1% |
| 1/N of the universe, the benchmark | +12.4% | +0.74 | −38.3% |

- **The thesis didn't hold.** The claim was a Sharpe ratio above 1/N's. It was +0.68 against +0.74, and +0.84 for buy and hold. Its mean excess over the benchmark after costs and tax was −0.022% a period, so the `excess after costs and tax` check failed. The deflated Sharpe ratio and StepM failed too.
- **The revision did better than the count.** On the same data, it earned 15.0% a year against the count's 12.5%, and its Sharpe ratio was +0.68 against +0.59. Its drawdown was deeper, 31% against 27%. A lead of 0.09 in Sharpe ratio over 10 years is well inside the noise, and the DSR counts all three trials of the family.
- **After the source.** All 2,684 periods are after the book's publication (1973). The `after the source` check gives a Sharpe ratio of +0.80 against the benchmark's +0.94, so the edge that the claim needs isn't there.
- **The reading.** Completing Graham's price tests and closing the hole for negative earnings didn't close the gap to the universe. The book stays a large-company value book, with a beta of 0.68 to the benchmark and 0.90 to the market. From 2016 to 2026, that kind of book lagged the large growth companies that fail Graham's tests. This is the cause that `graham-defensive-count` gave, and this trial doesn't change it.
- The family's earlier records were rerun with `--family`, so that each counts 3 trials. Both stay `rejected`.

## What it did without

- Shares outstanding come from the filing's cover page (`dei:EntityCommonStockSharesOutstanding`). A company with two share classes, such as GOOGL or BRK-B, may give the count of one class only, so its book value per share is too high, and it passes the P/B test too easily.
- A company that tags its equity only with noncontrolling interest included, and not `StockholdersEquity`, has no book value, so it has no score and isn't held.
- Graham asks for 20 years of dividends and 10 of earnings. XBRL starts about 2009, so each history test reads the last 10 filed values.
- Banks and companies that file no current assets or long-term debt have no score, so they are never held.
- The universe is survivor-biased (#830). The `wanted` entry in the spec names the data that would fix it.

## Literature issues

None opened. Both sources are already reviewed: `docs/literature/intelligent-investor.md` (#160) and `docs/literature/piotroski-f-score.md` (#762).

**Note, 2026-12-09 (#2300, #2306, #2311): rerun on a fuller dividend series, still rejected.** `sec-xbrl` now also reads dividends paid per share, so companies such as KO and JNJ have a dividend record. The rerun counts the family's 4 trials. It gives +15.0% a year, a Sharpe ratio of +0.65 against 1/N's +0.61, and a DSR of 0.936. The numbers above are from earlier runs. The P/E test and the tie-break also have a look-ahead: the close is adjusted for later splits, and the EPS as filed isn't. So the result is too good by an unknown amount.

**Note, 2026-12-09 (#2311): rerun with no split look-ahead, still rejected.** `Data.filed` now puts each filed EPS and share count on the basis of the close. So the P/E, the price-to-book and the tie-break read no later split. On 2021-04-05, NVDA's 3-year mean P/E now reads 92, not 2.3. The rerun gives +17.4% a year and a Sharpe ratio of +0.73 against 1/N's +0.67, with a DSR of 0.878. The run before the fix gave +15.8%, +0.68 and 0.944. So the look-ahead did not make this unit look better. The DSR is lower because the family's trials have a higher Sharpe variance.

**Note, 2027-01-01 (#5132): rerun with the debt of companies that changed their tag, still rejected.** `sec-xbrl` had lost the long-term debt of 40 companies, or kept a value of years ago. The return goes from +14.2% to +14.1% a year. The Sharpe ratio stays at +0.71 against 1/N's +0.75. The maximum drawdown goes from −32.2% to −34.1%, and the DSR from 0.843 to 0.855.
