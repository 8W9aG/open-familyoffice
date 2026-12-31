---
ticker: SPFI
written: 2026-12-31T02:00:00Z
quarter: 2026Q4
data_through: 2026-12-30
driver: ""
summary: >-
  South Plains Financial is the holding company of City Bank in Lubbock, Texas, and it bought
  a Houston bank in April 2026. Its shares fell 12.9% in the fourth quarter, a little more than
  the median small bank, although third-quarter earnings beat the consensus. Most of the insider
  buying in our data was private trades between insiders, so it says little about the stock.
sources:
  - https://data.sec.gov/submissions/CIK0001163668.json
  - https://data.sec.gov/api/xbrl/companyfacts/CIK0001163668.json
  - https://www.sec.gov/Archives/edgar/data/1163668/000114036126041807/spfi-20260930.htm
  - https://www.sec.gov/Archives/edgar/data/1163668/000114036126031701/ef20074919_10q.htm
  - "Registry dataset sec-text, the 10-Q of CIK 1163668 accepted 2026-05-05 (accession 0001140361-26-019131)"
  - https://www.sec.gov/Archives/edgar/data/1163668/000114036126008087/ef20060591_10k.htm
  - https://www.sec.gov/Archives/edgar/data/1163668/000114036124013519/ef20015269_10k.htm
  - https://www.sec.gov/Archives/edgar/data/1163668/000114036120006857/form10k.htm
  - https://www.sec.gov/Archives/edgar/data/1163668/000114036119007758/s002614x6_s1a.htm
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=1163668&type=4
  - https://www.alphavantage.co/documentation/#earnings
  - "Registry dataset fred, series DGS10 (10-year Treasury yield, to 2026-12-29)"
---

## 1. What it is

`SPFI` is the common stock of **South Plains Financial, Inc.** (SEC CIK 1163668), a Texas company that owns City Bank. Its office is in Lubbock. The SEC classes it under state commercial banks (SIC 6022).

- **Where it lends.** At the end of 2025 the bank had 24 branches, 10 of them around Lubbock. The others were in Dallas, El Paso, Houston, College Station, the Permian Basin and Ruidoso in New Mexico. The Lubbock area held USD 2.5 billion of its USD 3.9 billion of deposits (10-K, 2026-03-05).
- **How it grew.** It bought West Texas State Bank, with about USD 430 million of assets, in November 2019. On 2026-04-01 it bought BOH Holdings, the owner of Bank of Houston. It paid with 2,803,535 new shares, worth USD 117.5 million that day (10-Q, 2026-11-03).
- **What it sold.** It sold its insurance agency, Windmark, on 2023-04-01 for USD 36.1 million, with a pre-tax gain of USD 33.8 million (10-K, 2024-03-15).
- **Listing.** The shares have traded since May 2019, on the Nasdaq Global Select Market. Section 7 covers a new exchange registration in November 2026.

| Item | 2025-09-30 | 2025-12-31 | 2026-06-30 | 2026-09-30 |
| --- | ---: | ---: | ---: | ---: |
| Total assets, USD million | 4,479.4 | 4,480.5 | 5,391.2 | 5,410.9 |
| Deposits, USD million | 3,881.1 | 3,874.1 | 4,640.6 | 4,660.7 |
| Loans on nonaccrual, USD million | 8.5 | 7.1 | 6.9 | 13.4 |
| Goodwill, USD million | 19.3 | 19.3 | 66.6 | 66.6 |
| Equity, USD million | 477.8 | 493.8 | 629.8 | 622.8 |

The table comes from the company's XBRL facts.

- **Size.** The company had 18,847,573 shares on 2026-11-02. At the close of USD 36.18 on 2026-12-30, that is a market value of about USD 682 million.
- **Price against book.** Equity was about USD 33.04 a share on 2026-09-30, so the price was about 1.10 times book value. Without the goodwill, it was about 1.23 times.
- **Liquidity.** The median value traded was USD 4.2 million a day over the last 252 bars, or about 100,000 shares. It was USD 0.35 million over the first 252 bars.
- **Costs.** `registry/tickers/SPFI.yaml` has no quoted spread. So the harness estimates one from daily highs, lows and closes ([Abdi and Ranaldo](../literature/abdi-ranaldo-chl-spread.md)), and adds the commission in `open_familyoffice/costs/costs.py`.
- **Tax.** `open_familyoffice/costs/tax.py` treats the shares as an ordinary US stock. The US rules tax a gain held for 365 days or less as income. The UK rules tax net gains above GBP 3,000 a year at the gains rate. The Australian rules halve a gain held for more than 12 months. The New Zealand rules tax every gain as income.

## 2. Who runs it

