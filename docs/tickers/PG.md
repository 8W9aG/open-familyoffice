---
ticker: PG
written: 2026-12-10T08:40:00Z
quarter: 2026Q4
data_through: 2026-12-09
driver: ""
summary: >-
  The common stock of Procter & Gamble, an S&P 100 member that sells household and personal
  care brands, with daily bars from 1962. It is a low-beta stock, but its history has two
  single-day falls of more than 27%, in October 1987 and March 2000. Our copy has no results
  filings for it, so a results-day rule must infer the dates from its 10-Q filings.
sources:
  - "Registry dataset yahoo-finance, series PG (daily bars, dividends and splits, 1962-01-02 to 2026-12-09)"
  - "Registry dataset sec-text, series 80424: Form 10-K accepted 2026-08-04 (fiscal year to 2026-06-30), Form 10-Q accepted 2026-10-22 (quarter to 2026-09-30) and Form 10-K accepted 2019-08 (fiscal year to 2019-06-30)"
  - "Registry dataset sec-xbrl, series 80424 (fundamentals as filed)"
  - "Registry dataset sec-edgar, series 80424 (filing events, 2022-10-11 to 2026-11-06)"
  - "Registry dataset index-history, series sp100.PG"
  - "Registry dataset sec-insiders, series 80424"
  - registry/tickers/PG.yaml
  - "backtests/*.json and backtests/portfolios/*.json for the units in section 6"
  - papers/market-psychology/README.md
  - papers/news-managed-volatility/README.md
  - docs/literature/betting-against-beta.md
  - docs/literature/minimum-variance-us-equity.md
  - docs/literature/quality-minus-junk.md
  - docs/literature/event-studies.md
  - docs/literature/post-earnings-drift.md
  - docs/literature/lazy-prices.md
  - docs/literature/intelligent-investor.md
---

## 1. What it is

`PG` is the common stock of The Procter & Gamble Company (SEC CIK 80424). It trades on the NYSE in US dollars (`registry/tickers/PG.yaml`).

An unattended run wrote this report. It fetched no web page. Its facts about the business come from the company's own 10-K and 10-Q text in the registered `sec-text` dataset, and from `sec-xbrl`. Each fact below names the filing that states it.

**The business.** The 10-K for the fiscal year to 2026-06-30 describes P&G as a multinational consumer goods company. It sells branded products in about 180 countries and territories. It was incorporated in Ohio in 1905, and was first a New Jersey corporation in 1890. The fiscal year ends on 30 June. The same 10-K gives five reportable segments, with their shares of fiscal 2026 net sales:

| Segment | Share of net sales | Share of net earnings | Some brands that the 10-K names |
| --- | ---: | ---: | --- |
| Fabric & Home Care | 35% | 35% | Tide, Ariel, Downy, Dawn, Febreze |
| Baby, Feminine & Family Care | 24% | 24% | Pampers, Always, Bounty, Charmin |
| Beauty | 19% | 17% | Head & Shoulders, Pantene, Olay, SK-II |
| Health Care | 14% | 15% | Crest, Oral-B, Vicks, Metamucil |
| Grooming | 8% | 9% | Gillette, Braun, Venus |

The 10-K says that Walmart Inc. and its affiliates gave about 16% of net sales in each of 2024, 2025 and 2026. No other customer gave more than 10%.

**Size.** The 10-Q for the quarter to 2026-09-30 gives 2,317,783,143 shares outstanding on that date. At the close of $176.53 on 2026-12-09, that count is worth about $409 billion. `sec-xbrl` gives total assets of $133,132 million and total liabilities of $77,795 million on 2026-09-30. Long-term debt was $21,897 million and short-term debt $17,028 million.

**Results, as filed.** `sec-xbrl` gives these values for the fiscal years to 30 June:

