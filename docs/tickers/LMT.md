---
ticker: LMT
written: 2026-12-10T15:00:00Z
quarter: 2026Q4
data_through: 2026-12-09
driver: ""
summary: >-
  The stock of Lockheed Martin, a large US company that the news covers as a defence firm. Our
  copy has daily bars from 1962, but the store records a share exchange in 1995 as a split, so
  the early history may be a different company, and most of the largest moves are from before
  1990. No strategy trades it alone; it is one of the S&P 100 members in the project's
  cross-section rules.
sources:
  - https://www.sec.gov/search-filings/edgar-application-programming-interfaces
  - https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://finance.yahoo.com/
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
---

## 1. What it is

`LMT` is the common stock of Lockheed Martin. It trades on the NYSE in US dollars (`registry/tickers/LMT.yaml`). Its SEC filer number (CIK) is 936468.

This report comes from an unattended run, which reads no outside page. So this section gives only what the repo's files and registered datasets show. It does not describe the company's products, customers or contracts.

- **Size.** The last 10-Q in `sec-xbrl` gives 231,004,640 shares on 2026-10-19. At the close of $621.81 on 2026-12-09, that count is worth about $143.6 billion.
- **Business, as filed (`sec-xbrl`).** Revenue was $75.05 billion in 2025, against $71.04 billion in 2024 and $67.57 billion in 2023. Operating income was $7.73 billion in 2025, and net income $5.02 billion. Diluted earnings per share were $21.49 in 2025, $22.31 in 2024 and $27.55 in 2023. Long-term debt has been about $20.5 billion in each quarter since September 2025. Shareholders' equity rose from $6.18 billion on 2025-09-28 to $10.06 billion on 2026-09-27.
- **What the news says.** [Which Emotions Does Each Stock Bring Out in the News?](../../papers/market-psychology/README.md) measures the words in GDELT's news on 132 S&P 100 stocks from 2023. `LMT` has the most anger words of all of them: 9.42 words per 1,000, 2.7 times the mean, "through military conflict reporting". The same paper calls General Dynamics (`GD`) a defence firm.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 1.27 million shares, or $699 million. The registry gives a quoted spread of 2.38 basis points, from the SEC's spread and depth data since 2013. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $621.81 a share, $0.005 is about 0.08 basis points. The model's default borrow fee is 0.20% a year.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE). The store's last dividend is $3.60 a share, ex on 2026-12-01. Four of them are $14.40 a year, about 2.3% at $621.81.

## 2. Who runs it

Not yet researched, see #2434. The next renewal of this report fills in this section.

## 3. The data

The price source is `yahoo-finance`, symbol `LMT`: 16,343 daily bars from 1962-01-02 to 2026-12-09. Four more datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, splits and dividends | No quotes, and no delisted companies |
| `sec-edgar` | Events from filings, such as earnings releases (8-K Item 2.02) | For `LMT`, our copy has five events, and one earnings release |
| `sec-xbrl` | Fundamentals as filed, with each restatement | Starts in 2007, and a quarter that a 10-K reports is often missing |
| `index-history` | S&P 100 membership | Starts in December 2008, and can lag the index by weeks |
| `sec-insiders` | Daily sums of insider trades on Form 4 | Drops each insider's own history |

