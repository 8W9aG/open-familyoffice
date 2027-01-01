---
ticker: DD
written: 2026-12-10T06:56:11Z
quarter: 2026Q4
data_through: 2026-12-09
driver: ""
summary: >-
  The common stock of DuPont de Nemours, the company that DowDuPont became in June 2019. Our
  copy starts on 2019-06-03 and records a separation in November 2025 as a dividend of about
  58% of the price, and a reverse split in June 2026. `DD` left the S&P 100 in September
  2022, so the member-only strategies could hold it only from 2019 to 2022.
sources:
  - "Registry dataset alpha-vantage-prices, series DD@2019-06-03.. (daily bars, 2019-06-03 to 2026-12-09), and series DWDP and DD@..2017-08-31"
  - "Registry dataset sec-edgar, series 1666700 (8-K events, 2018-11-01 to 2026-11-03) and series spin-offs"
  - "Registry dataset sec-xbrl, series 1666700 (fundamentals as filed)"
  - "Registry dataset index-history, series sp100.DD, sp100.DWDP and sp100.DOW"
  - registry/README.md
  - registry/tickers/DD.yaml
  - registry/tickers/SPINCO-1755672.yaml
  - "backtests/*.json and backtests/portfolios/*.json for the units in section 6"
  - docs/literature/spinoff-returns.md
  - docs/literature/post-earnings-drift.md
  - docs/literature/event-studies.md
---

## 1. What it is

`DD` is the common stock of DuPont de Nemours, Inc. (SEC CIK 1666700). It trades on the NYSE in US dollars.

An unattended run wrote this report. It reads only the project's registered datasets, its `backtests/` records and `docs/literature/`. It fetched no web page. So it gives no fact about the business that the store cannot show, and it names no business that the company sold or spun off. Each statement that the store cannot back says so.

**One CIK, three tickers.** `registry/README.md` lists three tickers for the du Pont line: `DD.OLD` (E. I. du Pont, CIK 30554, to 2017-08-31), `DWDP` (DowDuPont) and `DD` (DuPont de Nemours from 2019-06-03). `DWDP` and `DD` share CIK 1666700 (`registry/tickers/DWDP.yaml`, `registry/tickers/DD.yaml`). The `sec-edgar` series for that CIK has a name change on 2019-05-31. The `DWDP` price series ends on that day, and the `DD` series starts on the next session.

**Changes to the company.** The `sec-edgar` series has five 8-K filings under Item 2.01, "completion of acquisition or disposition of assets": 2019-04-02, 2019-06-03, 2021-02-04, 2022-11-02 and 2025-11-03. The store does not say what each one bought or sold. Two of them show in the prices (section 3):

- **June 2019.** The registry has `SPINCO-1755672`, Corteva, Inc., with a distribution on 2019-06-01. Its Form 10 in the `sec-edgar` series `spin-offs` gives a ratio of one share for three and a record date of 2019-05-24. The store does not record Corteva's parent, so this report does not state that CIK 1666700 was the parent. The first `DD` bar, on the next session, has a distribution and a one-for-three split.
- **November 2025.** The first bar after the Item 2.01 filing of 2025-11-03 has a distribution of 58% of the price. The revenue that the company filed for 2024 went from $12,386 million in its first filing to $6,719 million in the filing of February 2026. So about half of the business left the company. The store does not name the business.

**Size.** The 10-Q for the quarter to 2026-09-30 gives 132,532,338 shares on 2026-10-30. At the close of $159.39 on 2026-12-09, that count is worth about $21.1 billion. Stockholders' equity was $13,573 million on 2026-09-30, so the price is about 1.6 times book value. Total assets were $20,809 million and cash $1,652 million.

**Results, as filed.** `sec-xbrl` gives revenue of $6,849 million for 2025, against $6,719 million for 2024 as restated. Diluted EPS was −$1.86 for 2025. Quarterly diluted EPS was $0.39, $1.05 and $0.91 for the first three quarters of 2026. Those quarters are after the reverse split of June 2026, so they are not on the same scale as the EPS of 2025 (section 3).