| Fiscal year | Revenue | Operating income | Net income | Diluted EPS | Operating cash flow |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2019 | $67,684 million | $5,487 million | $3,897 million | $1.43 | $15,242 million |
| 2020 | $70,950 million | $15,706 million | $13,027 million | $4.96 | $17,403 million |
| 2021 | $76,118 million | $17,986 million | $14,306 million | $5.50 | $18,371 million |
| 2022 | $80,187 million | $17,813 million | $14,742 million | $5.81 | $16,723 million |
| 2023 | $82,006 million | $18,134 million | $14,653 million | $5.90 | $16,848 million |
| 2024 | $84,039 million | $18,545 million | $14,879 million | $6.02 | $19,846 million |
| 2025 | $84,284 million | $20,451 million | $15,974 million | $6.51 | $17,817 million |
| 2026 | $87,032 million | $19,748 million | $16,046 million | $6.62 | $19,556 million |

- **Fiscal 2019.** The 10-K for that year says that operating income fell 59%. The main cause was non-cash impairment charges of $8.3 billion on Shave Care goodwill and the Gillette intangible assets.
- **Fiscal 2026.** The 10-K says that net sales rose 3% and organic sales 1%. Operating income fell 3%. It also says that the Glad joint venture with Clorox ended in January 2026, with an after-tax gain of $261 million to P&G.
- **The quarter to 2026-09-30.** The 10-Q says that net sales were $23.3 billion, up 4.0%, and diluted EPS was $1.97, up 1%.

**Recent corporate actions, from the filings.**

- **Thorne.** The 10-Q for the quarter to 2026-09-30 says that P&G bought Thorne, a wellness and supplement brand. The purchase closed on 2026-10-01, for $3.9 billion in cash. Thorne joins the Personal Health Care segment, and the 10-Q calls its results not material.
- **Restructuring.** The 2026 10-K describes a two-year plan announced in June 2025. It had incremental charges of $903 million in fiscal 2026, and the rest come in fiscal 2027. The plan includes a cut of up to 7,000 non-manufacturing overhead staff by the end of fiscal 2027.
- **Tariffs.** The 2026 10-K says that P&G paid about $200 million of tariffs under the International Emergency Economic Powers Act. The Supreme Court ruled those tariffs invalid on 2026-02-20, and P&G recognized the recovery of half that amount in the quarter to 2026-06-30.
- **Buybacks.** The 2026 10-K says that the company expected to repurchase about $5 billion of shares in fiscal 2026. `sec-xbrl` shows shares outstanding falling from 2,921.7 million on 2009-09-30 to 2,317.8 million on 2026-09-30, a fall of 21%.

**Payouts.** The 2026 10-K says that P&G has paid a dividend for 136 consecutive years and has raised it for 70 consecutive years, since 1956. The store's last four dividends are $1.089 each, ex-dates from 2026-04-24 to 2026-10-23. Four payments of $1.089 are $4.356 a year, about 2.5% at $176.53. In the store, each year's raise comes with the April ex-date ($1.007 to $1.057 in April 2025, $1.057 to $1.089 in April 2026).

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 9.11 million shares, or about $1.37 billion. The median daily range was 1.54% of the close. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum: about 0.28 basis points at $176.53. The registry gives `PG` a quoted spread of 1.34 basis points since 2013, from the SEC's market data (`registry/tickers/PG.yaml`). The model's default borrow fee is 0.20% a year.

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

The price source is `yahoo-finance`, symbol `PG`: 16,344 daily bars from 1962-01-02 to 2026-12-09. Five more datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, dividends and splits | No quotes. Closes are split-adjusted, and the adjusted close also takes out dividends |
| `sec-text` | Text of 103 10-Q and 10-K filings and 2 amendments, with similarity and tone measures | Starts with the 10-Q accepted 2001-05-09 |
| `sec-xbrl` | Fundamentals as filed, with each restatement | No stockholders' equity series, and cash stops at 2019-09-30 |
| `sec-edgar` | Filing events | 11 events only, all Form 15 and Form 25 notices, from 2022-10-11. No results filing (8-K Item 2.02) |
| `index-history` | S&P 100 membership | One record: a member on 2008-12-02 |
| `sec-insiders` | Daily sums of insider trades on Form 4 | Sums only, with no name or price for each trade |

