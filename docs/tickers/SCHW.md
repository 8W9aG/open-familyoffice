---
ticker: SCHW
written: 2026-12-11T13:33:21Z
quarter: 2026Q4
data_through: 2026-12-10
driver: ""
summary: >-
  The stock of Charles Schwab, a broker and bank whose largest revenue is the interest it
  earns on its clients' cash. Our copy has daily bars from 1987, filings text from 2001 and
  insiders' trades from 2006, but two faults matter: the store times each results release a
  session late (#2696), and it holds a later vintage of net income at a thousandth of its
  value (#2695). The stock joined the S&P 100 in March 2022, so the strategies that hold it
  can hold it only from then.
sources:
  - "Registry dataset yahoo-finance, series SCHW (daily bars, 1987-09-22 to 2026-12-10)"
  - "Registry dataset sec-text, the 10-K for 2025 of CIK 316709, accepted 2026-02-25 (accession 0000316709-26-000009): Executive Officers of the Registrant"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2026-09-30 of CIK 316709, accepted 2026-11-06 (accession 0000316709-26-000038)"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2023-03-31 of CIK 316709, accepted in May 2023"
  - "Registry dataset sec-text, the 10-K for 2023 of CIK 316709, accepted 2024-02-23"
  - "Registry dataset sec-edgar, series 316709 (8-K Item 2.02, 2021-10-15 to 2026-10-15)"
  - "Registry dataset sec-insiders, series 316709 (Form 4 daily sums, 2006-01-05 to 2026-12-01)"
  - "Registry dataset sec-xbrl, series 316709.* (shares_outstanding, equity, assets, preferred_stock, net_income, eps_diluted_q)"
  - "Registry dataset index-history, series sp100.SCHW"
  - "Registry dataset gdelt, series SCHW@hourly and _all@hourly"
  - "Lakonishok, J., & Lee, I. (2001). Are insider trades informative? Review of Financial Studies, 14(1), 79-111."
  - "Cohen, L., Malloy, C., & Pomorski, L. (2012). Decoding inside information. Journal of Finance, 67(3), 1009-1043."
  - "Ikenberry, D., Lakonishok, J., & Vermaelen, T. (1995). Market underreaction to open market share repurchases. Journal of Financial Economics, 39(2-3), 181-208."
---

## 1. What it is

`SCHW` is the common stock of The Charles Schwab Corporation (CSC), a holding company for a broker-dealer, Charles Schwab & Co. (CS&Co), and for banks. It trades on the NYSE (`registry/tickers/SCHW.yaml`). The cover of the 10-Q for the quarter to 2026-09-30 gives 1,726,007,705 shares outstanding on 2026-10-30. At the close of $92.46 on 2026-12-10, that count is worth about $160 billion. `index-history` shows `SCHW` in the S&P 100 from 2022-03-19, and not on the index's first page of 2008-12-02.

**Business.** All facts in this part come from the 10-Q for the quarter to 2026-09-30, unless the text names another source.

- Client assets were $13.33 trillion on 2026-09-30, 12% more than at the end of 2025. Core net new assets were $190.4 billion in the quarter, and 1.2 million new brokerage accounts opened.
- Total net revenues were $7.2 billion in the quarter, 17% more than a year before. Of these, net interest revenue was $3.5 billion (about half), asset management and administration fees $1.9 billion, and trading revenue $1.2 billion. Trading revenue rose with order flow revenue.
- Net income was $2.9 billion. Diluted EPS was $1.62, and adjusted diluted EPS $1.69, each 29% more than a year before.
- So Schwab earns most from the spread between what its assets yield and what it pays on its clients' cash. The rest comes from fees on client assets and from trading. The 10-Q says that the company sets the rate on some client cash. It expects to move that rate by "some fraction" of a move in short-term rates.
- Schwab bought Forge Global Holdings, a private-market trading platform, on 2026-03-02 for $636 million. In May 2026 it began to offer spot trading in bitcoin and ether to retail clients.
- `sec-xbrl` gives total assets of $520.7 billion and stockholders' equity of $51.4 billion on 2026-09-30, of which $6.2 billion is preferred stock.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 9.14 million shares, or about $868 million (`yahoo-finance`). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $92.46 a share, that is about 0.54 basis points. The registry gives `SCHW` a quoted spread of 4.79 bp from 2013, from the SEC's market data (`registry/tickers/SCHW.yaml`). That is wider than `MCD`'s 1.36 bp.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE) (`open_familyoffice/withholding/`). The 10-Q says that the company raised its quarterly dividend by 19% to $0.32 a share in the first quarter of 2026. That is $1.28 a year, about 1.4% at $92.46.

## 2. Who runs it

Each role, date and earlier job below comes from the 10-K for 2025, accepted on 2026-02-25. Its table is "Executive Officers of the Registrant". The 10-K for 2024, accepted on 2025-02-26, gives the same officers less Dennis Howard. Our copy of `sec-edgar` has no 8-K Item 5.02 events for Schwab. This report read no proxy statement, so it gives no pay.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| President and chief executive | Richard A. (Rick) Wurster | January 2025 | Promoted. President from 2021 |
| Managing director and chief financial officer | Michael D. Verdeschi | October 2024 | Hired from outside in May 2024 as deputy chief financial officer |
| Co-chair of the board | Charles R. Schwab | 2022 as co-chair | The founder. Chair from 1986 to 2022 |
| Co-chair of the board | Walter W. (Walt) Bettinger II | 2022 as co-chair | Joined in 1995, when Schwab bought his firm. Chief executive from 2008 to December 2024 |

**Rick Wurster** (52 in the 10-K) joined Schwab in 2016. He was chief executive of the subsidiaries ThomasPartners and Windhaven Investment Management from 2016 to 2018. He then ran Charles Schwab Investment Advisory (2018 to 2021) and Charles Schwab Investment Management (2019 to 2021). In 2021 he was head of Schwab Asset Management Services. He became president in 2021, and chief executive and a director in January 2025. Before Schwab he worked at Wellington Management and at McKinsey & Company, where he was a leader of the asset management practice. The 10-K names no departure under pressure, restatement or enforcement action in his record. This report read no other source on him.

**Michael Verdeschi** (57) spent more than 30 years at Citigroup. He was its Treasurer from 2017 to October 2023, and also its chief investment officer and head of rates portfolio management. He joined Schwab in May 2024 as deputy chief financial officer, and became chief financial officer in October 2024. A Treasurer manages a bank's funding and interest rate risk, which at Schwab drive half of the revenue (section 1). This report read no source on how Citigroup's treasury did under him.

**Charles Schwab** (88) has been a director since the company's incorporation in 1986. He was chair from 1986 to 2022 and chief executive from 1986 to 1997. He was co-chief executive from 1998 to 2003, and chief executive again from 2004 to 2008.

**Walt Bettinger** (65) founded The Hampton Company in 1983. Schwab bought it in 1995. He ran retirement plan services, corporate services and the individual investor business from 2000 to 2007. He was president from 2007 to 2021, and chief executive from 2008 to December 2024. So he led the company through the stock's falls of 2008, 2020, 2023 and 2024 (section 4). A history written today knows how each of these jobs ended (*Hindsight caution*).

**Other officers** in the 10-K:

- Jonathan Beatty, head of advisor services.
- Jonathan Craig, head of investor services.
- Dennis Howard, chief technology, operations and data officer from January 2026. Before that he was chief information officer, and before Schwab he worked 12 years at Visa.
- Peter Morgan III, general counsel.
- Nigel Murtagh, chief risk officer from 2012.
- Paul Woolway, chief banking officer.

 All but Verdeschi joined Schwab in 2016 or before.

**Insiders' trades.** Our copy of `sec-insiders` holds daily sums of Form 4 filings, not names. So this report can't say which person bought or sold. The sums from 2006 to 2026-12-01:

- Insiders sold every year. They sold $353.6 million of shares in 2026 to 2026-12-01, the most since $515.6 million in 2021. In the quarter from 2026-10-01 they sold 371,975 shares for $33.7 million, in 12 filings, 3 of them under a Rule 10b5-1 plan. The largest day was 2026-10-29: $18.1 million, in one filing by an officer who is also a director, not under a plan.
- They bought on the open market only in short clusters, and each came after a fall of the stock:
  - 2022-04-25 to 2022-04-29: $9.5 million.
  - 2023-03-14 to 2023-03-29: $8.2 million. The first filing came the day after the stock lost about a third in three sessions.
  - 2024-07-19: $2.3 million, three days after the results day of −10.18%.
  - 2026-05-28: $1.8 million, in filings by five directors and one officer, on the day of the year's lowest close.
- A cluster of buying is a description here, not an edge. Section 8 gives the idea with its test.

## 3. The data

The price source is `yahoo-finance`, symbol `SCHW`: 9,880 daily bars from 1987-09-22 to 2026-12-10. Five more datasets cover the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, adjusted for splits and dividends | No quotes. Early prices are tiny after the split adjustments (a close of $0.14 in 1987) |
| `sec-edgar` | Earnings releases (8-K Item 2.02) | 21 events, from 2021-10-15 to 2026-10-15. Each is a session late (below) |
| `sec-xbrl` | Fundamentals as filed, with each restatement | Net income has a false later vintage (below) |
| `sec-text` | The text of 105 10-K and 10-Q filings, from 2001 to 2026-11-06 | No 8-K or proxy text |
| `sec-insiders` | Daily sums of insiders' Form 4 trades | No names, so no person's history |
| `index-history` | S&P 100 membership | Member from 2022-03-19 |

- **Results are timed a session late (#2696).** Every Item 2.02 8-K in our copy was accepted between 20:16 and 21:21 UTC, after the close. So `8-K 2.02 close` is always the next session. But the price moved on the filing day: −10.18% on 2024-07-16, +12.57% on 2023-07-18, −7.63% on 2026-04-16. The next sessions moved much less. So the press release probably came before or during the filing day's session. This report read no release, so it can't give its time. So a rule that reads `8-K 2.02 close` itself is a session late for `SCHW`. The post-earnings rules mostly don't depend on it: they wait for the quarter's EPS, which comes with the 10-Q weeks later. An earlier close changes 1 of 17 surprise bars ([release-lag](../analyses/release-lag.md)).
- **Net income has a false later vintage (#2695).** For each year from 2022 to 2025, `sec-xbrl` holds the 10-K's value and then a second value filed on 2026-04-07. The second value is one-thousandth of the first: $8,852,000 in place of $8,852,000,000 for 2025. `Store.as_of` reads the later value as a restatement. So from 2026-04-07, a rule that reads `net_income` sees Schwab's profit as $8.85 million. A scan of the 173 `net_income` series in the local store found this fault for Schwab only.
- **Gaps:** none longer than 7 days. The longest is from 2001-09-10 to 2001-09-17.
- **Splits and dividends:** the store's adjusted close carries them. This report did not check the split factors against the company's records.
- **Fundamentals for a bank.** Schwab has no cost of goods, and its revenue is net of interest expense. So ratios built for industrial firms (gross profitability, accruals, the F-score, a Graham test of current assets) read a bank's balance sheet. Their results for `SCHW` mean less than for other members.
- **News:** `gdelt` counts an article when an organisation in it, cleaned, equals `charles schwab` (the registry name less its legal suffix). The same words name the founder, so some matches may be about the person. The series starts in 2023Q1.
- **Survivorship:** `SCHW` is in the registry because it is an S&P 100 member.

**What our copy cannot show, and better sources:**

- **The time of each results release** (the company's press releases, free, medium): with it, `8-K 2.02 close` is the right session. `alpha-vantage-earnings` already gives a day and a session for each report ([release-lag](../analyses/release-lag.md), #2696).
- **Monthly activity reports** (the company's releases, free, medium): Schwab's client assets, new accounts and client cash move each month. Our copy has them only each quarter, from the 10-Q.
- **Client cash balances and the rates paid on them** (the 10-Q's tables, free, high): the main input of net interest revenue. `sec-text` holds the text but not the tables of numbers.
- **Names on Form 4** (`sec-insiders`' source files, free, medium): to give each officer's trades. Names also separate routine from opportunistic sellers (Cohen, Malloy and Pomorski 2012, #911).
- **Analysts' consensus** (paid, medium): the project's earnings surprise is a proxy from past earnings.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py SCHW` through 2026-12-10. They describe the past and test nothing.

- **Return and risk:** the stock returned 16.40% a year, at a volatility of 43.75%. Its Sharpe ratio over bills was 0.49 ± 0.16.
- **Largest loss:** 86.79%, from 1999-04-13 to 2003-03-11. It recovered in 5,048 days, about 14 years.
- **Shape:** the skew is 0.58 and the kurtosis 8.89, against 3 for a normal distribution. The tail exponents are 2.96 ± 0.13 for losses and 2.77 ± 0.12 for gains, so both tails are heavy.
- **Autocorrelation:** returns show almost none at lags 1, 5 and 21 (−0.013, −0.017 and −0.016, standard error 0.010). Absolute returns show much (0.254, 0.183 and 0.138), so volatility clusters.
- **Calendar:** Wednesday has the highest daily mean (+0.167% ± 0.062%) and Monday the lowest (−0.035% ± 0.065%). November and December have the highest monthly means (+0.201%), and August the lowest (−0.056% ± 0.080%). These are the extremes of 17 means, so some large values are expected by chance.
- **Market conditions:** in condition 1 (calm) the daily mean is +0.167% ± 0.042%, with a standard deviation of 2.25%. In condition 3 it is +0.067% ± 0.105%, with a standard deviation of 3.58%.
- **Benchmarks:** the correlation with SPY is 0.616, with a beta of 1.45 ± 0.04. So `SCHW` is a high-beta stock. With AGG the correlation is −0.153 and the beta −1.06 ± 0.21: the stock falls when bond prices rise, that is, when yields fall. With GLD it is −0.069, and with BTC-USD 0.117.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best days of the series. "Not checked" means that this report read no source for that day. SPY has no data before 1993.

| Date | SCHW | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2000-04-14 | −17.35% | −5.72% | Not checked. The market fell too |
| 2008-12-01 | −15.17% | −8.86% | Not checked. The market fell too |
| 2009-01-29 | −14.60% | −3.25% | Not checked |
| 2001-09-17 | −14.44% | −5.22% | The first bar after the gap from 2001-09-10 (section 3). The market fell too |
| 1995-12-18 | −13.38% | −1.92% | Not checked |
| 1987-10-22 | −13.33% | no data | Not checked |
| 1987-10-29 | −13.33% | no data | Not checked |
| 2023-03-09 | −12.77% | −1.85% | The first of three falls (below) |
| 1987-10-26 | −12.50% | no data | Not checked |
| 2020-03-12 | −12.33% | −9.57% | Not checked. The market fell too |
| 2001-01-03 | +26.14% | +4.80% | Not checked. The market rose too |
| 1999-12-29 | +22.40% | +0.43% | Not checked |
| 1987-10-30 | +21.15% | no data | Not checked |
| 2008-09-30 | +19.65% | +4.14% | Not checked. The market rose too |
| 2020-03-13 | +19.13% | +8.55% | Not checked. The market rose too |
| 2000-06-02 | +17.54% | +1.74% | Not checked |
| 2000-09-22 | +16.67% | +1.82% | Not checked |
| 2000-03-10 | +16.48% | −0.53% | Not checked |
| 1998-12-21 | +16.48% | +1.40% | Not checked |
| 1999-11-12 | +16.07% | +0.90% | Not checked |

Most of the largest moves come from 1987 to 2001. Since 2021, results days matter more (section 3): −9.44% on 2022-04-18, +12.57% on 2023-07-18, −10.18% on 2024-07-16 and −7.63% on 2026-04-16.

**March 2023.** The stock fell 12.77% on 2023-03-09, 11.69% on 2023-03-10 and 11.57% on 2023-03-13, from $76.20 to $51.91, while SPY fell much less. Schwab's 10-K for 2023 names "the recent bank failures" as a cause of higher FDIC costs. Its 10-Q for the quarter to 2023-03-31 says that it suspended share repurchases in that quarter. It also says that clients had moved cash to higher-yielding products from the second quarter of 2022, so interest-earning assets fell. Insiders bought from 2023-03-14 (section 2). `gdelt`'s sadness score for 2023Q1, 10.31 words per 1,000, is the highest of its 16 quarters.

**2026.** The stock closed at $99.91 on 2025-12-31 and at $92.46 on 2026-12-10, a total return of −6.2%, after +36.6% in 2025. Its high close of the year was $113.65 on 2026-08-24, and its low $85.35 on 2026-05-28. Its largest falls of the year were −7.42% on 2026-02-10, −7.63% on 2026-04-16 and −6.11% on 2026-09-22. The 8-K for the first quarter came on 2026-04-16. This report read no source for 2026-02-10 or 2026-09-22.

## 5. What drives it

1. **Short-term interest rates and client cash.** Net interest revenue is about half of revenue (section 1). Schwab earns the spread between its assets and the rates it pays on client cash. It moves those rates by "some fraction" of a move in short-term rates (the 10-Q of 2026-11-06). When rates rise fast, clients move cash to higher-yielding products, as in 2022 and 2023 (the 10-Q for 2023Q1). Then the spread can shrink.
2. **Bond prices and capital.** The negative beta to AGG (section 4) fits a firm with a large book of securities. The 10-Q of 2026-11-06 says that the company's equity grew as losses on securities moved from available for sale to held to maturity amortised. The 10-Q for 2023Q1 says that buybacks stopped in light of expected rules on capital that could count such losses.
3. **Client assets and the market.** Asset management and administration fees are a share of client assets, which rise with the market and with net new assets. The beta to SPY is 1.45.
4. **Trading activity.** Trading revenue rose with order flow revenue in 2026 (the 10-Q).
5. **Cash returned to holders.** The company bought back $3.9 billion of stock in the first nine months of 2026, $500 million of it in the third quarter (the 10-Q). `sec-xbrl` shares outstanding fell from 1,739,135,507 on 2026-04-30 to 1,726,007,705 on 2026-10-30.
6. **Litigation.** A class action of 2022 says that the acquisition of TD Ameritrade made the market for retail order execution less competitive. On 2025-11-24 the court approved a settlement with non-monetary undertakings and immaterial fees. Objectors appealed to the Fifth Circuit (the 10-Q of 2026-11-06, Note 11).

**Literature.** Reviews that the project has:

- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it. For `SCHW`, the store's release time is a session late (#2696).
- [Event studies](../literature/event-studies.md): the method for a price response around an event. It needs the event's time, which section 3 shows is wrong for `SCHW`.
- [Betting against beta](../literature/betting-against-beta.md): high-beta stocks have earned less than the CAPM predicts. `SCHW`'s beta is 1.45.
- [In search of attention](../literature/in-search-of-attention.md): attention moves prices for a short time. `sp100-attention` reads it for `SCHW`.
- [Lazy prices](../literature/lazy-prices.md): firms whose 10-K text changes earn less. `sec-text` holds the measures for Schwab's 105 filings.

Papers with open issues and no review yet:

- **#910:** Lakonishok and Lee (2001) study whether insiders' trades predict returns.
- **#911:** Cohen, Malloy and Pomorski (2012) separate routine from opportunistic insiders.
- **#1368:** Ikenberry, Lakonishok and Vermaelen (1995) study returns after companies announce share repurchases.

## 6. What the project knows

35 strategies have `SCHW` in their universe. None trades it alone, so no verdict below is about `SCHW` itself. Each holds S&P 100 members as known at the time, and `SCHW` is a member only from 2022-03-19. So a strategy that starts earlier holds `SCHW` for less than five of its years. The table gives the net results in `backtests/`, against equal weights in the same universe (1/N) where the record has them.

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009 | 22.0% | 0.98 | 0.73 | paper trade |
| `pead-sp100-sue` | 2011 | 15.6% | 0.78 | 0.78 | candidate |
| `gross-profitability-sp100` | 2010 | 13.4% | 0.73 | 0.69 | candidate |
| `sp100-attention` | 2016 | 16.0% | 0.72 | 0.68 | candidate |
| `asset-growth-sp100` | 2010 | 13.3% | 0.64 | 0.69 | candidate |
| `insider-open-market-buyers` | 2008 | 12.8% | 0.63 | 0.75 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.5% | 0.59 | 0.73 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.7% | 0.46 | 0.67 | candidate |
| `graham-defensive-eight` | 2016 | 16.8% | 0.71 | 0.65 | **rejected** |
| `graham-defensive-count` | 2016 | 14.8% | 0.66 | 0.65 | **rejected** |
| `emotion-disgust-jump-21d` | 2023 | 13.0% | 0.62 | none | **rejected** |
| `graham-record-yield-momentum` | 2016 | 10.7% | 0.53 | 0.65 | **rejected** |
| `emotion-sadness-jump-21d` | 2023 | 11.5% | 0.51 | none | **rejected** |
| `emotion-surprise-jump-21d` | 2023 | 10.9% | 0.48 | none | **rejected** |
| `insider-net-buyers` | 2008 | 8.9% | 0.41 | 0.75 | **rejected** |
| `har-news-vol-managed-open` | 2024 | 8.2% | 0.41 | none | **rejected** |
| `har-vol-managed-open` | 2024 | 8.1% | 0.40 | none | **rejected** |
| `emotion-fear-jump-21d` | 2023 | 9.6% | 0.39 | none | **rejected** |
| `emotion-anger-jump-5d` | 2023 | 9.1% | 0.35 | none | **rejected** |
| `emotion-sadness-jump-5d` | 2023 | 9.1% | 0.35 | none | **rejected** |
| `emotion-anger-jump-21d` | 2023 | 8.0% | 0.29 | none | **rejected** |
| `emotion-disgust-jump-5d` | 2023 | 7.1% | 0.23 | none | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.18 | 0.75 | **rejected** |
| `pead-sp100-next-announcement` | 2011 | 1.6% | 0.11 | 0.77 | **rejected** |
| `emotion-fear-jump-5d` | 2023 | 4.8% | 0.09 | none | **rejected** |
| `emotion-surprise-jump-5d` | 2023 | 4.7% | 0.08 | none | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.04 | 0.65 | **rejected** |
| `lazy-prices-sp100` | 2009 | 0.3% | −0.22 | 0.74 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.7% | −0.32 | none | **rejected** |
| `emotion-anticipation-jump-21d` | 2023 | −18.1% | −1.67 | none | **rejected** |
| `emotion-joy-jump-21d` | 2023 | −18.5% | −1.70 | none | **rejected** |
| `emotion-anticipation-jump-5d` | 2023 | −25.3% | −2.14 | none | **rejected** |
| `emotion-joy-jump-5d` | 2023 | −25.2% | −2.20 | none | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | none | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.3% | −3.54 | none | **rejected** |

- **Rules that read net income** (`accruals-sp100`, the Piotroski strategies) read a false value for `SCHW` from 2026-04-07 (#2695). The records do not show how each rule ranked `SCHW` then.
- **The results-day rules** (`pead-sp100-sue`, `pead-sp100-next-announcement`) take a surprise at the later of `8-K 2.02 close` and the filing of its EPS. The first is a session late for `SCHW`, but the second decides all 16 of its surprise bars ([release-lag](../analyses/release-lag.md), #2696).
- **The emotion and HAR strategies** read `gdelt`, which matches `SCHW` by the name `charles schwab` (section 3).

**Portfolios.** Two hold one of these strategies: `equities-quarterly-invvol` holds `graham-defensive`, and `equities-daily-four-rules-hrp` holds `pead-sp100-sue`. Neither has a record in `backtests/` under its own name.

**Earlier draws.** No earlier draw names `SCHW`. `draw-1211132816`, this one, is its first research draw. No other broker or bank has a report.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-10. In unattended mode, this report read only the project's datasets, so it gives the events that they hold. The returns come from `scripts/ticker_news.py`, against SPY.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-15 | Results for the quarter to 2026-09-30 (8-K Item 2.02, accepted 20:18 UTC) | The 8-K came after the close. The release probably came before the session (section 3, #2696) | −2.73% | −3.01% |
| 2026-10-16 | The session that `8-K 2.02 close` gives for the same results | After the 8-K | −2.34% | −1.23% |
| 2026-11-04 | No event in our data | — | +4.58% | +2.93% |
| 2026-11-09 | The 10-Q for the quarter (accepted 2026-11-06, 21:22 UTC) | After the close on a Friday, so the next session | +1.36% | −1.01% |
| 2026-12-08 | No event in our data | — | +3.26% | +2.81% |

- **The results** (from the 10-Q): net revenues were $7.2 billion (+17%) and diluted EPS $1.62 (+29%). Client assets were $13.33 trillion, and core net new assets $190.4 billion. Buybacks were $500 million in the quarter, after $3.4 billion in the first half. The stock lost 5.0% over the two sessions of the table, and SPY about 0.8%.
- **Insiders** sold $33.7 million of shares in the quarter and bought none (section 2). The largest sale, $18.1 million, was filed for 2026-10-29.
- **The stock** closed at $97.74 on 2026-09-30, and at $92.46 on 2026-12-10, a loss of 5.1% with dividends. Its lowest close of the quarter was $88.05 on 2026-10-30.

**News and emotions.** `gdelt` gives 1,113 mentions in 68 days of 2026Q4, to 2026-12-07. Its share is 1.7 per 10,000 articles. That is close to 2026Q3 (1.6) and below 2023Q2 (3.4), the highest of its 16 quarters. Sadness is 10.21 words per 1,000, the highest since 2023Q1 (10.31), against 7.46 to 9.83 in the quarters between. Anger (3.18) and fear (3.56) are within their earlier range. The busiest days were 2026-11-18 (96 mentions), 2026-11-05 (50), 2026-10-01 (35), 2026-10-15 (33) and 2026-11-28 (30). Only 2026-10-15 matches an event in our data, the results day. The counts are thin, about 16 a day, and the name match also counts articles about the founder (section 3).

### Ahead

Known events from 2026-12-11 to the end of 2027Q1 (2027-03-31):

- **Results for the quarter to December 2026:** this report found no announced date. In our copy of `sec-edgar`, the results for the December quarter came on 2024-01-17, 2025-01-21 and 2026-01-21. So they may come in the second half of January 2027. Their session is probably the day of the 8-K, not the next one (#2696).
- **The 10-K for 2026:** the last three came on 2024-02-23, 2025-02-26 and 2026-02-25.
- **Dividends:** the quarterly dividend is $0.32 (the 10-Q). This report found no declared date for the next one.
- **Litigation:** the appeal of the settlement of the TD Ameritrade class action is before the Fifth Circuit (section 5).
- **Data:** #2695 may change the inputs of the strategies in section 6 for `SCHW`, and so their records. #2696 kept the SEC's clock, so it changes none.

**Company risk.** This report found no announced split, merger or spin-off in our data, and no sign of a delisting risk.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`.

- **Buy the S&P 100 members where insiders buy after a fall.** At each day, find the members whose stock lost more than 15% over the last 20 sessions. Of these, keep the members whose `sec-insiders` series has at least three filings with open-market buys in the next 10 sessions. Hold each in equal shares for six months. Insiders who buy against a fall know the firm's state better than the market, and the market is slow to believe them. `SCHW` shows four clusters of buying after falls (2022, 2023, 2024 and 2026, section 2). Source: Lakonishok and Lee (2001, #910), with Cohen, Malloy and Pomorski (2012, #911) on why trades out of routine carry more news. It is a trial in the family of `insider-open-market-buyers`. Refuted if the net excess return over 1/N in the S&P 100 is not positive after costs, or if the DSR is under 0.95. `data_through: 2026-12-10`.
- **Done: the results-day rules with the release's time.** This report proposed to rerun `pead-sp100-sue` with an earlier session for Schwab's results. #2696 did so for the three late filers of the S&P 100 universe. No period's return changed, because the rule waits for the EPS in the 10-Q ([release-lag](../analyses/release-lag.md)). It is not a new trial.
- **Hold the S&P 100 members whose share count fell most.** Each quarter, rank members by the change in `sec-xbrl` shares outstanding over four quarters, as known then. Hold the fifth whose count fell most, in equal shares, for a quarter. Schwab stopped buying back in 2023 and started again, and its count fell in 2026 (section 5). Source: Ikenberry, Lakonishok and Vermaelen (1995, #1368). Refuted if the net Sharpe ratio does not beat 1/N in the S&P 100, or if the DSR is under 0.95. `data_through: 2026-12-10`.
