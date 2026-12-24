---
ticker: WAG
written: 2026-12-09T06:10:00Z
quarter: 2026Q4
data_through: 2014-12-30
driver: ""
summary: >-
  The common stock of Walgreen Co., once the largest US drugstore chain. It stopped
  trading on 2014-12-30, when it became Walgreens Boots Alliance. Our copy starts on
  1999-11-01. It lacks the dividends before August 2007 and in 2014, so its total return
  is too low.
sources:
  - https://www.sec.gov/Archives/edgar/data/1618921/000119312514457671/d843789d8k12b.htm
  - https://www.sec.gov/Archives/edgar/data/0000104207/000010420707000032/ex991.htm
  - https://www.cnbc.com/2007/10/01/walgreen-profit-falls-4-as-costs-rise.html
  - https://thedailyrecord.com/2007/10/01/walgreen-shares-skid-as-4q-profit-slips-on-lower-reimbursements-on-generic-drugs-higher-costs/
  - https://fortune.com/2014/08/06/walgreen-buys-out-alliance-boots-commits-to-u-s-citizenship/
  - https://www.foxbusiness.com/markets/walgreen-shares-fall-on-media-reports-that-it-will-not-reorganize-overseas-to-lower-tax-bill
  - https://www.bloomberg.com/news/articles/2012-07-19/walgreen-reaches-express-scripts-deal-ending-dispute-1-
  - https://money.cnn.com/2012/07/19/investing/walgreens-express-scripts/index.htm
  - https://www.sec.gov/Archives/edgar/data/1618921/000119312525190603/d87240dex991.htm
  - https://www.businesswire.com/news/home/20250827891313/en
  - "Cohen, L., & Frazzini, A. (2008). Economic Links and Predictable Returns. Journal of Finance, 63(4), 1977-2011."
  - "Frazzini, A., & Lamont, O. (2007). The Earnings Announcement Premium and Trading Volume. NBER Working Paper 13090."
---

## 1. What it is

`WAG` was the common stock of Walgreen Co. (SEC CIK 104207), the largest US chain of drugstores. It traded on the NYSE in US dollars until 2014-12-30. **It cannot be traded now.** The registry keeps it so that the S&P 100 strategies can hold Walgreen while it was a member (#1352).

**The end of the symbol.** On 2014-12-31, Walgreen Co. became a subsidiary of a new holding company, Walgreens Boots Alliance (`WBA`, CIK 1618921). Each `WAG` share became one `WBA` share, and holders did not have to exchange certificates. `WBA` started to trade on the Nasdaq that day (Form 8-K12B). The reorganization came with Walgreen's purchase of the 55% of Alliance Boots that it did not already own. Walgreen had bought the first 45% in August 2012.

**The end of the successor.** Sycamore Partners bought Walgreens Boots Alliance on 2025-08-28. Holders received $11.45 in cash a share, plus a right to up to $3.00 more from future sales of the VillageMD stakes. `WBA` stopped trading on the Nasdaq that day. So no listed share continues the Walgreen line now.

**Business, at the end.** The `sec-xbrl` figures for the fiscal year to 2014-08-31 are revenue of $76.4 billion, diluted EPS of $2.00 and dividends of $1.28 a share. The company had 945.6 million shares outstanding on 2014-11-30. At the last close of $76.05, that count was worth about $71.9 billion. Most of the revenue came from prescriptions. So the payments of the pharmacy benefit managers (PBMs) and of Medicare, and the timing of new generic drugs, drove the margin (section 5).

**Venue, liquidity and costs.** The regular NYSE session was 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 5.5 million shares, or $357 million. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), a backtest pays $0.005 a share, with a $1.00 minimum: about 0.7 basis points at $76. The registry has no quoted spread for `WAG`, so the harness estimates one from daily ranges.

**Tax (`open_familyoffice/costs/tax.py`).** A backtest that holds `WAG` applies each regime's rules for shares, as for any US stock:

