---
ticker: AVP
written: 2026-12-27T03:38:35Z
quarter: 2026Q4
data_through: 2020-01-03
driver: ""
summary: >-
  The common stock of Avon Products, a US maker of cosmetics, which left the NYSE after a change
  in control on 2020-01-03. It lost 96% from August 2008 to July 2018, and seven of its ten worst
  days were results days. Our prices are complete to the last session, but the filed dividends
  are one quarter's amount, and the fixed spread is too low for a stock that traded near $2.
sources:
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000008868
  - https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://www.alphavantage.co/documentation/#dailyadj
  - https://en.wikipedia.org/wiki/S%26P_100
  - "Campbell, J. Y., Hilscher, J., & Szilagyi, J. (2008). In Search of Distress Risk. Journal of Finance, 63(6), 2899-2939."
---

## 1. What it is

`AVP` was the common stock of Avon Products, Inc. (SEC CIK 8868). It traded on the NYSE in US dollars (`registry/tickers/AVP.yaml`). EDGAR files the company under SIC code 2844, perfumes and cosmetics. **It cannot be traded now.** The registry keeps it so that the S&P 100 strategies can hold Avon while it was a member (#1352).

- **The end.** On 2020-01-03 at 22:24 UTC, after the close, the company filed an 8-K with Items 2.01, 3.01 and 5.01. They report a completed acquisition or disposal, a notice of delisting, and a change in control. The exchange's Form 25 followed on 2020-01-06, and two Forms 15 on 2020-01-24 (`sec-edgar`). The last bar is 2020-01-03, at $5.60. Our data do not give the buyer or the terms, so this report does not state them.
- **The company after the stock.** Filings under CIK 8868 went on until August 2023, when it filed another Form 15. So `sec-xbrl` has values up to 2023-03-31, more than three years after the last price.
- **Size.** Revenue peaked at $11.3 billion in 2011, and was $5.6 billion in 2018, the last year reported before the stock's end (`sec-xbrl`, as first filed). The company had 442.4 million shares on 2019-01-31. At the last close, that count was worth about $2.5 billion.

**Liquidity and costs.** The median day of the last 252 bars traded 6.2 million shares, or $24 million. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), a backtest pays $0.005 a share, with a $1.00 minimum. That is about 9 basis points at $5.60, and about 35 at the low close of $1.42. The registry charges a quoted spread of 4.93 basis points from 2013. Section 3 says why that is too low for the later years.

**Tax (`open_familyoffice/costs/tax.py`).** A backtest that holds `AVP` applies each regime's rules for shares, as for any US stock:

- **US:** first in, first out, with the wash-sale rule.
- **UK:** share matching, with Section 104.
- **Australia:** the 50% discount after 12 months.
- **New Zealand:** trading gains are income.
- **UAE:** no personal tax on gains.

Dividends pay the model's US withholding.

## 2. Who runs it

Nobody runs `AVP` as a listed company now. This report had no access to external pages, and **no registered dataset names Avon's chief executive, chief financial officer or chair**. So it names none. A renewal with web access should take the names, dates and earlier jobs from the filings below.

**Changes of officers and directors.** The project's index of Avon's 8-Ks starts in January 2008. It has filings with Item 5.02, a change of a director or an officer, in every year from 2008 to 2020. The index holds the item numbers and the file names, not the text. Two of the filings stand out:

- **2012-04-10:** an Item 5.02 filing with an exhibit, eight days after the 8-K of 2012-04-02, which also has Item 5.02.
- **2018-12-13:** its file name says that it is about the appointment of a chief financial officer.

**Insiders' trades (`sec-insiders`, Form 4).** Our series gives daily sums from 2006 to 2020, not names. `sec-insider-owners`, which splits the trades by person, has no file for CIK 8868 on the Volume.

