---
ticker: MSFT
written: 2026-12-08T21:05:00Z
quarter: 2026Q4
data_through: 2026-12-07
driver: ""
summary: >-
  The common stock of Microsoft, a US software and cloud company on NASDAQ. Our copy has
  10,263 daily bars from 1986-03-13, with no gap longer than 7 days. The registry holds it
  because it is large today, so its long rise is hindsight. No strategy trades it alone.
sources:
  - https://www.microsoft.com/en-us/investor/earnings/fy-2027-q1/press-release-webcast
  - https://www.sec.gov/Archives/edgar/data/0000789019/000119312526323660/msft-20260630.htm
  - https://www.sec.gov/Archives/edgar/data/0000789019/000119312526436149/msft-ex99_1.htm
  - https://news.microsoft.com/source/2026/09/15/microsoft-announces-quarterly-dividend-increase-7/
  - https://www.microsoft.com/en-us/investor/dividends-and-stock-history
  - https://www.stocktitan.net/news/MSFT/
  - https://finance.yahoo.com/markets/article/microsoft-stock-is-getting-crushed-openais-slowdown-may-be-to-blame-105251901.html
  - https://finance.yahoo.com/markets/stocks/articles/microsoft-shares-set-best-day-164900429.html
  - https://www.fool.com/coverage/stock-market-today/2026/01/29/stock-market-today-jan-29-microsoft-falls-after-azure-growth-slows-and-ai-spending-raises-investor-concerns
  - https://techcrunch.com/2013/07/19/as-shares-fall-12-percent-microsoft-experiences-its-biggest-drop-since-2000/
  - https://ir.nasdaq.com/news-releases/news-release-details/anthropic-pbc-join-nasdaq-100-indexr-inclusion-coincide-annual
  - https://www.irs.gov/pub/irs-lbi/tax-treaty-table-1.pdf
  - "Titman, S., Wei, K. C. J., & Xie, F. (2004). Capital Investments and Stock Returns. Journal of Financial and Quantitative Analysis, 39(4), 677-700."
---

## 1. What it is

`MSFT` is the common stock of Microsoft Corporation, a US software and cloud company. It trades on NASDAQ. The company had 7.43 billion shares on 2026-07-23. At the close of $458.57 on 2026-12-07, that count is worth about $3.4 trillion.

**Business.** The fiscal year ends on 30 June. In fiscal 2026 the revenue was $331.8 billion (up 18%) and the operating income was $155.2 billion (up 21%). Microsoft Cloud made $214.4 billion of that revenue. From fiscal 2027 the company reports two segments in place of three:

| Segment, quarter to 2026-09-30 | Revenue | Change from a year before |
| --- | ---: | ---: |
| Agents and Infra | $76.8 billion | +25% |
| Devices and Consumer | $15.5 billion | −3% |

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 29.0 million shares, or $12.9 billion. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $458.57 a share, $0.005 is about 0.1 basis points. The registry has no quoted spread for `MSFT`, so the harness estimates one from daily ranges. That estimate is mostly volatility, so it probably overstates the cost. The model's default borrow fee is 0.20% a year.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE).

## 2. Who runs it

Not yet researched, see #2434. The next renewal of this report fills in this section.

## 3. The data

The price source is `yahoo-finance`, symbol `MSFT`: 10,263 daily bars from 1986-03-13 to 2026-12-07. Four more datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, splits and dividends | No quotes, and no delisted companies |
| `sec-edgar` | Events from filings, such as earnings releases (8-K Item 2.02) | Recent filings only, so a short history |
| `sec-xbrl` | Fundamentals as filed, with each restatement | Starts in about 2009 |
| `index-history` | S&P 100 membership | Starts in December 2008, and can lag the index by weeks |
| `sec-insiders` | Daily sums of insider trades on Form 4 | Drops each insider's own history |