The biographies come from the amended S-1 of 2019-04-29, so they stop there. The trades come from the company's Form 4 filings. This run was unattended. It read no proxy statement and no text of an 8-K, so it gives no pay.

> **Who is chief executive is not clear in our data.** Curtis C. Griffith signed the 10-K of 2026-03-05 as chairman and chief executive. From the 10-Q of 2026-05-05, Cory T. Newsom signs as "President (Principal Executive Officer)". But Griffith's Form 4 of 2026-06-23 still says "Chairman and CEO". The company filed 8-Ks under Item 5.02 (changes of officers and directors) on 2026-04-01 and 2026-06-17, and we have only their item numbers.

- **Curtis C. Griffith, chairman.**
  - Griffith's father was among those who bought the bank in 1962. Griffith joined the board of a predecessor bank in 1972, became its chairman in 1984, and became chairman and president of the company in 1993. The title of chief executive came in 2019.
  - Griffith has sold steadily. The company itself bought 250,000 of the shares at USD 33.00 on 2025-03-10, and 300,000 at USD 41.39 on 2026-06-18. The second sale left 157,119 shares held directly, and 892,360 held by a spouse and by family trusts.
  - The only purchases after 2020 are 3,000 shares in June 2023, at USD 23.82 and USD 24.24.
- **Cory T. Newsom, president and director.** Newsom came up through the bank's lending and operations. Newsom was its chief operating officer, and has been its president and chief executive since 2008. Newsom bought 3,000 shares in March 2020, and 4,478 in June 2023 at about USD 23.60. We found no sale on the market.
- **Steven B. Crockett, chief financial officer and treasurer.** Crockett has held the post since 2015. Before that, Crockett was the bank's controller from 2001, and worked in public accounting for seven years. Crockett bought 5,000 shares at the listing, and we found no sale on the market.
- **Mikella D. Newsom, chief risk officer and secretary.** Newsom was the bank's chief financial officer before. The S-1 says that the two Newsoms are not related.
- **James D. Stein, director.** Stein joined with the purchase of Bank of Houston, and has an employment agreement with City Bank (10-Q, 2026-08-06). Stein received 372,872 shares in the merger. Stein sold 130,000 of them from May to July 2026, at USD 40.01 to USD 44.97.
- **Richard D. Campbell, director.** Campbell represents James C. Henry, whose family can name a director while it holds 5% of the shares. A partnership, Henry TAW LP, holds the shares. It sold 160,000 on 2026-08-03 and 2026-08-04, and 77,311 in November (section 7).

**Most of the buying by insiders was private.** Noe G. Valles, a director and lawyer, made nine purchases from August 2022 to March 2025, for 398,000 shares. The footnotes call each one a private transaction. Eight were from Griffith or a trust that Griffith runs, and one was from Henry TAW LP. They are about 98% of the shares that insiders bought from 2022, by the form's own code. Seven of the nine prices were outside the day's range on the exchange.

