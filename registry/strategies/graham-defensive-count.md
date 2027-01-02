# Hold the ten S&P 100 stocks that pass the most of Graham's defensive tests

Draw `draw-1202234709`: a revise draw for a quarterly strategy in the equities market, of `graham-defensive`. This thesis was written before any test. It is a new trial in that unit's family (`family: graham-defensive`).

## In brief

- **Claim:** Holding the S&P 100 stocks that pass the most of Graham's defensive tests beats the universe.
- **Rule:** Each quarter, hold the ten members that pass the most of seven tests, in equal shares, with ties broken by earnings yield.
- **Result:** Sharpe +0.75 against buy-and-hold's +0.94 from 2016 to 2026, with a drawdown of 34% against 36%; rejected.

## What failed before

`graham-defensive` held, in equal shares, each S&P 100 member that passed all seven of Graham's tests for the defensive investor, scored on XBRL filings as filed by then. From 2016-04 to 2026-12 it earned 0.6% a year, against 15.3% a year for 1/N of the universe, with a Sharpe ratio of −0.38. Its verdict was `rejected`. The cause was not the stocks it picked. It held stocks only 4.7% of the time, and held cash for the rest. Almost no S&P 100 member passes all seven tests at once: a current ratio of 2 and a price of at most 15 times average earnings rarely meet in today's large companies. So the earlier unit tested a cash account, not Graham's selection.

## The claim

Score each S&P 100 member by the count of Graham's seven defensive tests that it passes, from 0 to 7. Hold the ten members with the highest count, in equal shares, and rebalance each quarter. Break ties by the earnings yield (the 3-year average diluted EPS over the price), highest first. This book is fully invested. Its Sharpe ratio is above that of 1/N of the universe, and it keeps that lead after the sample end of the main source.

## The mechanism

Graham's tests ask for size, a strong balance sheet, stable earnings, an unbroken dividend, earnings growth and a moderate price. A company that passes many of them is a profitable, safe company at a fair price: the "quality at a reasonable price" that later work finds earns a premium. Piotroski showed that a count of simple binary signals from the financial statements separates winners from losers among value stocks. The ones who lose are investors who pay for growth stories and leave the steady, cheap, well-financed companies underpriced. The count keeps Graham's selection and drops his all-or-nothing gate, which emptied the book.

## The sources