| Years | Shares bought | Value | Shares sold | Value |
| --- | ---: | ---: | ---: | ---: |
| 2006 to 2010 | 10,150 | $0.3 million | 898,508 | $31.4 million |
| 2011 to 2013 | 23,200 | $0.5 million | 177,136 | $3.7 million |
| 2014 to 2017 | 272,944 | $2.0 million | 188,954 | $1.1 million |
| 2018 | 1,406,908 | $2.6 million | 0 | $0 |
| 2019 | 0 | $0 | 62,420 | $0.3 million |

- **The sales.** The two largest came in filings of 2009-11-04 and 2010-05-05. Each was 243,013 shares, for $7.8 million, by a filer who was both an officer and a director. The filings before 2023 do not say if a sale was under a Rule 10b5-1 plan.
- **The purchases.** In 2018, four days of filings, all marked with a director's role, hold every share bought. They are 2018-05-17, 2018-05-22, 2018-08-13 and 2018-08-14, at average prices of $1.69 to $1.92.

**Hindsight.** The stock closed at its low of $1.42 on 2018-07-20, and at $5.60 at the end. So the purchases of 2018 look well timed now. They are one case, chosen because we know the end.

## 3. The data

The price source is `alpha-vantage-prices`, symbol `AVP`: 5,076 daily bars from 1999-11-01 to 2020-01-03. It has a bar on each day that `SPY` has one. The longest gap is from 2001-09-10 to 2001-09-17, when the US exchanges closed.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `alpha-vantage-prices` | Daily bars, with an adjusted close | No delisting return. No bar before November 1999. |
| `sec-edgar` | 55 events from filings, 47 of them results (8-K Item 2.02) | Starts on 2009-05-05 |
| `sec-xbrl` | Fundamentals as filed, from fiscal 2007 | The annual dividend is one quarter's |
| `index-history` | S&P 100 membership | A member from 2008-12-02 to 2012-03-23 |
| `sec-insiders` | Daily sums of Form 4 trades, from 2006 | No names |

- **The filed dividend is a quarter's.** `sec-xbrl` gives annual `dividends_per_share` of $0.20, $0.21, $0.22 and $0.23 for 2008 to 2011. The steps of the adjusted close imply $0.81, $0.83, $0.88 and $0.92. So the filed value is about a quarter of the year's dividends. The same fault shows in AIG, DVN, RF and AGN, and #4453 tracks it. A rule that tests only that a dividend is above zero is not hurt. A rule on yield or payout would read a yield four times too low.
- **The fixed spread is too low at low prices.** The registry's 4.93 basis points come from the SEC's file of 2013, when the stock closed between $15 and $24. The smallest price step of a US stock is one cent. One cent is 18 basis points at $5.60, and 70 at $1.42. So a backtest that holds `AVP` after 2014 pays too little. No current strategy does, because Avon left the index in 2012.
- **Steps in the adjusted close.** The regular steps match a dividend each quarter up to November 2015, and then stop. Two steps look wrong. The one of 2004-05-13 is half the size of its neighbours ($0.07 against $0.14). The one of 2019-12-27 implies $0.016, four years after the last regular dividend, and this report found no reason for it. Each changes the total return by less than 0.4%.
- **Pairs of results filings.** Three quarters have two Item 2.02 events: 2009-10-22 and 2009-10-29, 2010-01-28 and 2010-02-04, and 2010-04-23 and 2010-04-30. Rules that pair each event with the quarter's EPS can take the wrong date.
- **A bad revenue vintage.** For fiscal 2021, `sec-xbrl` holds $3.40 billion, then $9 million from a filing of August 2022, then $3.40 billion again. The stock had no price by then, so no backtest reads it.
- **Survivorship:** `AVP` is in the registry because Alpha Vantage still has its prices. Sixteen other departed members of the S&P 100 have none (`registry/README.md`).

**What our copy cannot show, and better sources:**

