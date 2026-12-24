---
ticker: HPQ
written: 2026-12-09T01:35:30Z
quarter: 2026Q4
data_through: 2026-12-08
driver: ""
summary: >-
  The stock of HP Inc., a US maker of personal computers and printers. Our copy has daily
  bars from 1962, but it shows two spin-offs as a false dividend in 2000 and a false split
  in 2015. `HPQ` left the S&P 100 in November 2015, so member-only strategies could hold
  it only before then.
sources:
  - https://www.sec.gov/Archives/edgar/data/0000047217/000004721726000054/hp103126exhibit991q426.htm
  - https://s203.q4cdn.com/918857832/files/content_files/Q4-2026_HP-Inc_Earnings-Transcript.pdf
  - https://www.sec.gov/Archives/edgar/data/47217/000004721726000057/hpq-20261031.htm
  - https://finviz.com/news/415241/hp-inc-appoints-emma-walmsley-as-chief-executive-officer
  - https://finance.yahoo.com/markets/stocks/articles/hp-shares-jump-earnings-beat-173300204.html
  - https://stockstory.org/us/stocks/nyse/hpq/news/why-up-down/why-are-hp-hpq-shares-soaring-today
  - https://www.fool.com/investing/2019/02/28/why-hp-stock-tumbled-today.aspx
  - https://money.cnn.com/2011/08/19/technology/hp_stock/index.htm
  - https://siliconangle.com/2022/04/07/hp-shares-jump-berkshire-hathaway-acquires-11-4-stake
  - https://www.earningswhispers.com/stocks/HPQ
  - https://www.tipranks.com/stocks/hpq/earnings
  - "Cohen, L., & Frazzini, A. (2008). Economic Links and Predictable Returns. Journal of Finance, 63(4), 1977-2011."
---

## 1. What it is

`HPQ` is the common stock of HP Inc., a US maker of personal computers and printers. It trades on the NYSE. HP Inc. is the former Hewlett-Packard Company, which separated Hewlett Packard Enterprise (HPE) in November 2015. A machine summary of the 10-K gives 885.8 million shares on 2026-12-01. At the close of $31.19 on 2026-12-08, that count is worth about $27.6 billion.

**Business.** The fiscal year ends on 31 October. In fiscal 2026 the revenue was $60.5 billion (up 9.5%). Earnings per share were $2.62 under GAAP (down 1.1%) and $3.33 on the company's adjusted measure (up 6.7%).

| Segment, fiscal 2026 | Revenue | Change from a year before | Operating margin |
| --- | ---: | ---: | ---: |
| Personal Systems | $44.0 billion | +14% | 4.4% |
| Printing | $16.5 billion | −1% | 18.6% |

Printing made about a quarter of the revenue, but about three fifths of the two segments' operating profit.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 14.9 million shares, or $370 million. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $31.19 a share, $0.005 is about 1.6 basis points. The registry has no quoted spread for `HPQ`, so the harness estimates one from daily ranges. The model's default borrow fee is 0.20% a year.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE). The new dividend of $0.31 a quarter is about 4.0% a year at $31.19, so this tax matters more here than for most technology stocks.

## 2. Who runs it

Not yet researched, see #2434. The next renewal of this report fills in this section.

## 3. The data

The price source is `yahoo-finance`, symbol `HPQ`: 16,343 daily bars from 1962-01-02 to 2026-12-08. Four more datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, splits and dividends | No quotes, and no delisted companies |
| `sec-edgar` | Events from filings, such as earnings releases (8-K Item 2.02) | Our copy of these events starts in February 2017 |
| `sec-xbrl` | Fundamentals as filed, with each restatement | Starts in about 2009 |
| `index-history` | S&P 100 membership | Starts in December 2008, and can lag the index by weeks |
| `sec-insiders` | Daily sums of insider trades on Form 4 | Drops each insider's own history |

