---
ticker: ETR
written: 2026-12-09T11:00:00Z
quarter: 2026Q4
data_through: 2026-12-08
driver: ""
summary: >-
  The stock of Entergy, a regulated electric utility in Arkansas, Louisiana, Mississippi
  and Texas. Our copy has daily bars from 1972, but results dates only from mid-2025. It
  left the S&P 100 on 2012-03-23, so the strategies that hold only members could hold it
  only before then. No strategy trades it alone.
sources:
  - https://stockhub.kr/en/newswire/prn/302925978
  - https://zacks.com/stock/news/3021021/entergy-q3-earnings-top-estimates-revenues-increase-year-over-year
  - https://www.placera.se/pressmeddelanden/entergy-entergy-increases-quarterly-dividend-payment-to-shareholders-20261030
  - https://247wallst.com/investing/2026/10/31/entergy-just-raised-its-dividend-6-3-can-cash-flow-support-the-increase/
  - https://www.sec.gov/Archives/edgar/data/65984/000006598424000108/earningsrelease3q24_ex991.htm
  - https://www.sec.gov/Archives/edgar/data/65984/000006598425000074/saleofgasbusiness8-kex991.htm
  - https://www.sec.gov/Archives/edgar/data/65984/000006598425000132/etr-20250930.htm
  - https://www.spglobal.com/commodity-insights/en/news-research/latest-news/natural-gas/082025-louisiana-regulators-approve-new-entergy-infrastructure-for-10-bil-meta-data-center
  - https://fortune.com/2026/03/27/meta-hyperion-10-gas-power-plants-louisiana-entergy/
  - https://www.sec.gov/Archives/edgar/data/0000753308/000095015700000367/0005.txt
  - https://www.entergy.com/news/entergy-to-report-full-year-2025-financial-results-on-feb-12
  - "Sweeney, R. J., & Warga, A. D. (1986). The Pricing of Interest-Rate Risk: Evidence from the Stock Market. Journal of Finance, 41(2), 393-410."
---

## 1. What it is

`ETR` is the common stock of Entergy Corporation, a US electric utility holding company based in New Orleans. It trades on the NYSE, and also on NYSE Texas. Its operating companies serve "more than 3 million customers" in Arkansas, Louisiana, Mississippi and Texas (the release of 2026-11-02). They own gas, nuclear and renewable generation, and have about 12,000 employees. The release gave 474 million diluted shares for the quarter to 2026-09-30. At the close of $106.31 on 2026-12-08, that count is worth about $50 billion.

**The business.** Almost all the earnings come from five regulated utilities: Entergy Arkansas, Entergy Louisiana, Entergy Mississippi, Entergy New Orleans and Entergy Texas. A sixth company, System Energy Resources, owns most of the Grand Gulf nuclear plant. State commissions and the New Orleans City Council set their rates. So regulators, not a market price for power, set the return on each new dollar of plant.

**Changes since 2024.** Read these before any number below.

- **A two-for-one split, 2024-12-13.** The board approved it with the third-quarter 2024 results.
- **The sale of the gas distribution business, 2025-07-01.** Entergy Louisiana and Entergy New Orleans sold their gas utilities in Baton Rouge and New Orleans, about 204,000 customers, to Delta Utilities. The 8-K gives base prices of $198 million and $285.5 million. The 10-Q to 2025-09-30 gives $203 million and $288 million at closing. This is the `8-K 2.01` event in `sec-edgar` (section 3).
- **Large new industrial customers.** In August 2025, the Louisiana Public Service Commission approved three gas plants for Meta's Hyperion data center in Richland Parish. They total 2,262 MW and cost about $3.2 billion. In March 2026, Meta agreed to fund seven more plants, for more than 7 GW in all (search extracts). The seven need their own approval. Entergy Arkansas also expanded its agreement with Google in the quarter to 2026-09-30.

**The quarter to 2026-09-30** (release of 2026-11-02, verbatim figures):

| | Q3 2026 | Q3 2025 |
| --- | ---: | ---: |
| Diluted EPS, as reported and adjusted | $1.98 | $1.53 |
| Of which Utility | $2.28 | $1.79 |
| Of which Parent and Other | −$0.29 | −$0.26 |
| Net earnings | $940 million | $694 million |
| Retail sales | 39,864 GWh | 37,124 GWh |
| Diluted shares | 474 million | 454 million |