- **The delisting return** (CRSP, paid, medium): what a holder received after the last close.
- **Quoted spreads for each year** (NYSE TAQ or CRSP, paid, medium): the true cost of a stock near $2.
- **Officers by name** (Item 5.02 text and the proxy statements on EDGAR, free, medium): what section 2 lacks.
- **Trades by insider** (`sec-insider-owners` for CIK 8868, free, low): a pull of a registered dataset.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py AVP`, through 2020-01-03. The calendar years, the dividends and the table of moves come from the same bars. They describe the past and test nothing.

- **Return and risk:** the series returned −3.08% a year, at a volatility of 42.64%. Its Sharpe ratio over bills was 0.10 ± 0.22. The ratio is above zero although the return is not. It uses the mean of the daily returns, and high volatility pulls the compound return below that mean.
- **Largest loss:** 96.03%, from 2008-08-05 to 2018-07-20. It never recovered.
- **Shape:** the skew is 0.19 and the kurtosis 14.21, against 3 for a normal distribution. The tail exponents are 2.33 ± 0.15 for losses and 2.22 ± 0.14 for gains, so both tails are heavy.
- **Autocorrelation:** returns show 0.017 at lag 1, 0.007 at lag 5 and 0.008 at lag 21, with a standard error of 0.014. None differs from zero. Absolute returns show 0.246, 0.167 and 0.168, so volatility clusters.
- **Calendar:** Tuesday has the highest daily mean (0.136% ± 0.083%), and Thursday the lowest (−0.095% ± 0.099%). April has the highest monthly mean (0.304% ± 0.130%), and May the lowest (−0.243% ± 0.129%). April is about 2.3 standard errors above zero, which the highest of 17 means can show by chance.
- **Market conditions:** no condition's daily mean is a standard error away from zero. The daily standard deviation is lowest in condition 4, the most turbulent (2.363%), and highest in condition 2 (2.810%). So the market's turbulence does not explain Avon's volatility. Most of its largest falls came on days when SPY hardly moved.
- **Benchmarks:** the correlation with SPY is 0.375, with a beta of 0.85 ± 0.04. With AGG it is −0.027, with GLD 0.011, and with BTC-USD −0.003.
- **Dependency graph:** the latest build has no usable edge.

**Three periods.**

- **1999 to 2004:** the stock rose in four of the five full years, and rose 48.0% in 2000, when SPY fell 9.7%. Its highest close was $46.14, on 2004-06-30.
- **2005 to 2010:** it moved up and down by a fifth or more in most years. It fell 37.7% in 2008, about as much as SPY, and rose 35.2% in 2009.
- **2011 to 2019:** it fell 37.5% in 2011, 44.5% in 2014, 54.8% in 2015 and 57.3% in 2017. SPY rose in each of those years. Then `AVP` rose 272.1% in 2019, from $1.52 to $5.64.

**The largest moves.** The table has the ten worst and the ten best returns of the adjusted close. "Results" means that an 8-K with Item 2.02 came that day, before the open. The events happened at the time of the moves. This report did not test that they caused them. "Not known" means that the 8-K index has no filing that the session could react to first. For 2000 and 2005, the index does not reach back.

| Date | AVP | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2017-05-04 | −22.15% | +0.12% | Results |
| 2013-10-31 | −21.88% | −0.28% | Results |
| 2015-11-04 | −19.95% | −0.30% | Results |
| 2016-02-11 | −19.08% | −1.30% | Results |
| 2017-02-16 | −18.60% | −0.09% | Results |
| 2011-10-27 | −17.47% | +3.48% | Results |
| 2008-10-30 | −15.37% | +3.46% | Results |
| 2015-09-11 | −15.12% | +0.45% | Not known |
| 2005-07-19 | −14.48% | +0.55% | Not known |
| 2016-01-07 | −12.54% | −2.40% | Not known. An 8-K on restructuring costs came after that close. |
| 2015-01-22 | +14.55% | +1.49% | Not known |
| 2016-01-29 | +15.70% | +2.44% | Not known |
| 2016-02-17 | +16.32% | +1.63% | Not known |
| 2015-11-24 | +17.19% | +0.13% | Not known |
| 2012-04-02 | +17.25% | +0.73% | Not known. An 8-K with Item 5.02 came after that close. |
| 2008-07-30 | +17.41% | +1.78% | Results |
| 2000-04-12 | +19.21% | −2.74% | Not known |
| 2013-02-12 | +20.31% | +0.16% | Results |
| 2016-02-12 | +20.53% | +2.06% | The day after results, and after a fall of 19.08% |
| 2019-01-31 | +23.81% | +0.88% | An 8-K on restructuring costs (Item 2.05) came after the close on 2019-01-30 |

Seven of the ten worst days were results days. On none of those seven did SPY fall by more than 1.30%, so the losses were Avon's own.

## 5. What drives it

1. **Falling sales.** Revenue fell in each year from 2012 to 2018, from $11.3 billion in 2011 to $5.6 billion in 2018. Sold businesses explain part of the fall. The 10-K for 2015 restates 2014 from $8.9 billion to $7.6 billion.
2. **Losses and debt.** Net income was $606 million in 2010, and negative in six of the seven years from 2012 to 2018. The worst was −$1,149 million in 2015. Equity was $1.66 billion at the end of 2010, and below zero from the end of 2015. Long-term debt was $2.5 billion at the end of 2011 and $1.6 billion at the end of 2018. So the share became a small claim below a large debt, and its price moved more for the same news.
3. **The dividend.** The steps of the adjusted close show about $0.23 a quarter to August 2012, $0.06 from November 2012, and none after November 2015. The cut and the stop both came after large falls in the price.
4. **Results days.** They gave most of the worst days (section 4).
5. **Restructuring and control.** Item 2.05, the cost of a restructuring, appears in filings from 2009 to 2019. The change in control ended the series.

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it.
- [Dividend initiations and omissions](../literature/dividend-initiations-omissions.md): prices drift down for up to 12 months after a firm stops its dividend.
- [The F-score](../literature/piotroski-f-score.md): nine signals from the annual report separate firms that recover from those that fail.
- [Merger arbitrage risk](../literature/merger-arbitrage-risk.md): the returns of targets in announced deals.
- [Event studies](../literature/event-studies.md): the method to measure a return around a dated event.

A paper with an open issue and no review yet:

- **#2353:** Campbell, Hilscher and Szilagyi (2008) on distress risk and stock returns.

## 6. What the project knows

No strategy trades `AVP` alone, so no verdict below is about Avon itself. The S&P 100 strategies hold a stock only while it is a member as known then, and `index-history` shows `AVP` as a member from 2008-12-02 to 2012-03-23. In that time, the stock returned 3.2% in total and SPY 76.6%. The table lists each strategy with `AVP` in its universe that starts before 2012-03-23. "1/N" is the Sharpe ratio of equal weights in the same universe, where the record has it. The figures are net of costs and before UK tax (`backtests/`).

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009-10 | 21.9% | 1.01 | 0.79 | candidate |
| `sp100-buyback-capex-discipline` | 2010-01 | 14.0% | 0.88 | 0.77 | candidate |
| `sp100-gross-profitability-capex` | 2010-01 | 12.9% | 0.85 | 0.77 | candidate |
| `fund-net-sellers-skipped` | 2008-12 | 17.5% | 0.83 | 0.83 | candidate |
| `fund-net-sellers-kept` | 2008-12 | 16.3% | 0.81 | 0.83 | candidate |
| `share-count-shrink-sp100` | 2010-01 | 13.4% | 0.80 | 0.75 | candidate |
| `insider-copy-hashed` | 2008-12 | 17.0% | 0.80 | 0.82 | **rejected** |
| `quality-profit-safety-sp100` | 2009-10 | 17.0% | 0.79 | 0.79 | candidate |
| `gross-profitability-sp100` | 2010-01 | 13.2% | 0.78 | 0.75 | candidate |
| `insider-open-market-buyers` | 2008-12 | 13.0% | 0.69 | 0.82 | candidate |
| `asset-growth-sp100` | 2010-01 | 13.0% | 0.68 | 0.75 | candidate |
| `fund-breadth-top-fifth` | 2008-12 | 10.9% | 0.67 | 0.82 | candidate |
| `pead-sp100-sue` | 2011-11 | 12.2% | 0.67 | 0.80 | candidate |
| `sp100-post-split-drift` | 2009-01 | 9.8% | 0.67 | 0.80 | candidate |
| `fund-copy-weighted-hashed` | 2008-12 | 8.8% | 0.63 | 0.81 | candidate |
| `sp100-momentum-12-1` | 2009-01 | 13.3% | 0.63 | 0.79 | candidate |
| `fund-copy-amended-hashed` | 2008-12 | 8.2% | 0.59 | 0.81 | candidate |
| `fund-copy-amended-skilled` | 2008-12 | 8.1% | 0.59 | 0.81 | candidate |
| `fund-copy-hashed` | 2008-12 | 8.1% | 0.58 | 0.81 | candidate |
| `sp100-announcement-month` | 2009-08 | 11.0% | 0.58 | 0.79 | candidate |
| `fund-copy-weighted-skilled` | 2008-12 | 8.1% | 0.58 | 0.82 | candidate |
| `fund-copy-skilled` | 2008-12 | 8.0% | 0.58 | 0.81 | candidate |
| `insider-buyers-in-uptrend` | 2008-12 | 9.6% | 0.56 | 0.82 | candidate |
| `fund-copy-resized-skilled` | 2008-12 | 7.7% | 0.56 | 0.81 | **rejected** |
| `insider-copy-purchases-hashed` | 2008-12 | 11.6% | 0.55 | 0.82 | **rejected** |
| `fund-copy-resized-hashed` | 2008-12 | 7.4% | 0.53 | 0.81 | **rejected** |
| `financial-comps-sp100` | 2010-04 | 10.8% | 0.53 | 0.79 | candidate |
| `insider-copy-opportunistic-hashed` | 2008-12 | 10.4% | 0.47 | 0.82 | **rejected** |
| `greenwald-epv-sp100` | 2011-04 | 8.6% | 0.45 | 0.73 | candidate |
| `insider-copy-purchases-skilled` | 2008-12 | 9.3% | 0.44 | 0.82 | **rejected** |
| `insider-net-buyers` | 2008-12 | 8.7% | 0.42 | 0.82 | **rejected** |
| `insider-copy-opportunistic-skilled` | 2008-12 | 8.8% | 0.41 | 0.82 | **rejected** |
| `insider-copy-skilled` | 2008-12 | 8.3% | 0.39 | 0.82 | **rejected** |
| `sp100-calm-conditions` | 2008-12 | 5.8% | 0.38 | 0.81 | **rejected** |
| `sp100-earnings-price-divergence` | 2010-03 | 2.7% | 0.17 | 0.78 | **rejected** |
| `piotroski-f-score-sp100` | 2010-07 | 2.7% | 0.17 | 0.81 | **rejected** |
| `pead-sp100-next-announcement` | 2011-11 | −0.9% | 0.01 | 0.80 | **rejected** |
| `lazy-prices-sp100` | 2009-01 | 0.2% | −0.24 | 0.80 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010-10 | −4.7% | −0.32 | none | **rejected** |
| `sp100-weekly-reversal` | 2008-12 | −42.8% | −5.10 | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010-10 | 1.6% | none | none | **rejected** |
| `sp100-post-inclusion-fade` | 1962-01 | 4.6% | none | none | **rejected** |

- **A record that shows a holding.** `gross-profitability-sp100` held `AVP` in 2011 and 2012: it was the strategy's largest position against volume in both years ([the paper on order-book depth](../../papers/order-book-depth/README.md)). The other records do not name the tickers that they held.
- **Strategies that start later.** The rest of the S&P 100 strategies, such as the four Graham rules, `sp100-attention` and the rules on `gdelt` emotions, start in 2016 or after. They have `AVP` in their universe, but they can never hold it.
- **The insider-copying rules** read trades by person. `sec-insider-owners` has no file for Avon on the Volume, so section 2's trades may not reach them.

**Portfolios.** Eight portfolios hold a strategy from the table.

| Portfolio | Strategy in the table | Verdict |
| --- | --- | --- |
| `eight-sources-past-risk` | `gross-profitability-sp100` | paper trade |
| `eight-sources-equal-risk` | `gross-profitability-sp100` | paper trade |
| `eight-sources-traded-bonds` | `gross-profitability-sp100` | candidate |
| `crypto-monthly-paper-trades-hrp` | `accruals-sp100` | candidate |
| `equities-weekly-four-sources-minvar` | `insider-open-market-buyers` | candidate |
| `bonds-daily-curve-carry-two-equity-rules-hrp` | `pead-sp100-sue` | candidate |
| `equities-daily-four-rules-hrp` | `pead-sp100-sue` | **rejected** |
| `all-kinds-climbed-pool` | `piotroski-f-score-sp100` | none recorded |

**Earlier draws.** No earlier draw names `AVP`. `draw-1227032957`, this one, is its first research draw. The [news archive study](../analyses/ccfinance.md) found no links to Avon in its archive, although the stock traded until January 2020.

## 7. This quarter

### The quarter's news

Not applicable: `AVP` has had no session since 2020-01-03, so no news of 2026Q4 can move it, and there is no return to report.

- **Sentiment.** `gdelt` counts three mentions of the name in the quarter, on two days: two on 2026-12-03 and one on 2026-12-15. It is 0.3 mentions per 10,000 articles on those days. The series has no earlier quarter to compare with. Three mentions are too few to read an emotion from, and they cannot be about a listed stock.

### Ahead

From 2020-01-03 on, the price series is final. It has no known event to the end of 2027Q1 (2027-03-31).

- **The source can change old bars.** A new pull from Alpha Vantage that changes the steps of 2004-05-13 and 2019-12-27 moves the numbers block a little.
- **`index-history` can change.** A new reading of the Wikipedia article's history can move the dates of membership.
- **#4453** can change the annual dividends.
- **The next report.** This report goes stale after 2026Q4. A renewal with web access should fill in section 2, and add the buyer and the terms of the deal to section 1.

## 8. Ideas

None of these is evidence of an edge. Each comes after a read of the whole history, so a test counts as a trial and splits at `data_through`.

- **Avoid S&P 100 members in distress.** Rank the members each month on two filed measures: liabilities over assets, and net income over assets. Hold in equal shares those outside the worst fifth. Avon's equity fell in each year from 2011 to 2015, when it went below zero. Source: Campbell, Hilscher and Szilagyi (2008), #2353, and section 5 of this report. Refuted if the net Sharpe ratio does not beat 1/N of the same members after costs. `data_through: 2020-01-03`.
- **Step aside after a very bad results day.** Watch the first close after each Item 2.02 filing. When a member falls 10% or more against SPY on it, leave it out for 60 sessions. The book holds the other S&P 100 members in equal weights. Seven of Avon's ten worst days were such days, but only one of them, 2011-10-27, came while it was a member. Source: [post-earnings drift](../literature/post-earnings-drift.md). Refuted if the stocks left out do as well as the book over those 60 sessions. `data_through: 2020-01-03`.
- **Leave out a stock that cuts its dividend.** For 12 months after a member's quarterly dividend falls by half or more, leave it out of an equal-weight book. Avon cut its dividend in November 2012, after it left the index, so it would not count in the test. Use the price source's dividends until #4453 closes. Source: [dividend initiations and omissions](../literature/dividend-initiations-omissions.md). Refuted if the stocks left out do as well as the book over those 12 months. `data_through: 2020-01-03`.
- **Put a floor of one cent under each quoted spread.** This is a check of the costs, not a strategy. For each stock with a fixed `spread`, charge at least one cent over the price of the day. Then compare the net results of the strategies that hold stocks below $20. Source: section 3 of this report. Refuted, as a cause of bias, if no strategy's net Sharpe ratio moves by more than its standard error. `data_through: 2020-01-03`.
