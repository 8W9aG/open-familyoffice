---
ticker: ABBV
written: 2026-12-10T08:20:00Z
quarter: 2026Q4
data_through: 2026-12-09
driver: ""
summary: >-
  The common stock of AbbVie, an S&P 100 member whose daily bars start on 2013-01-02 and have
  no split. From mid-2025 its book equity is negative, so ratios to book value break, and our
  copy of its results filings starts only in July 2024. The stock reached its highest close in
  November 2026, after its largest loss of 45% from 2018 to 2019.
sources:
  - "Registry dataset yahoo-finance, series ABBV (daily bars and dividends, 2013-01-02 to 2026-12-09)"
  - "Registry dataset sec-edgar, series 1551152 (filing events, 2019-10-18 to 2026-10-30) and series 1578845 (Allergan plc)"
  - "Registry dataset sec-xbrl, series 1551152 (fundamentals as filed)"
  - "Registry dataset index-history, series sp100.ABBV"
  - "Registry dataset sec-insiders, series 1551152"
  - "Registry dataset alpha-vantage-prices, series AGN"
  - registry/tickers/ABBV.yaml
  - registry/tickers/AGN.yaml
  - registry/README.md
  - "backtests/*.json and backtests/portfolios/*.json for the units in section 6"
  - docs/literature/post-earnings-drift.md
  - docs/literature/event-studies.md
  - docs/literature/betting-against-beta.md
  - docs/literature/quality-minus-junk.md
  - docs/literature/merger-arbitrage-risk.md
  - docs/literature/biopharmcatalyst.md
---

## 1. What it is

`ABBV` is the common stock of AbbVie Inc. (SEC CIK 1551152). It trades on the NYSE in US dollars (`registry/tickers/ABBV.yaml`).

An unattended run wrote this report. It reads only the project's registered datasets, its `backtests/` records and `docs/literature/`. It fetched no web page. So it gives no fact about the business that the store cannot show. The store does not record the company's industry, its products or its segments. Each statement that the store cannot back says so.

**Size.** The 10-Q for the quarter to 2026-09-30 gives 1,767,616,306 shares on 2026-10-26. At the close of $291.54 on 2026-12-09, that count is worth about $515 billion. Total assets were $147,680 million on 2026-09-30, and cash $10,774 million. Stockholders' equity was −$4,583 million, so the stock has no price-to-book ratio (section 3).

**Results, as filed.** `sec-xbrl` gives these yearly values:

| Year | Revenue | Net income | Diluted EPS | Operating cash flow |
| --- | ---: | ---: | ---: | ---: |
| 2019 | $33,266 million | $7,882 million | $5.28 | $13,324 million |
| 2020 | $45,804 million | $4,616 million | $2.72 | $17,588 million |
| 2021 | $56,197 million | $11,542 million | $6.45 | $22,777 million |
| 2022 | $58,054 million | $11,836 million | $6.63 | $24,943 million |
| 2023 | $54,318 million | $4,863 million | $2.72 | $22,839 million |
| 2024 | $56,334 million | $4,278 million | $2.39 | $18,806 million |
| 2025 | $61,160 million | $4,226 million | $2.36 | $19,030 million |

Quarterly diluted EPS was $0.39, $2.03 and $2.37 for the first three quarters of 2026. Net income fell by more than half from 2022 to 2023 while revenue fell 6%, and operating cash flow stayed far above net income. The store does not show which charges made the gap.

**A purchase in 2020.** The store shows that AbbVie bought another company in May 2020, but it does not name the deal's terms:

- AbbVie filed an 8-K under Item 2.01, "completion of acquisition or disposition of assets", on 2020-05-08.
- On the same day, Allergan plc (`AGN`, CIK 1578845) filed an 8-K under Items 2.01, 3.01 and 5.01. Item 5.01 is "changes in control of registrant". Its last price bar in `alpha-vantage-prices` is 2020-05-08. It filed a Form 25 on 2020-05-11 and a Form 15 on 2020-05-21, which end its listing and its reports.
- AbbVie's shares outstanding rose from 1,476.7 million on 2020-04-30 to 1,765 million on 2020-07-28. So AbbVie paid in part with about 288 million new shares.
- Revenue rose 38% from 2019 to 2020, and long-term debt was $84,948 million at the end of 2020, against $67,233 million a year before.

The store does not state that AbbVie was the buyer of Allergan. It shows the two filings on one day, the end of `AGN`'s listing, and the new shares.

