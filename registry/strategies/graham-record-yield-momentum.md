# Graham's earnings and dividend record, ranked by dividend yield and momentum, on the S&P 100

Draw `draw-1208232331`: a revise draw for a quarterly strategy in the equities market, of `graham-defensive`. This thesis was written before any test. It is a new trial in that unit's family (`family: graham-defensive`), the fourth after `graham-defensive`, `graham-defensive-count` and `graham-defensive-eight`.

## In brief

- **Claim:** S&P 100 stocks with Graham's 10-year earnings and dividend record beat the universe when ranked by dividend yield and momentum.
- **Rule:** Each quarter, hold in equal shares the 20 members with the record that have the highest sum of yield and momentum percentiles.
- **Result:** Sharpe +0.57 against buy-and-hold's +0.94 from 2016 to 2026, with a drawdown of 38% against 36%; rejected.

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

## A data fix before the test

The first run finished on an incomplete dividend series. `sec-xbrl` read only the tag for dividends declared. KO, JNJ, IBM, HD, HON, EMR, NEE and SO tag only the dividends paid for a year, so they had no series and could not pass the record. I saw this in the log of the pulls, and deleted the run's record without reading its result. #2306 added the second tag and merged first. The rule and its parameters didn't change. The result below is the first one I read.

## The result

**Note, 2027-01-01 (#5136): rerun without the values that a company stopped filing, still rejected.** The rule input `filed` gives no value once a field is more than 456 days older than the company's newest balance sheet. COF, BLK, MDLZ, COST and DUK had a dividend with no newer value for years. The rule still counted it, and now it doesn't. At the same date, the Sharpe ratio is +0.571, against +0.635 before. The return a year is +10.0%, against +11.2%, and the largest fall is 37.9%, against 37.8%. The DSR is 0.725, against 0.768. The numbers below are from the earlier runs.

**Note, 2026-12-26 (#4333): rerun after a data fix, still rejected.** `MRK` has its annual EPS of 2007 and 2008 again, which Merck filed in 2010 under its new CIK. So the rule can hold `MRK` from 2017-04. At the same date, the Sharpe ratio is +0.587, against +0.585. The return a year is 10.36%, against 10.32%. The DSR is 0.716, against 0.713.

**Note, 2026-12-25 (#4329): rerun after a data fix, still rejected.** `MRK` read Schering-Plough's filings from before the merger of 2009-11-03, because the merged company kept that CIK. It now reads Old Merck's. At the same date, the Sharpe ratio is +0.585, against +0.587. The return a year is 10.32%, against 10.36%. The DSR is 0.713, against 0.716. The annual EPS of 2007 and 2008 drops out for now, so the rule can't hold `MRK` from 2017 to early 2019 (#4333).

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still rejected.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 1.5% of the starting capital, against 13.1% before. The Sharpe ratio is +0.55, against +0.50, and the return a year is 11.0%, against 10.2%. Buy-and-hold has a Sharpe ratio of +0.82. The DSR is 0.872 over 4 trials, against 0.849. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

`scripts/backtest.py graham-record-yield-momentum --family`, from 2016-04-04 to 2026-12-07 (2,686 periods): **`rejected`**. The deflated Sharpe ratio is 0.849 over the family's 4 trials, against the level of 0.95. StepM and the excess after costs and tax failed too.

| | a year | Sharpe | max drawdown |
| --- | --- | --- | --- |
| graham-record-yield-momentum, net | +10.2% | +0.50 | −37.3% |
| 1/N of the universe | +12.4% | +0.61 | −38.2% |
| buy and hold of the universe | +20.0% | +0.82 | −34.1% |

- **The thesis is refuted on each of its tests.** The Sharpe ratio is below 1/N's, the mean excess over buy and hold is −0.042% a period after costs and tax, and the verdict is `rejected`. It also trailed SPY, by 0.017% a period.
- **After the source.** The whole run is after the sample end of Asness, Moskowitz and Pedersen (July 2011). The `after the source` check gives a Sharpe ratio of +0.64 against the benchmark's +0.93.
- **Costs aren't the cause.** They took 7% of the Sharpe ratio before costs, against 80% for the monthly momentum book.
- **The book had the tilts it asked for, and they didn't pay.** In the five-factor fit with momentum, the loading is +0.27 on value and +0.13 on momentum. The alpha is −3.4% a year, with a standard error of 2.6%.

**Where the return went.** I computed the rule's choice at the start of each of the 43 quarters, and its return to the next one, with dividends and before costs and tax. Each group has equal weights:

| Group | Stocks | a year |
| --- | --- | --- |
| Every S&P 100 member with a price | 96 to 101 | +14.3% |
| Members with the record | 1 to 56 | +12.8% |
| The 20 best of those, the book | 1 to 20 | +10.7% |

- The record cost 0.39% a quarter against the members (t = −0.88). It shut out the companies that pay no dividend, as the thesis warned.
- The ranking cost another 0.48% a quarter against the stocks with the record (t = −1.19). So the two signals did not repay the filter. Neither t-statistic is far from 0, so this is no evidence that the signals are harmful either.
- The stocks held most often were SO, JPM, PM, USB and DUK: utilities, banks and tobacco.
- I looked at these groups after the result. They explain it, and they aren't a rule to trade.

**The first year isn't the rule's book.** XBRL starts in about 2009, so few companies had 10 filed values in 2016. The book held 1 stock at the first two rebalances, then 2, then 3. It held 20 from April 2017. The thesis expected a diversified book throughout, so the first four quarters say little about it.

**The family.** The three earlier units were rerun with `--family`, on the fuller dividend series and with 4 trials each. All stay `rejected`. `graham-defensive` now holds stocks 16% of the time, up from 2%, and its Sharpe ratio is +0.26.

**The look-ahead in the earlier units is real (#2311).** On 2021-04-05, `graham-defensive-eight` reads a P/E of 2.3 for NVDA, because the close is already divided by 40 for splits in 2021 and 2024. The real figure was about 92. This unit has no such ratio, so part of its gap to the two count units may be their look-ahead. I have not measured that part. **Measured, 2026-12-09:** after the fix, the two count units gain a little: `graham-defensive-count` gives a Sharpe ratio of +0.68 and `graham-defensive-eight` +0.73. So the look-ahead was not the cause of their gap to this unit. Its own rerun gives the same returns, and a DSR of 0.711, as its family's trials changed.

## What it did without

- Fundamentals from before 2009, which would fill the book in 2016 and start the test earlier.
- Some payers have no annual dividend per share under either tag, such as GD, C and DHR. They can't pass the record. XOM now files under a new CIK with no annual value yet, so it can't either.
- Graham asks for 20 years of dividends. The rule reads 10 filed values.
- Four or more members have no prices at the start, so a little survivorship bias remains (#830).

## Literature issues

None opened. Both sources are already reviewed, in `docs/literature/value-momentum-everywhere.md` and `docs/literature/intelligent-investor.md`.