- **US:** first in, first out, with the wash-sale rule.
- **UK:** share matching, with Section 104.
- **Australia:** the 50% discount after 12 months.
- **New Zealand:** trading gains are income.
- **UAE:** no personal tax on gains.

Dividends pay the model's US withholding. This report did not check the tax treatment of the exchange for `WBA` in 2014. The harness does not model the exchange: the `WAG` series ends, and the position has no price after 2014-12-30.

## 2. Who runs it

Not yet researched, see #2434. The next renewal of this report fills in this section.

## 3. The data

The price source is `alpha-vantage-prices`, symbol `WAG`: 3,803 daily bars from 1999-11-01 to 2014-12-30. Four more datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `alpha-vantage-prices` | Daily bars, with an adjusted close | Dividends missing from the adjustment before 2007 and in 2014, and 12 sessions missing in 2014 |
| `sec-edgar` | Events from filings, such as results (8-K Item 2.02) | Starts on 2007-12-21 |
| `sec-xbrl` | Fundamentals as filed | Annual values from fiscal 2008, quarterly EPS from 2008-11-30 |
| `index-history` | S&P 100 membership | First shows `WAG` on 2009-05-17, and shows it until 2015-01-16 |
| `sec-insiders` | Daily sums of insider trades on Form 4 | Drops each insider's own history |