Weather-adjusted retail sales rose 4.5%, and industrial sales 4.9%, "driven by higher sales to data center and primary metals customers". Entergy narrowed its 2026 adjusted EPS guidance to $4.35 to $4.45, from $4.25 to $4.45. A search extract gives adjusted EPS outlooks of $4.90 to $5.20 for 2027 and $7.05 to $7.35 for 2030. That is growth above 8% a year. This report did not find those figures in the release text it read.

**Financing.** The share count rose by about 4% in a year, because Entergy settles equity sold forward (October 2025, February, June and September 2026). It also issued junior subordinated debentures of $1.3 billion (November 2025) and $1.5 billion (August 2026). `sec-xbrl` shows long-term debt of $31.2 billion on 2026-03-31.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 2.76 million shares, or about $290 million. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $106.31 a share, $0.005 is about 0.5 basis points. The registry has no quoted spread for `ETR`, so the harness estimates one from daily ranges. The model's default borrow fee is 0.20% a year.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE). The board raised the dividend to $0.68 a quarter on 2026-10-30, from $0.64. That is $2.72 a year, about 2.6% at $106.31. For a utility, the dividend is a large part of the total return, so the withholding rate matters more than for most stocks.

## 2. Who runs it

Not yet researched, see #2434. The next renewal of this report fills in this section.

## 3. The data

The price source is `yahoo-finance`, symbol `ETR`: 13,744 daily bars from 1972-06-01 to 2026-12-08. Four more datasets cover the company, under its SEC number 65984.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, splits and dividends | No quotes. Yahoo misses spin-offs, mergers and symbol changes |
| `sec-edgar` | Events from filings, such as earnings releases (8-K Item 2.02) | For Entergy, our copy has Item 2.02 events only from 2025-07-30 |
| `sec-xbrl` | Fundamentals as filed, with each restatement | Starts in 2007 or 2008, and the copy read has gaps (below) |
| `index-history` | S&P 100 membership | Starts in December 2008, and can lag the index by weeks |
| `sec-insiders` | Daily sums of insider trades on Form 4 | Drops each insider's own history |

- **Gaps:** none is longer than 7 days. The longest is from 2001-09-10 to 2001-09-17, when the US exchanges closed after the attacks of 11 September.
- **Splits:** the store has one, two for one on 2024-12-13. Yahoo's earlier `Close` and `Dividends` are divided by 2. So the store shows the old $1.13 dividend as $0.565. `actions.py` puts each bar on the share basis that was known at the time.
- **Dividends:** the store has 206, the first on 1972-06-06, so it covers about 54 years of ex-dates. The last is $0.68 on 2026-11-13.
- **The name before 1989.** The company was Middle South Utilities until 1989. The store's history before then is under the same symbol. `sec-edgar` has a "name change" event on 1994-02-09, at the start of EDGAR, which is not the date of the change.
- **Earnings events:** `sec-edgar` has Item 2.02 events on 2025-07-30, 2025-10-29, 2026-02-12, 2026-04-29, 2026-07-29 and 2026-11-02. Entergy releases results before the open, so the same session shows the reaction. A rule that trades on results dates cannot use this copy for Entergy before mid-2025.
- **`sec-xbrl`:** in the copy read for this report, the quarterly diluted EPS series has no values for the quarters to 2025-12-31, 2026-06-30 and 2026-09-30. Values filed before the split were restated on the new basis later. For example, the dividend per share for 2023 is $4.34 as first filed and $2.17 as filed in 2025. A rule that reads the first filing sees a halved dividend on the split.
- **Index membership:** `index-history` shows `ETR` in the S&P 100 from its first page (2008-12-02) to 2012-03-23, and out of it since. This matters for every strategy in section 6.
- **Insiders:** `sec-insiders` has 455 days with filings from 2006-01-04. In the autumn of 2026, the filings show sales by officers and grants to directors, and no open-market buys.
- **Survivorship:** `ETR` is in the registry as a former S&P 100 member that still trades. Members that were bought or failed are often missing.

**What our copy cannot show, and better sources:**

