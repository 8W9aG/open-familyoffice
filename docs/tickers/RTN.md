---
ticker: RTN
written: 2026-12-23T00:30:00Z
quarter: 2026Q4
data_through: 2020-04-03
driver: ""
summary: >-
  The common stock of Raytheon Company, a US company that left the NYSE on 2020-04-03. Our
  copy runs from 1999-11-01, and it ends in the crash of March 2020 with the largest loss of
  its history. This report was written with no access to outside pages, so it names no officer
  and gives no deal terms.
sources:
  - https://www.sec.gov/search-filings/edgar-application-programming-interfaces
  - https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://www.gdeltproject.org/
  - "Mitchell, M., & Pulvino, T. (2001). Characteristics of Risk and Return in Risk Arbitrage. Journal of Finance, 56(6), 2135-2175."
  - "Cohen, L., & Frazzini, A. (2008). Economic Links and Predictable Returns. Journal of Finance, 63(4), 1977-2011."
---

## 1. What it is

`RTN` was the common stock of Raytheon Company (SEC CIK 1047122). It traded on the NYSE in US dollars (`registry/tickers/RTN.yaml`). **It cannot be traded now.** The registry keeps it so that the S&P 100 strategies can hold Raytheon while it was a member (#1352, `registry/README.md`).

An unattended run wrote this report, with no access to outside pages (#1528). So it gives only what the registry, the registered datasets and `docs/literature/` show. It does not describe the company's products, customers or contracts.

**The end of the share.** `sec-edgar` has these events for CIK 1047122:

- **2020-04-03, 13:19 UTC:** an 8-K with Items 2.01 (a completed acquisition), 3.01 (a delisting notice) and 5.01 (a change in control). It came 11 minutes before the NYSE's open.
- **2020-04-03, 17:42 UTC:** a Form 25-NSE, which removes the share from the exchange.
- **2020-04-13, 20:39 UTC:** a Form 15-12B, which ends the registration.

The last session with normal volume was 2020-04-02, at a close of $116.96.

**The buyer.** No file in the repo states who took over Raytheon, or on what terms. The data point to United Technologies, now `RTX` (CIK 101829). `sec-edgar` records a name change of that company on 2020-04-06. From 2019-06-10, the daily returns of `RTN` and `RTX` correlate at 0.92, against 0.60 from 2010 to 2019-06-07 (section 4). That is an inference from prices and dates, and not a source. A renewal with web access should check it and give the terms.

**Business.** The `sec-xbrl` figures for each calendar year:

| Year | Revenue | Operating income | Net income | Diluted EPS | Dividends a share |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2008 | $23.17bn | $2.62bn | $1.67bn | $3.92 | $1.12 |
| 2010 | $25.15bn | $2.61bn | $1.84bn | $4.88 | $1.50 |
| 2012 | $24.41bn | $2.99bn | $1.89bn | $5.65 | $2.00 |
| 2014 | $22.83bn | $3.18bn | $2.24bn | $7.18 | $2.42 |
| 2016 | $24.12bn | $3.90bn | $2.24bn | $7.55 | $2.93 |
| 2017 | $25.35bn | $4.23bn | $2.02bn | $6.95 | $3.19 |
| 2018 | $27.06bn | $4.54bn | $2.91bn | $10.15 | $3.47 |
| 2019 | $29.18bn | $4.77bn | $3.34bn | $11.93 | $3.77 |

- **Size.** The last cover count of shares is 278.4 million on 2020-02-10. At the last close, that count was worth about $32.6 billion. At the high close of $232.31 on 2020-01-16, it was worth about $64.7 billion.
- **Fewer shares.** The count fell from 389.4 million on 2009-07-17 to 278.4 million, or 28%. So EPS grew faster than net income.

**Venue, liquidity and costs.** The regular NYSE session was 09:30 to 16:00 Eastern Time. The median day of the last 252 sessions with normal volume traded 1.70 million shares, or $329 million. The registry gives a quoted spread of 2.56 basis points from 2013. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), a backtest pays $0.005 a share, with a $1.00 minimum: about 0.4 basis points at $116.96.

**Tax (`open_familyoffice/costs/tax.py`).** A backtest that holds `RTN` applies each regime's rules for shares, as for any US stock:

- **US:** first in, first out, with the wash-sale rule.
- **UK:** share matching, with Section 104.
- **Australia:** the 50% discount after 12 months.
- **New Zealand:** trading gains are income.
- **UAE:** no personal tax on gains.

Dividends pay the model's US withholding. The harness does not model the takeover or the tax on it.

## 2. Who runs it

Nobody runs it now: the 8-K of 2020-04-03 reports a change in control and a delisting (section 1).

**This report names no officer.** Its run had no access to outside pages, and no registered dataset names Raytheon's chief executive, chief financial officer or chair:

- `sec-edgar` reads Items 2.01, 2.02, 3.01 and 5.01 of the 8-K, and not Item 5.02, which reports a change of officer (`registry/datasets/sec-edgar.yaml`).
- The project reads no proxy statement (DEF 14A), so it has no pay or biographies.
- `sec-insiders` gives the daily sums of each company's Form 4 filings, with no names.

**What insiders traded, from `sec-insiders`.** Our copy has 370 days with a Form 4 filing, from 2006-01-13 to 2020-04-08. The sums count open-market purchases (code P) and sales (code S) only.

| Year | Filings | Value bought | Shares sold | Value sold |
| --- | ---: | ---: | ---: | ---: |
| 2006 | 88 | $0.00m | 131,643 | $5.72m |
| 2007 | 106 | $0.00m | 1,036,355 | $56.75m |
| 2008 | 72 | $0.00m | 567,002 | $35.30m |
| 2009 | 81 | $0.00m | 690,949 | $33.46m |
| 2010 | 91 | $0.00m | 432,573 | $22.13m |
| 2011 | 70 | $0.00m | 332,014 | $16.41m |
| 2012 | 84 | $0.00m | 836,276 | $44.99m |
| 2013 | 72 | $0.00m | 364,975 | $24.21m |
| 2014 | 77 | $0.00m | 332,334 | $32.99m |
| 2015 | 70 | $0.00m | 267,713 | $28.54m |
| 2016 | 53 | $0.00m | 128,701 | $16.09m |
| 2017 | 75 | $0.20m | 107,085 | $16.67m |
| 2018 | 94 | $0.25m | 157,126 | $33.65m |
| 2019 | 80 | $0.00m | 118,763 | $22.31m |
| 2020 | 58 | $0.02m | 41,809 | $9.04m |

- **Purchases were very rare.** In 14 years, only three days have an open-market purchase: 2017-08-02 ($199,852), 2018-05-02 ($249,895) and 2020-03-03 ($19,112).
- **The largest day of sales** was 2018-02-15: 92,904 shares for $20.06 million, in ten filings by officers.
- The data cannot say if the insiders planned these sales, because filings state a Rule 10b5-1 plan only from 2023.

A renewal with web access should fill this section from the 8-K Item 5.02 filings and the proxy statements of CIK 1047122.

## 3. The data

The price source is `alpha-vantage-prices`, symbol `RTN`: 5,139 daily bars from 1999-11-01 to 2020-04-03. Four more registered sources name the company, and `gdelt` matches its name.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `alpha-vantage-prices` | Daily bars, with an adjusted close | One stale bar at the end. One step in 2004 that no dividend explains. |
| `sec-edgar` | Events from filings, such as results (8-K Item 2.02) | Starts on 2011-07-28 for results. No Item 5.02. |
| `sec-xbrl` | Fundamentals as filed | Annual values from 2007 or 2008 |
| `index-history` | S&P 100 membership | Starts on 2008-12-02, and ends four sessions after the share |
| `sec-insiders` | Daily sums of insider trades on Form 4 | Daily sums with no names |
| `gdelt` | Mentions and emotions in the news | Counts news of 2026 for a share that ended in 2020 |

- **One stale bar at the end.** The bar of 2020-04-03 has the open, high, low and close at $116.96, the close of the day before, on 2,307 shares. So the last true return is that of 2020-04-02. A rule that reads the last bar sees a zero return on a day when `SPY` fell 1.45%.
- **A step in 2004 that looks like an error.** The ratio of the adjusted close to the close changes on 82 days, about once a quarter. On 2004-05-12, it implies a payment of $0.99 a share. The quarterly payments near it, on 2004-04-01 and 2004-07-02, are $0.20 each. That day the close rose 1.10%, and the adjusted close rose 4.34%. This report found no filing that explains it. If it is an error, the total return of the whole history is about 3% too high, or about 0.15% a year.
- **The other dividends agree with the filings.** From 2009, `sec-xbrl` gives the dividend of each quarter, such as $0.31 in 2009 and $0.9425 in 2019. The steps in the adjusted close are within 4% of them.
- **Membership ends after the share.** `index-history` shows `RTN` as a member from its first page, 2008-12-02, to a revision of 2020-04-09. The last true session is 2020-04-02. So for the four sessions from 2020-04-03 to 2020-04-08, the store has a member that no one could trade. This report did not check what the harness does with a held ticker that has no more bars.
- **News that is not about this share.** `gdelt` matches the name `raytheon`. From 2026-12-03, it counts current news for `RTN`, and `RTX` has no alias for that name (#3855). So the `gdelt` series of `RTN` says nothing about the share in this report.
- **Earnings events.** `sec-edgar` has 35 Item 2.02 events, one a quarter from 2011-07-28 to 2020-01-30. All came between 10:57 and 12:07 UTC, before the open. So each day's own session took the news.
- **Fundamentals.** `sec-xbrl` has 13 annual values of revenue, from 2007 to 2019, and 46 quarterly values of diluted EPS. A later filing restates some early values, so a backtest reads each value as known at its date.
- **Missing sessions.** None against `SPY`. The longest gap is from 2001-09-10 to 2001-09-17, when the US exchanges closed after the attacks of 11 September.
- **Suspect moves.** The harness's data-quality check flags two of the series' moves, the first on 2001-09-17 (`backtests/accruals-sp100.json`). `LMT` and `GD` also rose that day, so the move is not a bad bar on that evidence (section 4).

**Survivorship:** `RTN` is in the registry because Alpha Vantage still has its prices (#1352). Sixteen other departed members of the S&P 100 have no prices (`registry/README.md`).

**What our copy cannot show, and better sources:**

- **What holders received** (the 8-K of 2020-04-03 and the merger proxy on EDGAR, free, high): the deal terms, and the true last return.
- **Prices with a delisting return** (CRSP, paid, high): one total-return series to the end, which also settles the step of 2004-05-12.
- **Officers' changes and pay** (8-K Item 5.02 and DEF 14A for CIK 1047122, free, medium): the facts that section 2 lacks.
- **Results dates before 2011** (older 8-Ks on EDGAR, free, medium): `sec-edgar` reads only a company's recent filings.
- **Analysts' estimates** (paid, medium): `alpha-vantage-earnings` returned no quarters for `RTN` (`registry/datasets/alpha-vantage-earnings.yaml`).

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py RTN`, through 2020-04-03. They describe the past and test nothing.

- **Return and risk:** the series returned 9.94% a year, at a volatility of 28.63%. Its Sharpe ratio over bills was 0.42 ± 0.22.
- **Largest loss:** 51.53%, from 2020-01-16 to 2020-03-18. The share left the exchange 12 sessions later, so the series never recovered. Three earlier losses were almost as large: 49.0% (2008-02 to 2009-03), 45.2% (1999-11 to 2000-03) and 44.6% (2002-06 to 2003-03).
- **Shape:** the skew is 0.09 and the kurtosis 26.36, against 3 for a normal distribution. The tail exponents are 2.46 ± 0.15 for losses and 2.38 ± 0.15 for gains. Two days explain much of the kurtosis: −25.11% on 2000-01-18 and +26.76% on 2001-09-17.
- **Autocorrelation:** returns show −0.010, 0.007 and −0.008 at lags 1, 5 and 21, with a standard error of 0.014. So there is no linear pattern. Absolute returns show 0.235, 0.283 and 0.141, so volatility clusters.
- **Calendar:** Thursday has the highest daily mean (+0.121% ± 0.060%), and Monday the lowest (−0.012% ± 0.063%). November has the highest monthly mean (+0.178% ± 0.076%) and June the lowest (−0.133% ± 0.078%). These are the extremes of 17 means, and none is more than 2.4 standard errors from zero.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. Condition 1 held 48.6% of days, with a daily mean of +0.107% ± 0.031%. The mean was +0.052% ± 0.037% in condition 2, −0.057% ± 0.182% in condition 3 and −0.067% ± 0.083% in condition 4. The daily standard deviation was 1.554% in condition 1 and 3.110% in condition 3.
- **Benchmarks:** the correlation with `SPY` is 0.451, with a beta of 0.65 ± 0.04. With `AGG` it is −0.043, with `GLD` 0.006 and with `BTC-USD` 0.063.
- **Dependency graph:** the latest build has no usable edge.

**Peers** (computed by this report from daily returns):

| Span | `RTX` | `LMT` | `GD` | `BA` | `SPY` |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2010-01-04 to 2019-06-07 | 0.60 | 0.75 | 0.70 | 0.55 | 0.63 |
| 2019-06-10 to 2020-04-02 | 0.92 | 0.55 | 0.76 | 0.74 | 0.73 |

Before June 2019, `RTN` moved most with `LMT`. After it, `RTN` moved most with `RTX`. The first session of the change was 2019-06-10. `RTN` rose 0.69% that day on 5.9 million shares, against 1.0 million the session before, while `RTX` fell 3.13%. The next day `RTN` fell 5.11%. This report read no source that dates the announcement of a deal. It chose the split date after it saw the prices.

**The largest moves.** The table has the ten worst and the ten best returns of the adjusted close. "Not checked" means that this report read no source for that day. `sec-edgar` has no results dates before 2011-07.

| Date | RTN | SPY | LMT | Event at the time |
| --- | ---: | ---: | ---: | --- |
| 2000-01-18 | −25.11% | −0.79% | −2.44% | Not checked. The fall was the company's own. |
| 2000-12-01 | −14.97% | −0.05% | −7.92% | Not checked |
| 2020-03-16 | −13.53% | −10.94% | −12.37% | The crash of March 2020 |
| 2020-03-18 | −12.67% | −5.06% | +4.57% | The crash of March 2020 |
| 2020-03-11 | −9.51% | −4.87% | −2.79% | The crash of March 2020 |
| 2002-06-24 | −9.24% | +0.52% | −1.22% | Not checked |
| 2002-07-01 | −8.59% | −1.95% | −1.37% | Not checked |
| 2008-10-15 | −8.52% | −9.84% | −8.67% | The crash of October 2008 |
| 2020-03-27 | −8.49% | −2.98% | −0.56% | The crash of March 2020 |
| 2008-10-09 | −8.38% | −6.98% | −6.12% | The crash of October 2008 |
| 2020-03-25 | +8.39% | +1.50% | +10.65% | The rebound of March 2020 |
| 2000-04-20 | +8.53% | +0.48% | +8.68% | Not checked |
| 2000-01-25 | +9.23% | +1.14% | −1.60% | Not checked |
| 2000-04-24 | +9.69% | −1.09% | +14.05% | Not checked |
| 2000-06-09 | +10.09% | −0.21% | +2.27% | Not checked |
| 2001-01-25 | +10.26% | −0.25% | +7.84% | Not checked |
| 2000-07-20 | +11.94% | +1.39% | +5.42% | Not checked |
| 2008-10-28 | +12.17% | +11.69% | +10.52% | The market rally of 2008-10-28 |
| 2020-03-24 | +15.60% | +9.06% | +4.38% | The rebound of March 2020 |
| 2001-09-17 | +26.76% | −5.22% | +14.69% | The first session after the attacks of 11 September |

- **After 11 September 2001:** `RTN`, `LMT` and `GD` (+9.12%) rose on the day that `SPY` fell 5.22%. From 2001-09-10 to the end of 2001, `RTN` returned +32.2% and `LMT` +22.1%, against +4.6% for `SPY`.
- **March 2020:** from 2020-01-16 to 2020-03-18, `RTN` lost 51.5% and `RTX` 48.0%. `LMT` lost 21.2% and `SPY` 27.5%. So in the crash `RTN` fell like `RTX`, and not like `LMT`, its closest peer until June 2019.
- **Results days:** on the 35 sessions that took an Item 2.02, the return less `SPY`'s ranged from −4.86% (2018-10-25) to +6.98% (2015-07-23).
- **Years:** the best were +62.5% in 2013, +45.5% in 2019, +36.4% in 2004, and +34.2% in both 2006 and 2017. The worst full years were −16.5% in 2018 and −14.2% in 2008. In 2020, to the end, the return was −46.6%.

## 5. What drives it

This unattended run read no outside source on the company. So each driver below is what the project's own data show, and a question for a later report.

1. **A common factor of its peers.** `RTN` correlated more with `LMT` (0.75) and `GD` (0.70) than with `SPY` (0.63) from 2010 to June 2019. [The report on Lockheed Martin](LMT.md) and [the one on General Dynamics](GD.md) call them defence firms. Defence budgets may be the common factor, but our data can't show it.
2. **War and attack.** The day of the largest gain was the first session after 11 September 2001, when `LMT` and `GD` rose too. That is one event. #2565 is the open issue to review Caldara and Iacoviello (2022), who measure geopolitical risk from news.
3. **The pending deal.** From June 2019, `RTN` moved with `RTX`. Mitchell and Pulvino (2001) show that a hedged position in pending deals barely moves with the market, except in sharp market falls ([review](../literature/merger-arbitrage-risk.md)). They hedge a stock deal with a short in the acquirer. A holder of the target alone has no such hedge, and that holder lost half in 2020.
4. **Earnings.** Results days moved the share by up to 7.0% against `SPY` (section 4). Prices drift in the direction of an earnings surprise for weeks after it ([review](../literature/post-earnings-drift.md)).
5. **Fewer shares.** The share count fell 28% from 2009 to 2020 (section 1). Ikenberry, Lakonishok and Vermaelen (1995) report that prices underreact to repurchases ([review](../literature/share-repurchase-underreaction.md)). `share-count-shrink-sp100` tests that on the S&P 100.

**Literature.** Reviews that the project has:

- [Characteristics of risk and return in risk arbitrage](../literature/merger-arbitrage-risk.md): the returns of announced deals, and their losses in crashes.
- [Economic links and predictable returns](../literature/economic-links-predictable-returns.md): news about one firm reaches linked firms late.
- [Simple pairs trading](../literature/simple-pairs-trading.md): pairs of close substitutes, such as `RTN` and `LMT` before 2019.
- [Post-earnings drift](../literature/post-earnings-drift.md) and [share repurchase underreaction](../literature/share-repurchase-underreaction.md): slow reactions to results and to buybacks.

Papers with open issues and no review yet:

- **#2565:** Caldara and Iacoviello (2022), on measuring geopolitical risk.
- **#910:** Lakonishok and Lee (2001), on whether insider trades are informative.
- **#3423:** Moeller, Schlingemann and Stulz (2005), on the returns of acquirers. `RTX` fell 3.13% on 2019-06-10 and 3.96% the day after.

## 6. What the project knows

24 strategies have `RTN` in their universe, through the basket `sp100` or a list of its tickers. None trades it alone, so no verdict below is about Raytheon itself. Most hold a stock only while it is an S&P 100 member as known then, which for `RTN` is from 2008-12-02 to 2020-04-09. The table gives their net results in `backtests/`, against equal weights in the same universe (1/N) where the record has them.

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009-10 | 21.9% | 1.01 | 0.79 | candidate |
| `sp100-buyback-capex-discipline` | 2010-01 | 14.0% | 0.88 | 0.77 | candidate |
| `share-count-shrink-sp100` | 2010-01 | 13.4% | 0.80 | 0.75 | candidate |
| `quality-profit-safety-sp100` | 2009-10 | 17.0% | 0.79 | 0.79 | candidate |
| `gross-profitability-sp100` | 2010-01 | 13.2% | 0.78 | 0.75 | candidate |
| `asset-growth-sp100` | 2010-01 | 13.0% | 0.68 | 0.75 | candidate |
| `pead-sp100-sue` | 2011-11 | 12.3% | 0.68 | 0.80 | candidate |
| `sp100-post-split-drift` | 2009-01 | 9.8% | 0.67 | 0.80 | candidate |
| `sp100-momentum-12-1` | 2009-01 | 13.3% | 0.63 | 0.79 | candidate |
| `sp100-announcement-month` | 2009-08 | 11.6% | 0.61 | 0.79 | candidate |
| `financial-comps-sp100` | 2010-04 | 10.9% | 0.53 | 0.79 | candidate |
| `greenwald-epv-sp100` | 2011-04 | 8.7% | 0.45 | 0.73 | candidate |
| `graham-defensive-eight` | 2016-04 | 16.5% | 0.78 | 0.72 | **rejected** |
| `graham-defensive-count` | 2016-04 | 14.5% | 0.74 | 0.72 | **rejected** |
| `graham-record-yield-momentum` | 2016-04 | 10.4% | 0.59 | 0.72 | **rejected** |
| `sp100-calm-conditions` | 2008-12 | 5.8% | 0.38 | 0.81 | **rejected** |
| `sp100-earnings-price-divergence` | 2010-03 | 2.7% | 0.18 | 0.78 | **rejected** |
| `piotroski-f-score-sp100` | 2010-07 | 2.7% | 0.17 | 0.81 | **rejected** |
| `pead-sp100-next-announcement` | 2011-11 | −0.4% | 0.03 | 0.80 | **rejected** |
| `graham-defensive` | 2016-04 | 2.0% | −0.05 | 0.72 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010-10 | −4.7% | −0.32 | none | **rejected** |
| `sp100-weekly-reversal` | 2008-12 | −45.3% | −3.72 | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010-10 | 1.6% | none | none | **rejected** |
| `sp100-post-inclusion-fade` | 1962-01 | 4.6% | none | none | **rejected** |

- **The records do not show** if most of these strategies held `RTN`. Each record lists the ticker in its warnings, such as the bad-tick check. The paper on [accruals](../../papers/accruals-sp100/README.md) does say. From 2015Q2 to 2016Q1, its quarterly results list `RTN` in the book of high accruals, and not in the rule's own book.
- **Rules that read fundamentals** can use `RTN` well, because `sec-xbrl` has each annual value from 2008 to 2019 for the fields that this report read.
- **The end of the share reaches them all.** A strategy that held `RTN` at the end met the stale bar and the four days of membership with no true price (section 3).

**Portfolios.** Seven portfolios hold one of these strategies:

- `gross-profitability-sp100` is in `eight-sources-equal-risk` and `eight-sources-past-risk`.
- `pead-sp100-sue` is in `bonds-daily-curve-carry-two-equity-rules-hrp` and `equities-daily-four-rules-hrp`.
- `accruals-sp100` is in `crypto-monthly-paper-trades-hrp`.
- `graham-defensive` is in `equities-quarterly-invvol`.
- `piotroski-f-score-sp100` is in `all-kinds-climbed-pool`.

The first two are paper trades. `equities-daily-four-rules-hrp` and `all-kinds-climbed-pool` are **rejected**, and the other three are candidates.

**Earlier draws.** No earlier draw names `RTN`. `draw-1222234515`, this one, is its first research draw. Its peers [LMT](LMT.md) and [GD](GD.md) have reports. `RTX` and `BA` have none.

## 7. This quarter

### The quarter's news

`RTN` left the exchange on 2020-04-03. So no event of 2026Q4 can move the series. Its last months had three dated events in `sec-edgar`. The returns come from `scripts/ticker_news.py RTN`.

| Date | Event | Session | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2020-01-30 | 8-K Item 2.02, results, accepted at 11:57 UTC | Before the open of 2020-01-30 | −0.54% | −0.86% |
| 2020-04-03 | 8-K Items 2.01, 3.01 and 5.01, accepted at 13:19 UTC | Before the open of 2020-04-03. The bar is stale (section 3). | 0.00% | +1.45% |
| 2020-04-03 | Form 25-NSE, accepted at 17:42 UTC | The same stale bar | 0.00% | +1.45% |

The last true session, 2020-04-02, returned −4.47%, or −6.78% less `SPY`'s return.

**News and emotions (`gdelt`).** These numbers are about news of 2026 that names Raytheon, and not about this share.

- The series has 372 mentions on 19 days, from 2026-12-03 to 2026-12-22. That is 8.1 for each 10,000 articles of `_all`. It has no earlier quarter to compare.
- Anger is the highest emotion that the block prints, at 13.31 words per 1,000. Sadness has 6.59 and fear 3.25.
- Two days hold 253 of the 372 mentions: 2026-12-16 (154) and 2026-12-15 (99). This report read no article, so it does not say why.
- In the same quarter `RTX` has 19 mentions. #3855 is the open issue to count this news for `RTX`.

### Ahead

From 2026-12-23 to the end of 2027Q1 (2027-03-31), no market event can change the series.

- **The series is final.** Alpha Vantage can still change the old bars. A new pull that drops the stale bar, or corrects the step of 2004-05-12, changes the numbers block.
- **The `gdelt` series can stop.** If `RTX` takes the name `raytheon` (#3855), new articles no longer count for `RTN`.
- **The next report.** This report goes stale after 2026Q4. A renewal with web access should fill section 2, and check the buyer and the terms. It should also find the events of 2000, 2001 and 2002 in section 4.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`. The history of `RTN` ends on 2020-04-03, so a split at that date leaves the test only the other members' later data.

- **End each departed member at its last true session.** This is a check of the data before it is a strategy. For each departed S&P 100 member, take the first Form 25-NSE or 8-K Item 3.01 in `sec-edgar` that comes with an 8-K Item 2.01. End the prices and the membership at the last session before it. `RTN` has one stale bar and four such days of membership. Covidien has six stale bars ([COV](COV.md)). Then rerun, as new trials, the S&P 100 strategies that start before 2020. Source: section 3 of this report. Refuted, as a cause of bias, if no strategy's net Sharpe ratio moves by more than its standard error. `data_through: 2020-04-03`.
- **Follow a defence firm's results into its peers, with Raytheon in the sample.** [The report on Lockheed Martin](LMT.md) proposes a rule on results days. When one firm's results move it by more than 5% against `SPY`, hold its peers in that direction for 21 sessions. It lacks results dates, because `sec-edgar` has one for `LMT`. `RTN` adds 35, from 2011-07 to 2020-01. Only two of them moved it by more than 5% against `SPY`: 2015-07-23 and 2019-07-25. So the test should set its threshold as a multiple of the stock's own volatility, before it reads the returns. Source: Cohen and Frazzini (2008), [review](../literature/economic-links-predictable-returns.md). Their links run from customers to suppliers, so peers are an extension. Refuted if the peers' mean return less `SPY`'s over the 21 sessions is not positive after costs. `data_through: 2020-04-03`.
- **Pairs that include departed members.** Each six months, form pairs of S&P 100 members in one industry from the last 12 months of total returns. Trade a pair when its spread moves two standard deviations from its formation mean. Include the members that later left, such as `RTN` with `LMT`. End a pair when a company announces a takeover of one leg. Source: [Simple pairs trading](../literature/simple-pairs-trading.md), and the correlation of 0.75 in section 4, which fell to 0.55 in the last ten months. It needs announcement dates that `sec-edgar` does not read (8-K Item 1.01). Refuted if the net return a year does not beat bills after costs and borrow fees, or if it fails StepM. `data_through: 2020-04-03`.
- **Leave a stock-deal target when market conditions turn turbulent.** Hold S&P 100 members with a pending stock takeover, hedged with a short in the acquirer at the deal's ratio. Hold bills in conditions 3 and 4. `RTN` alone lost 51.5% in the crash of 2020, and `RTX` 48.0%, so the hedge would have carried most of the loss. Source: Mitchell and Pulvino (2001), [review](../literature/merger-arbitrage-risk.md), who find the losses of such portfolios in sharp market falls. It needs deal terms, which the project does not have. Refuted if the net return a year does not beat bills after costs and borrow fees. Also refuted if the market filter does not make the largest loss smaller. `data_through: 2020-04-03`.