- **Dividends in the adjusted close.** The ratio of the adjusted close to the close changes on each ex-dividend date from 2007-08-16 to 2014-02-13 only. Before 2007-08-16, it stays at 0.876. After 2014-02-13, it stays at 1.000. So the series has no dividend before August 2007 and none of the last three in 2014. Walgreen paid a dividend each quarter in all these years. So the total return in the numbers block is too low from 1999 to 2007 and in 2014, by about the dividend yield. A rule that reads the dividend yield from the price series sees no dividend in those years.
- **Missing sessions.** In its span, the series has 12 fewer bars than `SPY`. All are in 2014: 2014-05-01, 05-23, 06-12, 10-02, 11-05, 11-28, 12-03, 12-05, 12-08, 12-11, 12-12 and 12-29. The return on the bar after a missing day covers two or more sessions. The profile's gap count does not see these, because no gap is longer than 7 days. The longest gap is from 2001-09-10 to 2001-09-17, when the US exchanges closed after the attacks of 11 September.
- **The end of the series.** The last bar is 2014-12-30, the last day of `WAG` on the NYSE. But `index-history` shows `WAG` as a member until 2015-01-16, and `WBA` as a member only from that date. So for 17 days, the store has a member with no prices, and the successor is not a member yet. This report did not check what the harness does with a held ticker that has no more bars.
- **The successor repeats the history.** The `alpha-vantage-prices` series for `WBA` starts on 1999-11-01 too, with the same closes as `WAG`. Its adjusted close is different, because it includes the dividends to 2025. The S&P 100 strategies gate each ticker on membership, so they do not hold Walgreen twice. A rule without a membership gate would hold both from 1999 to 2014.
- **Index membership.** `index-history` comes from revisions of a Wikipedia article. Its first page, 2008-12-02, does not list `WAG`. This report did not check when Walgreen joined the index itself. The README of the registry says in one line that Walgreens has no free prices (#663). Another line says that `WAG` and `WBA` read Alpha Vantage (#1352). The second line is the current one.
- **Earnings events.** `sec-edgar` has 54 events for CIK 104207, from 2007-12-21 to 2015-08-10. Of these, 44 are Item 2.02. From June 2011, Walgreen filed two Item 2.02 events a quarter. The first came in the first week of the quarter's last month. The results release came about two weeks later. This report did not read the earlier filings of each pair. Walgreen published its sales each month, so they are probably sales releases. Some rules, such as `pead-sp100-sue`, pair each Item 2.02 with that quarter's EPS. They can pair the EPS with the wrong date. The store has no results date for the fall of 2007-10-01, which was a results day.
- **Timing.** Walgreen released results before the open, from about 11:00 to 13:00 UTC. So the reaction is in that day's bar.
- **Survivorship.** `WAG` is in the registry because it left the S&P 100 and Alpha Vantage still has its prices (#1352). Sixteen other departed members have no prices.

**What our copy cannot show, and better sources:**

- **Prices with all dividends** (CRSP, paid, high): a total return with each dividend and with the exchange for `WBA` as one series.
- **Monthly sales** (Walgreen's 8-K filings, free, medium): comparable-store sales and prescriptions filled, each month. They are news about the pharmacy market before each quarter's results.
- **The sessions missing in 2014** (any other daily source, free, medium).
- **Earlier results dates** (SEC EDGAR full-text search, free, medium): the dates before December 2007.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py WAG`, through 2014-12-30. They describe the past and test nothing. The dividends missing in section 3 make the return too low.

- **Return and risk:** the stock returned 8.85% a year, at a volatility of 28.52%. Its Sharpe ratio over bills was 0.37 ± 0.26.
- **Largest loss:** 57.67%, from 2006-09-11 to 2008-10-27. The recovery took 1,605 days from that low, into 2013.
- **Shape:** the skew is 0.09 and the kurtosis 10.27, against 3 for a normal distribution. The tail exponents are 2.58 ± 0.19 for losses and 2.97 ± 0.22 for gains. So the loss tail is a little heavier.
- **Autocorrelation:** returns show −0.057 at lag 1, 0.022 at lag 5 and −0.032 at lag 21, with a standard error of 0.016. The value at lag 1 is about 3.6 standard errors below zero, but it is small. Absolute returns show 0.165, 0.117 and 0.117, so volatility clusters.
- **Calendar:** Thursday (+0.114% ± 0.063%) and Tuesday (+0.113% ± 0.068%) have the highest daily means, and Friday the lowest (+0.005% ± 0.057%). February has the highest monthly mean (+0.122% ± 0.097%) and June the lowest (−0.088% ± 0.102%). These are the extremes of 17 means, and none is far from zero for its standard error.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The daily mean was +0.133% ± 0.039% in condition 1, and from −0.036% to −0.017% in the other three. The daily standard deviation rose from 1.657% to 2.083%.
- **Benchmarks:** the correlation with SPY is 0.475, with a beta of 0.66 ± 0.03. With AGG it is −0.054, and with GLD −0.023. A drugstore sells things that people buy in a recession too, so a beta below 1 is what a defensive stock shows.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best returns of the series. The events happened at the same time as the moves. The report did not test that they caused them. "Not checked" means that this report read no source for that day.

| Date | WAG | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2007-10-01 | −14.99% | +1.13% | Results for the quarter to August 2007. Profit fell, for the first time since fiscal 1998, on lower payments for new generic drugs such as simvastatin. It was 40 cents a share, against 47 cents expected. |
| 2014-08-06 | −14.34% | +0.03% | Walgreen said that it would buy the rest of Alliance Boots but would not move its tax home abroad. It also took back its earlier targets for the combined company. |
| 2002-09-30 | −9.24% | −1.16% | Not checked |
| 2001-06-25 | −9.17% | −0.92% | Not checked |
| 2000-05-03 | −8.24% | −2.34% | Not checked |
| 2008-10-10 | −8.15% | −2.43% | The crash of October 2008 |
| 2003-06-23 | −7.63% | −1.03% | Not checked |
| 2006-09-21 | −7.35% | −0.48% | Not checked |
| 2000-08-15 | −7.31% | −0.08% | Not checked |
| 2002-11-04 | −6.96% | +0.95% | Not checked |
| 2008-10-28 | +16.64% | +11.69% | The rally of 2008-10-28 |
| 2012-07-19 | +11.79% | +0.26% | Walgreen and Express Scripts, a PBM, made a new contract. Walgreen had been out of Express Scripts' network since January 2012. CVS fell about 4.4% that day. |
| 2010-09-28 | +11.40% | +0.35% | An Item 2.02 event that day: results for the quarter to August 2010. Not checked further. |
| 2009-03-23 | +9.43% | +7.18% | The market rally of 2009-03-23, and an Item 2.02 event that day |
| 2000-03-08 | +9.36% | −0.13% | Not checked |
| 2009-09-29 | +9.24% | −0.30% | An Item 2.02 event that day. Not checked further. |
| 2014-12-15 | +7.76% | −1.80% | Not checked. The two bars before it are missing, so this return covers three sessions. |
| 2008-10-16 | +7.30% | +4.17% | Not checked |
| 2008-11-13 | +7.23% | +6.23% | The market rally of 2008-11-13 |
| 2000-06-30 | +7.09% | +0.76% | Not checked |

The two largest falls were about the company, not the market. Four of the best days were results days, or days with a market rally. The calendar returns were +58.9% in 2013 and +33.0% in 2014, after −13.3% in 2011 and +15.3% in 2012. The high of the last 252 bars was $76.67 on 2014-12-24. The low, on the adjusted close, was $55.31 on 2014-02-03.

## 5. What drives it

1. **Payments for prescriptions.** Most of the revenue came from prescriptions, paid by PBMs, insurers and Medicare. A PBM can drop a chain from its network. Walgreen left Express Scripts' network in January 2012, and its shares rose 11.8% on the day that it came back (section 4).
2. **Generic drugs.** A new generic drug pays a pharmacy well in its first months and less after that. The fall of 2007-10-01 came when the payments on generic simvastatin went down.
3. **Deals and structure.** The two stages of the Alliance Boots purchase, in 2012 and 2014, changed what the stock was. The choice not to move the tax home abroad moved the stock by −14.3% in one day.
4. **The economy.** Drugstore sales fall less than other sales in a recession. The beta to SPY was 0.66. But the stock still lost 57.67% from 2006 to 2008, partly before the crisis, from the generic drug margins.
5. **News from rivals.** CVS and Rite Aid sold the same products to the same customers. CVS also owned a PBM, Caremark. So news about one chain was often news about the others.

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it.
- [Event studies](../literature/event-studies.md): the method to measure a return around a dated event, such as the results days in section 4.
- [Merger arbitrage risk](../literature/merger-arbitrage-risk.md): the returns of targets in announced deals. The Sycamore purchase of `WBA` in 2025 was one such deal.

Papers with open issues and no review yet:

- **#2320:** Cohen and Frazzini (2008) report that prices are slow to include news about a firm's economic links. The Express Scripts dispute was news for both Walgreen and CVS.
- **#1365:** Frazzini and Lamont (2007) report that stocks earn more in the months when they are expected to announce results.
- **#1366:** Petajisto (2011) on the price effects when a stock joins or leaves an index.

## 6. What the project knows

Eleven strategies have `WAG` in their universe. None trades it alone, so no verdict below is about `WAG` itself. All of them hold a stock only while it is an S&P 100 member as known then. `index-history` shows `WAG` as a member from 2009-05-17 to 2015-01-16. So only the seven strategies that start before 2015 could hold it. The table gives their net results in `backtests/`, against equal weights in the same universe (1/N) where the record has them.

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `gross-profitability-sp100` | 2010 | 13.8% | 0.75 | 0.66 | candidate |
| `greenwald-epv-sp100` | 2011 | 15.9% | 0.61 | 0.64 | candidate |
| `asset-growth-sp100` | 2010 | 12.1% | 0.60 | 0.66 | candidate |
| `pead-sp100-sue` | 2011 | 10.7% | 0.54 | 0.74 | candidate |
| `sp100-momentum-12-1` | 2009 | 11.9% | 0.53 | 0.69 | candidate |
| `piotroski-f-score-sp100` | 2010 | −0.4% | −0.02 | 0.72 | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |

- **The four Graham strategies** (`graham-defensive`, `graham-defensive-count`, `graham-defensive-eight` and `graham-record-yield-momentum`) start in 2016. They are all **rejected**, and none of them can hold `WAG`.
- **`greenwald-epv-sp100`** needs five years of filings, so its window opens about 2014. It had at most a few months to hold `WAG`.
- **`pead-sp100-sue`** pairs Item 2.02 events with quarterly EPS. For Walgreen from 2011, each quarter has two Item 2.02 events (section 3). Its record does not show which one it used.
- **`sp100-momentum-12-1`** reads the adjusted close. The dividends missing in 2014 make Walgreen's 12-month return in 2014 a little too low.
- **The records do not show** if any of these strategies held `WAG`. They also do not show what happened to a position at the end of the series.

**Portfolios.** `equities-quarterly-invvol` holds `graham-defensive` and is a candidate. `equities-daily-four-rules-hrp` holds `pead-sp100-sue` and is **rejected**.

**Earlier draws.** No earlier draw names `WAG`. `draw-1209055525`, this one, is its first research draw. `WBA`, its successor, and `CVS`, its rival, are in the registry. Neither has a report.

## 7. This quarter

`WAG` stopped trading on 2014-12-30. Its successor `WBA` stopped trading on 2025-08-28. So no market event can change the series from 2026-12-09 to the end of 2027Q1 (2027-03-31).

- **The series is final.** Alpha Vantage can still change the old bars. A new pull that fills the 12 missing sessions of 2014, or adds the missing dividends, changes the numbers block.
- **`index-history` can change.** A new revision of the Wikipedia article can move the dates of membership in section 3.
- **The VillageMD right.** Former `WBA` holders have a right to up to $3.00 a share from future sales of the VillageMD stakes. It does not trade, and it is not in the registry. This report found no payment date.
- **The next report.** This report goes stale after 2026Q4. A renewal should check only the data faults of section 3, and whether a source with all of Walgreen's dividends is in the registry.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`. The history of `WAG` ends on 2014-12-30, so a split at that date leaves the test only the other members' later data.

- **Follow a drugstore's results into its rival.** Take the session of a results release by Walgreen (`WAG`, then `WBA`) or CVS. If the reporting stock beats SPY by more than 5%, hold the other chain long for the next 21 sessions. If it trails SPY by more than 5%, hold the other chain short. Otherwise hold bills. The 2012-07-19 move, when Walgreen rose 11.8% and CVS fell 4.4%, shows that news about one chain can be news about the other. But the sign can go both ways, as it did that day. Source: Cohen and Frazzini (2008, #2320). Their links run from customers to suppliers, and this rule uses rivals, so it is an extension and not a replication. It needs the results dates before December 2007, which our `sec-edgar` copy lacks. It also needs the Item 2.02 pairs of section 3 sorted into sales and results. Refuted if the rival's mean excess return over SPY in the 21 sessions is not positive after costs. Also refuted if it has opposite signs for the two chains. `data_through: 2014-12-30`.
- **Hold S&P 100 members in the month that they announce results.** Each day, hold in equal shares the members with a results release expected in the next 21 sessions. Take the expected date from the date of the same quarter's release a year before. Hold bills when none qualify. Source: Frazzini and Lamont (2007, #1365). Walgreen's results came in the same weeks of each quarter from 2008 to 2014 (section 3), so its dates were easy to expect. The rule must drop the sales releases of the Item 2.02 pairs. Refuted if the net return a year does not beat 1/N of the same members after costs, or if it fails StepM. `data_through: 2014-12-30`.
- **Join a delisted member to its successor.** This is a fix to the data before it is a strategy. Join `WAG` to `WBA` at 2014-12-31, with one `WBA` share for each `WAG` share, so that a member that changes its symbol keeps one price series. Then rerun the S&P 100 strategies that start before 2015, as new trials. Source: section 3 of this report, and the README of the registry (#1352). Refuted, as a cause of bias, if no strategy's net Sharpe ratio moves by more than its standard error. `data_through: 2014-12-30`.
