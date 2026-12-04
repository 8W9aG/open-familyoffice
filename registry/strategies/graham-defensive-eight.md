# Count all eight of Graham's defensive tests, with his price-to-book test, on the S&P 100

Draw `draw-1204165347`: a revise draw for a quarterly strategy in the equities market, of `graham-defensive`. This thesis was written before any test. It is a new trial in that unit's family (`family: graham-defensive`), the third after `graham-defensive` and `graham-defensive-count`.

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