**Payouts.** The store's dividends rise from $0.40 a quarter in 2013 to $1.73 a quarter in 2026, with a rise each January from 2016. `sec-xbrl` gives $6.65 a share for 2025. Four payments of $1.73 are $6.92 a year, about 2.4% at $291.54.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 5.53 million shares, or about $1.31 billion. The median daily range was 2.2% of the close. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum: about 0.17 basis points at $291.54. The registry gives `ABBV` a quoted spread of 2.98 basis points since 2013, from the SEC's market data (`registry/tickers/ABBV.yaml`). The model's default borrow fee is 0.20% a year.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE) (`open_familyoffice/withholding/`).

## 2. Who runs it

Not yet researched, see #2434. The next renewal of this report fills in this section.

## 3. The data

The price source is `yahoo-finance`, symbol `ABBV`: 3,506 daily bars from 2013-01-02 to 2026-12-09. Four more datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars and dividends | No quotes, and no record before the first bar |
| `sec-edgar` | Filing events, such as results (8-K Item 2.02) | Our copy starts on 2019-10-18, and its first results filing is on 2024-07-03 |
| `sec-xbrl` | Fundamentals as filed, with each restatement | Negative book equity in 15 quarter ends, and long-term debt for year ends only |
| `index-history` | S&P 100 membership | Two records only: a non-member on 2008-12-02 and a member from 2013-12-01 |
| `sec-insiders` | Daily sums of insider trades on Form 4 | Sums only, with no name or price for each trade |

- **Gaps:** none is longer than 7 days. The longest is 4 days, from 2013-01-18 to 2013-01-22, a weekend and a holiday.
- **Splits:** the store has none, and the closes show no fall that looks like a missed split.
- **Dividends:** the store has 56, from $0.40 on 2013-01-11 to $1.73 on 2026-10-15, the ex-date. It has no pay dates.
- **Results filings.** The `sec-edgar` copy has 26 events: five Form 25 notices, one Item 2.01 and 20 Item 2.02 filings. The Item 2.02 filings come in two kinds, ten of each, one pair a quarter from July 2024:
  - **The results.** They come before the open, at about 11:40 to 12:55 UTC, on the last days of the month after the quarter ends.
  - **An earlier filing.** About four weeks before each results filing, the company files a second Item 2.02. Eight of them came after the close, at about 20:00 to 21:10 UTC. Two came on 3 July (2024 and 2025) at 18:07 and 17:07 UTC. This report counts each of those two on the same day's bar. The store does not say what these filings contain.
  - A rule that trades on results dates cannot use this copy before July 2024, so it sees only ten quarters of `ABBV`.
- **Negative book equity.** Stockholders' equity was −$0.35 billion on 2012-12-31, before the first bar. It was negative again from 2018-06-30 to 2020-03-31 (lowest −$8.57 billion on 2019-06-30) and from 2025-06-30 to now (lowest −$6.66 billion on 2026-03-31). Its highest value was $17.25 billion on 2022-12-31. Some rules divide by book equity, such as book-to-market, return on equity and a Graham test of book value. In those quarters, they read a negative or huge number for `ABBV`.
- **Long-term debt** has year-end values only, from 2019-12-31 to 2025-12-31. A rule that reads leverage each quarter reads a value up to a year old.
- **Share count.** The count rose about 4% in the June quarter of 2015 and 20% in the quarter after April 2020. It fell about 5% in the quarter after April 2018. The store does not say what made the 2015 and 2018 changes. A rule that reads the change in shares sees these as issues and buybacks.
- **Index membership.** `index-history` has `ABBV` as a non-member on its first page (2008-12-02) and as a member from 2013-12-01 to now. So the strategies that hold only members cannot hold `ABBV` in its first eleven months of trading, even if it was a member then. This report did not check the date that it joined.
- **Insiders.** `sec-insiders` has 266 days with Form 4 filings, from 2012-12-14 to 2026-11-18. Over the whole span, the sums give about $14.8 million of open-market buys and $849 million of sales. Recent days are officer sales and director filings with no trade.
- **Survivorship.** `ABBV` is in the registry because it is an S&P 100 member (`registry/README.md`).

**What our copy cannot show, and better sources:**