- **Gaps:** none is longer than 7 days. The longest is from 2001-09-10 to 2001-09-17, when the US exchanges closed after the attacks of 11 September.
- **Two spin-offs, recorded in two ways:** the store has a dividend of $7.08 on 2000-06-05, at about the time of the Agilent spin-off. It has a split of 2.202 on 2015-11-02, when HPE separated. Both keep the total return close to what a holder earned. Neither is a normal dividend or split. A rule that reads dividend yield sees a false yield in 2000. A rule that reads share counts sees a false split in 2015.
- **Splits:** the store has seven more, each two for one, from 1970-03-20 to 2000-10-30. The check for missed splits (`actions.suspect_splits`) flags no bar.
- **Dividends:** the store has 223, the first on 1965-03-29.
- **One symbol, different companies:** the fundamentals before November 2015 include the HPE business. A growth rate that crosses that date compares two different companies.
- **Index membership:** `index-history` shows `HPQ` in the S&P 100 from its first page (2008-12-02) until 2015-11-02.
- **Timing:** earnings releases usually come after the close, so the next session shows the reaction. Not each Item 2.02 event is a quarterly report: the one on 2026-02-03 came with the change of chief executive.
- **Survivorship:** `HPQ` is in the registry because it is a former S&P 100 member that still trades. Members that were bought or failed are often missing.

**What our copy cannot show, and better sources:**