- **Gaps:** none is longer than 7 days. The longest is from 2001-09-10 to 2001-09-17, when the US exchanges closed after the attacks of 11 September.
- **Splits:** the store has nine, from 1987-09-21 to 2003-02-18. Microsoft's own page also calls the 2003 split its ninth. The check for missed splits (`actions.suspect_splits`) flags no bar.
- **Dividends:** the store has 92, the first on 2003-02-19. The one on 2004-11-15 was $3.08 a share, far above the others. A return from closes alone shows a false fall on that day. `open_familyoffice/data/markets/actions.py` adds the dividend back.
- **Price level:** Yahoo divides old prices by later splits. A rule that reads the price level in the 1990s sees a level that no one traded at.
- **Timing:** earnings releases usually come after the close, so the next session shows the reaction.
- **Survivorship:** `MSFT` is in the registry because it is large today. Its own history is whole, but the choice of this company is hindsight. Its past return says little about a stock picked in 1986.

**What our copy cannot show, and better sources:**

- **Analysts' consensus** (paid, high): the project's earnings surprise is a proxy from past earnings. It cannot show what the market expected for Azure or for capital spending.
- **Segment revenue and guidance** (Microsoft's releases, free, medium): `sec-xbrl` has company totals only. Azure's growth is in the release's text.
- **Earnings release times before the EDGAR window** (SEC filing indexes, free, medium): Item 2.02 began in August 2004, and our copy holds recent filings only.
- **Quotes** (paid, low): they would replace the estimated spread.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py MSFT` through 2026-12-07. They describe the past and test nothing.

- **Return and risk:** the stock returned 24.60% a year, at a volatility of 33.23%. Its Sharpe ratio over bills was 0.73 ± 0.16.
- **Largest loss:** 69.45%, from 1999-12-27 to 2009-03-09. The recovery took 1,955 days from that low, into 2014. So a buyer at the 1999 high waited more than 14 years.
- **Shape:** the skew is −0.06 and the kurtosis 13.86, against 3 for a normal distribution. The tail exponents are 2.79 ± 0.12 for losses and 2.85 ± 0.13 for gains. Both tails are heavy, and about equally so.
- **Autocorrelation:** returns show almost none at lags 1, 5 and 21 (−0.016, 0.005 and −0.013, standard error 0.010). Absolute returns do (0.236, 0.195 and 0.131), so volatility clusters.
- **Calendar:** Wednesday has the highest daily mean (+0.213% ± 0.044%) and Friday the lowest (+0.031% ± 0.046%). January (+0.229% ± 0.078%) and October (+0.227% ± 0.092%) have the highest monthly means. These are the extremes of 17 means, and the stock rose strongly over the whole period, so most means are positive.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The daily mean was close in all four, from 0.079% to 0.105%. The daily standard deviation rose from 1.704% to 2.401%.
- **Benchmarks:** the correlation with SPY is 0.658, with a beta of 1.10 ± 0.02. With AGG it is 0.001, with GLD 0.033 and with BTC-USD 0.218. `MSFT` is a large part of SPY, so part of that first correlation is the stock with itself.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst days, three of the best days, and 2026-01-29. The events happened at the same time as the moves. The report did not test that they caused them. "Not checked" means that this report read no source for that day.

| Date | MSFT | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 1987-10-19 | −30.12% | no data | The crash of October 1987 |
| 1987-10-26 | −18.65% | no data | One week after the crash |
| 2000-04-24 | −15.60% | −1.09% | Not checked |
| 2020-03-16 | −14.74% | −10.94% | The Covid crash |
| 2000-04-03 | −14.47% | +0.58% | Not checked |
| 1989-03-07 | −13.71% | no data | Not checked |
| 2000-11-30 | −11.82% | −0.87% | Not checked |
| 2009-01-22 | −11.71% | −1.55% | Not checked |
| 2013-07-19 | −11.40% | +0.18% | TechCrunch linked the fall to a write-down of the Surface RT tablet |
| 2006-04-28 | −11.38% | +0.34% | Not checked |
| 2026-01-29 | −9.99% | −0.20% | The day after results. Capital spending rose, and Azure growth slowed to 39%. |
| 2000-10-19 | +19.57% | +3.77% | Not checked |
| 2008-10-13 | +18.60% | +14.52% | A rebound in the financial crisis |
| 2026-07-30 | +15.51% | +1.68% | The day after results. Azure grew 43%. |

On each large fall in the table since 1993, except 2020-03-16, SPY moved by less than 2%. So most of these falls were about the company, not the market.

The total return for 2026 through 2026-12-07 was −4.4%. The stock lost 17.3% from its high on 2026-11-04 to 2026-12-07.

## 5. What drives it

1. **Azure's growth.** Azure revenue was $33.2 billion in the quarter to 2026-09-30, up 48%. The two large moves of 2026 both came on the day after results, and the press named Azure's growth each time.
2. **Capital spending.** Cash paid for property and equipment was $39.4 billion in that quarter, against an operating income of $45.9 billion. The spending comes before the revenue, and later depreciation lowers the margin.
3. **OpenAI.** Yahoo Finance says that Microsoft owns roughly 24% of it. The stake changes reported earnings: in fiscal 2026 it added $5.0 billion to net income. Adjusted earnings leave it out. On 2026-12-07 Yahoo quoted a Stifel analyst who blamed OpenAI's slower growth for the recent fall. That is one analyst's view.
4. **Contracted revenue.** Commercial remaining performance obligation was $677 billion on 2026-09-30, up 73% from a year before. This report did not find how much of it is from OpenAI.
5. **The market.** The beta to SPY is 1.10. The zero correlation with AGG gives no sign of a steady link to bond returns.
6. **Tax and law.** The US tax authority seeks $28.9 billion, plus penalties and interest, for 2004 to 2013. The dispute is about prices between Microsoft's own companies. Several sites also report a US antitrust inquiry into its cloud business. This report did not read a primary source for that.

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it.
- [Quality Minus Junk](../literature/quality-minus-junk.md): profitable, growing and safe companies against their opposites.
- [Do Stocks Outperform Treasury Bills?](../literature/do-stocks-outperform-treasury-bills.md): a few stocks make most of the market's gain. A long record like this one is the exception, and it is known only afterwards.

Three papers have open issues and no review yet:

- **#2277:** Titman, Wei and Xie (2004) report that firms that raise capital investment a lot later earn less than their benchmarks. This report opened the issue, and read only a search extract of the abstract.
- **#1653:** Cooper, Gulen and Schill (2008) report a similar effect for growth in total assets.
- **#1365:** Frazzini and Lamont (2007) study a return premium in the months of earnings announcements.

## 6. What the project knows

29 strategies have `MSFT` in their universe. None trades it alone, so no verdict below is about `MSFT` itself. Six are candidates and 23 are rejected.

The table gives the net results in `backtests/` against equal weights in the same universe (1/N).

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `gross-profitability-sp100` | 2010 | 13.8% | 0.75 | 0.66 | candidate |
| `greenwald-epv-sp100` | 2011 | 15.9% | 0.61 | 0.64 | candidate |
| `asset-growth-sp100` | 2010 | 12.1% | 0.60 | 0.66 | candidate |
| `insider-open-market-buyers` | 2008 | 11.4% | 0.57 | 0.71 | candidate |
| `pead-sp100-sue` | 2011 | 10.7% | 0.54 | 0.74 | candidate |
| `sp100-momentum-12-1` | 2009 | 11.9% | 0.53 | 0.69 | candidate |
| `graham-defensive-eight` | 2016 | 15.0% | 0.68 | 0.61 | **rejected** |
| `narrative-dcf-sp100` | 2020 | 21.8% | 0.63 | 0.72 | **rejected** |
| `graham-defensive-count` | 2016 | 12.5% | 0.59 | 0.61 | **rejected** |
| `insider-net-buyers` | 2008 | 7.1% | 0.34 | 0.71 | **rejected** |
| `sp100-attention` | 2016 | 0.9% | 0.02 | 0.62 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | −0.4% | −0.02 | 0.71 | **rejected** |
| `graham-defensive` | 2016 | 0.4% | −0.43 | 0.61 | **rejected** |
| `lazy-prices-sp100` | 2009 | −1.6% | −0.60 | 0.71 | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |

- **The candidates:** all six failed StepM and the excess after costs and tax. Only `gross-profitability-sp100` has a higher Sharpe ratio than 1/N.
- **`piotroski-f-score-long-short-sp100`:** it never left Treasury bills, because no quarter had a stock for each side.
- **The emotion strategies:** the other 14 are `emotion-<name>-jump-5d` and `emotion-<name>-jump-21d`, for anger, anticipation, disgust, fear, joy, sadness and surprise. They trade jumps in the emotion of a stock's news, from 2023. All are **rejected**, with net Sharpe ratios from −4.70 to +0.23. Each 5-day version did worse than its 21-day version.

**Portfolios.** Two hold one of these strategies. `equities-quarterly-invvol` holds `graham-defensive` and is a candidate. `equities-daily-four-rules-hrp` holds `pead-sp100-sue` and is **rejected**.

**Earlier draws.** No earlier draw names `MSFT`. `draw-1208205633`, this one, is its first research draw.

## 7. This quarter

Known events from 2026-12-08 to the end of 2027Q1 (2027-03-31):

- **2026-12-08, annual meeting:** the shareholders meet online on the day of this report. Its results were not read.
- **2026-12-10, dividend payment:** $0.98 a share, for holders on 2026-11-19. It was $0.91 before.
- **2026-12-11 and 2026-12-21, Nasdaq-100:** the yearly changes are due after the close on 11 December, and take effect before the open on 21 December. These dates come from a search extract of Nasdaq's release, because the page did not load. A new large member lowers the weight of the others, so funds that track the index may sell some `MSFT`.
- **Late January 2027, results for the December quarter:** this report found no announced date. Last year's came on 2026-01-28. A search extract gives the company's guidance as revenue of $96.0 billion to $97.1 billion, with Azure up 49% to 50% in constant currency.
- **2027-02-18, ex-dividend date:** $0.98 a share, paid on 2027-03-11. StockTitan and MarketBeat give these dates. Microsoft's own release did not load.

**Company risk.** This report found no announced split, merger or spin-off, and no sign of a delisting risk. The share repurchase programme had $40.6 billion left on 2026-06-30.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`. Each idea uses many stocks, because one company gives too few events to test.

- **Avoid the S&P 100 members that raise capital spending the most.** Each quarter, rank the members by annual `capex` over revenue, against the company's own mean of the three years before. Hold the lowest third in equal shares. `sec-xbrl` has both fields, and no strategy uses `capex` yet. Source: Titman, Wei and Xie (2004, #2277). Refuted if it does not beat 1/N in the same universe after costs and tax, or if it fails StepM. `asset-growth-sp100` is close to it and did not beat 1/N. `data_through: 2026-12-07`.
- **Hold S&P 100 members over their expected earnings dates.** Predict each date from the same quarter of last year, and hold the stock from five sessions before to one session after. Source: Frazzini and Lamont (2007, #1365). It needs a longer history of 8-K Item 2.02 dates than `sec-edgar` has now. Refuted if the mean excess return over SPY is not positive after costs, with events on the same dates counted as one. `data_through: 2026-12-07`.
- **Use the price reaction as the earnings surprise.** Rank S&P 100 members by their return less SPY's on the first session after results. Hold the top ten for 60 sessions. The reaction includes news on guidance and Azure that earnings per share leaves out. Source: the post-earnings drift review (`docs/literature/post-earnings-drift.md`) and the 2026 moves in section 4. Refuted if it does not beat both 1/N and `pead-sp100-sue` after costs. It shares that strategy's mechanism, so it counts as a trial in the same family. `data_through: 2026-12-07`.