- **Gaps:** none is longer than 7 days. The longest is from 2001-09-10 to 2001-09-17.
- **Splits:** the store has six 2-for-1 splits, on 1970-05-19, 1983-02-22, 1989-11-20, 1992-06-15, 1997-09-22 and 2004-06-21. The closes are already adjusted for them, so a close of $1.43 on 1962-01-02 is in today's shares.
- **Dividends:** the store has 261, from $0.0059 (split-adjusted) on 1962-01-16 to $1.089 on 2026-10-23, the ex-date. It has no pay dates.
- **No results dates.** The `sec-edgar` copy has no 8-K for P&G. So a rule that trades on results dates from `sec-edgar` never sees `PG`. The 10-Q and 10-K acceptance times in `sec-text` are a proxy. Most come at 20:00 to 21:30 UTC, after the close, in late January, late April, early August and late October. Section 4 shows that the session in which they are filed moves much more than other sessions.
- **No book equity.** `sec-xbrl` has no stockholders' equity series for P&G. Assets less liabilities is a proxy, but it includes the noncontrolling interest. A rule that reads book value, return on equity or a Graham test of book value may skip `PG` or read the proxy. This report did not check which.
- **Cash** stops at 2019-09-30 in `sec-xbrl`. A rule that reads cash, or net debt, reads a value seven years old for `PG`.
- **Fiscal year.** P&G's year ends on 30 June. So its fiscal quarters end in September, December, March and June. A rule that compares the last annual values of many companies reads P&G's year to June against other companies' years to December.
- **Index membership.** `index-history` has one record, a member on 2008-12-02. The strategies that hold only members can hold `PG` from then to now.
- **Insiders.** `sec-insiders` has 795 days with Form 4 filings, from 2006-02-01 to 2026-11-12. Over the whole span, the sums give about $2.3 million of open-market buys and $5,453 million of sales. In the 12 months to 2026-12-09, there were 25 filing days, with no buys and $93.9 million of sales. The store does not say who sold.
- **GDELT news.** Before #2007, the project's GDELT matching dropped companies whose names have "&", so `PG` had no news series before December 2026 (`papers/market-psychology/README.md`). So the emotion and HAR strategies leave `PG` out.
- **Survivorship.** `PG` is in the registry because it is an S&P 100 member (`registry/README.md`).

**What our copy cannot show, and better sources:**

