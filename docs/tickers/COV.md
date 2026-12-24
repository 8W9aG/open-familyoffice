---
ticker: COV
written: 2026-12-19T21:40:00Z
quarter: 2026Q4
data_through: 2015-02-03
driver: ""
summary: >-
  The common stock of Covidien, a maker of medical products, which Medtronic took over on
  2015-01-26. Our copy runs from 2007-06-14 to 2015-02-03, but its last six bars are stale
  copies of the last close, and it does not adjust for the Mallinckrodt spin-off of 2013. This
  report was written with no access to outside pages, so it names no officer and gives no deal
  terms.
sources:
  - "Cusatis, P. J., Miles, J. A., & Woolridge, J. R. (1993). Restructuring through spinoffs: The stock market evidence. Journal of Financial Economics, 33(3), 293-311."
  - "Mitchell, M., & Pulvino, T. (2001). Characteristics of Risk and Return in Risk Arbitrage. Journal of Finance, 56(6), 2135-2175."
  - "Lakonishok, J., & Lee, I. (2001). Are Insider Trades Informative? Review of Financial Studies, 14(1), 79-111."
---

## 1. What it is

`COV` is the registry's name for the common stock of Covidien (SEC CIK 1385187). It traded on the NYSE in US dollars (`registry/tickers/COV.yaml`). **It cannot be traded now.** The registry keeps it so that the S&P 100 strategies can hold Covidien while it was a member (#1352, `registry/README.md`).