- **Gaps:** none is longer than 7 days. The longest is from 2001-09-10 to 2001-09-17, when the US exchanges closed after the attacks of 11 September.
- **The store records a share exchange as a split.** It has three splits: 3 for 1 on 1983-09-09, 1.63 on 1995-03-16, and 2 for 1 on 1999-01-04. A factor of 1.63 is not a split ratio. It looks like the number of new shares that each old share was exchanged for when two companies combined. The volume on 1994-08-30 was 5.03 million shares, against 0.41 million the day before, and the price rose 16.29% that day. This report read no source for either date. If the factor is an exchange, the bars before 1995-03-16 are one of the old companies, not the combined one. The store also divides each price before that date by 1.63. Read every number in section 4 that reaches back before 1995 with that in mind.
- **Dividends:** the store has 202, from 1962-02-13. Since 2024 the ex-dates fall on the first trading day of March, June, September and December. The amount went up each December: $3.30 to $3.45 on 2025-12-01, and $3.45 to $3.60 on 2026-12-01.
- **Earnings events:** `sec-edgar` has only five events for the CIK. The first two are an 8-K Item 2.01 (an acquisition or a sale of assets) on 2016-08-22 and a Form 15-12B on 2017-05-01. Next is an 8-K Item 2.02 on 2026-10-22. The last two are events named "name change", on 2026-10-27 and 2026-12-08. This report did not find what the two name changes are. So a rule that trades on results dates has one date for `LMT` in our copy.
- **Fundamentals:** `sec-xbrl` has 82 quarterly diluted EPS values from 2008-06-29. The fourth quarter, which the 10-K reports, is missing in recent years: for example, no quarter ends on 2025-12-31. The quarter to 2025-06-29 has diluted EPS of $1.46, against $6.95 in the next quarter. A rule that reads EPS growth will see that quarter as a large fall and then a large rise. This report did not read the 10-Q that explains it.
- **Index membership:** `index-history` shows `LMT` out of the S&P 100 on its first page (2008-12-02), and in it from the next change it records (2009-05-17) to now.
- **Insiders:** `sec-insiders` has 344 days with Form 4 filings, from 2006-01-04 to 2026-12-08. Only 14 days have open-market buys. Six of them, from 2022-04-25 to 2023-07-19, are about $250,000 each, about three months apart. 120 days have sales.
- **Survivorship:** `LMT` is in the registry because it is an S&P 100 member. Members that were bought or failed are often missing.

**What our copy cannot show, and better sources:**

