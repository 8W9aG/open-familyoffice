---
ticker: AAPL
written: 2026-12-10T18:50:00Z
quarter: 2026Q4
data_through: 2026-12-09
driver: ""
summary: >-
  The common stock of Apple, a US hardware and services company on NASDAQ. Our copy has
  11,591 daily bars from 1980-12-12, with no gap longer than 7 days, and the filings show
  fewer shares each year as the company buys its own stock back. The registry holds it
  because it is large today, so its long rise is hindsight, and no strategy trades it alone.
sources:
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
  - https://ir.nasdaq.com/news-releases/news-release-details/anthropic-pbc-join-nasdaq-100-indexr-inclusion-coincide-annual
---

## 1. What it is

`AAPL` is the common stock of Apple Inc., a US company that sells hardware and services. It trades on NASDAQ (`registry/tickers/AAPL.yaml`). This report was written in an unattended run, which reads no external page. So every fact below comes from the registered datasets or from files in this repo. The company's own filings in `sec-xbrl` give the numbers.

**Size.** The company had 14.53 billion shares on 2026-10-23. At the close of $352.27 on 2026-12-09, that count is worth about $5.1 trillion.

**Business.** The fiscal year ends on the last Saturday of September. `sec-xbrl` has company totals only, so this report can't split the revenue by product or by region.

| Fiscal year to | Revenue | Operating income | Net income | Diluted EPS |
| --- | ---: | ---: | ---: | ---: |
| 2024-09-28 | $391.0 billion | $123.2 billion | $93.7 billion | $6.08 |
| 2025-09-27 | $416.2 billion | $133.1 billion | $112.0 billion | $7.46 |
| 2026-09-26 | $478.8 billion | $158.1 billion | $132.2 billion | $8.98 |

In fiscal 2026 the revenue rose 15.1% and the net income 18.0%. Operating cash flow was $145.1 billion, and capital spending $9.0 billion, about 6% of it. On 2026-09-26 the balance sheet held $36.3 billion of cash, $20.4 billion of short-term investments and $68.2 billion of long-term debt. Equity was $112.1 billion against assets of $404.5 billion.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 41.9 million shares, or $12.8 billion. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $352.27 a share, $0.005 is about 0.1 basis points. The registry gives a quoted spread of 2.37 basis points from the SEC's spread data, from 2013 (`registry/tickers/AAPL.yaml`, checked 2026-12-08). The model's default borrow fee is 0.20% a year.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE). The dividend is small: $1.06 a share in fiscal 2026, about 0.3% of the price.

## 2. Who runs it

Not yet researched, see #2434. The next renewal of this report fills in this section.

## 3. The data

The price source is `yahoo-finance`, symbol `AAPL`: 11,591 daily bars from 1980-12-12 to 2026-12-09. Five more datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, adjusted for splits and dividends | No quotes, and no delisted companies |
| `alpha-vantage` | Dividends as paid, with the lag to the pay date | Starts on 2012-08-09, and has one false row |
| `sec-edgar` | Events from filings, such as earnings releases (8-K Item 2.02) | Recent filings only: one Item 2.02, on 2026-11-02 |
| `sec-xbrl` | Fundamentals as filed, with each restatement | Starts in fiscal 2007, and has company totals only |
| `index-history` | S&P 100 membership | One row: a member since 2008-12-02, when the record starts |
| `sec-insiders` | Daily sums of insider trades on Form 4 | Drops each insider's own history |

- **Gaps:** none is longer than 7 days. The longest is from 2001-09-10 to 2001-09-17, when the US exchanges closed after the attacks of 11 September.
- **Splits:** Yahoo's closes are already divided by every later split, so the first close is $0.128. The check for missed splits (`actions.suspect_splits`) flags no bar. `alpha-vantage` shows two splits in its dividends as paid. The dividend went from $3.29 a share on 2014-05-08 to $0.47 on 2014-08-07 (seven for one). It went from $0.82 on 2020-08-07 to $0.205 on 2020-11-06 (four for one).
- **Dividends:** Yahoo's adjusted close changes on 93 days. 35 are from 1987-05-11 to 1995-11-21, and 58 are from 2012-08-09. So the company paid no dividend from 1996 to mid-2012. A return from closes alone misses them. `open_familyoffice/data/markets/actions.py` adds them back.
- **A false dividend:** `alpha-vantage` has a dividend of $0.00 on 2022-12-23, with a pay lag of 17 days. It is between two real dividends and adds nothing to a return. A rule that counts dividends must skip it.
- **Price level:** a rule that reads the price level before 2020 sees a level that no one traded at.
- **Timing:** the one Item 2.02 in our copy came at 21:30 UTC on 2026-11-02, after the close, so the next session shows the reaction. The quarterly EPS in `sec-xbrl` is known about a month after the quarter ends: on 2026-01-31, 2026-05-02 and 2026-08-01 for the last three.
- **Survivorship:** `AAPL` is in the registry because it is large today. Its own history is whole, but the choice of this company is hindsight. Its past return says little about a stock picked in 1980.