- **Results release dates** (SEC EDGAR 8-K Item 2.02, free, high): a results-day rule then reads the release itself, not a later 10-Q.
- **Stockholders' equity and cash as filed** (SEC XBRL company facts, free, medium): these fix the book-value and net-debt rules for `PG`.
- **Sales by segment each quarter** (the 10-Q text that `sec-text` already holds, free, medium): a parser of its tables gives segment sales as filed.
- **Analysts' consensus** (paid, medium): the project's earnings surprise is a proxy from past earnings.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py PG` through 2026-12-09. They describe the past and test nothing.

- **Return and risk:** the stock returned 10.69% a year, at a volatility of 21.24%. Its Sharpe ratio over bills was 0.37 ± 0.12.
- **Largest loss:** 54.23%, from 2000-01-11 to 2000-03-10, with a recovery of 1,517 days (to 2004-05-06). The other large losses were 41.0% from 1973-01-19 to 1974-10-03, 40.2% from 1987-10-05 to 1987-10-19, and 39.0% from 2007-12-12 to 2009-03-09.
- **Shape:** the skew is −0.81 and the kurtosis 37.85, against 3 for a normal distribution. Two days make most of that kurtosis: −27.22% on 1987-10-19 and −30.24% on 2000-03-07. The tail exponents are 2.81 ± 0.10 for losses and 2.90 ± 0.10 for gains.
- **Autocorrelation:** returns show almost none at lags 1, 5 and 21 (−0.013, −0.004 and −0.014, standard error 0.008). Absolute returns show 0.254, 0.169 and 0.112, so volatility clusters.
- **Calendar:** Friday has the highest daily mean (+0.084% ± 0.023%) and Thursday the lowest (+0.015% ± 0.022%). October has the highest monthly mean (+0.164% ± 0.047%) and February the lowest (−0.031% ± 0.034%). These are the extremes of 17 means, so some large values are expected by chance.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The daily means are close in all four: +0.054%, +0.053%, +0.058% and +0.035%. The daily standard deviation rises from 1.23% in condition 1 to 1.62% in condition 3 and 1.60% in condition 4.
- **Benchmarks:** the correlation with SPY is 0.456, with a beta of 0.53 ± 0.02. With AGG it is 0.029, with GLD 0.033 and with BTC-USD 0.050. `PG` is a low-beta stock.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best days. The events happened at the same time as the moves. The report did not test that they caused them. "Not checked" means that the store has no event or filing for that day. The SPY series starts on 1993-01-29.

| Date | PG | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2000-03-07 | −30.24% | −1.93% | Not checked. The worst day of the series, inside the largest loss. `sec-text` starts in 2001. |
| 1987-10-19 | −27.22% | none | Not checked. SPY has no bar then. |
| 1998-09-09 | −9.73% | −2.43% | Not checked |
| 2000-04-14 | −9.35% | −5.72% | A market fall |
| 2000-04-25 | −8.87% | +4.15% | Not checked |
| 2000-01-21 | −8.77% | −0.22% | Not checked. Ten days after the peak before the largest loss. |
| 2020-03-12 | −8.74% | −9.57% | The market fall of March 2020 |
| 2001-09-21 | −7.98% | −1.08% | Not checked. The week after the gap of 2001-09-10 to 2001-09-17 (section 3). |
| 2008-10-09 | −7.90% | −6.98% | The market fall of October 2008 |
| 2020-03-20 | −7.58% | −4.31% | The market fall of March 2020 |
| 1987-10-20 | +22.20% | none | Not checked. The session after the second-worst day. |
| 2020-03-13 | +12.01% | +8.55% | A market rally |
| 2008-10-28 | +10.21% | +11.69% | A market rally |
| 1970-05-27 | +9.94% | none | Not checked |
| 2000-04-17 | +9.52% | +3.49% | A market rally |
| 2020-03-17 | +8.98% | +5.40% | A market rally |
| 2018-10-19 | +8.80% | −0.05% | A 10-Q filed after the close of that session |
| 2000-09-28 | +8.40% | +1.29% | Not checked |
| 1987-10-21 | +8.00% | none | Not checked |
| 2000-01-07 | +8.00% | +5.81% | A market rally |

Ten of the 16 moves with an SPY bar came with an SPY move of more than 3%, in 2000, 2008 and 2020. The others were about the company. Six of the twenty moves fell in the first four months of 2000, when the stock fell 54% in two months while SPY moved little. The store does not say what happened to the company then.

**Filing sessions.** From 2010, 63 10-Q and 10-K filings came after 19:00 UTC. On the sessions in which they were filed, the mean absolute return was 2.01%, against 0.74% on other sessions. Of those 63 sessions, 37 were rises. The session after the filing moved no more than other sessions (0.85% against 0.79% over all filings from 2001). So the news comes before the filing, during the session in which it is filed. The store does not say what was released then. This is a description, not a test.

**By year.** The total returns were +36.8% in 1995, +32.2% in 1996, +50.5% in 1997, +15.9% in 1998 and +21.6% in 1999. They were −27.1% in 2000 and −13.8% in 2008, the two worst years since 1995. From 2015 they were −10.0%, +9.4%, +12.7%, +3.6%, +39.7% (2019), +14.2%, +20.5%, −5.0%, −0.9%, +17.3%, −12.3% (2025) and +26.8% in 2026 through 2026-12-09. In the last 252 bars, the low close was $138.04 on 2026-01-07. The high close was $177.08 on 2026-12-08, the highest close of the series.

## 5. What drives it

1. **Steady demand, low beta.** The segments in section 1 sell everyday household goods. The beta to SPY is 0.53, and the daily mean hardly changes across the market conditions of section 4. So the stock falls less than the market in most falls. But it is not safe from crashes: on 1987-10-19 it fell 27% in one day.
2. **Company shocks.** The largest loss, in early 2000, came while SPY moved little. The filing sessions of section 4 move the stock nearly three times as much as other sessions. So much of the stock's tail risk is its own news.
3. **Margins and costs.** Revenue rose 29% from fiscal 2019 to fiscal 2026, and cost of goods sold rose from $34,768 million to $43,362 million (`sec-xbrl`). Cost of goods rose 14% in fiscal 2022 alone, while revenue rose 5%. The 2026 10-K describes restructuring charges and tariffs in fiscal 2026. A rise in input costs that the company cannot pass on cuts its margin.
4. **One large customer.** Walmart gave about 16% of net sales in each of the last three fiscal years (2026 10-K).
5. **Payouts.** Dividends ($4.26 a share in fiscal 2026, `sec-xbrl`) are about 64% of diluted EPS ($6.62). The company also buys back about $5 billion of shares a year. So the stock may trade in part as an income stock, which a rise in bond yields can hurt. This report did not test that.

**Literature.** Reviews that the project has:

- [Betting against beta](../literature/betting-against-beta.md): low-beta stocks have earned more than the CAPM predicts. `PG`'s beta is 0.53.
- [Minimum-variance portfolios](../literature/minimum-variance-us-equity.md): from 1968 to 2005, a portfolio built for the least risk had about three-quarters of the market's risk and no lower return. Its beta was 0.65. It leans to low-beta stocks such as `PG`.
- [Quality minus junk](../literature/quality-minus-junk.md): profitable, stable firms earn more. Its measures that use book equity cannot read `PG` from our copy (section 3).
- [Event studies](../literature/event-studies.md): the method to measure a return around a dated event, such as the filing sessions in section 4.
- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it.
- [Lazy prices](../literature/lazy-prices.md): a 10-K that changes much from the year before predicts lower returns. `sec-text` has these measures for 99 of P&G's filings.
- [The Intelligent Investor](../literature/intelligent-investor.md): Graham's defensive investor wants uninterrupted dividends for at least 20 years. P&G's 10-K gives 136 years.

Papers with open issues and no review yet:

- **#1371:** Hartzmark and Solomon (2013), on the higher returns of stocks in the months when they are expected to pay a dividend. `PG` pays in January, April, July and October.
- **#1365:** Frazzini and Lamont (2007), on the higher returns of stocks in the months when they announce results.
- **#1368:** Ikenberry, Lakonishok and Vermaelen (1995), on returns after companies announce share repurchases.

## 6. What the project knows

20 strategies have `PG` in their universe. None trades it alone, so no verdict below is about `PG` itself. The S&P 100 strategies hold a stock only while it is a member as known then, which for `PG` is from 2008-12-02. The emotion and HAR strategies leave `PG` out, because it had no GDELT news history when their universes were fixed (`papers/news-managed-volatility/README.md`).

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
| `graham-record-yield-momentum` | 2016 | 11.0% | 0.55 | 0.67 | **rejected** |
| `insider-net-buyers` | 2008 | 9.2% | 0.42 | 0.76 | **rejected** |
| `narrative-dcf-sp100` | 2020 | 8.0% | 0.31 | 0.78 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.21 | 0.76 | **rejected** |
| `pead-sp100-next-announcement` | 2011 | 1.0% | 0.09 | 0.78 | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.04 | 0.67 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.9% | −0.33 | none | **rejected** |
| `lazy-prices-sp100` | 2009 | −0.4% | −0.35 | 0.75 | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.0% | −3.59 | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |

- **`narrative-dcf-sp100`** is the only strategy with a short list of 20 names, and `PG` is one. It values each name with a DCF from its 10-Ks, and it was rejected: a Sharpe ratio of 0.31 against buy-and-hold's 0.85.
- **Rules that read book equity:** the Graham, Piotroski and EPV strategies read fundamentals from `sec-xbrl`, which has no equity series for `PG` (section 3). Their records do not show how each rule treated `PG`.
- **`pead-sp100-sue`** and **`pead-sp100-next-announcement`** trade on results dates. Our `sec-edgar` copy has no results filing for P&G. This report did not check which dates these strategies read for `PG`.
- **`insider-open-market-buyers`** holds members whose insiders bought shares on the open market in the last 126 bars. `PG`'s insiders bought only about $2.3 million in 20 years (section 3), so the rule seldom holds it.

**Portfolios.** Two hold one of these strategies. `equities-quarterly-invvol` holds `graham-defensive` and is a candidate. `equities-daily-four-rules-hrp` holds `pead-sp100-sue` and is **rejected**.

**Earlier draws.** No earlier draw names `PG`. `draw-1210083552`, this one, is its first research draw. #2007, now closed, added its GDELT news history.

## 7. This quarter

Known events from 2026-12-10 to the end of 2027Q1 (2027-03-31). Each date below is a pattern of the store's past dates, not a date that the company set.

- **Results for the quarter to 2026-12-31:** the last two January 10-Qs were accepted on 2025-01-22 and 2026-01-23. So the next will probably come in the fourth week of January 2027. Section 4 shows that the session of the filing moves most.
- **Thorne:** the 10-Q says that the fair values of Thorne's assets will be final in the quarter to 2026-12-31. So the January 10-Q will be the first with Thorne's results and its final purchase accounting.
- **Restructuring:** the 2026 10-K expects the rest of the plan's charges in fiscal 2027, which ends 2027-06-30.
- **Dividends:** the January ex-dates were 2025-01-24 and 2026-01-23. So the next will probably be in the fourth week of January 2027, at $1.089. The store's raise comes in April, after this quarter. The store has no declaration.
- **Index:** `PG` is an S&P 100 member as `index-history` knows it, so the member-only strategies can hold it this quarter.

**Company risk.** The filings in the store show no pending split, merger or spin-off after the Thorne purchase. This report did not read the legal proceedings in the 10-K.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`. One company gives too few events to test, so each idea uses many stocks.