- **Results filings before July 2024** (SEC EDGAR, free, high): with them, a results-day rule sees 47 quarters of `ABBV`, not ten.
- **The text of each Item 2.02 filing** (SEC EDGAR, free, high): it would show what the earlier filing of each quarter reports. Then a rule could use it.
- **Sales by product and segment** (the company's 10-K and 10-Q, free, medium): `sec-xbrl` has company totals only.
- **A point-in-time calendar of drug approvals and trial results** (openFDA and ClinicalTrials.gov, free, medium). The [BioPharmCatalyst review](../literature/biopharmcatalyst.md) found that the free sources cannot give past calendars.
- **Analysts' consensus** (paid, medium): the project's earnings surprise is a proxy from past earnings.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py ABBV` through 2026-12-09. They describe the past and test nothing.

- **Return and risk:** the stock returned 21.09% a year, at a volatility of 26.24%. Its Sharpe ratio over bills was 0.79 ± 0.27.
- **Largest loss:** 45.08%, from 2018-01-26 to 2019-08-15, with a recovery of 477 days. The peak close was $123.21, on the day of the series' best return (+13.77%). The low close was $62.98.
- **Shape:** the skew is −0.61 and the kurtosis 12.68, against 3 for a normal distribution. The tail exponents are 2.48 ± 0.19 for losses and 2.98 ± 0.23 for gains, so the loss tail is the heavier.
- **Autocorrelation:** returns show almost none at lags 1, 5 and 21 (0.003, 0.010 and 0.019, standard error 0.017). Absolute returns show 0.162, 0.097 and 0.057, so volatility clusters.
- **Calendar:** Friday has the highest daily mean (+0.190% ± 0.065%) and Monday the lowest (+0.002% ± 0.064%). November has the highest monthly mean (+0.279% ± 0.104%) and January the lowest (−0.052% ± 0.116%). These are the extremes of 17 means, so some large values are expected by chance.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. Conditions 1 and 2 cover 97% of the days, with daily means of +0.128% ± 0.040% and +0.103% ± 0.037%. Condition 3 has 34 days with −0.540% ± 0.422%, and condition 4 has 62 days with −0.888% ± 0.458%. The daily standard deviation rises from 1.54% to 3.61%.
- **Benchmarks:** the correlation with SPY is 0.418, with a beta of 0.65 ± 0.03. With AGG it is 0.025, with GLD −0.020 and with BTC-USD 0.046. `ABBV` is a low-beta stock, and much of its risk is its own.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best days. The events happened at the same time as the moves. The report did not test that they caused them. "Not checked" means that the store has no event for that day. Before 2019-10-18 the `sec-edgar` copy has no events, so a results day before then shows as "Not checked".

| Date | ABBV | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2019-06-25 | −16.25% | −0.98% | Not checked. The worst day of the series, near the low of the largest loss. |
| 2020-03-16 | −13.00% | −10.94% | The market fall of March 2020 |
| 2018-03-22 | −12.76% | −2.50% | Not checked |
| 2024-11-11 | −12.57% | +0.10% | Not checked |
| 2015-10-22 | −10.33% | +1.69% | Not checked |
| 2023-04-27 | −7.99% | +1.99% | Not checked |
| 2015-02-04 | −7.69% | −0.38% | Not checked |
| 2020-03-12 | −7.35% | −9.57% | The market fall of March 2020 |
| 2025-04-04 | −7.28% | −5.85% | A market fall, on the session after an earlier Item 2.02 filing |
| 2021-09-01 | −7.05% | +0.05% | Not checked |
| 2018-01-26 | +13.77% | +1.16% | Not checked. The peak before the largest loss. |
| 2015-10-30 | +10.07% | −0.43% | Not checked |
| 2020-03-26 | +8.72% | +5.84% | A market rally |
| 2020-03-13 | +8.60% | +8.55% | A market rally |
| 2020-11-04 | +7.44% | +2.23% | Not checked |
| 2016-01-14 | +6.60% | +1.64% | Not checked |
| 2016-11-09 | +6.51% | +1.06% | Not checked |
| 2015-11-02 | +6.43% | +1.18% | Not checked |
| 2024-10-30 | +6.36% | −0.30% | Results |
| 2026-06-22 | +6.25% | −0.31% | Not checked |

Most of the largest moves came with a small move in SPY, so they were about the company, not the market. Only March 2020 and April 2025 were market days.

**Results days.** On the ten results days from July 2024, the mean absolute return was 3.30%, against 1.11% on the other 594 days since July 2024. The moves went both ways: six rises and four falls. On the ten sessions after the earlier Item 2.02 filings, the mean absolute return was 1.72%, and nine of the ten were falls. Ten events are too few to test, and this is a description.

**By year.** The total returns were +56.4% in 2013, +27.9% in 2014 and −6.5% in 2015. They were +9.8% in 2016, +60.1% in 2017, −1.0% in 2018 and +1.5% in 2019. They were +27.7% in 2020, +32.4% in 2021, +24.0% in 2022 and −0.2% in 2023. They were +18.9% in 2024, +33.1% in 2025 and +31.4% in 2026 through 2026-12-09. In the last 252 bars, the low close was $197.38 on 2026-04-27. The high close was $300.28 on 2026-11-24, the highest close of the series.

## 5. What drives it

This run read no filing text and no outside source. So this section gives the drivers that the store shows, and it does not describe the company's products or markets.

1. **Company news.** Seven of the ten worst days and eight of the ten best came with a move in SPY of less than 3%. The beta to SPY is 0.65, and the correlation 0.42. So most of the stock's risk is its own. Results days moved it three times as much as other days (section 4).
2. **The purchase of 2020.** The new shares, the rise in revenue and the rise in debt in 2020 (section 1) changed what one share holds. The history before May 2020 is partly the history of a smaller company.
3. **Leverage and payouts.** Long-term debt was $64,503 million at the end of 2025, and book equity is negative. Dividends paid ($6.65 a share for 2025) are more than diluted EPS ($2.36), but less than operating cash flow per share. The dividend has risen each year in the store. So the stock may trade in part as an income stock, which a rise in bond yields can hurt. This report did not test that.
4. **Earnings against charges.** Net income fell from $11.8 billion in 2022 to $4.2 billion in 2025, while operating cash flow stayed between $18.8 billion and $24.9 billion. A rule that reads earnings sees a falling company, and a rule that reads cash flow sees a steady one.
5. **The market.** In the store's turbulent conditions 3 and 4, the daily mean was negative and the daily standard deviation more than twice the calm one.

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it.
- [Event studies](../literature/event-studies.md): the method to measure a return around a dated event, such as the results days in section 4.
- [Betting against beta](../literature/betting-against-beta.md): low-beta stocks have earned more than the CAPM predicts. `ABBV`'s beta is 0.65.
- [Quality minus junk](../literature/quality-minus-junk.md): profitable, stable firms earn more. Its measures that use book equity cannot read `ABBV` in the quarters of section 3.
- [Risk arbitrage](../literature/merger-arbitrage-risk.md): Mitchell and Pulvino (2001) study the target and acquirer after a merger is announced, as with the purchase of 2020.
- [BioPharmCatalyst](../literature/biopharmcatalyst.md): large moves come on the days of drug approvals and trial results, but the free sources give no past calendar. This report did not check whether any day in section 4 was such an event.

Papers with open issues and no review yet:

- **#1365:** Frazzini and Lamont (2007), on the higher returns of stocks in the months when they announce results.
- **#1371:** Hartzmark and Solomon (2013), on the higher returns of stocks in the months when they are expected to pay a dividend.
- **#1368:** Ikenberry, Lakonishok and Vermaelen (1995), on returns after companies announce share repurchases.

## 6. What the project knows

35 strategies have `ABBV` in their universe. None trades it alone, so no verdict below is about `ABBV` itself. The S&P 100 strategies hold a stock only while it is a member as known then, which for `ABBV` is from 2013-12-01. The emotion and HAR strategies list their tickers. This report did not check which of them held `ABBV`.

The table gives the net results in `backtests/`, against equal weights in the same universe (1/N) where the record has them.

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
| `emotion-disgust-jump-21d` | 2023 | 13.9% | 0.68 | none | **rejected** |
| `emotion-sadness-jump-21d` | 2023 | 12.5% | 0.57 | none | **rejected** |
| `graham-record-yield-momentum` | 2016 | 11.0% | 0.55 | 0.67 | **rejected** |
| `emotion-surprise-jump-21d` | 2023 | 11.8% | 0.54 | none | **rejected** |
| `emotion-fear-jump-21d` | 2023 | 10.4% | 0.45 | none | **rejected** |
| `insider-net-buyers` | 2008 | 9.2% | 0.42 | 0.76 | **rejected** |
| `emotion-anger-jump-5d` | 2023 | 10.1% | 0.41 | none | **rejected** |
| `emotion-sadness-jump-5d` | 2023 | 10.3% | 0.41 | none | **rejected** |
| `har-news-vol-managed-open` | 2024 | 8.2% | 0.41 | none | **rejected** |
| `har-vol-managed-open` | 2024 | 8.1% | 0.40 | none | **rejected** |
| `emotion-anger-jump-21d` | 2023 | 8.9% | 0.35 | none | **rejected** |
| `emotion-disgust-jump-5d` | 2023 | 7.9% | 0.29 | none | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.21 | 0.76 | **rejected** |
| `emotion-fear-jump-5d` | 2023 | 5.7% | 0.14 | none | **rejected** |
| `emotion-surprise-jump-5d` | 2023 | 5.7% | 0.14 | none | **rejected** |
| `pead-sp100-next-announcement` | 2011 | 1.0% | 0.09 | 0.78 | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.04 | 0.67 | **rejected** |
| `lazy-prices-sp100` | 2009 | −0.4% | −0.35 | 0.75 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.9% | −0.33 | none | **rejected** |
| `emotion-joy-jump-21d` | 2023 | −19.1% | −1.77 | none | **rejected** |
| `emotion-anticipation-jump-21d` | 2023 | −18.7% | −1.74 | none | **rejected** |
| `emotion-joy-jump-5d` | 2023 | −25.8% | −2.25 | none | **rejected** |
| `emotion-anticipation-jump-5d` | 2023 | −26.0% | −2.21 | none | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.0% | −3.59 | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |

- **Rules that read book equity:** the Graham, Piotroski and EPV strategies read fundamentals from `sec-xbrl`. In 2018 to 2020 and from mid-2025, `ABBV`'s book equity is negative (section 3). Their records do not show how each rule ranked or screened `ABBV` then.
- **`pead-sp100-sue`** trades on results dates, which our copy has for `ABBV` only from July 2024. It may also read the earlier Item 2.02 filing each quarter as a results date. This report did not check which filing the strategy uses.
- **The emotion strategies:** `papers/market-psychology/README.md` puts `ABBV` among the three members with the lowest mean anger, anticipation and surprise in GDELT's news.

**Portfolios.** Two hold one of these strategies. `equities-quarterly-invvol` holds `graham-defensive` and is a candidate. `equities-daily-four-rules-hrp` holds `pead-sp100-sue` and is **rejected**.

**Earlier draws.** No earlier draw names `ABBV`. `draw-1210080057`, this one, is its first research draw. `AGN` has no report.

## 7. This quarter

Known events from 2026-12-10 to the end of 2027Q1 (2027-03-31). This run read no announcement, so each date below is a pattern of the store's past dates, not a date that the company set.

- **The earlier Item 2.02 filing:** the last two in January came on 2025-01-06 and 2026-01-07, after the close. So the next will probably come in the first week of January 2027.
- **Results for the fourth quarter of 2026:** the last two came on 2025-01-31 and 2026-02-04, before the open. So the next will probably come in late January or early February 2027.
- **Dividends:** the January ex-dates were 2025-01-15 and 2026-01-16. Each January from 2016 the store's dividend rose. So the next ex-date will probably be in mid-January 2027, perhaps with a rise. The store has no declaration of it.
- **Index:** `ABBV` is an S&P 100 member as `index-history` knows it, so the member-only strategies can hold it this quarter.

**Company risk.** The store shows no announced split, merger or spin-off after the Item 2.01 filing of 2020-05-08. This report read no filing text, so it does not know the company's legal cases, patents or debt terms.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`. One company gives too few events to test, so each idea uses many stocks.

- **Short after an earlier results filing.** `ABBV` files an Item 2.02 about four weeks before its results, and other members may do the same. For `ABBV`, nine of the ten sessions after such a filing were falls (section 4). Rule: a member may file an Item 2.02 after the close in the first ten days of the month after a quarter ends. Then hold it short for the next session against the 1/N of the members. Source: the [event studies](../literature/event-studies.md) review, and the `ABBV` events of section 4, which the project observed. Count the events of one day as one. Refuted if the mean return of the short is not positive after costs and borrow fees, or if it fails StepM. `data_through: 2026-12-09`.
- **Hold S&P 100 members in the month of their results.** Each month, hold in equal shares the members whose results filing a year before fell in the next month. Results days move `ABBV` three times as much as other days (section 4). Source: Frazzini and Lamont (2007, #1365). Refuted if it does not beat 1/N of the members after costs and tax, or if the DSR is under 0.95. `data_through: 2026-12-09`.
- **Screen out negative book equity before a value or quality rule.** `ABBV` had negative book equity in 15 quarter ends (section 3). Rule: rerun the Graham and Piotroski screens without the members of negative book equity, as a new trial in each family. Compare each with its recorded run. Source: [Quality minus junk](../literature/quality-minus-junk.md). Refuted if the change to the net Sharpe ratio is inside its standard error. `data_through: 2026-12-09`.