**What our copy cannot show, and better sources:**

- **Segment and product revenue** (the company's 10-K and 10-Q text, free, high): `sec-xbrl` has company totals only. A thesis about one product line can't be tested.
- **Earnings release times before 2026** (SEC filing indexes, free, medium): our `sec-edgar` copy has one Item 2.02. An event study needs each release since 2004.
- **Analysts' consensus** (paid, high): the project's earnings surprise is a proxy from past earnings.
- **Quotes** (paid, low): the registry's spread is one figure for the whole period.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py AAPL` through 2026-12-09. They describe the past and test nothing.

- **Return and risk:** the stock returned 19.48% a year, at a volatility of 43.59%. Its Sharpe ratio over bills was 0.54 ± 0.15.
- **Largest loss:** 81.80%, from 2000-03-22 to 2003-04-17. The recovery took 650 days from that low.
- **Shape:** the skew is −0.36 and the kurtosis 21.78, against 3 for a normal distribution. The tail exponents are 2.86 ± 0.12 for losses and 2.88 ± 0.12 for gains. Both tails are heavy, and about equally so.
- **Autocorrelation:** returns show almost none at lags 1, 5 and 21 (0.017, 0.001 and −0.019, standard error 0.009). Absolute returns do (0.213, 0.162 and 0.106), so volatility clusters.
- **Calendar:** Wednesday has the highest daily mean (+0.226% ± 0.057%) and Friday the lowest (−0.054% ± 0.059%). October (+0.280% ± 0.103%) and August (+0.246% ± 0.081%) have the highest monthly means, and September (−0.191% ± 0.105%) and June (−0.100% ± 0.075%) the lowest. These are the extremes of 17 means, so some extremes this large come by chance.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by the VIX and the 10-year less 2-year Treasury spread (`open_familyoffice/evaluation/conditions.py`). The daily mean was +0.183% and +0.180% in conditions 1 and 2, +0.074% in condition 3, and −0.066% ± 0.069% in condition 4. The daily standard deviation was 2.34% and 2.25% in the calm two, and 3.31% and 3.09% in the others.
- **Benchmarks:** the correlation with SPY is 0.486, with a beta of 1.10 ± 0.03. With AGG it is −0.011, with GLD 0.014 and with BTC-USD 0.184. `AAPL` is a large part of SPY, so part of that first correlation is the stock with itself.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst days, three of the best days, and the large moves of 2025 and 2026. The events happened at the same time as the moves. The report did not test that they caused them. "Not checked" means that this report read no source for that day.

| Date | AAPL | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2000-09-29 | −51.87% | −0.95% | Not checked |
| 1983-09-23 | −25.38% | no data | Not checked |
| 1987-10-19 | −24.35% | no data | The crash of October 1987 |
| 1993-07-16 | −23.08% | −0.28% | Not checked |
| 1987-10-26 | −21.13% | no data | One week after the crash |
| 2008-09-29 | −17.92% | −7.84% | A market-wide fall in the financial crisis |
| 1997-01-06 | −17.82% | −0.87% | Not checked |
| 2001-07-18 | −17.17% | −0.68% | Not checked |
| 2000-12-06 | −15.81% | −1.60% | Not checked |
| 2002-06-19 | −15.04% | −2.33% | Not checked |
| 1997-08-06 | +33.23% | +0.82% | Not checked |
| 1998-01-02 | +23.81% | +0.52% | Not checked |
| 1996-07-18 | +23.70% | +1.38% | Not checked |
| 2025-04-03 | −9.25% | −4.93% | The market fall after the US tariff announcement of 2 April (`HPQ.md`) |
| 2025-04-04 | −7.29% | −5.85% | The second day of that fall |
| 2025-04-09 | +15.33% | +10.50% | A market-wide rebound |
| 2026-06-25 | −6.12% | +0.14% | Not checked |
| 2026-07-31 | −7.35% | +0.72% | Not checked |
| 2026-11-04 | +5.31% | +1.65% | Two sessions after the results of 2026-11-02 |

On most large falls in the table since 1993, SPY moved by less than 2.5%. So most of these falls were about the company, not the market. The exceptions are 2008-09-29 and April 2025. The largest move of all, on 2000-09-29, came in the fall of 81.80%.

The total return for 2026 through 2026-12-09 was +30.0%, after +9.1% in 2025 and +30.7% in 2024. The 2026 low close was $246.70 on 2026-01-20, and the high close $358.54 on 2026-11-27. The close on 2026-12-09 was 1.7% below that high.

## 5. What drives it

1. **Sales and margins.** Revenue rose 15.1% in fiscal 2026, and operating income 18.8%. So the margin rose. `sec-xbrl` can't show which products did it.
2. **Fewer shares.** Diluted shares fell from 15.81 billion in fiscal 2023 to 14.72 billion in fiscal 2026, by 6.9%. So EPS rose faster than net income: 20.4% against 18.0% in fiscal 2026. `sec-xbrl` in our copy has no series of the cash spent on repurchases, so this report can't say how much of the cash flow they take.
3. **Little capital spending.** Capital spending was $9.0 billion against an operating cash flow of $145.1 billion. Microsoft spent $39.4 billion in one quarter (`MSFT.md`). So `AAPL` doesn't carry the depreciation that comes after such spending.
4. **The market.** The beta to SPY is 1.10. The daily mean was negative in the most turbulent condition and positive in the calm ones. That is a description of the past, not a test.
5. **Insiders sell.** `sec-insiders` shows open-market buys on six days only, the last on 2015-07-28, for $3.9 million in all. Sales since 2006 total $4.49 billion, and $283 million in 2026. Since 2024, 47 of the 142 filings are marked as planned in advance, which carry less news about what insiders expect.

**Literature.** Reviews that the project has:

- [Quality Minus Junk](../literature/quality-minus-junk.md): profitable, growing and safe companies against their opposites.
- [Do Stocks Outperform Treasury Bills?](../literature/do-stocks-outperform-treasury-bills.md): a few stocks make most of the market's gain. A long record like this one is the exception, and it is known only afterwards.
- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it.
- [Betting against beta](../literature/betting-against-beta.md): its review notes that the project once held `AAPL` as its only single stock.
- [A Machine Learning Approach to Regime Modeling](../literature/regime-modeling-gmm.md): the source of the four market conditions in section 4.

Four papers have open issues and no review yet:

- **#1368:** Ikenberry, Lakonishok and Vermaelen (1995) on the returns after open-market share repurchases.
- **#2390:** Sloan (1996) on accruals and cash flows. `accruals-sp100` rests on it.
- **#2277:** Titman, Wei and Xie (2004) on capital investment and later returns.
- **#1365:** Frazzini and Lamont (2007) on the return premium in the months of earnings announcements.

## 6. What the project knows

36 strategies have `AAPL` in their universe, all of them S&P 100 rules. None trades it alone, so no verdict below is about `AAPL` itself.

The table gives the net results in `backtests/` against equal weights in the same universe (1/N).

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009 | 22.1% | 0.99 | 0.74 | paper trade |
| `gross-profitability-sp100` | 2010 | 14.0% | 0.76 | 0.71 | candidate |
| `sp100-attention` | 2016 | 16.0% | 0.72 | 0.68 | candidate |
| `pead-sp100-sue` | 2011 | 13.6% | 0.68 | 0.79 | candidate |
| `asset-growth-sp100` | 2010 | 13.5% | 0.66 | 0.71 | candidate |
| `insider-open-market-buyers` | 2008 | 12.9% | 0.63 | 0.76 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.7% | 0.60 | 0.74 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.7% | 0.46 | 0.68 | candidate |
| `graham-defensive-eight` | 2016 | 17.7% | 0.75 | 0.67 | **rejected** |
| `graham-defensive-count` | 2016 | 16.1% | 0.72 | 0.67 | **rejected** |
| `graham-record-yield-momentum` | 2016 | 10.9% | 0.54 | 0.67 | **rejected** |
| `insider-net-buyers` | 2008 | 8.9% | 0.41 | 0.76 | **rejected** |
| `narrative-dcf-sp100` | 2020 | 8.0% | 0.31 | 0.78 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.21 | 0.76 | **rejected** |
| `pead-sp100-next-announcement` | 2011 | 1.1% | 0.09 | 0.78 | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.04 | 0.67 | **rejected** |
| `lazy-prices-sp100` | 2009 | −0.3% | −0.34 | 0.75 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.9% | −0.33 | none | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.0% | −3.59 | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |

- **The best result:** `accruals-sp100` is the only one at paper trade, and it has the highest Sharpe ratio over 1/N. Its source, Sloan (1996), has no review yet (#2390).
- **The candidates:** of the seven, only `gross-profitability-sp100` and `sp100-attention` have a higher Sharpe ratio than 1/N.
- **The volatility-managed pair:** `har-vol-managed-open` and `har-news-vol-managed-open` hold the members in inverse proportion to a forecast of their variance, from 2024. Both are **rejected**, with net Sharpe ratios of 0.40 and 0.41.
- **The emotion strategies:** the other 14 are `emotion-<name>-jump-5d` and `emotion-<name>-jump-21d`, for anger, anticipation, disgust, fear, joy, sadness and surprise. They trade jumps in the emotion of a stock's news, from 2023. All are **rejected**, with net Sharpe ratios from −2.25 to +0.68.

**Portfolios.** Two hold one of these strategies. `equities-quarterly-invvol` holds `graham-defensive` and is a candidate. `equities-daily-four-rules-hrp` holds `pead-sp100-sue` and is **rejected**. The write-up of `equities-quarterly-invvol` notes that Alpha Vantage's daily limit stopped the pull of `alpha-vantage/AAPL`, so that run credited dividends on Yahoo's ex-dates.

**Earlier draws.** No earlier draw names `AAPL`. `draw-1210184305`, this one, is its first research draw.

## 7. This quarter

Known events from 2026-12-10 to the end of 2027Q1 (2027-03-31). An unattended run reads no external page, so this list has only what the repo's files show.

- **2026-12-11 and 2026-12-21, Nasdaq-100:** the yearly changes are due after the close on 11 December (`MSFT.md`, from Nasdaq's release). They take effect before the open on 21 December. A new large member lowers the weight of the others, so funds that track the index may sell some `AAPL`.
- **Late January or early February 2027, results for the December quarter:** this report found no announced date. Last year's quarterly EPS was known in `sec-xbrl` on 2026-01-31.
- **About 2027-02-08, ex-dividend date:** the last two February ex-dates were 2025-02-10 and 2026-02-09 (`alpha-vantage`). The amount was $0.27 a share at the last ex-date, 2026-11-12. The date and amount are a pattern, not an announcement.

**Company risk.** The repo has no record of an announced split, merger or spin-off, and no sign of a delisting risk. The share count fell each quarter of 2026 in `sec-xbrl`.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`. Each idea uses many stocks, because one company gives too few events to test.

- **Hold the S&P 100 members that shrink their share count the most.** Each quarter, rank the members by the fall in `shares_diluted` over the last four quarters, as filed in `sec-xbrl`. Hold the top third in equal shares. No strategy ranks on this yet. Source: Ikenberry, Lakonishok and Vermaelen (1995, #1368), and the fall of 6.9% in `AAPL`'s diluted shares in section 5. Refuted if it does not beat 1/N in the same universe after costs and tax, or if it fails StepM. `data_through: 2026-12-09`.
- **Hold S&P 100 members only in the calm market conditions.** Hold 1/N of the members on days in conditions 1 and 2 of `conditions.py`, and bills otherwise. The conditions read the VIX and the 10-year less 2-year spread, fitted on the past only. Source: the condition means in section 4 and `docs/literature/regime-modeling-gmm.md`. `AAPL`'s means were described on the whole sample, so this is in-sample for it. Refuted if its Sharpe ratio over bills does not beat 1/N held at all times after costs and tax. `data_through: 2026-12-09`.
- **Drop the planned insider sales from the insider signal.** Rank S&P 100 members by unplanned insider sales over the last 90 days, as a share of their value, from the `planned` field of `sec-insiders`. Hold the third with the fewest unplanned sales. Planned sales are set in advance, so they should carry less news. Source: `insider-net-buyers` (rejected) and `insider-open-market-buyers` (candidate), which count all trades. `AAPL`'s insiders have not bought on the open market since 2015. Refuted if it does not beat both 1/N and `insider-net-buyers` after costs. It shares that strategy's mechanism, so it counts as a trial in the same family. `data_through: 2026-12-09`.