**Hindsight.** This account knows how the price moved after each trade. It describes these people, and shows no edge.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `alpha-vantage-prices` | 1,922 daily bars from 2019-05-09 | No fault found |
| `sec-edgar` | The times and items of filings | No text of an 8-K |
| `sec-xbrl` | Quarterly accounts | Loans and provisions change their tags over time |
| `alpha-vantage-earnings` | Reported and expected earnings from 2019 | Not in the ticker's registry file |
| `sec-insiders` | Form 4 trades | Counts private purchases as open-market buys (#5074) |
| `gdelt` | Nothing | No mention of the ticker |

- **Prices.** The series has no gap over 7 days and no day without volume. It starts on the first day of trading, so it holds the first close of USD 17.71 and not the offer price of USD 17.50.
- **One warning.** The harness flags the rise of 15.82% on 2024-11-06 as a suspect move. It is real: SPY rose 2.49% that day, after the US election, and [another small bank](MVBF.md) rose 19.02%.
- **Dividends.** The adjusted close holds 30 payouts, from 2019-07-23 to 2026-11-02. They rose from USD 0.03 to USD 0.19 a quarter.
- **Survivorship:** the ticker came with the basket `small-banks`, which chooses banks by their traded value in their first 12 months, delisted ones included. But the basket needs prices that we can still get, and banks delisted before 2014 are missing.
- **What would help.** The text of 8-Ks (free, SEC EDGAR, high impact) would settle section 2 and the listing in section 7. A quoted spread (free, SEC market data, medium impact) would replace the estimate.

## 4. How it behaves

- **Return and risk.** The annual return is 11.47%, with a volatility of 36.58%. The Sharpe ratio over bills is 0.40 ± 0.36, so chance alone can explain it.
- **Largest loss.** It lost 46.50% from 2020-01-27 to 2020-09-23, and recovered in 163 days. The lowest close is USD 11.60, on 2020-09-23. The highest is USD 45.96, on 2026-07-17.
- **The COVID-19 crash holds most of the large moves.** The price fell 21.97% on 2020-03-27, rose 20.02% on 2020-03-30 and fell 17.11% on 2020-04-01. SPY moved between -4.50% and +3.25% on those days. The stock traded little then, so a few orders could move it.
- **Results days.** It rose 10.45% on 2025-07-17, the session after its second-quarter results. It fell 7.41% on 2026-04-29, after earnings of USD 0.85 a share against a consensus of USD 0.88.
- **Shape.** The skew is -0.26 and the kurtosis is 17.53. The tail exponents are 2.11 ± 0.22 for losses and 2.63 ± 0.27 for gains, so extreme days are common.
- **Autocorrelation.** Lag 1 is -0.157, against a standard error of 0.023. In a stock that trades little, closes that jump between the bid and the ask give this sign with no profit to take. The absolute returns have 0.320 at lag 1 and 0.186 at lag 21, so calm and wild periods persist.
- **Calendar.** The highest day is Friday, at 0.188% ± 0.117%. The highest month is July, at 0.334% ± 0.154%. July is just over two standard errors, but it is the best of 12 months, so chance can explain it.
- **Market conditions.** Conditions 1 and 2 hold on 96.2% of days, with means of 0.155% ± 0.117% and 0.074% ± 0.052%. Conditions 3 and 4 have negative means, but from only 72 days and with errors larger than the means.
- **Other assets.** The correlation with `SPY` is 0.440, and the beta is 0.82 ± 0.07. The correlation is 0.035 with `AGG`, 0.006 with `GLD` and 0.167 with `BTC-USD`.
- **Dependency graph.** The latest build has no usable edge for `SPFI`.

## 5. What drives it

- **The lending margin.** Net interest income was USD 51.5 million in the third quarter of 2026, against USD 43.0 million a year before. The 10-Q credits most of the growth to the Houston bank. The margin itself was 4.00%, against 4.05%. [Banking on Deposits](../literature/banking-on-deposits-maturity-transformation.md) finds that US banks match the rate sensitivity of their income and their costs, so margins move less than rates do.
- **Rates and the bond book.** The 10-year Treasury yield rose from 4.44% to 5.29% in the third quarter (`DGS10`). The company reported an other comprehensive loss of USD 25.5 million, more than its net income of USD 20.8 million. So equity fell in a quarter with good earnings. [Interest Rate Risk and Bank Equity Valuations](../literature/interest-rate-risk-bank-equity.md) finds that bank stocks fall after surprise rises in the level or the slope of rates.
- **Deposits.** The company estimates that 39% of its deposits are uninsured, without the public funds that have collateral. Its 20 largest depositors held about 22.3% of deposits at the end of 2025. [The Deposits Channel](../literature/deposits-channel-monetary-policy.md) finds that deposits leave when the policy rate rises.
- **Property in Texas.** Commercial property and home-building loans are 39.7% of loans, and 96% of them have collateral in Texas. Loans on nonaccrual rose from USD 6.9 million to USD 13.4 million in the third quarter, or 0.35% of loans.
- **Mortgage servicing rights.** Mortgage income rose to USD 4.9 million from USD 2.6 million a year before. A change of USD 2.5 million in the value of servicing rights explains more than all of it. These rights gain when rates rise, so they offset a small part of the bond loss.
- **Purchases of other banks.** The deal issued shares worth USD 117.5 million for net assets of USD 70.8 million. [What Do Returns to Acquiring Firms Tell Us](../literature/serial-acquirers-returns.md) finds that frequent buyers gain when they announce the purchase of a private firm. `SPFI` rose 0.94% on 2025-12-01, but the 8-K came after that close. It fell 0.46% in the next session.
- **Size.** [Size Anomalies in U.S. Bank Stock Returns](../literature/bank-size-anomalies.md) finds that smaller banks earned more for their risk than the largest ones from 1970 to 2005. It says nothing about one stock.

## 6. What the project knows

- **One strategy lists it.** `pead-small-banks-sue` holds small banks for about 60 sessions after a positive earnings surprise, and its verdict is rejected. It trailed the equal-weighted basket after costs, and had no excess before them. We didn't replay its trades in `SPFI`.
- **No portfolio holds that strategy.**
- **Rules on insiders' trades** cover other stocks. `insider-net-buyers` is rejected, and `insider-open-market-buyers` is a candidate. Both trade members of the S&P 100.
- **Earlier draws.** No earlier draw in `registry/draws/` names `SPFI`, and this is its first report.

## 7. This quarter

### The quarter's news

From the close of 2026-09-30 to 2026-12-30, `SPFI` returned -12.9% with dividends, and SPY returned -4.0%. The times below are EDGAR's acceptance times, in New York time.

| Session | Event | Return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-10-23 | 8-K Item 2.02, third-quarter results, 2026-10-22 16:30, after the close | -2.07% | -1.55% |
| 2026-11-02 | The shares trade without the dividend of USD 0.19 | +1.23% | +1.71% |
| 2026-11-04 | 10-Q for the third quarter, 2026-11-03 16:21, after the close | +1.20% | -0.45% |
| 2026-11-30 | Form 8-A12B, a registration on an exchange, 12:03, during the session | -0.92% | -1.55% |
| 2026-12-01 | The exchange's certificate, 2026-11-30 15:37, and the first full session after it | -1.03% | -1.87% |

- **The results.** Earnings were USD 1.06 a share, against a consensus of USD 0.97 (`alpha-vantage-earnings`). The price still fell.
- **A new exchange registration.** Form 8-A12B registers a class of securities on a national exchange, and the certificate is the exchange's approval. We have the entries in EDGAR's list, and not their text. So we don't know the exchange, or whether the shares move or gain a second listing. The registry gives NASDAQ as the venue, and EDGAR's list still says Nasdaq. The list has no Form 25, which would end the old listing.
- **A large holder sold before the fall.** Henry TAW LP sold 77,311 shares from 2026-11-03 to 2026-11-10, at USD 43.28 to USD 44.06. The Form 4s came after the close of 2026-11-05 and 2026-11-12.
- **The fall was not only about this bank.** The close went from USD 44.36 on 2026-11-02 to USD 36.02 on 2026-12-16, the lowest of the quarter. We took every ninth bank of `small-banks` by name, and 25 of them still trade. Their median return was -15.1% between those dates, against -18.8% for `SPFI`. Over the quarter to 2026-12-30, the median was -10.7%.
- **Sentiment.** Not applicable: `gdelt` has no mention of this ticker.

### Ahead

The dates of results and filings are guesses from the same filings of the last two years. The data that we read has no date from the company.

- **Fourth-quarter results: late January 2027.** They came on 2025-01-24 before the open, and on 2026-01-26 after the close. The figures to read are the loans on nonaccrual and the change in equity from bond prices.
- **The next dividend: ex-date near the start of February 2027.** The last ones were 2025-02-03 and 2026-02-02.
- **The 10-K: early March 2027.** The last ones were accepted on 2025-03-07 and 2026-03-05. It should name the exchange and the chief executive.
- **The Houston purchase.** The company can still adjust the values of the assets that it bought until 2027-04-01, one year after the deal.
- **Buybacks.** USD 9.6 million was left in the program at the end of September. The company bought nothing in the third quarter.
- **Delisting risk:** EDGAR's list shows no delisting notice (8-K Item 3.01) for this company.

## 8. Ideas

Each idea needs a group of small banks, such as `small-banks`. One stock can't test any of them.

- **Insiders' purchases on the exchange, without the private ones.** Hold a small bank for six months after insiders buy. Drop each purchase that is priced outside the day's range, or that matches another insider's sale. Source: section 2, #5074, and Lakonishok and Lee (2001), #910. It counts as a trial in the family of `insider-net-buyers`. Refuted if the return over an equal-weighted basket is not above zero by two standard errors, net of costs. `data_through: 2026-12-30`.
- **Banks after a quarter of bond losses.** Each quarter, hold the small banks whose other comprehensive loss was smallest against equity, and avoid those where it was largest. Source: section 5, and [English, Van den Heuvel and Zakrajšek](../literature/interest-rate-risk-bank-equity.md). It needs a field for this loss in `sec-xbrl`. Refuted if the first group does not beat the second by two standard errors after costs. `data_through: 2026-12-30`.
- **Small banks that buy private banks.** Hold the buyer for 60 sessions from the first close after its 8-K under Item 2.01. Source: [Fuller, Netter and Stegemoller](../literature/serial-acquirers-returns.md), which measures only the days around the announcement. Refuted if the return over an equal-weighted basket is not above zero by two standard errors, net of costs. `data_through: 2026-12-30`.
- **Shares that a company buys from its own chief executive.** Avoid a small bank for six months after a Form 4 reports a sale back to the company of more than 1% of its shares. Source: section 2, which has two such sales. The price rose in the months after each one, which speaks against the idea. Refuted if these banks do not trail the basket by two standard errors. `data_through: 2026-12-30`.