- **Rate cases and allowed returns** (state commission dockets, free, high): the regulated return on equity, and the dates of each decision, drive the earnings.
- **Retail sales by class and the weather** (Entergy's quarterly statistical reports and NOAA degree days, free, medium): the reports split sales by class. They also give the effect of the weather.
- **Earlier results dates** (EDGAR full-text search, free, high): rules on results dates need the dates before 2025.
- **Analysts' consensus** (paid, medium): the project's earnings surprise is a proxy from past earnings.
- **A utility sector series** (`XLU` on Yahoo, free, medium): the registry has five peer utilities (`AEP`, `DUK`, `EXC`, `NEE`, `SO`) but no sector fund. So it cannot split Entergy's return into the sector's part and its own part.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py ETR` through 2026-12-08. They describe the past and test nothing.

- **Return and risk:** the stock returned 10.23% a year, at a volatility of 24.29%. Its Sharpe ratio over bills was 0.34 ± 0.14.
- **Largest loss:** 63.01%, from 1972-11-24 to 1974-09-13. The recovery took 2,467 days from that low, into 1981. That was the oil shock and the inflation of the 1970s, when US utilities' costs rose faster than regulators let rates rise. This report did not read a source for Entergy's own part in it.
- **Shape:** the skew is −0.09 and the kurtosis 17.62, against 3 for a normal distribution. The tail exponents are 2.60 ± 0.10 for losses and 2.70 ± 0.10 for gains. The kurtosis is twice FedEx's (8.69, `FDX.md`), at a lower volatility: most days are quiet, and a few are very large.
- **Autocorrelation:** at lag 1, returns show −0.050, about five standard errors (0.009) below zero. At lags 5 and 21 they show −0.003 and −0.001. Absolute returns show 0.229, 0.188 and 0.113, so volatility clusters strongly.
- **Calendar:** Friday has the highest daily mean (+0.098% ± 0.029%) and Tuesday the lowest (+0.023% ± 0.028%). May (+0.150% ± 0.040%) and October (+0.146% ± 0.055%) have the highest monthly means, and February the lowest (−0.032% ± 0.039%). These are the extremes of 17 means, so some large values are expected by chance.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The daily mean was +0.070% ± 0.024% in condition 1 and +0.084% ± 0.027% in condition 2. It was −0.025% ± 0.044% in condition 3 and +0.025% ± 0.036% in condition 4. The daily standard deviation rose from 1.311% to 1.612%.
- **Benchmarks:** the correlation with SPY is 0.420, with a beta of 0.53 ± 0.03. The beta to AGG is also 0.52 ± 0.15, with a correlation of 0.118. So the stock moves partly with bonds, as long-lived, regulated cash flows would suggest. With GLD the correlation is 0.112 and with BTC-USD 0.083.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best days of the series. The events happened at the same time as the moves. The report did not test that they caused them. "Not checked" means that this report read no source for that day. SPY's series starts in 1993.

| Date | ETR | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2000-03-06 | −18.10% | −0.97% | Not checked |
| 1984-06-15 | −17.53% | no data | Not checked. Middle South Utilities was then building the Grand Gulf and Waterford nuclear plants |
| 2020-03-16 | −15.73% | −10.94% | The Covid crash |
| 1985-07-31 | −15.18% | no data | Not checked |
| 1987-10-19 | −14.63% | no data | The crash of October 1987 |
| 1985-08-16 | −14.12% | no data | Not checked |
| 2020-03-18 | −13.26% | −5.06% | The Covid crash |
| 1984-09-06 | −10.89% | no data | Not checked |
| 2000-07-31 | −10.52% | +0.64% | The first session after Entergy and FPL Group announced a merger of equals, signed on 2000-07-30. They ended it on 2001-04-01 |
| 1987-04-28 | −10.00% | no data | Not checked |
| 1988-06-24 | +19.10% | no data | Not checked |
| 1985-10-10 | +15.94% | no data | Not checked |
| 2024-10-31 | +15.16% | −1.96% | The third-quarter 2024 results, before the open: EPS of $2.99, narrowed guidance, higher long-term outlooks, and the split (search extracts). Utilities had rallied that year on demand from data centers |
| 2020-03-17 | +14.85% | +5.40% | The Covid crash |
| 2008-10-13 | +14.20% | +14.52% | The market's rebound in the financial crisis |
| 2020-04-06 | +11.54% | +6.72% | The Covid crash |
| 2008-11-21 | +11.39% | +5.39% | The market's rebound in the financial crisis |
| 2000-08-01 | +10.60% | +0.61% | The session after the fall on the merger news |
| 2020-03-24 | +10.42% | +9.06% | The Covid crash |
| 1984-06-18 | +10.00% | no data | The session after the fall of 1984-06-15. Not checked |

Half the twenty days are in the 1980s, when the company's nuclear building and the rate cases that followed carried large risks. Since 2001, most of the largest days came with the whole market (2008, 2020). 2024-10-31 is the exception: a gain of 15% on a day when SPY fell. The six results dates in our copy moved the stock less: from −4.03% (2026-07-29, SPY −1.54%) to +1.76% (2026-02-12, SPY −1.54%).

The total return was +56.0% in 2024, +25.3% in 2025, and +17.8% in 2026 through 2026-12-08. Over the last 252 bars, the low close was $91.19 on 2026-01-08 and the high $117.91 on 2026-04-30.

## 5. What drives it

1. **Allowed returns and rate base.** A regulated utility earns roughly the allowed return on equity times the equity part of its rate base. So earnings grow with the plant that regulators let it put into rates. The gas plants and transmission for Hyperion add to that base. So does the $1.2 billion Babel to Webre transmission project that the LPSC approved.
2. **Industrial and data center demand.** Entergy's service area has much heavy industry, such as petrochemicals and primary metals, and now data centers. Industrial sales grew 9.6% in the first nine months of 2026. Contracts with data centers carry minimum bills and a parent guarantee from Meta (search extract). Their risk is that a customer leaves after its contract, and the plant stays in rates.
3. **Interest rates.** The beta to AGG is 0.52 (section 4). Long-lived regulated assets and a dividend near 2.6% make the stock behave in part like a long bond. Higher rates also raise the cost of the debt and the hybrid securities that fund the capital plan.
4. **Share issuance.** Entergy funds part of the plan with new equity, sold forward. Diluted shares rose from 454 million to 474 million in a year. Growth in earnings per share is less than growth in earnings.
5. **Weather and storms.** Hot summers and cold winters raise residential sales. Hurricanes on the Gulf Coast, such as Katrina (2005) and Ida (2021), damage the grid. Their costs are mostly recovered later through securitised storm charges, but the timing and the amount are regulators' decisions.
6. **Nuclear operations.** Entergy runs nuclear plants in Arkansas, Louisiana and Mississippi. An unplanned outage costs replacement power and can bring a regulator's review.

**Literature.** Reviews that the project has:

- [Pairs trading](../literature/pairs-trading.md): on average, 82% of the stocks in the top 20 pairs of Gatev, Goetzmann and Rouwenhorst are utilities.
- [Simple pairs trading](../literature/simple-pairs-trading.md): pairs within the utilities industry earn 0.64% a month over the full sample.
- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it.
- [Security Analysis](../literature/security-analysis.md): Graham and Dodd give separate coverage tests for public utilities' bonds and stocks.

Papers with open issues and no review yet:

- **#2366:** Sweeney and Warga (1986) find that interest-rate risk is priced in stock returns, mainly through electric utilities. This report opened the issue.
- **#2320:** Cohen and Frazzini (2008) report that prices are slow to include news about a firm's economic links. A data center's owner and its utility are linked.

## 6. What the project knows

32 strategies have `ETR` in their universe. None trades it alone, so no verdict below is about `ETR` itself. Five are candidates and 27 are rejected.

**`ETR` left the S&P 100 on 2012-03-23.** 18 of the strategies hold only members, as known at the time (`member(sp100) > 0`). So they could hold `ETR` only before that date, and those that start later never held it. The table gives their net results in `backtests/`, against equal weights in the same universe (1/N) where the record has them.

| Strategy | Start | Could hold `ETR` | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | --- | ---: | ---: | ---: | --- |
| `gross-profitability-sp100` | 2010 | to 2012-03 | 13.8% | 0.75 | 0.66 | candidate |
| `greenwald-epv-sp100` | 2011 | no (scores from about 2014) | 15.9% | 0.61 | 0.64 | candidate |
| `asset-growth-sp100` | 2010 | to 2012-03 | 12.1% | 0.60 | 0.66 | candidate |
| `insider-open-market-buyers` | 2008 | to 2012-03 | 11.4% | 0.57 | 0.71 | candidate |
| `sp100-momentum-12-1` | 2009 | to 2012-03 | 11.9% | 0.53 | 0.69 | candidate |
| `graham-defensive-eight` | 2016 | no | 15.0% | 0.65 | 0.61 | **rejected** |
| `graham-defensive-count` | 2016 | no | 13.1% | 0.60 | 0.61 | **rejected** |
| `pead-sp100-sue` | 2011 | to 2012-03 | 10.5% | 0.53 | 0.74 | **rejected** |
| `graham-record-yield-momentum` | 2016 | no | 10.2% | 0.50 | 0.61 | **rejected** |
| `insider-net-buyers` | 2008 | to 2012-03 | 7.1% | 0.34 | 0.71 | **rejected** |
| `graham-defensive` | 2016 | no | 5.8% | 0.26 | 0.61 | **rejected** |
| `sp100-attention` | 2016 | no | 0.9% | 0.02 | 0.62 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | no (scores from about 2012) | −0.4% | −0.02 | 0.71 | **rejected** |
| `har-vol-managed-open` | 2024 | no | 2.8% | −0.11 | none | **rejected** |
| `har-news-vol-managed-open` | 2024 | no | 2.4% | −0.15 | none | **rejected** |
| `pead-sp100-next-announcement` | 2011 | to 2012-03 | −12.6% | −0.52 | 0.73 | **rejected** |
| `lazy-prices-sp100` | 2009 | to 2012-03 | −1.6% | −0.60 | 0.71 | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | no | 1.6% | none | none | **rejected** |

- **The candidates:** only `gross-profitability-sp100` has a higher Sharpe ratio than 1/N. Its records do not show whether it held `ETR` in its first two years.
- **`ETR` is in these universes as a former member.** The universes are today's members and former members still trading. So `ETR` is one of the survivors that keep the survivorship bias of section 3 in place.
- **The emotion strategies:** the other 14 are `emotion-<name>-jump-5d` and `emotion-<name>-jump-21d`, for anger, anticipation, disgust, fear, joy, sadness and surprise. They trade jumps in the emotion of a stock's news, from 2023, with no membership test, so they could hold `ETR`. All are **rejected**, with net Sharpe ratios from −4.70 to +0.23.

**Portfolios.** `equities-quarterly-invvol` holds `graham-defensive` and is a candidate. `equities-daily-four-rules-hrp` holds `pead-sp100-sue` and is **rejected**.

**Earlier draws.** No earlier draw names `ETR`, and no strategy is built on utilities. `draw-1209102008`, this one, is its first research draw. Five peer utilities are in the registry (`AEP`, `DUK`, `EXC`, `NEE`, `SO`), with no report.

## 7. This quarter

Known events from 2026-12-09 to the end of 2027Q1 (2027-03-31):

- **Results for the fourth quarter and the year 2026:** this report found no announced date. Last year's came before the open on 2026-02-12, announced a week ahead. The release usually starts the new year's guidance. The 2026 range is $4.35 to $4.45 a share, adjusted.
- **The next dividend:** this report found no declaration. The rate is $0.68 a quarter. Recent ex-dates were 2025-02-10 and 2026-02-09, so the next may come in early February 2027. The store's next bar would show it.
- **The seven further Hyperion plants:** they need the Louisiana Public Service Commission's approval. This report found no date for a decision.
- **Equity sold forward:** Entergy has settled forward sales of shares each few months. More settlements would add to the share count.
- **Storms:** the Atlantic hurricane season is over until June 2027. Winter storms in Texas and Arkansas are a smaller risk to the grid.

**Company risk.** This report found no announced split, merger or spin-off, and no sign of a delisting risk. The notes to the 10-Q, with their legal and regulatory cases, were not read.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`.

- **Pairs within the registered utilities.** Over each 12 months, scale the total-return series of `ETR`, `AEP`, `DUK`, `EXC`, `NEE` and `SO` to start at 1, and pick the pairs with the smallest sum of squared differences. In the next 6 months, open a position when a pair's spread moves more than two standard deviations from its formation mean. Go long the cheaper and short the dearer, and close it when the spread crosses zero. Source: [Pairs trading](../literature/pairs-trading.md) and [Simple pairs trading](../literature/simple-pairs-trading.md), where utilities made most of the top pairs. Six stocks give 15 pairs, far fewer than the papers had. Refuted if the net return a year does not beat bills after costs and borrow fees, or if it fails StepM. `data_through: 2026-12-08`.
- **Utilities' rate sensitivity, hedged.** Each month, estimate the beta of each of the six registered utilities to `AGG` over the last 252 days. Hold the six long in equal shares, and short `AGG` at their average beta. Then the book has little net exposure to rates. Compare it with the unhedged basket. The test asks whether the utilities' excess return over the market survives once their bond-like part is removed. Source: Sweeney and Warga (1986, #2366), and the beta of 0.52 to `AGG` in section 4. Refuted if the hedged book's Sharpe ratio is not above the unhedged basket's, or not above zero after costs. `data_through: 2026-12-08`.
- **Drift after utilities' results.** On each results date in `sec-edgar` for the six registered utilities, take the sign of the stock's excess return over SPY on the results session. Hold the stock in that direction for the next 21 sessions, in equal shares, and bills otherwise. Regulated earnings are guided closely, so a surprise in the results may carry news about rate decisions or demand that the market prices slowly. Source: [Post-earnings drift](../literature/post-earnings-drift.md). Our `sec-edgar` copy has Entergy's dates only from mid-2025 (section 3), so the test needs earlier dates first. Refuted if the mean excess return over SPY in the 21 sessions is not positive after costs. `data_through: 2026-12-08`.
