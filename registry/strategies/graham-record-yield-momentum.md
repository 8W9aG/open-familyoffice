# Graham's earnings and dividend record, ranked by dividend yield and momentum, on the S&P 100

Draw `draw-1208232331`: a revise draw for a quarterly strategy in the equities market, of `graham-defensive`. This thesis was written before any test. It is a new trial in that unit's family (`family: graham-defensive`), the fourth after `graham-defensive`, `graham-defensive-count` and `graham-defensive-eight`.

## What failed before

- `graham-defensive` held only the members that passed all seven of its tests. Almost none did, so it held cash about 98% of the time.
- `graham-defensive-count` and `graham-defensive-eight` held the ten members that passed the most tests. They were in the market all the time, but their Sharpe ratios were below 1/N's. Both write-ups give the same cause: a book chosen on cheapness alone lagged from 2016, while the dear companies kept rising.
- All three divide a price by EPS as filed. Yahoo's close is adjusted for every split up to the day of the pull, and the EPS in a filing isn't adjusted for a later split. So before a later split, the price is too low against the EPS, and the stock looks cheaper than it was. Companies split after their price has risen, so this can favour future winners. It is a look-ahead in the P/E test, the P/B test and the tie-break. None of the three write-ups names it. How much it changed their results isn't known.

## The claim

Take the S&P 100 members with an unbroken record: earnings in each of the last 10 years, and a dividend in each. Rank them by the sum of two percentiles, the trailing dividend yield and the 12-month momentum with the last month skipped. Hold the best 20, in equal shares, and rebalance each quarter. This book has a Sharpe ratio above that of 1/N of the universe, and a mean return above 1/N's after costs and tax.

## The mechanism

- **The record is Graham's filter for safety.** A company that earned and paid in each of 10 years is unlikely to be a value trap, which is the main risk of a high yield.
- **Value and momentum fail at different times.** Asness, Moskowitz and Pedersen find a correlation of −0.65 between the two in US stocks. The Sharpe ratio is 0.26 for value, 0.45 for momentum and 0.86 for the half-and-half combination, before costs. The earlier units held the value leg alone, in a decade that was bad for it. A stock that is cheap and already rising isn't a stock that the market is still marking down.
- **Who loses.** Investors who sell steady payers to buy growth stories leave the yield too high. Investors who react slowly to better news leave the momentum.
- **Twenty stocks, not ten.** Graham asks the defensive investor for adequate diversification. The ten-stock momentum book, `sp100-momentum-12-1`, lost to its own volatility.

## The sources

- Asness, Moskowitz and Pedersen (2013), "Value and Momentum Everywhere", *Journal of Finance* 68(3), reviewed in `docs/literature/value-momentum-everywhere.md`. This is the main source, for the combination and for the momentum signal. Its data end in July 2011, and it was published in June 2013. The whole backtest is after its sample end.
- Graham, *The Intelligent Investor*, 4th revised edition (1973), Chapter 14, reviewed in `docs/literature/intelligent-investor.md`. It gives the two record tests: "Some earnings for the common stock in each of the past ten years", and "Uninterrupted payments for at least the past 20 years".
- The differences from the main source: its value measure is book to market, and this one is the dividend yield. Its portfolios are long and short, and rebalanced each month. This one is long only, and rebalanced each quarter. So its Sharpe ratios aren't a forecast of this unit's.

**What I knew before the test.** I read the results of the family's three units and of `sp100-momentum-12-1`, over much the same years. In the latter, momentum beat the equal-weighted S&P 100 by 3.4% a year before costs, with t = 0.87. So the choice of momentum as the second leg isn't blind to this sample, and the DSR counts only the family's trials.

## The exact rule

- Universe: the tickers of `graham-defensive`. A ticker can be held only while it is a member of the S&P 100 as known then.
- The record, on XBRL filings as filed by then:
  1. Diluted EPS above 0 in each of the last 10 filed values.
  2. Dividends per share above 0 in each of the last 10 filed values.
- Yield: the 252-bar return of the price with dividends reinvested, less the 252-bar return of the price. Both read the same close, so a later split changes neither. This is the dividends of the last year over the price a year ago, with a small part for reinvestment.
- Momentum: the 231-bar return of the price, 21 bars back.
- The score is the yield's percentile plus the momentum's percentile. Each percentile is across every ticker of the universe with a value, not only across the members with the record.
- Hold the 20 highest scores, long, in equal shares. When fewer than 20 pass, hold those that pass, in equal shares. Rebalance each quarter.
- Both tests of the record read only a sign, which a split doesn't change. No input divides a price by a per-share value from a filing.
- Parameters, fixed before the test: `years: 10`, `year: 252`, `lookback: 231`, `skip: 21`, `holdings: 20`. I run one set only.

## The result expected, and what refutes it

Expected: a book in the market all the time, with a lower volatility than 1/N, a Sharpe ratio above 1/N's, and a smaller cost than the monthly momentum book's.

Refuted: a Sharpe ratio at or below 1/N's, a mean excess over the benchmark at or below 0 after costs and tax, or a verdict of `rejected`. The record shuts out the companies that pay no dividend, which led the market from 2016. If that filter costs more than the two signals earn, the book lags again, and the claim is refuted.