- Graham, *The Intelligent Investor*, Chapter 14, "Stock Selection for the Defensive Investor". The seven tests and their parameters are the ones that `graham-defensive` already encodes (#160, #752, #828). The book's last revision was by Graham himself in 1971–72. Its sample end and publication date aren't confirmed from a page read for this draw, so neither is given. In any case, the whole backtest from 2016 is long after the book.
- Piotroski (2000), "Value Investing: The Use of Historical Financial Statement Information to Separate Winners from Losers", *Journal of Accounting Research* 38 (Supplement), read in the University of Chicago GSB's Selected Paper 84 reprint (January 2002). This is the main source for the count. It sums nine binary signals from the financial statements into a score of 0 to 9, and among high book-to-market firms, buying high scores and shorting low scores earned 23% a year from 1976 to 1996. Sample end: 1996, as the abstract states it. Published: 2000, the journal issue, as `docs/literature/piotroski-f-score.md` gives it. The backtest is split at the sample end, 1996, so all of it is after the source.
- The difference here: Piotroski's signals are changes in profitability, leverage and efficiency within value stocks. This unit counts Graham's level tests across a large-company universe. It borrows Piotroski's method, summing pass/fail signals, not his signals.

## The exact rule

- Universe: the 140 tickers of `graham-defensive`. A ticker can be held only while it is a member of the S&P 100 as known then.
- The seven tests, each 1 when it passes and 0 when it fails, all on XBRL filings as filed by then, with the parameters of `graham-defensive`:
  1. Revenue of at least 1 billion dollars.
  2. A current ratio of at least 2.
  3. Long-term debt no more than net current assets.
  4. Diluted EPS above 0 in each of the last 10 filed values.
  5. Dividends per share above 0 in each of the last 10 filed values.
  6. The 3-value mean of diluted EPS at least 4/3 of that mean 7 values before.
  7. A price no more than 15 times the 3-value mean of diluted EPS.
- The score is the count of passed tests, plus half the ticker's percentile of earnings yield across the tickers. The percentile is at most 1, so the half breaks ties within a count and never lifts a ticker past a higher count.
- Hold the 10 highest scores, long, in equal shares. Rebalance each quarter.
- A ticker that has no value for any input, such as a bank that files no current assets, has no score and isn't held, as in `graham-defensive`.

## The result expected, and what refutes it

Expected: a book that is invested all the time, with a Sharpe ratio above 1/N's and a deflated Sharpe ratio, over the family's trials, high enough for a verdict better than `rejected`.

Refuted: a Sharpe ratio at or below 1/N's, or a verdict of `rejected`. The period from 2016 favoured large growth companies, which fail most of Graham's tests, so the count may lag 1/N. That would also refute the claim.

## The result

**Note, 2027-01-01 (#5136): rerun without the values that a company stopped filing, still rejected.** The rule input `filed` gives no value once a field is more than 456 days older than the company's newest balance sheet. Most of the change is F, whose long-term debt ended in 2020. The debt test passed on that old number. At the same date, the Sharpe ratio is +0.752, against +0.706 before. The return a year is +14.6%, against +13.9%, and the largest fall is 34.4%, against 34.1%. The DSR is 0.881, against 0.853. The numbers below are from the earlier runs.

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still rejected.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 1.1% of the starting capital, against 14.6% before. The Sharpe ratio is +0.63, against +0.60, and the return a year is 13.8%, against 13.1%. Buy-and-hold has a Sharpe ratio of +0.82. The DSR is 0.922 over 4 trials, against 0.912. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

`uv run python scripts/backtest.py graham-defensive-count`, from 2016-04-04 to 2026-12-01 (2,727 periods): **`candidate`**. The deflated Sharpe ratio is 0.995 over the family's 2 trials, against the level of 0.95.

| | a year | Sharpe | max drawdown |
| --- | --- | --- | --- |
| graham-defensive-count, net | +12.8% | +0.81 | −18.9% |
| graham-defensive, net | +0.6% | −0.38 | −20.7% |
| 1/N of the universe | +15.3% | +1.59 | −19.8% |
| buy and hold | +19.5% | +1.26 | −24.2% |

- **The revision fixed what failed.** The book was in the market all the time (time in market 1.0, against 0.047), and it earned 12.8% a year, not 0.6%. Its beta to the benchmark was 0.51.
- **The thesis didn't hold.** The claim was a Sharpe ratio above 1/N's. It was 0.81 against 1.59, and its mean excess over the benchmark after costs and tax was −0.028% a period, so the `excess after costs and tax` check failed. StepM doesn't reject a zero alpha at a family-wise error of 10%. The `competitor` warning says it also trailed SPY.
- **After the source.** All 2,727 periods are after Piotroski's sample end (1996). The `after the source` check gives a Sharpe ratio of +1.00 against the benchmark's +1.45, so the edge that the claim needs isn't there.
- **Why the verdict is `candidate` anyway.** The verdict gates on the deflated Sharpe ratio of the unit's own returns, which are high and steady over the period. It doesn't require a lead over 1/N. So the label passes a unit whose claim, as this thesis stated it, is refuted. The label isn't an endorsement (#598).
- **The reading.** Counting Graham's tests chooses large, steady, cheap companies with dividends. From 2016 to 2026 those lagged the large growth companies that fail most of the tests, as the thesis warned. The count earned a market-like return with half the market's beta, but no lead over 1/N.
- `graham-defensive`'s record was rerun with `--family` so that it counts both trials. It stays `rejected`.

## What it did without

- Graham's price-to-book test, which needs shares outstanding (#589). The price test is P/E alone.
- Graham asks for 20 years of dividends and 10 of earnings. XBRL starts about 2009, so each history test reads the last 10 filed values.
- Banks and companies that file no current assets or long-term debt have no score, so they are never held.
- The universe is survivor-biased (#830): members that were delisted or whose symbol now names another company aren't in it. The `wanted` entries in the spec name the data for both gaps.

## Literature issues

None opened. Both sources are already reviewed: `docs/literature/intelligent-investor.md` (#160) and `docs/literature/piotroski-f-score.md` (#762).

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/graham-defensive-count.json`) has a DSR of 0.777, against 0.995 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.

**Note, 2026-12-09 (#2300, #2306, #2311): rerun on a fuller dividend series, still rejected.** `sec-xbrl` now also reads dividends paid per share, so companies such as KO and JNJ have a dividend record. The rerun counts the family's 4 trials. It gives +13.1% a year, a Sharpe ratio of +0.60 against 1/N's +0.61, and a DSR of 0.912. The numbers above are from earlier runs. The P/E test and the tie-break also have a look-ahead: the close is adjusted for later splits, and the EPS as filed isn't. So the result is too good by an unknown amount.

**Note, 2026-12-09 (#2311): rerun with no split look-ahead, still rejected.** `Data.filed` now puts each filed EPS and share count on the basis of the close, so a price over a filed EPS reads no later split. The rerun gives +15.1% a year and a Sharpe ratio of +0.68 against 1/N's +0.67, with a DSR of 0.848. The run before the fix gave +13.8%, +0.63 and 0.922. So the look-ahead did not help this unit. The DSR is lower because the family's trials have a higher Sharpe variance.

**Note, 2027-01-01 (#5132): rerun with the debt of companies that changed their tag, still rejected.** The debt test compares long-term debt with net current assets, and `sec-xbrl` had lost the debt of 40 companies, or kept a value of years ago. The return goes from +15.5% to +13.9% a year, the Sharpe ratio from +0.78 to +0.71 against 1/N's +0.75, and the DSR from 0.887 to 0.853.