- **Earlier results dates** (SEC EDGAR full-text search or the company's releases, free, high): our `sec-edgar` copy has one Item 2.02 event for `LMT`. The project's earnings rules need the others.
- **The history of the 1995 exchange** (the 8-K and S-4 filings on EDGAR, free, medium): they would show what the bars before 1995-03-16 are. They would also show if the factor of 1.63 is right.
- **US defence budgets and contract awards** (USAspending.gov and the Department of Defense's contract notices, free, medium): they would show what drives the company's revenue.
- **A geopolitical risk index** (Caldara and Iacoviello, free, medium): a monthly news-based index that a rule on defence stocks could read. The registry has none.
- **Analysts' consensus** (paid, medium): the project's earnings surprise is a proxy from past earnings.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py LMT` through 2026-12-09. They describe the past and test nothing. Many of them reach back to 1962, past the exchange of 1995 (section 3).

- **Return and risk:** the stock returned 10.75% a year, at a volatility of 34.69%. Its Sharpe ratio over bills was 0.34 ± 0.12.
- **Largest loss:** 95.23%, from 1967-07-18 to 1973-12-28. The recovery took 3,169 days from that low. This is before the exchange of 1995, so it is a loss of the company that the series held then.
- **Shape:** the skew is 0.72 and the kurtosis 15.07, against 3 for a normal distribution. The tail exponents are 2.60 ± 0.09 for losses and 2.20 ± 0.08 for gains. The gain tail is the heavier, which is uncommon for a stock.
- **Autocorrelation:** returns show little at lags 1, 5 and 21 (0.041, 0.011 and 0.000, standard error 0.008). The value at lag 1 is about five standard errors from zero, but it is small. Absolute returns show much more (0.262, 0.208 and 0.147), so volatility clusters strongly.
- **Calendar:** Friday has the highest daily mean (+0.152% ± 0.037%) and Monday the lowest (−0.003% ± 0.042%). January has the highest monthly mean (+0.163% ± 0.064%) and October the lowest (−0.100% ± 0.064%). These are the extremes of 17 means, so some large values are expected by chance.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The daily mean was +0.111% ± 0.026% in condition 1, +0.068% ± 0.028% in condition 2, −0.003% ± 0.055% in condition 3 and +0.050% ± 0.043% in condition 4. The daily standard deviation rose from 1.384% to 1.922%.
- **Benchmarks:** the correlation with SPY is 0.388, with a beta of 0.54 ± 0.03. With AGG it is −0.043, with GLD 0.036 and with BTC-USD 0.065. A beta near one half makes `LMT` one of the less market-bound stocks in the S&P 100 universe.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best days of the series. SPY's bars start in 1993, so most rows have no SPY move. "Not checked" means that this report read no source for that day.

| Date | LMT | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 1987-10-19 | −24.93% | no data | The crash of October 1987 (`docs/literature/quantitative-trading.md`) |
| 1973-12-04 | −20.59% | no data | Not checked |
| 1976-03-09 | −16.84% | no data | Not checked |
| 1971-02-04 | −16.22% | no data | Not checked |
| 1973-05-18 | −14.81% | no data | Not checked |
| 1978-10-24 | −14.77% | no data | Not checked |
| 1975-08-04 | −13.95% | no data | Not checked |
| 1999-06-09 | −13.76% | −0.09% | Not checked |
| 1980-02-27 | −13.64% | no data | Not checked |
| 1999-10-29 | −12.81% | +1.81% | Not checked |
| 1975-05-23 | +26.76% | no data | Not checked |
| 1974-01-24 | +23.53% | no data | Not checked |
| 1973-12-06 | +22.22% | no data | Not checked |
| 1975-03-12 | +19.15% | no data | Not checked |
| 1981-12-08 | +19.03% | no data | Not checked |
| 1978-10-30 | +17.27% | no data | Not checked |
| 1970-09-11 | +17.05% | no data | Not checked |
| 1986-11-14 | +16.93% | no data | Not checked |
| 1970-06-01 | +16.67% | no data | Not checked |
| 1994-08-30 | +16.29% | +0.26% | Volume of 5.03 million shares, 12 times the day before (section 3) |

Eighteen of the twenty days are before 1990, and fourteen are from 1970 to 1978, the span of the largest loss. The losses on 2020-03-12 (−12.76%) and 2020-03-16 (−12.37%), in the Covid crash, are the largest since 1999. Both were close to SPY's (−9.57% and −10.94%).

**Recent results.** The table gives the sessions near each 10-Q or 10-K that `sec-xbrl` records since mid-2025. Only the one on 2026-10-22 has an 8-K Item 2.02 in our copy. The other dates are the day before the filing's date in `sec-xbrl`, so they may not be the day of the release.

| Session | LMT | SPY | Quarter's diluted EPS (`sec-xbrl`) |
| --- | ---: | ---: | ---: |
| 2025-07-22 | −10.81% | +0.01% | $1.46 (to 2025-06-29) |
| 2025-10-21 | −3.24% | −0.00% | $6.95 (to 2025-09-28) |
| 2026-01-29 | +4.23% | −0.20% | year 2025: $21.49 |
| 2026-04-23 | −4.62% | −0.39% | $6.44 (to 2026-03-29) |
| 2026-07-23 | +10.54% | −1.23% | $7.94 (to 2026-06-28) |
| 2026-10-22 | +6.96% | −1.18% | $7.97 (to 2026-09-27) |

Most of these moves were much larger than SPY's on the same day, so they were about the company and not the market.

**Recent years.** The total return was +31.8% in 2017, −16.3% in 2018, +52.5% in 2019, −6.5% in 2020 and +3.2% in 2021. It was +40.5% in 2022, −4.3% in 2023, +10.0% in 2024 and +2.5% in 2025. In 2026 it was +31.7% through 2026-12-09. The low of the last 252 bars was $466.89 on 2025-12-09. The high was $676.70 on 2026-03-02.

**Peers.** From 2010, the daily returns of `LMT` correlate at 0.66 with `GD`, 0.56 with `RTX` and 0.40 with `BA`, against 0.46 with SPY. `GD` and `RTX` correlate more with SPY (0.64 and 0.63) than `LMT` does.

## 5. What drives it

This unattended run read no outside source on the company. So the drivers below are what the project's own data show, and each is a question for a later report, not a finding.

1. **Its own results.** The results sessions in section 4 moved the stock by 3% to 11%, in either direction, on days when SPY moved little. The quarter to 2025-06-29, with diluted EPS of $1.46, came before the largest fall of the six.
2. **Low exposure to the market.** The beta to SPY is 0.54, and the correlation 0.39. The calmest market condition had the highest mean, but the stock did not fall on average in the most turbulent one.
3. **News of conflict.** The market-psychology paper finds that `LMT`'s news has the most anger words in the S&P 100, from war reporting. That paper's emotion jumps did not predict returns, and fear and sadness jumps followed falls rather than led them.
4. **Its peers.** `GD`, `RTX` and `BA` share part of its daily moves (section 4). A common factor such as defence budgets may move them, but our data can't show it.
5. **Cash returned to holders.** The dividend went up each December in our copy, and the share count fell from 231.4 million on 2025-10-16 to 230.1 million on 2026-01-26. It rose a little after that, to 231.0 million.

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it. Our copy has one results date for `LMT`.
- [Simple pairs trading](../literature/simple-pairs-trading.md) and [Pairs trading](../literature/pairs-trading.md): pairs matched within an industry earn more. `LMT` and `GD` correlate at 0.66.
- [Betting against beta](../literature/betting-against-beta.md): stocks with low beta earn more than the CAPM says. `LMT`'s beta is 0.54.
- [When are contrarian profits due to overreaction?](../literature/contrarian-profits-overreaction.md): one stock's weekly return can predict another's, a lead-lag pattern that bears on peers such as `GD` and `RTX`.

Papers with open issues and no review yet:

- **#2320:** Cohen and Frazzini (2008) report that prices are slow to include news about a firm's economic links. A defence company's results carry news about its peers and suppliers.
- **#2056:** Hong, Torous and Valkanov (2007) on industries that lead the stock market.
- **#2565:** Caldara and Iacoviello (2022), a monthly index of geopolitical risk built from news articles.

## 6. What the project knows

35 strategies have `LMT` in their universe. None trades it alone, so no verdict below is about `LMT` itself. The table gives their net results in `backtests/`, against equal weights in the same universe (1/N) where the record has them.

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009 | 22.3% | 0.99 | 0.74 | paper trade |
| `gross-profitability-sp100` | 2010 | 14.0% | 0.76 | 0.71 | candidate |
| `sp100-attention` | 2016 | 16.0% | 0.72 | 0.68 | candidate |
| `pead-sp100-sue` | 2011 | 13.1% | 0.65 | 0.79 | candidate |
| `asset-growth-sp100` | 2010 | 13.1% | 0.64 | 0.71 | candidate |
| `insider-open-market-buyers` | 2008 | 12.8% | 0.63 | 0.76 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.7% | 0.60 | 0.74 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.7% | 0.46 | 0.69 | candidate |
| `graham-defensive-eight` | 2016 | 17.4% | 0.73 | 0.67 | **rejected** |
| `graham-defensive-count` | 2016 | 15.1% | 0.68 | 0.67 | **rejected** |
| `graham-record-yield-momentum` | 2016 | 11.0% | 0.55 | 0.67 | **rejected** |
| `insider-net-buyers` | 2008 | 9.2% | 0.42 | 0.76 | **rejected** |
| `har-news-vol-managed-open` | 2024 | 8.2% | 0.41 | none | **rejected** |
| `har-vol-managed-open` | 2024 | 8.1% | 0.40 | none | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.21 | 0.76 | **rejected** |
| `pead-sp100-next-announcement` | 2011 | 1.0% | 0.09 | 0.78 | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.04 | 0.67 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.9% | −0.33 | none | **rejected** |
| `lazy-prices-sp100` | 2009 | −0.4% | −0.35 | 0.75 | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.0% | −3.59 | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |

- **Above 1/N:** `accruals-sp100`, `gross-profitability-sp100` and `sp100-attention` have higher net Sharpe ratios than 1/N in their universe. The other candidates trail it.
- **Rules that trade on results dates:** `pead-sp100-sue` and `pead-sp100-next-announcement` need results dates. For `LMT`, our `sec-edgar` copy has one (section 3).
- **Rules that read fundamentals:** the Graham, Piotroski, accruals, asset-growth and EPV strategies read `sec-xbrl`. Its missing fourth quarters, and the quarter to 2025-06-29, change what they read for `LMT`. Their records do not show if that changed what they held.
- **The emotion strategies:** the other 14 are `emotion-<name>-jump-5d` and `emotion-<name>-jump-21d`, for anger, anticipation, disgust, fear, joy, sadness and surprise. They trade jumps in the emotion of a stock's news, from 2023. All are **rejected**, with net Sharpe ratios from −2.25 to +0.68. Each one scores a stock against its own trailing 60 days, so `LMT`'s high level of anger does not by itself make it a holding.

**Portfolios.** Two hold one of these strategies. `equities-quarterly-invvol` holds `graham-defensive` and is a candidate. `equities-daily-four-rules-hrp` holds `pead-sp100-sue` and is **rejected**.

**Earlier draws.** No earlier draw names `LMT`. `draw-1210145558`, this one, is its first research draw. Its peers `GD`, `RTX` and `BA` are in the registry and have no report.

## 7. This quarter

Events from 2026-12-10 to the end of 2027Q1 (2027-03-31) that the project's data show or suggest. This run read no announcement, so no source backs a date below.

- **The March dividend:** since 2024, the ex-dates fall on the first trading day of March, June, September and December. If that holds, the next one is about 2027-03-01, at $3.60 if the amount does not change. The store's next bar would show it.
- **Results for 2026:** last year, `sec-xbrl` records the 10-K for 2025 as known on 2026-01-30, and the stock moved +4.23% on 2026-01-29. So results for 2026 may come in late January 2027. This report found no announced date.
- **The name changes:** `sec-edgar` records "name change" events on 2026-10-27 and 2026-12-08. This report did not find what they are. A later report should read the filings.
- **Index membership:** `index-history` shows no change for `LMT` since 2009.

**Company risk.** This report read no filing text, so it can't say if a split, merger, spin-off or legal case is pending.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`.

- **Follow a defence firm's results into its peers.** Take the session of an 8-K Item 2.02 from `LMT`, `GD` or `RTX`. If the reporting stock beats SPY by more than 5%, hold the other two long for the next 21 sessions. If it trails SPY by more than 5%, hold them short. Otherwise hold bills. A defence firm's results may carry news about budgets and programmes that its peers take weeks to price. Source: Cohen and Frazzini (2008, #2320), and the results sessions in section 4. Their links run from customers to suppliers, and this rule uses peers, so it is an extension and not a replication. It needs results dates that our `sec-edgar` copy lacks for `LMT` (section 3). Refuted if the peers' mean excess return over SPY in the 21 sessions is not positive after costs, or if it has the other sign. `data_through: 2026-12-09`.
- **Trade the spread of `LMT` and `GD`.** Over each 12 months, scale the two total-return series to start at 1. In the next 6 months, open a position when the spread moves more than two standard deviations from its formation mean. Go long the cheaper and short the dearer. Close it when the spread crosses zero. Source: [Simple pairs trading](../literature/simple-pairs-trading.md), and the correlation of 0.66 since 2010 in section 4. One pair is too few, so the test should add `RTX` and the other S&P 100 pairs within an industry. Refuted if the net return a year does not beat bills after costs and borrow fees, or if it fails StepM. `data_through: 2026-12-09`.
- **Hold defence stocks when geopolitical risk rises.** Each month, compare the Caldara and Iacoviello index with its trailing 12-month mean. When it is above the mean, hold `LMT`, `GD` and `RTX` in equal weights. Otherwise hold SPY. A rise in the risk of war may raise expected defence spending before the budgets show it. Source: #2565, and the anger finding of the [market-psychology paper](../../papers/market-psychology/README.md). It needs the index registered as a dataset first. The paper's own result warns against it: emotion jumps in the news followed price moves rather than led them. Refuted if the net Sharpe ratio does not beat SPY's over the same months. Also refuted if the three stocks' mean excess return is not higher in the months of high risk. `data_through: 2026-12-09`.
