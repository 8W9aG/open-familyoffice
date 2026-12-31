---
ticker: ESSA
written: 2026-12-31T12:45:00Z
quarter: 2026Q4
data_through: 2025-07-24
driver: ""
summary: >-
  ESSA Bancorp owned a savings bank in Stroudsburg, Pennsylvania. CNB Financial took it over on
  2025-07-23 and paid with its own shares, so nobody can trade this ticker now. The stock beat
  other small banks in the crisis of 2008 and trailed them for the ten years after it, and the
  takeover paid less than the bank's book value.
sources:
  - https://data.sec.gov/submissions/CIK0001382230.json
  - https://data.sec.gov/api/xbrl/companyfacts/CIK0001382230.json
  - https://www.sec.gov/Archives/edgar/data/1382230/000119312507024214/ds1a.htm
  - https://www.sec.gov/Archives/edgar/data/1382230/000119312507269304/d10k.htm
  - https://www.sec.gov/Archives/edgar/data/1382230/000119312508252801/d10k.htm
  - https://www.sec.gov/Archives/edgar/data/1382230/000119312512503174/d421885d10k.htm
  - https://www.sec.gov/Archives/edgar/data/1382230/000156459018030936/essa-10k_20180930.htm
  - https://www.sec.gov/Archives/edgar/data/1382230/000156459020056993/essa-10k_20200930.htm
  - https://www.sec.gov/Archives/edgar/data/1382230/000095017023070332/essa-20230930.htm
  - https://www.sec.gov/Archives/edgar/data/1382230/000095017024136130/essa-20240930.htm
  - https://www.sec.gov/Archives/edgar/data/1382230/000095017025067969/essa-20250331.htm
  - https://www.sec.gov/Archives/edgar/data/736772/000073677226000031/ccne-20251231.htm
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=1382230&type=4
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - "Dataset yahoo-finance, symbol CCNE (CNB Financial's daily closes; the registry has no ticker for it)"
---

## 1. What it is

`ESSA` was the common stock of **ESSA Bancorp, Inc.** (SEC CIK 1382230). The company owned ESSA Bank & Trust, a savings bank in Stroudsburg, Pennsylvania. The SEC classes it under savings institutions (SIC 6036). It traded on the Nasdaq in US dollars.

**It cannot be traded now.** CNB Financial Corporation (Nasdaq: CCNE) completed its takeover on 2025-07-23. The registry keeps `ESSA` so that a test on small banks can hold the ones that left the market.

- **The bank.** It was organized in 1916. At the end of September 2024 it had 21 offices in eastern Pennsylvania, and it closed one the next day. It held about 29% of the deposits in Monroe County, more than any other bank (10-K, 2024-12-13).
- **How it came to the market.** It was a mutual savings bank, with no shareholders, until April 2007. Then the new holding company sold 15,870,000 shares at $10.00 and gave 1,110,900 more to its own charitable foundation (10-K, 2007-12-20). The first close was $11.78.
- **How it grew.** It bought First Star Bancorp on 2012-07-31 for $24.6 million, half of it in cash (10-K, 2012-12-14).
- **How it changed.** Home loans were once its main business. By September 2024, commercial property was 50.3% of its loans, and homes for one to four families were 41.0%. In September 2018, commercial property was 31.6%.

| Item, at the end of September | 2008 | 2012 | 2016 | 2020 | 2022 | 2023 | 2024 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Total assets, USD million | 993.5 | 1,418.8 | 1,772.5 | 1,893.5 | 1,861.8 | 2,293.2 | 2,187.7 |
| Equity, USD million | 200.1 | 175.4 | 176.3 | 191.4 | 212.3 | 219.7 | 230.4 |
| Net income in the year, USD million | 6.1 | 0.2 | 7.7 | 14.4 | 20.1 | 18.6 | 17.0 |
| Diluted earnings a share, USD | 0.38 | 0.02 | 0.73 | 1.39 | 2.06 | 1.91 | 1.78 |

The table comes from the company's XBRL facts, and the figures for 2008 from its 10-K of 2008-12-12. The company's year ends on 30 September.