An unattended run wrote this report, with no access to outside pages (#1528). So it gives only what the registry, the registered datasets and `docs/literature/` show. It gives no company history that those files do not state.

**What the project's files say about the company.**

- **A maker of medical products.** `registry/tickers/MDT.yaml` says that Medtronic plc took over Medtronic Inc on 2015-01-26, "when it bought Covidien" (#2558).
- **The end of the share.** `sec-edgar` has, for CIK 1385187, an 8-K accepted at 01:24 UTC on 2015-01-27. Its items are 2.01 (a completed acquisition), 3.01 (a delisting notice) and 5.01 (a change in control). It has a Form 25-NSE (removal from the exchange) on 2015-01-30, and a Form 15-12G (end of registration) on 2015-02-27. The last session with volume in our copy is 2015-01-26. This report did not read the terms that holders received, so it does not give them.
- **The Mallinckrodt spin-off.** [The report on Mallinckrodt](SPINCO-1567892.md) says that Covidien separated its pharmaceuticals business, Mallinckrodt plc, on 2013-06-28, and that `MNK` traded from 2013-07-01. `sec-edgar` has a Covidien 8-K Item 2.01 accepted at 21:16 UTC on 2013-07-01. That report found no primary source for the record date or the ratio, and this report has none either.
- **Name changes.** `sec-edgar` records a change of the registrant's name on 2007-01-18 and on 2009-06-18. This report did not read either filing, so it does not give the names.

**Business.** The `sec-xbrl` figures, as each 10-K filed them:

| Fiscal year to | Revenue | Net income | Diluted EPS | Dividends a share |
| --- | ---: | ---: | ---: | ---: |
| 2007-09 | $9.32bn | −$0.34bn | −$0.69 | |
| 2008-09 | $10.36bn | $1.36bn | $2.70 | |
| 2009-09 | $10.68bn | $0.91bn | $1.79 | |
| 2010-09 | $10.43bn | $1.63bn | $3.24 | $0.74 |
| 2011-09 | $11.57bn | $1.87bn | $3.76 | $0.83 |
| 2012-09 | | $1.91bn | $3.92 | $0.94 |
| 2013-09 | | $1.70bn | $3.61 | $1.10 |
| 2014-09 | | $1.66bn | $3.65 | $1.32 |

The last cover count of shares is 454.5 million on 2015-01-21. At the last close of $106.71, that count was worth about $48.5 billion.

**Venue, liquidity and costs.** The regular NYSE session was 09:30 to 16:00 Eastern Time. The median day of the last 252 bars with volume traded 2.76 million shares, or $242 million. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), a backtest pays $0.005 a share, with a $1.00 minimum: about 0.5 basis points at $106.71. `registry/tickers/COV.yaml` gives a quoted spread of 9.13 basis points from 2013.

**Tax (`open_familyoffice/costs/tax.py`).** A backtest that holds `COV` applies each regime's rules for shares, as for any US stock:

- **US:** first in, first out, with the wash-sale rule.
- **UK:** share matching, with Section 104.
- **Australia:** the 50% discount after 12 months.
- **New Zealand:** trading gains are income.
- **UAE:** no personal tax on gains.

Dividends pay the model's US withholding. The harness does not model a spin-off or a takeover. It gives no Mallinckrodt or Medtronic shares to a holder, and it does not model the tax on them.

## 2. Who runs it

Nobody runs it now: the company became part of Medtronic on 2015-01-26 (`registry/tickers/MDT.yaml`).

**This report names no officer.** Its run had no access to outside pages, and no registered dataset names Covidien's chief executive, chief financial officer or chair:

- `sec-edgar` reads Items 2.01, 2.02, 3.01 and 5.01 of the 8-K, and not Item 5.02, which reports a change of officer (`registry/datasets/sec-edgar.yaml`). It also reads only a company's recent filings, so Covidien's events start in 2011-11.
- The project reads no proxy statement (DEF 14A), so it has no pay or biographies.
- `sec-insiders` gives the daily sums of each company's Form 4 filings, with no names.

**What insiders traded, from `sec-insiders`.** Our copy has 188 days with a Form 4 filing, from 2007-07-02 to 2015-01-28. The sums count open-market purchases (code P) and sales (code S) only.

| Year | Filings | Shares bought | Value bought | Shares sold | Value sold |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2007 | 52 | 23,900 | $0.95m | 0 | $0.00m |
| 2008 | 97 | 23,088 | $1.17m | 336,731 | $16.40m |
| 2009 | 123 | 2,991 | $0.11m | 72,913 | $3.42m |
| 2010 | 148 | 19,500 | $0.74m | 77,011 | $3.82m |
| 2011 | 164 | 18,000 | $1.02m | 848,058 | $47.29m |
| 2012 | 191 | 18,061 | $1.02m | 872,486 | $49.95m |
| 2013 | 169 | 0 | $0.00m | 1,110,992 | $71.03m |
| 2014 | 110 | 19,015 | $1.71m | 487,905 | $37.12m |
| 2015 | 22 | 0 | $0.00m | 0 | $0.00m |

- **The largest day of sales** was 2011-04-29: 552,307 shares for $31.07 million, in seven filings. All seven were by officers, and one of them was also by a director.
- **Purchases were small.** No year has more than $1.71 million of open-market purchases. In 2014, insiders bought $1.13 million from 2014-08-19 to 2014-08-28 and $0.58 million on 2014-11-17. These came after the jump of 2014-06-16 (section 4) and before the takeover.
- **Sales grew from 2011 to 2013.** The data cannot say if the insiders planned them, because filings state a Rule 10b5-1 plan only from 2023.

A renewal with web access should fill this section from the 8-K Item 5.02 filings and the proxy statements of CIK 1385187.

## 3. The data

The price source is `alpha-vantage-prices`, symbol `COV`: 1,924 daily bars from 2007-06-14 to 2015-02-03. Four more datasets name the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `alpha-vantage-prices` | Daily bars, with an adjusted close | Six stale bars at the end. Misses the 2013 spin-off. |
| `sec-edgar` | Events from filings, such as results (8-K Item 2.02) | Starts on 2011-11-15 for results. No Item 5.02. |
| `sec-xbrl` | Fundamentals as filed | Revenue stops after fiscal 2011, long-term debt after 2012-06 |
| `index-history` | S&P 100 membership | Shows a member only from 2008-12-02 to 2010-07-10 |
| `sec-insiders` | Daily sums of insider trades on Form 4 | Daily sums with no names |

- **Six stale bars at the end.** The last bar with volume is 2015-01-26, at $106.71 on 24.9 million shares. The bars of 2015-01-27 to 2015-02-03 repeat $106.71 as the open, high, low and close, with a volume of zero. So the series runs six sessions after the takeover. The harness's data-quality check flags it: "1 runs of 5 or more equal closes, the longest 7" (`backtests/accruals-sp100.json`). A rule that reads `COV` sees six days of zero return after the company was gone.
- **The Mallinckrodt spin-off is not in the adjusted close.** The bar of 2013-07-01 shows −8.64% on both the close and the adjusted close, while `SPY` rose 0.59%. It is the first session after the separation of 2013-06-28. The ratio of the adjusted close to the close does not change that day. So the series counts the value of the Mallinckrodt shares as a loss. The true return of a holder that day was the price change plus the value of the Mallinckrodt shares. This report has no ratio, so it did not compute that.
- **The dividends agree with the filings.** The ratio of the adjusted close to the close changes on 30 days, about once a quarter, from 2007-10-04 to 2014-12-30. The dividend that each step implies rises from $0.16 to $0.36 a quarter. For fiscal 2012 to 2014, the four steps of each year sum to $0.88, $1.04 and $1.28. `sec-xbrl` gives $0.94, $1.10 and $1.32. So the steps are 3% to 6% below the filed amounts, which changes the total return by less than 0.1% a year. Calendar 2012 has five steps, because one came on 2012-12-12 and not in January.
- **A short membership.** `index-history` shows `COV` as a member from 2008-12-02 to a revision of 2010-07-10. This report did not check that against another list of members. If Covidien stayed in the index after 2010, the S&P 100 strategies miss it from then to 2015.
- **Gaps in the fundamentals.** `sec-xbrl` has revenue only to fiscal 2011, and long-term debt only to 2012-06-29. The 10-Ks after that may use other tags, which this report did not check. A rule that needs revenue, such as gross profitability, sees the fiscal 2011 value until the company leaves the store. Fiscal 2010 and 2012 also appear with two period ends each, such as 2012-09-28 and 2012-09-30. Fiscal 2008 and 2009 have two values of revenue, from the 10-Ks of 2009 and 2010. The later value is the restated one.
- **Earnings events.** `sec-edgar` reads only a company's recent filings (`registry/datasets/sec-edgar.yaml`). So Covidien's 21 Item 2.02 events start on 2011-11-15. Covidien filed most of them between 10:00 and 13:00 UTC, before the open. It filed some after the close, such as on 2012-11-26, 2013-05-03, 2013-05-17 and 2013-09-12. Some quarters have two events, such as 2011-11-15 with 2011-12-15, and 2014-07-11 with 2014-07-25. This report did not read the second filing of each pair.
- **Missing sessions.** None before the takeover. The longest gap is from 2012-10-26 to 2012-10-31, two sessions with no bar. `SPY` has no bar on those days either.
- **Survivorship:** `COV` is in the registry because Alpha Vantage still has the Covidien prices (#1352). Sixteen other departed members of the S&P 100 have no prices (`registry/README.md`).

**What our copy cannot show, and better sources:**

- **Prices with each distribution** (CRSP, paid, high): one total-return series to the takeover. It includes the Mallinckrodt shares and what Medtronic paid.
- **The deal terms** (the 8-Ks of CIK 1385187, free, high): the ratio of Mallinckrodt shares, and what holders got on 2015-01-26.
- **Officers' changes and pay** (8-K Item 5.02 and DEF 14A for CIK 1385187, free, medium): the facts that section 2 lacks.
- **A second list of S&P 100 members** (S&P's own notices, paid, medium): to check the removal of 2010-07-10.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py COV`, through 2015-02-03. They describe the past and test nothing. The faults in section 3 change the return a little.

- **Return and risk:** the series returned 13.47% a year, at a volatility of 27.38%. Its Sharpe ratio over bills was 0.58 ± 0.36.
- **Largest loss:** 50.42%, from 2008-09-11 to 2009-03-09. The recovery took 773 days from that low, to about 2011-04.
- **Shape:** the skew is +0.99 and the kurtosis 17.88, against 3 for a normal distribution. The tail exponents are 2.81 ± 0.29 for losses and 2.79 ± 0.28 for gains. The positive skew comes mostly from one day, 2014-06-16 (below).
- **Autocorrelation:** returns show +0.003 at lag 1, −0.058 at lag 5 and −0.086 at lag 21, with a standard error of 0.023. The values at lags 5 and 21 are about 2.5 and 3.7 standard errors below zero, and small. Absolute returns show 0.177, 0.149 and 0.165, so volatility clusters.
- **Calendar:** Tuesday has the highest daily mean (+0.184% ± 0.075%), and Wednesday the lowest (+0.003% ± 0.085%). January has the highest monthly mean (+0.280% ± 0.121%) and July the lowest (−0.059% ± 0.123%). These are the extremes of 17 means. Tuesday is about 2.5 standard errors above zero, which the highest of 17 means can show by chance.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. Condition 1 held 65% of days, with a daily mean of +0.154% ± 0.040%. The mean was −0.171% ± 0.152% in condition 2, −0.002% in condition 3 and −0.071% ± 0.112% in condition 4. The daily standard deviation rose from 1.400% in condition 1 to 2.163% in condition 4.
- **Benchmarks:** the correlation with `SPY` is 0.586, with a beta of 0.71 ± 0.04. With `AGG` it is −0.028, and with `GLD` 0.015.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best returns of the adjusted close. "Item 2.02" means that `sec-edgar` has a results filing before that session's open. The events happened at the same time as the moves. This report did not test that they caused them, and it read no source about why the price moved. "Not checked" means that it read no source for that day. `sec-edgar` has no events before 2011-11, so the days of 2008 and 2009 can have no Item 2.02.

| Date | COV | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2008-10-09 | −9.26% | −6.98% | The crash of October 2008 |
| 2013-07-01 | −8.64% | +0.59% | The first session after the Mallinckrodt spin-off (section 3). Not a loss to a holder. |
| 2008-10-15 | −8.19% | −9.84% | The crash of October 2008 |
| 2008-12-01 | −7.33% | −8.86% | The market's fall of 2008-12-01 |
| 2014-10-15 | −7.04% | −0.68% | Not checked |
| 2013-04-26 | −6.64% | −0.18% | Item 2.02, accepted at 10:03 UTC |
| 2008-10-27 | −6.01% | −3.55% | The crash of October 2008 |
| 2009-01-23 | −5.99% | +0.44% | Not checked |
| 2008-10-06 | −5.92% | −5.09% | The crash of October 2008 |
| 2009-02-26 | −5.72% | −1.63% | Not checked |
| 2008-12-17 | +5.76% | −0.97% | Not checked |
| 2007-07-30 | +5.85% | +1.56% | Not checked |
| 2008-10-28 | +5.96% | +11.69% | The market rally of 2008-10-28 |
| 2009-01-26 | +6.03% | +0.69% | Not checked |
| 2009-09-11 | +6.38% | −0.02% | Not checked |
| 2011-08-09 | +6.78% | +4.65% | The market rally of 2011-08-09 |
| 2008-11-24 | +7.34% | +6.93% | The market rally of 2008-11-24 |
| 2011-08-11 | +8.75% | +4.49% | The market rally of 2011-08-11 |
| 2008-10-13 | +14.61% | +14.52% | The market rally of 2008-10-13 |
| 2014-06-16 | +20.45% | +0.08% | Not checked |

- **2014-06-16 is the largest move** by far: 20.3 standard deviations, by the harness's bad-tick check. `sec-edgar` has no event for that day. It is about seven months before the takeover closed. This report read no source that dates the announcement of the deal, so it does not say that this was the day.
- **Results days.** On the 21 sessions that took an Item 2.02, the return less `SPY`'s ranged from −6.47% (2013-04-26) to +4.12% (2012-01-26).
- **Calendar years** of the adjusted close: −17.0% in 2008, +34.5% in 2009, −3.0% in 2010 and +0.3% in 2011. Then +31.1% in 2012, +19.5% in 2013 and +53.2% in 2014. The high of the last 252 bars was $108.07 on 2015-01-23, and the low was $66.42 on 2014-02-05.

## 5. What drives it

1. **Spin-off and takeover.** Covidien separated Mallinckrodt in 2013-06, and Medtronic took it over in 2015-01 (section 1). Cusatis, Miles and Woolridge (1993) report that parents and spun-off firms earn more than matched firms for up to three years after a spin-off ([review](../literature/spinoff-returns.md)). They find that the excess comes from the firms taken over afterwards. Medtronic took over Covidien, a parent, about 19 months after its spin-off. That is one case, and it fits the paper's account. It is not a test of it.
2. **The takeover premium and the deal spread.** From the jump of 2014-06-16 to 2015-01-26, the share was a target with a pending deal. Mitchell and Pulvino (2001) show that the returns of targets in pending deals barely move with the market. In sharp falls they do, because deals fail more often then ([review](../literature/merger-arbitrage-risk.md)). This report did not read the deal's terms, so it cannot give the spread.
3. **Earnings.** Results days moved the share by up to 6.6% against `SPY` (section 4). Prices drift in the direction of an earnings surprise for weeks after it ([review](../literature/post-earnings-drift.md)).
4. **The economy.** The beta to `SPY` was 0.71, below the market's. But the share still fell with the market in October 2008 and rose with it in August 2011.
5. **Insiders.** Insiders sold much more than they bought in every year from 2008 (section 2). Lakonishok and Lee (2001) report that insider purchases predict returns better than sales. #910 is the open issue to review that paper.

**Literature.** Reviews that the project has:

- [Restructuring through spinoffs](../literature/spinoff-returns.md): returns of parents and spun-off firms after a spin-off.
- [Characteristics of risk and return in risk arbitrage](../literature/merger-arbitrage-risk.md): the returns of targets in announced deals.
- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it.
- [Event studies](../literature/event-studies.md): the method to measure a return around a dated event, such as the results days in section 4.

Papers with open issues and no review yet:

- **#910:** Lakonishok and Lee (2001), on whether insider trades are informative.
- **#3396:** McConnell, Ozbilgin and Wahal (2001), on the returns of spin-offs and parents.
- **#2197:** Desai and Jain (1999), on the performance of firms after a spin-off that makes them more focused.
- **#2196:** Abarbanell, Bushee and Raedy (2003), on the price pressure when institutions sell the shares of a spun-off firm.

## 6. What the project knows

Twenty strategies have `COV` in their universe, through the basket `sp100` or a list of its tickers. None trades it alone, so no verdict below is about Covidien itself. All of them hold a stock only while it is an S&P 100 member as known then. `index-history` shows `COV` as a member from 2008-12-02 to 2010-07-10 (section 3). So only the strategies that start before mid-2010 could hold it. The table gives their net results in `backtests/`.

| Strategy | Start | Net return a year | Net Sharpe | Verdict |
| --- | --- | ---: | ---: | --- |
| `accruals-sp100` | 2009-10 | 22.0% | 1.02 | candidate |
| `quality-profit-safety-sp100` | 2009-10 | 17.0% | 0.79 | candidate |
| `share-count-shrink-sp100` | 2010-01 | 13.6% | 0.81 | candidate |
| `gross-profitability-sp100` | 2010-01 | 13.3% | 0.79 | candidate |
| `asset-growth-sp100` | 2010-01 | 13.2% | 0.69 | candidate |
| `sp100-momentum-12-1` | 2009-01 | 13.4% | 0.63 | candidate |
| `sp100-announcement-month` | 2009-08 | 11.6% | 0.61 | candidate |
| `financial-comps-sp100` | 2010-04 | 10.9% | 0.53 | candidate |
| `sp100-calm-conditions` | 2008-12 | 5.9% | 0.38 | **rejected** |
| `sp100-weekly-reversal` | 2008-12 | −45.3% | −3.71 | **rejected** |

- **Ten more strategies start after 2010-07,** so none of them can hold `COV`. They are `piotroski-f-score-sp100` (2010-07), the two Piotroski long-short rules (2010-10) and `greenwald-epv-sp100` (2011-04). They also include `pead-sp100-sue` and `pead-sp100-next-announcement` (2011-11), and the four Graham strategies (2016-04). Of these, `greenwald-epv-sp100` and `pead-sp100-sue` are candidates, and the rest are **rejected**.
- **The faults of section 3 come after the membership.** The spin-off bar of 2013-07-01 and the stale bars of 2015 come after 2010-07-10. So, as the store stands, no strategy holds `COV` on those days. If a second source moves the end of the membership to 2015, the two faults reach every S&P 100 strategy.
- **The records do not show** if any of these strategies held `COV`. Each record lists the ticker only in its warnings, such as the bad-tick check of 11 days.

**The spin-off.** Mallinckrodt is `SPINCO-1567892`, in the spin-off strategies' universe. [Its report](SPINCO-1567892.md) gives its history.

**Earlier draws.** No earlier draw names `COV`. `draw-1219210845`, this one, is its first research draw.

## 7. This quarter

### The quarter's news

`COV` stopped trading when Medtronic's takeover closed on 2015-01-26. So no event of 2026Q4, from 2026-10-01 to this report, can move the series. The series' last quarter, 2015Q1, had three dated events in `sec-edgar`:

| Date | Event | Session |
| --- | --- | --- |
| 2015-01-22 | 8-K Item 2.02, results, accepted at 13:05 UTC | Before the open of 2015-01-22: +3.90%, +2.42% against `SPY` |
| 2015-01-27 | 8-K Items 2.01, 3.01 and 5.01, accepted at 01:24 UTC | None. The last session was 2015-01-26 (+0.23% for `SPY`, −1.26% for `COV`). |
| 2015-01-30 | Form 25-NSE, removal from the NYSE | None |

The sentiment is **Not applicable**: `gdelt` has no series for `COV`.

### Ahead

From 2026-12-19 to the end of 2027Q1 (2027-03-31), no market event can change the series.

- **The series is final.** Alpha Vantage can still change the old bars. A new pull that drops the six stale bars, or adjusts the spin-off bar, changes the numbers block.
- **`index-history` can change.** A new revision of the Wikipedia article can move the dates of membership in section 3.
- **The next report.** This report goes stale after 2026Q4. A renewal with web access should fill section 2, give the terms of the spin-off and the takeover, and check the end of the membership.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`. The history of `COV` ends on 2015-02-03, so a split at that date leaves the test only the other members' later data.

- **Drop the stale bars after a takeover.** This is a check of the data before it is a strategy. For each departed member that reads `alpha-vantage-prices`, find the runs of bars at the end of the series with zero volume. In such a bar, the open, high, low and close are equal. Match each run to an 8-K Item 2.01 or a Form 25-NSE in `sec-edgar`. `COV` has one run of six bars, after the Item 2.01 of 2015-01-27. Then rerun, as new trials, the S&P 100 strategies whose windows hold such a run. Source: section 3 of this report. Refuted, as a cause of bias, if no strategy's net Sharpe ratio moves by more than its standard error. `data_through: 2015-02-03`.
- **Adjust the S&P 100 prices for spin-offs.** For each S&P 100 member, list each day with a fall of more than 5% against `SPY`. Keep the days on which the ratio of the adjusted close to the close does not change. Match the days to the Form 10 filings of the `sec-edgar` series `spin-offs`, which give each distribution's terms. `COV` has one such day, 2013-07-01, for Mallinckrodt. Sara Lee has another ([HSH](HSH.md)). Source: section 3 of this report. Refuted, as a cause of bias, if the corrected series change no strategy's net Sharpe ratio by more than its standard error. `data_through: 2015-02-03`.
- **Hold S&P 100 parents for three years after a spin-off.** Each day, hold in equal shares the S&P 100 members that completed a spin-off in the last 36 months, from the `spin-offs` series. Hold bills when none qualify. Covidien would qualify from 2013-07 until its takeover. Source: Cusatis, Miles and Woolridge (1993), [review](../literature/spinoff-returns.md), who found the parents' excess return mostly in parents taken over later. It needs the parent's CIK in each spin-off, which this report did not check the series gives, and the corrected prices of the idea above. Refuted if the net return a year does not beat 1/N of the same members after costs, or if it fails StepM. `data_through: 2015-02-03`.
- **Insiders' purchases in an S&P 100 member.** Hold the S&P 100 members whose insiders made net open-market purchases in the last six months, by the `insider` operator on `sec-insiders`. Covidien's insiders sold more than they bought in each year from 2008, but they bought in 2014-08 and 2014-11, during the pending deal. Source: Lakonishok and Lee (2001), #910. Refuted if the net Sharpe ratio does not beat 1/N of the same members, or if it fails StepM. `data_through: 2015-02-03`.