- **Memory contract prices** (paid, high): DRAM and NAND prices drive the Personal Systems margin. The registry has the shares of memory makers, not the prices that HP pays.
- **PC shipments by maker** (research firms, part free, medium): they would show demand before HP's own results.
- **Analysts' consensus** (paid, medium): the project's earnings surprise is a proxy from past earnings.
- **Segment revenue and margin** (HP's releases, free, medium): `sec-xbrl` has company totals only.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py HPQ` through 2026-12-08. They describe the past and test nothing.

- **Return and risk:** the stock returned 10.83% a year, at a volatility of 36.00%. Its Sharpe ratio over bills was 0.34 ± 0.12.
- **Largest loss:** 82.90%, from 2000-07-13 to 2002-10-09. The recovery took 5,574 days from that low, into 2018. So a buyer at the 2000 high waited more than 17 years, with dividends included.
- **Shape:** the skew is 0.02 and the kurtosis 9.42, against 3 for a normal distribution. The tail exponents are 2.82 ± 0.10 for losses and 2.88 ± 0.10 for gains. Both tails are heavy, and about equally so.
- **Autocorrelation:** returns show almost none at lags 1, 5 and 21 (−0.002, −0.002 and −0.007, standard error 0.008). Absolute returns do (0.167, 0.123 and 0.096), so volatility clusters.
- **Calendar:** Wednesday has the highest daily mean (+0.104% ± 0.040%) and Thursday the lowest (+0.031% ± 0.041%). November has the highest monthly mean (+0.211% ± 0.074%) and September the lowest (−0.050% ± 0.059%). These are the extremes of 17 means, so some large values are expected by chance.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The daily mean was from 0.015% to 0.087%, with standard errors of 0.039% to 0.081%, so the four are not clearly different. The daily standard deviation rose from 2.110% to 2.782%.
- **Benchmarks:** the correlation with SPY is 0.548, with a beta of 1.12 ± 0.03. With AGG it is −0.028, with GLD 0.033 and with BTC-USD 0.144.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst days, four of the ten best days, and the day after the latest results. The events happened at the same time as the moves. The report did not test that they caused them. "Not checked" means that this report read no source for that day.

| Date | HPQ | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 1987-10-19 | −20.29% | no data | The crash of October 1987 |
| 2011-08-19 | −20.03% | −1.63% | The day after HP said that it would buy Autonomy and might spin off its PC unit (search extract) |
| 2001-09-04 | −18.14% | −0.64% | Not checked |
| 1992-08-07 | −17.66% | no data | Not checked |
| 2019-02-28 | −17.27% | −0.19% | The day after results. Sales of printing supplies fell, and HP cut its forecast for them. |
| 2020-03-16 | −15.83% | −10.94% | The Covid crash |
| 2003-02-26 | −15.46% | −1.46% | Not checked |
| 2025-04-03 | −14.71% | −4.93% | The market fall after the US tariff announcement of 2 April |
| 2020-04-01 | −14.52% | −4.50% | Not checked |
| 1998-05-14 | −13.86% | −0.50% | Not checked |
| 2013-05-23 | +17.10% | −0.29% | Not checked |
| 2024-05-30 | +16.95% | −0.66% | The day after results |
| 2026-05-22 | +15.25% | +0.39% | Five days before results. StockStory linked it to hopes for AI PCs. |
| 2022-04-07 | +14.75% | +0.50% | Berkshire Hathaway had disclosed a stake of about 11% (search extract) |
| 2026-11-25 | +11.49% | −0.29% | The day after results. Earnings and revenue were above the estimates. |

Six of the 20 largest moves since February 2017 came on the session after an Item 2.02 filing. Eight came in March and early April 2020.

The total return was −28.7% in 2025, and +45.3% in 2026 through 2026-12-08. The closing price was $18.20 on 2026-02-24 and $35.48 on 2026-09-11, the low and the high of the last 252 bars.

## 5. What drives it

1. **Memory and storage costs.** The finance chief gave their share of the cost of a PC's parts on the November call. It was 15% to 18% at the start of fiscal 2026, and closer to 40% by the fourth quarter. The company expects them to rise further in fiscal 2027, but more slowly. The Personal Systems margin was 3.0% in the fourth quarter, against 5.8% a year before.
2. **PC demand and prices.** Personal Systems revenue rose 14% in the fourth quarter while its units fell 29%, so prices and mix made the growth. HP expects PC units in the market to fall by a high single-digit to low double-digit percentage in calendar 2027, with market revenue about flat. It also said that the Windows 11 refresh is mostly over.
3. **Printing supplies.** This is the steady, high-margin part. Supplies revenue fell 2% in the fourth quarter, and HP expects a low to mid single-digit fall in fiscal 2027.
4. **Cash returned to holders.** Free cash flow was $3.3 billion in fiscal 2026. HP paid $1.1 billion in dividends and bought back $1.2 billion of shares, about 46.7 million. It expects free cash flow of $2.9 billion to $3.1 billion in fiscal 2027, and a negative first quarter.
5. **Tariffs.** Refunds added $0.26 to earnings per share in fiscal 2026. HP has received all the refunds that it applied for, so its outlook has none.
6. **Inventory and suppliers' credit.** Inventory rose 44% in the year to $12.3 billion, or 84 days. Accounts payable were $22.7 billion, or 155 days. If sales fall quickly, the payables fall too and use cash.

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it.
- [Restructuring through Spinoffs](../literature/spinoff-returns.md): the returns of spun-off firms and their parents. `HPQ` was the parent of two.
- [Value Investing: From Graham to Buffett and Beyond](../literature/value-investing-graham-buffett.md): the value of a business from its present earnings, with no growth.

Two papers have open issues and no review yet:

- **#2320:** Cohen and Frazzini (2008) report that prices are slow to include news about a firm's customers. This report opened the issue, and read only a search extract of the abstract.
- **#1368:** Ikenberry, Lakonishok and Vermaelen (1995) study returns after companies announce share repurchases.

## 6. What the project knows

31 strategies have `HPQ` in their universe. None trades it alone, so no verdict below is about `HPQ` itself. Six are candidates and 25 are rejected.

**`HPQ` left the S&P 100 in November 2015.** 17 of the strategies hold only S&P 100 members, as known at the time. So they could hold `HPQ` only before that date. The seven that start in 2016 or later could never hold it.

The table gives the net results of those 17 in `backtests/`, against equal weights in the same universe (1/N) where the record has them.

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `gross-profitability-sp100` | 2010 | 13.8% | 0.75 | 0.66 | candidate |
| `greenwald-epv-sp100` | 2011 | 15.9% | 0.61 | 0.64 | candidate |
| `asset-growth-sp100` | 2010 | 12.1% | 0.60 | 0.66 | candidate |
| `insider-open-market-buyers` | 2008 | 11.4% | 0.57 | 0.71 | candidate |
| `pead-sp100-sue` | 2011 | 10.7% | 0.54 | 0.74 | candidate |
| `sp100-momentum-12-1` | 2009 | 11.9% | 0.53 | 0.69 | candidate |
| `graham-defensive-eight` | 2016 | 15.0% | 0.65 | 0.61 | **rejected** |
| `graham-defensive-count` | 2016 | 13.1% | 0.60 | 0.61 | **rejected** |
| `graham-record-yield-momentum` | 2016 | 10.2% | 0.50 | 0.61 | **rejected** |
| `insider-net-buyers` | 2008 | 7.1% | 0.34 | 0.71 | **rejected** |
| `graham-defensive` | 2016 | 5.8% | 0.26 | 0.61 | **rejected** |
| `sp100-attention` | 2016 | 0.9% | 0.02 | 0.62 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | −0.4% | −0.02 | 0.71 | **rejected** |
| `har-vol-managed-open` | 2024 | 2.8% | −0.11 | none | **rejected** |
| `har-news-vol-managed-open` | 2024 | 2.4% | −0.15 | none | **rejected** |
| `lazy-prices-sp100` | 2009 | −1.6% | −0.60 | 0.71 | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |

- **The candidates:** all six failed StepM and the excess after costs and tax. Only `gross-profitability-sp100` has a higher Sharpe ratio than 1/N.
- **The emotion strategies:** the other 14 are `emotion-<name>-jump-5d` and `emotion-<name>-jump-21d`, for anger, anticipation, disgust, fear, joy, sadness and surprise. They trade jumps in the emotion of a stock's news, from 2023. They have no membership test, so they can hold `HPQ` now. All are **rejected**, with net Sharpe ratios from −4.70 to +0.23.

**Portfolios.** Two hold one of these strategies. `equities-quarterly-invvol` holds `graham-defensive` and is a candidate. `equities-daily-four-rules-hrp` holds `pead-sp100-sue` and is **rejected**.

**Earlier draws.** No earlier draw names `HPQ`. `draw-1209012934`, this one, is its first research draw.

## 7. This quarter

Known events from 2026-12-09 to the end of 2027Q1 (2027-03-31):

- **2026-12-09, record date:** $0.31 a share, paid on 2027-01-06. It was $0.30 before. Search extracts give the same day as the ex-dividend date, so the first bar after this report should have a dividend.
- **2027-01-04, new chief executive:** Emma Walmsley, who led GSK until December 2025, takes over. Bruce Broussard, the interim chief executive since February 2026, becomes chair of the board.
- **Late February or early March 2027, results for the January quarter:** this report found no announced date. Earnings Whispers expects 2027-02-23, and TipRanks 2027-03-02. Last year's came on 2026-02-24. HP's outlook is $0.66 to $0.76 a share on its adjusted measure.
- **A new adjusted measure:** from that report, HP leaves stock-based pay out of its adjusted earnings. That was worth $0.38 a share in fiscal 2026. So the outlook of $3.15 to $3.45 for fiscal 2027 does not compare with the reported $3.33. Add the $0.38 and take off the $0.26 of refunds, and the base is about $3.45.
- **Annual meeting:** this report found no date for 2027.

**Company risk.** This report found no announced split, merger or spin-off, and no sign of a delisting risk. Stockholders' equity was only $527 million on 2026-10-31, after a deficit a year before. So ratios to book value say little about this company. The notes to the 10-K, with its legal cases, were not read.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`. One company gives too few events to test, so each idea uses more than one stock.

- **Trade PC makers on the past returns of memory makers.** Each month, hold `HPQ` and `DELL` in equal shares when `MU` returned less than SPY in the month before, and bills otherwise. A fall in memory makers can mean lower costs for PC makers. Source: Cohen and Frazzini (2008, #2320) and the cost share in section 5. The paper's links run from customers to suppliers, and this rule reverses them, so it is an extension and not a replication. Refuted if it does not beat equal shares of `HPQ` and `DELL` after costs and tax, or if the sign changes between the two stocks. `data_through: 2026-12-08`.
- **Hold the S&P 100 members that return the most cash.** Each quarter, rank the members by dividend yield plus the fall in `shares_diluted` over the year, and hold the top 20 in equal shares. `sec-xbrl` has both fields. Adjust the share count for splits first, because section 3 shows how a spin-off can look like one. Source: Ikenberry, Lakonishok and Vermaelen (1995, #1368) and HP's repurchases in section 5. Refuted if it does not beat 1/N in the same universe after costs and tax, or if it fails StepM. `data_through: 2026-12-08`.
- **Hold stocks for a year after they leave the S&P 100.** Buy each departed member at the first close after `index-history` shows the change, and hold it for 252 sessions in equal shares. Funds that track the index must sell, whatever the price. Source: the membership record of `HPQ` in section 3, so this is the project's own observation and not a published rule. Refuted if the mean excess return over SPY is not positive after costs, with removals on the same date counted as one. Departed members with no prices bias the result upward, so the test must count them. `data_through: 2026-12-08`.