- **Results dates from 10-Q acceptance times.** For `PG`, the session in which a 10-Q or 10-K is accepted after the close moves 2.7 times as much as other sessions (section 4). And `sec-edgar` has no 8-K for it. Rule: for each S&P 100 member with no Item 2.02 in `sec-edgar`, take the session of each after-close 10-Q or 10-K as its results date. Rerun `pead-sp100-sue` with these dates, as a new trial in its family. Source: [post-earnings drift](../literature/post-earnings-drift.md) and the `PG` filing sessions of section 4, which the project observed. Refuted if the change to the net Sharpe ratio is inside its standard error. Also refuted if, for the members that have both, the inferred dates miss more than 10% of the Item 2.02 dates. `data_through: 2026-12-09`.
- **Hold low-beta members in the months of their dividends.** Each month, take the S&P 100 members with a beta to SPY under 0.7. Hold in equal shares those whose ex-date a year before fell in that month. `PG` pays in January, April, July and October, with a beta of 0.53. Source: Hartzmark and Solomon (2013, #1371) and [betting against beta](../literature/betting-against-beta.md). Refuted if it does not beat 1/N of the low-beta members after costs and tax, or if the DSR is under 0.95. `data_through: 2026-12-09`.
- **Minimum variance on the S&P 100.** Hold the S&P 100 portfolio of least variance from a shrunk covariance of 252 days, long only, rebalanced each month. Low-beta stocks such as `PG` receive large weights. Source: [Minimum-variance portfolios](../literature/minimum-variance-us-equity.md). Refuted if its Sharpe ratio after costs does not exceed 1/N of the members, or if its largest loss is not smaller than 1/N's. `data_through: 2026-12-09`.