**The takeover.** Each share became 0.8547 of a CNB share. CNB closed at $24.23 on 2025-07-23, so that was worth $20.71. The whole price was about $202.6 million (CNB's 10-K, 2026-03-11).

- **It was below book value.** Equity was $236.5 million on 2025-03-31, or $23.29 for each of the 10,154,664 shares. So holders received about 0.89 times book value. Without the goodwill of $13.8 million, it was about 0.94 times.
- **Payouts.** The company paid a dividend each quarter from June 2008. It rose from $0.04 to $0.15 a share.
- **Liquidity.** The median value traded was about $250,000 a day in the last 252 bars, or about 12,900 shares.
- **Costs.** `registry/tickers/ESSA.yaml` gives a quoted spread of 91.52 basis points from 2013, from the SEC's market data. That is large: about four months of the last dividends. Before 2013 the harness estimates a spread from daily highs, lows and closes ([Abdi and Ranaldo](../literature/abdi-ranaldo-chl-spread.md)).
- **Tax.** `open_familyoffice/costs/tax.py` treats the shares as an ordinary US stock. The US rules tax a gain held for 365 days or less as income. The UK rules tax net gains above GBP 3,000 a year at the gains rate. The Australian rules halve a gain held for at least 12 months. The New Zealand rules tax every gain as income. This report did not check how each country taxes the swap into CNB shares.

## 2. Who runs it

Nobody runs `ESSA` now. These people ran it at the end. The biographies come from the amended S-1 of 2007-02-08, the titles from the signatures on the 10-Ks, and the trades from the Form 4 filings. This run read no proxy statement and no text of an 8-K. So it gives no pay, and it did not check for lawsuits or enforcement.

- **Gary S. Olson, president and chief executive.** Olson joined the bank in 1977 and was promoted to the job in 2000, so Olson led it for its whole life on the market. Olson sold about 148,000 shares from June 2009 to March 2020, at an average of $14.38. The filings show no purchase on the market. Olson held 74,079 shares directly when the deal closed, and more through other accounts. Olson is now a director of CNB.
- **Allan A. Muto, chief financial officer.** Muto took the job in January 2006, after five years as the bank's chief operating officer. Before that, Muto was chief financial officer of Pioneer American Bank in Carbondale, Pennsylvania. Muto sold about 45,000 shares from November 2016 to May 2018, at an average of $14.69. The filings show no purchase on the market.
- **Robert C. Selig, Jr., chairman.** Selig became president of a construction company in 1972, and was a director at the listing. Selig signed as chairman from the 10-K of December 2020, and William A. Viechnicki did in December 2018. Selig bought 17,000 shares from 2008 to 2023 and sold none. Selig is now a director of CNB.
- **Peter A. Gray, chief operating officer.** Gray bought 12,150 shares from 2017 to 2023, at an average of $14.98, and sold none.

**Insiders bought after the bank failures of 2023.** From 2023-08-15 to 2023-09-13, Selig and Gray bought 13,000 shares at an average of $16.19. From 2017 to 2018, insiders sold about 274,000 shares at an average of $15.33. We found no trade on the market in 2025, so nobody reported one while the deal was pending.

**One date in the filings is wrong.** A Form 4 of 2023-08-25 says that Selig bought 750 shares on 2022-08-24, at about $16.00. The stock traded at $19.10 or more on that day. It traded from $15.92 to $16.42 on 2023-08-24, so the year is wrong. `sec-insiders` dates a trade by its filing, so this does not harm it.

**Hindsight.** This account knows how the price moved after each trade. It describes these people, and shows no edge.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `alpha-vantage-prices` | 4,606 daily bars from 2007-04-04 | No terms of the takeover |
| `sec-edgar` | The times and items of filings | No text of an 8-K |
| `sec-xbrl` | The accounts | Two false share counts, below |
| `sec-insiders` | Form 4 trades | Not in the ticker's registry file |
| `gdelt` | Nothing | No mention of the ticker |

- **The last bar is stale.** The last session with trades was 2025-07-23. The bar of 2025-07-24 copies its close of $20.61, with no volume. A holder received CNB shares worth $20.71, which is 0.5% more. The series does not say so.
- **Two false share counts.** `sec-xbrl` gives 18,133,095 shares for the covers of 2024-12-11 and 2025-01-24. That is the number ever issued. The cover of the 10-K says that 10,154,664 were outstanding. So a market value from this field is 79% too large, from December 2024 to the 10-Q of February 2025. No strategy reads this field for `ESSA`. I added the case to #4455.
- **Closes from few trades.** One more day has no volume, 2008-03-05. The price did not move on 4.0% of days.
- **The first day may be missing.** The 10-K of 2008-12-12 says that trading began on 2007-04-03, and our first bar is 2007-04-04. Of the six quarters to September 2008, its highs and lows match ours in four. The other two differ in one figure each, by up to $0.64.
- **Dividends.** The adjusted close holds 69 payouts, from 2008-06-12 to 2025-06-16. The start agrees with the 10-K of 2008-12-12, which says that dividends began in the third quarter of fiscal 2008.
- **What our copy cannot show:** quotes, the prices at which the closing trades were made, and what analysts expected. `alpha-vantage-earnings` has nothing for the delisted banks that the project asked for (`registry/strategies/pead-small-banks-sue.md`).

**Survivorship:** `ESSA` is here because the basket `small-banks` includes banks that were delisted. The basket still lacks the banks that left before 2014.

Better sources to consider:

| Dataset | Provider | Access | What it adds | Impact |
| --- | --- | --- | --- | --- |
| Text of 8-Ks and proxy statements | SEC EDGAR | free | Deal terms, votes, pay | high |
| Delisting returns | CRSP | paid | What each holder received at the end | high |
| Bank call reports | FFIEC | free | Deposits and loans of each bank, each quarter | medium |

## 4. How it behaves

- **Return and risk.** The stock returned 5.50% a year with dividends, with a volatility of 29.62%. The Sharpe ratio over bills is 0.28 ± 0.23, so chance alone can explain it. In the same days, `SPY` turned $1.00 into $6.21, and `ESSA` turned it into $2.67.
- **Largest loss.** It lost 39.96% from 2022-11-21 to 2023-05-16, and recovered in 540 days.
- **The price bounces.** The autocorrelation at one day is −0.210, against a standard error of 0.015. A close that jumps between the bid and the ask gives this sign, with no profit to take. It is −0.17 without the months of the COVID-19 crash. The absolute returns have 0.361 at one day and 0.141 at 21 days, so calm and wild periods persist.
- **Shape.** The skew is 1.57 and the kurtosis is 47.72, against 3 for a normal distribution. The tail exponents are 2.30 ± 0.15 for losses and 2.66 ± 0.18 for gains, so extreme days are common.

**Against other small banks.** The table gives each phase beside the median bank of `small-banks`. It counts only banks that traded on both dates, so it leaves out those that failed or were bought in between. The phases were chosen after the fact, from the chart.

| Phase | From | To | `ESSA` | Median bank | Banks | `SPY` |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Financial crisis | 2007-04-04 | 2009-02-02 | +16.3% | −43.3% | 210 | −40.4% |
| Slow return of capital | 2009-02-02 | 2012-03-06 | −27.0% | +11.8% | 225 | +73.8% |
| Long rise | 2012-03-06 | 2019-12-31 | +116.7% | +191.2% | 187 | +180.2% |
| COVID-19 crash | 2019-12-31 | 2020-04-02 | −29.0% | −38.0% | 241 | −21.3% |
| Recovery | 2020-04-02 | 2022-11-21 | +95.7% | +80.4% | 213 | +62.7% |
| Second recovery | 2023-05-16 | 2024-11-06 | +70.9% | +69.1% | 209 | +47.1% |

The largest loss lies between the last two rows. In its last part, from 2023-03-08 to 2023-05-16, `ESSA` lost 32.0% and the median bank 26.2%.

**The largest days came when it hardly traded.** On 2020-03-16 it fell 16.32%, and on 2020-03-17 it rose 38.26%, while `SPY` rose 5.40%. Only 28,206 and 35,933 shares traded. The first close, $10.56, was within one cent of the day's low. It also fell 15.53% on 2020-04-01, 13.88% on 2008-12-01 and 8.29% on 2023-03-13. The last of these was in the bank failures of that spring.

- **Results days.** It rose 8.65% on 2023-10-26, when it reported at the open. It rose 8.38% two sessions later, with no filing that explains it in our data.
- **Calendar.** Friday has the highest mean, at 0.157% ± 0.057%, and November at 0.193% ± 0.093%. With 17 means to look at, one or two high ones are not proof.
- **Market conditions.** The mean is 0.060% ± 0.029% in the calmest condition. The other three are all within one standard error of zero.
- **Other assets.** The correlation with `SPY` is 0.459, and the beta is 0.68 ± 0.06. The beta to `AGG` is −0.45 ± 0.18, so it tended to fall when bonds rose. The correlation is −0.011 with `GLD` and 0.109 with `BTC-USD`.
- **Dependency graph.** The latest build has no usable edge for `ESSA`.

## 5. What drives it

- **Too much capital, then its return.** The listing raised $158.7 million before costs. So equity was 20.1% of assets in September 2008, against 10.5% in September 2024. That can explain why the stock held up in the crisis, and why it trailed after it. The company bought back shares from May 2008: 16,980,900 were outstanding in 2007 and 10,154,664 in 2025, although it issued more for First Star.
- **The lending margin.** The margin was 3.38% of earning assets in fiscal 2022, 3.24% in 2023 and 2.80% in 2024. Net interest income fell from $61.6 million to $58.3 million in the last of these years. [Banking on Deposits](../literature/banking-on-deposits-maturity-transformation.md) finds that US banks match the rate sensitivity of their income and their costs. The margin of this bank moved more than that.
- **Deposits that it had to buy.** It had no brokered deposits in September 2022, and $214.2 million a year later. By September 2024, wholesale funding was 26.0% of assets. [The Deposits Channel](../literature/deposits-channel-monetary-policy.md) finds that deposits leave when the policy rate rises.
- **Interest rates.** Its loans on homes last longer than its deposits. The company's own model said that a rise of 4 points in rates would cut the value of its equity by 23.3% (10-K, 2024-12-13). [Interest Rate Risk and Bank Equity Valuations](../literature/interest-rate-risk-bank-equity.md) finds that bank stocks fall after surprise rises in rates.
- **Bad loans were few at the end.** They were 0.51% of all loans in September 2024.
- **Size.** [Size Anomalies in U.S. Bank Stock Returns](../literature/bank-size-anomalies.md) finds that smaller banks earned more for their risk than the largest ones from 1970 to 2005. It says nothing about one stock.
- **After 2025-01-10, CNB's share price.** The payment was a fixed number of CNB shares. So the correlation of daily returns with CNB went from 0.61 in the year before to 0.96 in the months of the deal.

**The gap to the offer.** This is the value of 0.8547 CNB shares over the price of `ESSA`:

| Close | `ESSA` | Offer value | Gap |
| --- | ---: | ---: | ---: |
| 2025-01-08, the last before the news | $18.63 | $20.61 | +10.6% |
| 2025-01-10, the first after it | $18.97 | $19.87 | +4.8% |
| 2025-01-31 | $20.91 | $21.62 | +3.4% |
| 2025-03-31 | $18.85 | $19.02 | +0.9% |
| 2025-04-07, the lowest close of the deal | $17.12 | $17.50 | +2.2% |
| 2025-06-30 | $19.40 | $19.54 | +0.7% |
| 2025-07-23, the last session | $20.61 | $20.71 | +0.5% |

The first row knows the terms, and the market did not. The gap was largest on the first day and never below zero. [Mitchell and Pulvino](../literature/merger-arbitrage-risk.md) say that this gap is pay for the risk that a deal fails. They say that deals fail more often when the market falls. The gap here did widen in the fall of April 2025. One deal that closed is not a test.

## 6. What the project knows

- **One strategy lists it.** `pead-small-banks-sue` holds small banks for about 60 sessions after a rise in earnings, and its verdict is rejected. It had no excess over the basket before costs, and trailed it after them. We didn't replay its trades in `ESSA`.
- **No portfolio holds that strategy.**
- **No strategy in the registry trades announced mergers.** The review of Mitchell and Pulvino is there, but no rule uses it.
- **Earlier draws.** No earlier draw in `registry/draws/` names `ESSA`, and this is its first report. The nearest reports are on [SPFI](SPFI.md) and [MVBF](MVBF.md), two small banks that still trade.

## 7. This quarter

### The quarter's news

`ESSA` stopped trading in July 2025. So no event of 2026Q4 can move the series. These are the events of its last seven months. The times are EDGAR's acceptance times in New York, and the returns are from `scripts/ticker_news.py`.

| Session | Event | Return | Less SPY |
| --- | --- | ---: | ---: |
| 2025-01-10 | 8-K Items 1.01 and 8.01, the merger agreement of 2025-01-09, 07:46, before the open | +1.83% | +3.35% |
| 2025-01-30 | 8-K Item 2.02, first-quarter results, 10:39, during the session | −1.78% | −2.32% |
| 2025-04-16 | 8-K Item 5.07, a vote of shareholders, 2025-04-15 16:16, after the close | +1.21% | +3.43% |
| 2025-04-24 | 8-K Item 2.02, second-quarter results, 09:00, before the open | +1.47% | −0.63% |
| 2025-05-09 | 10-Q for March 2025, 15:58, at the end of the session | −0.74% | −0.61% |
| 2025-07-01 | 8-K Item 8.01, other events, 2025-06-30 16:16, after the close | +3.76% | +3.80% |
| 2025-07-23 | The last session. The deal closed on this day | +2.54% | +1.69% |
| none | 8-K Items 2.01, 3.01 and 5.01, 2025-07-24 08:15, and Form 25-NSE, 08:47 | none | none |

- **The news of the deal raised the price by little.** The stock rose 1.83%, and CNB fell 3.6%, on 2025-01-10. At the closes before the news, the offer was worth 10.6% more than the stock. After the first session it was worth 4.8% more. The stock then rose on 14 of 21 days, to its highest close, $22.18 on 2025-02-11.
- **The deal cut the profit.** Net income was $2.7 million in the quarter to March 2025, against $4.6 million a year before. Costs of the merger were $1.0 million (10-Q, 2025-05-09).
- **The end of June.** `ESSA` rose 3.76% on 2025-07-01, and CNB rose 3.7%. So the stock followed the offer. We have the 8-K's item number and not its text, so we don't say what it announced.
- **Sentiment.** Not applicable: `gdelt` has no mention of this ticker.

### Ahead

No market event can change the series from here to 2027-03-31. The company filed Form 15, which ends its duty to report, on 2025-08-04.

- **The old bars can still change,** if Alpha Vantage changes them or drops the stale one.
- **CNB carries on the business.** ESSA's offices trade as a division of CNB Bank. A holder who kept the CNB shares gained about 21% with dividends from 2025-07-23 to 2026-12-30, against 17% for `SPY`. The registry has no ticker for CNB.
- **The next report** should read the 8-Ks and the merger proxy statement, if it runs with web access.

## 8. Ideas

**Hindsight.** Each idea comes from the full history to 2025-07-24, and none is evidence of an edge. One stock can't test any of them, so each needs the basket `small-banks`.

- **Buy small banks that agree to be bought for shares.** Start at the close of the first session after the agreement (8-K Item 1.01). Hold the target, and sell the buyer's shares short in the deal's ratio. Close when the deal closes or ends. Source: [Mitchell and Pulvino](../literature/merger-arbitrage-risk.md), and the gap of section 5. It needs the ratio from each filing, the buyers' prices and a borrow fee. Refuted if the return after the quoted spread and the borrow fee is not above bills by two standard errors, counting the deals that failed. `data_through: 2025-07-24`.
- **Sell the target after the first weeks.** Most of the gap of this deal was gone by the end of March, four months before the close. Hold as in the idea above, but close the trade when the gap falls below the target's quoted spread. Source: section 5. It is a second trial in the same family. Refuted if the net return a day held is not above that of holding to the end. `data_through: 2025-07-24`.
- **Hold banks with the most equity through a crisis.** When the VIX is high and short rates are above long ones, hold the fifth of `small-banks` with the highest equity over assets. Hold the whole basket otherwise, and choose again each quarter. Source: section 4, where `ESSA` gained 16.3% while the median bank lost 43.3%. The basket lacks the banks that failed in 2008, so the test must start in 2014. Refuted if the largest loss is not smaller than the basket's and the net Sharpe ratio is not higher. `data_through: 2025-07-24`.
- **Follow insiders who buy a small bank after a fall.** Hold a bank for six months after two or more insiders buy within a month. The price must be at least 20% below its high of the year. Source: section 2, and #910. It counts as a trial in the family of `insider-net-buyers`. Refuted if the return over an equal-weighted basket is not above zero by two standard errors, net of costs. `data_through: 2025-07-24`.