**Payouts.** These amounts are on the shares of the time, before the split of 2026. The store's dividends give $0.30 a quarter from 2019 to 2021 and $0.33 in 2022. They give $0.36 in 2023, $0.38 in 2024 and $0.41 in 2025. After the separation, the dividend was $0.20, which is $0.60 on the shares after the split. `sec-xbrl` gives $1.43 a share for 2025, which agrees: three payments of $0.41 and one of $0.20. Four payments of $0.60 are about 1.5% a year at $159.39. The store also has a second, unexplained payment each quarter from August 2026 (section 3).

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 1.19 million shares, or $169 million. The median daily range was 2.2% of the close. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum: about 0.3 basis points at $159. The registry gives `DD` a quoted spread of 9.13 basis points since 2013 (`registry/tickers/DD.yaml`). The model's default borrow fee is 0.20% a year.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE) (`open_familyoffice/withholding/`). This report did not check how the model taxes the two distributions in the `Dividends` field, which were not cash dividends.

## 2. Who runs it

Not yet researched, see #2434. The next renewal of this report fills in this section.

## 3. The data

The price source is `alpha-vantage-prices`, symbol `DD@2019-06-03..`: 1,892 daily bars from 2019-06-03 to 2026-12-09. The window keeps the bars of this company only, because the symbol `DD` named E. I. du Pont before 2017 (`registry/README.md`, #1352). The dataset's terms let the site show results derived from these prices, but not the prices.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `alpha-vantage-prices` | Daily bars, with dividends, splits and an adjusted close | Two corporate actions recorded as dividends, and an unexplained second dividend each quarter from August 2026 |
| `sec-edgar` | Events from filings, such as results (8-K Item 2.02) | Our copy for CIK 1666700 starts on 2018-11-01 |
| `sec-xbrl` | Fundamentals as filed, with each restatement | DowDuPont's figures before June 2019, and EPS on two share scales |
| `index-history` | S&P 100 membership | One series, `DD`, for two companies |
| `sec-insiders` | Daily sums of insider trades on Form 4 | This report did not read the series for CIK 1666700 |

- **Gaps:** the series has a bar on each session that `SPY` has, with no gap longer than 4 days. The longest is from 2019-08-30 to 2019-09-03, a weekend and Labor Day.
- **Two distributions recorded as dividends.** The store's `Dividends` field has $80.91 on 2019-06-03 and $142.50 on 2025-11-03, on the share scale after the split of 2026. On 2025-11-03 the close fell from $244.95 to $104.07 on that scale, but the adjusted close rose 0.7%. So the adjusted close treats the value that left the company as paid to the holder. The total return in the numbers block assumes that the holder kept it. A rule that reads the dividend yield from this field sees a yield of 58% in November 2025.
- **Two reverse splits.** The first bar has a split of 1/3. The store has a second split of 1/3 on 2026-06-24. `sec-xbrl` agrees: shares outstanding fell from 409.9 million on 2026-05-01 to 135.0 million on 2026-07-31. The closes, volumes and dividends before 2026-06-24 are on the scale after the split: a volume before it is the real volume divided by 3. The check for missed splits (`actions.suspect_splits`) has nothing to find, because the store records both.
- **An unexplained second dividend.** From August 2026, the store has two payments a quarter: $0.35 on 2026-08-28 and $0.60 on 2026-08-31, then $0.35 on 2026-11-27 and $0.60 on 2026-11-30. The adjusted close changes on all four days. Before August 2026, each quarter had one payment. This report could not check the $0.35 payments against a filing. If they are false, the total return of the last two quarters is about 0.5% too high.
- **EPS on two share scales.** The 10-Q of July 2026 restated the quarterly EPS of 2025 for the reverse split. The quarter to 2025-06-30 went from $0.14 to $0.42. The quarter to 2025-09-30 went from −$0.29 to −$0.88. A seasonal earnings surprise can compare EPS from filings before and after July 2026. Such a rule mixes the two scales unless it adjusts for the split.
- **Restatements for the businesses that left.** `sec-xbrl` has three values of revenue for 2020: $20,397 million, $14,338 million and $11,128 million, from three filings. It has two for 2023 and 2024 too. Each later value leaves out a business that the company sold or separated. A growth rate from the first-filed values compares different companies.
- **Two values of net income for 2025.** `sec-xbrl` has −$779 million, known on 2026-02-18, and +$88 million, known on 2026-04-11. This report did not find which filing gave the second value, or what it measures.
- **A field that changed its tag.** `long_term_debt` stopped at 2024-09-30, until #5132 added the tag that DuPont uses now. It was $3.09 billion at 2026-09-30.
- **DowDuPont's figures.** CIK 1666700 was DowDuPont from 2017 to 2019, so `sec-xbrl` values before June 2019 include the Dow and Corteva businesses.
- **Index membership.** `index-history` has one series, `DD`, for both `DD.OLD` and `DD`. It shows a member from its first page (2008-12-02) to 2017-09-05, which is E. I. du Pont. From 2019-06-05 it shows `DD` in, then out on 2019-06-11, in on 2019-06-25, out on 2019-06-27, and in from 2019-07-19 to 2022-09-19. These flips in June 2019 come from edits of the article that the dataset reads. This report did not check which revision is correct. `DWDP` is a member from 2017-09-05 to 2019-06-05. Because each ticker has prices only for its own company, the shared series lets no strategy hold the wrong company. But `DD.OLD` is a member for three sessions after its last bar on 2017-08-31.
- **The change of ticker in 2019.** The last `DWDP` bar is 2019-05-31 and the first `DD` bar is 2019-06-03, so the store has no return across that weekend for the one company. This report did not check what the harness does with a held `DWDP` position after its last bar.
- **Timing of results.** Of the 34 Item 2.02 filings in the span of the prices, 33 came before the open, from about 10:00 to 13:05 UTC. One, on 2021-02-01, came at 21:05 UTC, after the close. So the reaction to most results is in the bar of the same day.
- **Survivorship.** `DD` is in the registry because it is a former S&P 100 member on Alpha Vantage's prices (#1352). That dataset's survivorship is unknown.

**What our copy cannot show, and better sources:**

- **The terms of each separation** (SEC EDGAR filings, free, high): the business that left on each Item 2.01 date, and the ratio. A study of parents after a spin-off needs them.
- **Segment revenue and margin** (the company's 10-K, free, medium): `sec-xbrl` has company totals only, and those change with each sale.
- **Prices with a code for each distribution** (CRSP, paid, medium): with the code, a rule can tell a spin-off from a cash dividend.
- **Analysts' consensus** (paid, medium): the project's earnings surprise is a proxy from past earnings.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py DD` through 2026-12-09. They describe the past and test nothing.

- **Return and risk:** the stock returned 9.05% a year, at a volatility of 33.39%. Its Sharpe ratio over bills was 0.34 ± 0.36, so the 7.5 years cannot tell it from zero.
- **Largest loss:** 62.03%, from the first bar on 2019-06-03 to 2020-03-23. The recovery took 288 days from that low. The series starts on its peak, so the loss before the first bar is not in the record.
- **Shape:** the skew is −0.02 and the kurtosis 10.13, against 3 for a normal distribution. The tail exponents are 2.44 ± 0.25 for losses and 2.48 ± 0.25 for gains. Both tails are heavy, and about equally so.
- **Autocorrelation:** returns show −0.032 at lag 1, 0.048 at lag 5 and −0.020 at lag 21, with a standard error of 0.023. The value at lag 5 is about two standard errors from zero. With three lags read, one such value is not rare. Absolute returns show 0.258, 0.145 and 0.128, so volatility clusters.
- **Calendar:** Tuesday has the highest daily mean (+0.339% ± 0.115%), and Wednesday the lowest (−0.042% ± 0.112%). November has the highest monthly mean (+0.417% ± 0.184%), and June the lowest (−0.139% ± 0.140%). These are the extremes of 17 means, and with 7.5 years, each month has only seven or eight years of data.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. Conditions 1 and 2 cover 96% of the days, with daily means of +0.077% ± 0.092% and +0.106% ± 0.049%. Condition 3 has 28 days with a mean of −1.766% ± 0.883%, and condition 4 has 44 days with −0.597% ± 0.869%. The daily standard deviation rose from 1.78% to 5.76%.
- **Benchmarks:** the correlation with SPY is 0.660, with a beta of 1.12 ± 0.04. With AGG it is 0.085, with GLD 0.128 and with BTC-USD 0.213.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best days. The events happened at the same time as the moves. The report did not test that they caused them. "Results" means an 8-K Item 2.02 filing before the open of that day. "Not checked" means that the store has no event for that day.

| Date | DD | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2024-01-24 | −14.04% | +0.11% | Results: an Item 2.02 filing two weeks before the regular results of 2024-02-06 |
| 2020-03-09 | −13.21% | −7.81% | The market fall of March 2020 |
| 2025-04-04 | −12.75% | −5.85% | A market fall: SPY's worst two days of 2025 |
| 2020-03-18 | −10.97% | −5.06% | The market fall of March 2020 |
| 2025-04-03 | −9.93% | −4.93% | A market fall: SPY's worst two days of 2025 |
| 2020-03-23 | −9.56% | −2.56% | The low of the largest loss |
| 2020-03-12 | −9.22% | −9.57% | The market fall of March 2020 |
| 2020-01-30 | −8.62% | +0.32% | Results |
| 2023-11-01 | −8.18% | +1.07% | Results |
| 2021-02-01 | −7.94% | +1.66% | Not checked. An Item 2.02 filing came after that day's close. |
| 2020-03-24 | +14.05% | +9.06% | A market rally |
| 2025-04-09 | +12.37% | +10.50% | A market rally |
| 2020-03-13 | +11.48% | +8.55% | A market rally |
| 2020-04-06 | +11.04% | +6.72% | A market rally |
| 2025-11-04 | +8.85% | −1.19% | The session after the Item 2.01 filing and the distribution of 2025-11-03 |
| 2021-11-02 | +8.79% | +0.40% | Results |
| 2026-11-03 | +8.61% | +0.30% | Results |
| 2020-03-10 | +8.45% | +5.17% | A market rally |
| 2026-05-05 | +8.43% | +0.80% | Results |
| 2020-03-26 | +8.19% | +5.84% | A market rally |

Six of the 20 largest moves came on a results day, and none of the six came with a large move in SPY. Over the 34 results days, the mean absolute return was 4.51%, against 1.39% on the other 1,857 days. This describes the past, and it is not a test. Most of the other large moves came with large moves in SPY.

The return was −14.9% from the first bar to the end of 2019. The calendar returns were +13.3% in 2020, +15.4% in 2021, −13.4% in 2022 and +14.3% in 2023. They were +1.0% in 2024, +27.6% in 2025 and +35.0% in 2026 through 2026-12-09. These include the two distributions as paid. The high close of the last 252 bars was $160.72 on 2026-12-04, and the low was $120.60 on 2025-12-31.

## 5. What drives it

This run read no filing text and no outside source. So this section gives the drivers that the store shows, and it does not describe the company's markets.

1. **Changes to the company.** Five Item 2.01 filings in seven years, and two distributions that the price series shows, changed what one `DD` share holds. After November 2025, the revenue was about half of what it was before. So the stock's history before a separation is partly the history of businesses that it no longer holds. The return of 2025 includes the value that left on 2025-11-03.
2. **Results.** Results days moved the stock about three times as much as other days (section 4). The largest single fall, on 2024-01-24, came on a results filing outside the usual calendar.
3. **The market.** The beta to SPY is 1.12, and the worst and best days of 2020 and 2025 were market days. In the store's turbulent conditions 3 and 4, the daily standard deviation was three times the calm one.
4. **Earnings and their scale.** EPS swung from −$1.86 for 2025 to a positive EPS in each quarter of 2026. The reverse split of June 2026 multiplies each EPS by three, so a reader of `sec-xbrl` must adjust before a comparison.
5. **Cash returned to holders.** The dividend rose each year from 2022 to 2025, then fell with the separation. The share count fell from 459.1 million on 2023-07-31 to 417.6 million on 2024-02-13, and from 419.0 million on 2025-11-04 to 408.9 million on 2026-02-12. So the company bought back shares in those periods. This report did not read the filings that would show the buybacks.

**Literature.** Reviews that the project has:

- [Restructuring through Spinoffs](../literature/spinoff-returns.md): Cusatis, Miles and Woolridge (1993) report positive matched-firm returns for parents as well as for spun-off firms, for up to three years. `DD`'s company was the parent of at least one spin-off in the store.
- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it.
- [Event studies](../literature/event-studies.md): the method to measure a return around a dated event, such as the results days in section 4.

Papers with open issues and no review yet:

- **#2197:** Desai and Jain (1999), on firm performance and focus after spin-offs.
- **#2196:** Abarbanell, Bushee and Raedy (2003), on the selling of spun-off shares by institutions after a spin-off.
- **#1365:** Frazzini and Lamont (2007), on the higher returns of stocks in the months when they announce results.
- **#1366:** Petajisto (2011), on the price effects when a stock joins or leaves an index.

## 6. What the project knows

Fifteen strategies have `DD` in their universe. None trades it alone, so no verdict below is about `DD` itself. All of them hold a stock only while it is an S&P 100 member as known then. `index-history` shows `DD` as a member from 2019-06-05 to 2022-09-19, with the gaps in section 3. So each strategy could hold `DD` only in those three years. This report did not check which of them held it.

The table gives the net results in `backtests/`, against equal weights in the same universe (1/N) where the record has them.

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009 | 22.3% | 0.99 | 0.74 | paper trade |
| `gross-profitability-sp100` | 2010 | 14.0% | 0.76 | 0.71 | candidate |
| `pead-sp100-sue` | 2011 | 13.1% | 0.65 | 0.79 | candidate |
| `asset-growth-sp100` | 2010 | 13.1% | 0.64 | 0.71 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.7% | 0.60 | 0.74 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.7% | 0.46 | 0.69 | candidate |
| `graham-defensive-eight` | 2016 | 17.4% | 0.73 | 0.67 | **rejected** |
| `graham-defensive-count` | 2016 | 15.1% | 0.68 | 0.67 | **rejected** |
| `graham-record-yield-momentum` | 2016 | 11.0% | 0.55 | 0.67 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.21 | 0.76 | **rejected** |
| `pead-sp100-next-announcement` | 2011 | 1.0% | 0.09 | 0.78 | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.04 | 0.67 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.9% | −0.33 | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.0% | −3.59 | none | **rejected** |

- **Data faults that touch these strategies.** The rules that read `sec-xbrl` see DowDuPont's figures for 2019 and the restated revenue of later filings (section 3). `graham-defensive` and its family read the dividend record. This report did not check whether they read the `Dividends` field of the prices, which has the two distributions. `DD` left the index before the reverse split of 2026, so no strategy that holds only members mixes its two EPS scales.

**Portfolios.** Two hold one of these strategies. `equities-quarterly-invvol` holds `graham-defensive` and is a candidate. `equities-daily-four-rules-hrp` holds `pead-sp100-sue` and is **rejected**.

**Earlier draws.** No earlier draw names `DD`, `DD.OLD` or `DWDP`. `draw-1210065202`, this one, is the first research draw on `DD`.

## 7. This quarter

Known events from 2026-12-10 to the end of 2027Q1 (2027-03-31). This run read no announcement, so each date below is a pattern of the store's past dates, not a date that the company set.

- **Results for the fourth quarter of 2026:** the last three results for a fourth quarter came on 2024-02-06, 2025-02-11 and 2026-02-10, each before the open. So the next ones will probably come in early or mid February 2027.
- **Dividends:** in the last two years, the first ex-date of each year was in late February or early March (2025-03-03, 2026-03-02). The others were in mid or late May, late August and late November. So the next ex-date will probably be in late February or early March 2027. Whether the second payment of $0.35 comes again is a test of whether it is real (section 3).
- **Index:** `DD` is not an S&P 100 member as `index-history` knows it, so no strategy that holds only members can buy it this quarter.

**Company risk.** The store shows no announced split, merger or spin-off after the Item 2.01 filing of 2025-11-03. Since 2019, the company filed under Item 2.01 about once every 18 months. So a reader should check the 8-K filings before each use of the series. This report read no filing text, so it does not know the company's legal cases or debt terms.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`. One company gives too few events to test, so each idea uses many stocks.

- **Hold the parent after a large spin-off.** Hold each S&P 500 or S&P 100 parent for 12 months from the first session after a spin-off's distribution date, in equal shares, against SPY. Keep only spin-offs whose `relative size` in the `sec-edgar` series `spin-offs` is at least 0.3, because a large separation changes the parent most. Source: Cusatis, Miles and Woolridge (1993, [review](../literature/spinoff-returns.md)), whose parents earned 12.5% more than matched firms in 12 months, and #2197. The project's spin-off strategies hold the spun-off firm only. Refuted if the mean excess return over SPY is not positive after costs and tax, or if it fails StepM. The store has a `parent` field for few spin-offs, so the test needs that field filled first. `data_through: 2026-12-09`.
- **Sell after a results filing outside the calendar.** An S&P 100 member can file an 8-K Item 2.02 more than 21 sessions from its usual results date. When the stock falls on that day, hold it short for 21 sessions against the 1/N of the members. The `DD` fall of 2024-01-24 came on such a filing, and the drift after a surprise can last weeks. Source: the post-earnings drift review ([post-earnings drift](../literature/post-earnings-drift.md)) and the `DD` event of section 4, which is the project's own observation. Refuted if the mean return of the short is not positive after costs and borrow fees, with the events of one day counted as one. `data_through: 2026-12-09`.
- **Hold S&P 100 members in the month of their results.** Each month, hold in equal shares the members whose Item 2.02 filing a year before fell in the next month. Section 4 shows that results days move `DD` much more than other days. Frazzini and Lamont (2007, #1365) report that stocks also earn more in those months. Refuted if it does not beat 1/N of the members after costs and tax, or if it fails StepM. `data_through: 2026-12-09`.
