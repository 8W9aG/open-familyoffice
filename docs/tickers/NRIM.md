---
ticker: NRIM
written: 2027-01-01T07:51:00Z
quarter: 2027Q1
data_through: 2026-12-31
driver: ""
summary: >-
  Northrim BanCorp owns a commercial bank in Alaska, and it expected to complete the purchase
  of an Oregon bank on or about 2027-01-01. Its shares lost 20.1% in 2026, with falls after two
  quarters whose earnings missed the consensus, and one bad loan in its lending against invoices
  explains most of the second miss. Insiders bought after the falls of 2023 and 2026, but one
  stock can't show whether such purchases predict anything.
sources:
  - https://data.sec.gov/submissions/CIK0001163370.json
  - https://data.sec.gov/api/xbrl/companyfacts/CIK0001163370.json
  - https://www.sec.gov/Archives/edgar/data/1163370/000116337026000036/nrim-20260930.htm
  - https://www.sec.gov/Archives/edgar/data/1163370/000116337026000007/nrim-20251231.htm
  - https://www.sec.gov/Archives/edgar/data/1163370/000116337025000007/nrim-20241231.htm
  - https://www.sec.gov/Archives/edgar/data/1163370/000116337024000010/nrim-20231231.htm
  - https://www.sec.gov/Archives/edgar/data/1163370/000116337023000015/nrim-20221231.htm
  - https://www.sec.gov/Archives/edgar/data/1163370/000116337019000009/nrim2018-10k.htm
  - https://www.sec.gov/Archives/edgar/data/1163370/000116337015000008/nrim2014-10k.htm
  - https://www.sec.gov/Archives/edgar/data/1163370/000095012310024671/v55221e10vk.htm
  - https://www.sec.gov/Archives/edgar/data/1163370/000091205702011577/a2074278z10-k.htm
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=1163370&type=4
  - https://www.alphavantage.co/documentation/#earnings
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
---

## 1. What it is

`NRIM` is the common stock of **Northrim BanCorp, Inc.** (SEC CIK 1163370), a bank holding company in Anchorage, Alaska. It trades on the Nasdaq Global Select Market. The SEC classes it under federally chartered savings institutions (SIC 6035), but its bank has a charter from the State of Alaska.

The bank opened in December 1990, and the holding company dates from the end of 2001. At the end of 2025 it was the third largest commercial bank in Alaska by deposits, with 20 branches there (10-K, 2026-03-06). It reports three segments:

- **Community Banking** lends to businesses and takes deposits in Alaska.
- **Home Mortgage Lending** makes home loans through Residential Mortgage, LLC, and sells most of them.
- **Specialty Finance** lends against invoices and other assets. It holds Northrim Funding Services, in Washington State, and Sallyport Commercial Finance, which the company bought on 2024-10-31. Sallyport also works in Canada and the United Kingdom.

**A purchase in Oregon is pending in our data.** On 2026-07-22 the company agreed to buy PBCO Financial Corporation, the owner of People's Bank of Commerce. It pays only in shares: 1.160 new ones for each PBCO share. PBCO's holders would own about 21% of the combined company, which would have about USD 4.2 billion of assets. Both groups of shareholders approved it on 2026-10-20. The 10-Q of 2026-10-30 expected it to close on or about 2027-01-01. We have no document that says that it closed.

| Item | 2025-09-30 | 2025-12-31 | 2026-06-30 | 2026-09-30 |
| --- | ---: | ---: | ---: | ---: |
| Total assets, USD million | 3,312.3 | 3,290.3 | 3,415.4 | 3,580.0 |
| Deposits, USD million | 2,906.5 | 2,813.0 | 2,918.8 | 3,051.3 |
| Loans before the allowance, USD million | 2,219.0 | 2,295.5 | 2,386.3 | 2,400.6 |
| Loans on nonaccrual, USD million | 9.8 | 12.0 | 23.0 | 40.7 |
| Equity, USD million | 315.7 | 326.5 | 347.6 | 356.1 |

The table comes from the company's XBRL facts.

- **Size.** The company had 22,244,766 shares on 2026-10-30. At the close of USD 20.67 on 2026-12-31, that is a market value of about USD 460 million, before any shares for PBCO.
- **Price against book.** Equity was about USD 16.01 a share on 2026-09-30, so the price was about 1.29 times book value. Without goodwill and other intangible assets, it was about 1.51 times.
- **Liquidity.** The median value traded was USD 3.4 million a day over the last 252 bars, or about 136,000 shares. It was about USD 65,000 over the first 252 bars.
- **Costs.** `registry/tickers/NRIM.yaml` gives a quoted spread of 109.78 basis points since 2013, from the SEC's market data. So a round trip costs about 1.1% before the commission in `open_familyoffice/costs/costs.py`. One average over many years can be far from today's spread.
- **Tax.** `open_familyoffice/costs/tax.py` treats the shares as an ordinary US stock. The US rules tax a gain held for 365 days or less as income. The UK rules tax net gains above GBP 3,000 a year at the gains rate. The Australian rules halve a gain held for more than 12 months. The New Zealand rules tax every gain as income.

## 2. Who runs it

The titles come from the signatures and the risk factors of the company's 10-Ks, and from its Form 3 and Form 4 filings. This run was unattended. It read no proxy statement and no text of an 8-K. So it gives no pay and no career outside the company, and it did not check for enforcement against a person.

- **Michael G. Huston, chairman, president and chief executive.**
  - Huston rose from inside. An employment agreement dates from 2019-01-01. By the 10-K of March 2023, Huston was president and chief lending officer of Northrim Bank. A Form 3 of April 2024 gives the title of president and chief executive of the company.
  - The title of chairman is newer. Huston signs as chairman in the 10-K of 2026-03-06, but a Form 4 of 2026-01-29 does not have that title.
  - Huston bought 1,500 shares at USD 22.80 on 2026-01-29, and 2,000 at USD 20.35 on 2026-12-15. The second purchase left 98,127 shares held directly.
  - The only sale on the market is of 453 shares in February 2025, before the four-for-one split.
- **Jed W. Ballard, chief financial officer.** Ballard's first filing with the SEC for this company is of November 2018, and Ballard signed the 10-K of March 2019 in this post. Ballard bought in March and May 2023, and 1,290 shares at about USD 23.24 on 2026-01-30. Ballard sold 3,492 shares at about USD 25.91 on 2026-08-28.
- **Joseph M. Schierhorn, chief executive before Huston.** Schierhorn was the chief financial officer by March 2002, the chief operating officer by March 2015, and the chief executive by November 2017. Schierhorn stayed as chairman after April 2024, and still had that title on 2025-12-10. The 10-K of March 2026 does not list Schierhorn among the directors.
- **Two earlier chief executives.** R. Marc Langland led the company in the first 10-K that we read, of March 2002, and was its chairman in March 2015. Joseph M. Beedle had become chief executive by then. Beedle was the president of Northrim Bank in March 2010. So each chief executive since Langland had another senior post here first.
- **Four officers of the bank began to report their trades in June 2026.** They are Amber Zins (operations), Jason Criqui (banking), Mark Edwards (credit) and Nathan Reed (information). Their Form 3s give 2026-05-28 as the date.

**Officers sold in the summer, before the bad loan was public.** Criqui sold 13,488 shares on 2026-07-31, at about USD 26.44, which was just over half of the shares held directly. Edwards sold 4,000 on 2026-07-31 and 2026-08-03. With Ballard's sale, that is 20,980 shares for about USD 555,000. The sales came after the second-quarter results, and seven to eleven weeks before the 8-K of 2026-10-15. The filings give no reason for them, and nothing that we read says that the sellers knew of the loss.

**Insiders bought together after one fall.** On 2023-04-28 the price fell 16.95%. From 2023-05-02 to 2023-05-04, seven insiders bought on the market: Schierhorn, Ballard and five directors. The directors also buy small amounts in most years.

**Hindsight.** This account knows how the price moved after each trade. It describes these people, and shows no edge.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `alpha-vantage-prices` | 6,833 daily bars from 1999-11-01 | 38 bars with no volume, all before 2012 |
| `sec-edgar` | The times and items of filings from 2002 | No text of an 8-K, and no Item 2.06 |
| `sec-xbrl` | Quarterly accounts | Share data from before September 2025 is on the old share count |
| `alpha-vantage-earnings` | Reported and expected earnings from 1996 | Not in the ticker's registry file |
| `sec-insiders` | Form 4 trades | Share counts are as filed, so a split changes the unit |
| `gdelt` | Nothing | No mention of the ticker |

- **The split.** The company split its shares four for one on 2025-09-18. The price series is adjusted for it, and the return of that day is +3.60%, so it shows no false jump. The accounts are not all adjusted. Diluted earnings for 2023 are USD 4.49 in the 10-K of March 2024, and USD 1.12 in the 10-K of March 2026. A rule that compares two years must use one basis.
- **Early prices are thin.** The bars with no volume run from 2000-04-25 to 2011-10-13. With USD 65,000 a day at the start, a daily test before about 2012 would assume trades that the market could not fill.
- **Gaps.** The series has no gap over 7 days. The longest is after 2001-09-10.
- **Dividends.** The adjusted close holds 108 payouts, from 2000-01-18 to 2026-12-16. The company paid USD 0.64 a share in 2025, and declared USD 0.17 in the third quarter of 2026.
- **Survivorship:** the ticker came with the basket `small-banks`, which chooses banks by their traded value in their first 12 months from January 2013, delisted ones included. Banks delisted before 2014 are missing. So a test on the basket before that year holds only survivors.
- **What would help.** The text of 8-Ks (free, SEC EDGAR, high impact) would show what the company said on 2026-10-15 and 2026-12-21. A spread for each year (free, SEC market data, medium impact) would replace the single figure of section 1.

## 4. How it behaves

- **Return and risk.** The annual return is 11.09%, with a volatility of 32.25%. The Sharpe ratio over bills is 0.43 ± 0.19.
- **Largest loss.** It lost 74.61% from 2007-04-13 to 2009-03-09, in the banking crisis, and took 1,572 days to recover. The highest close is USD 29.76, on 2026-01-21, two days before the fall of section 7.
- **The COVID-19 crash holds seven of the twelve largest moves.** The price fell 20.37% on 2020-03-16 and 23.61% on 2020-03-18. SPY fell 10.94% and 5.06% on those days.
- **Results days hold three more.** The falls of 16.95% on 2023-04-28 and 14.95% on 2026-01-23 came with earnings far below the consensus. They were USD 0.21 a share against USD 0.37, and USD 0.54 against USD 0.66. The rise of 12.24% on 2009-04-23 came after an 8-K with results on the evening before.
- **The election.** It rose 15.85% on 2024-11-06, and SPY rose 2.49%. [Another small bank](MVBF.md) rose 19.02% that day, so most of it was probably about banks and not about Northrim.
- **Shape.** The skew is -0.15 and the kurtosis is 13.62. The tail exponents are 2.47 ± 0.13 for losses and 2.70 ± 0.15 for gains, so extreme days are common.
- **Autocorrelation.** Lag 1 is -0.097, against a standard error of 0.012. In a stock that trades little, closes that jump between the bid and the ask give this sign with no profit to take. The absolute returns have 0.266 at lag 1 and 0.119 at lag 21, so calm and wild periods persist.
- **Calendar.** The highest day is Thursday, at 0.103% ± 0.055%. The highest month is November, at 0.193% ± 0.086%. November is over two standard errors, but it is the best of 12 months, so chance can explain it.
- **Market conditions.** The daily mean is 0.098% ± 0.033% in condition 1, the calmest, and 0.045% ± 0.037% in condition 2. In conditions 3 and 4 the errors are larger than the means.
- **Other assets.** The correlation with `SPY` is 0.271, and the beta is 0.45 ± 0.06. The thin trading of the early years can lower both. The correlation is -0.015 with `AGG`, -0.006 with `GLD` and 0.132 with `BTC-USD`.
- **Dependency graph.** The latest build has no usable edge for `NRIM`.

## 5. What drives it

- **The lending margin.** Net interest income was USD 38.9 million in the third quarter of 2026, against USD 35.3 million a year before. The margin was 4.96%, up 0.13 points. Interest-bearing deposits cost 1.69%, and 27% of deposits pay no interest. [Banking on Deposits](../literature/banking-on-deposits-maturity-transformation.md) finds that US banks match the rate sensitivity of their income and their costs, so margins move less than rates do.
- **Deposits that can leave.** Uninsured deposits were 45% of the total on 2026-09-30, up from 38% at the end of 2025. Only 35 customers held 26% of all deposits. [The Deposits Channel](../literature/deposits-channel-monetary-policy.md) finds that deposits leave when the policy rate rises, and the Federal Reserve raised its rate in 2026. But total deposits rose 8% in those nine months.
- **Single large loans.** At the end of 2025, 28 large borrowing relationships were about 20% of loans. One loan of USD 20.0 million at Northrim Funding Services took an impairment of USD 8.8 million in the third quarter of 2026. That is more than the whole provision of the quarter, USD 7.7 million, because other provisions fell. The company expects the collection to take several quarters.
- **Bad loans from two borrowers.** Nonperforming loans, without the parts that the government guarantees, rose from USD 11.3 million to USD 40.8 million in nine months. The 10-Q credits most of it to four loans to two borrowers. The allowance covers 82% of these loans, against 210% at the end of 2025.
- **Oil and Alaska.** Direct loans to the oil and gas industry were USD 127.7 million on 2026-09-30, or about 5% of loans. The larger link is through the state's economy and its budget. Alaska's crude averaged USD 105.54 a barrel in September 2026, against USD 68.89 a year before. The state's real output still fell 0.3% in the year to the second quarter. So a high oil price did not bring fast growth, and we did not test whether it moves the stock.
- **Gains that do not repeat.** The company owns part of a wealth manager, which sold its business in 2025. That gain added USD 13.9 million more to the third quarter of 2025 than to the same quarter of 2026. A sale of Visa shares added USD 1.9 million in the third quarter of 2026. A rule on the change in earnings from a year before reads such gains as news about the bank.
- **Interest rates.** The bonds available for sale had unrealized losses of USD 6.0 million on 2026-09-30, or 1.7% of equity. So rises in rates have cost this bank little on its bonds. [Interest Rate Risk and Bank Equity Valuations](../literature/interest-rate-risk-bank-equity.md) finds larger falls after surprise rises for banks that rely on core deposits.
- **Purchases.** [What Do Returns to Acquiring Firms Tell Us](../literature/serial-acquirers-returns.md) studies frequent buyers on the days around an announcement. They gain on average when the target is a private firm, and lose when it is public. `NRIM` returned -1.45% on 2026-07-23, or -0.22% less SPY. One event does not test the paper.
- **Size.** [Size Anomalies in U.S. Bank Stock Returns](../literature/bank-size-anomalies.md) finds that smaller banks earned more for their risk than the largest ones from 1970 to 2005. It says nothing about one stock.

## 6. What the project knows

- **One strategy lists it.** `pead-small-banks-sue` holds small banks for about 60 sessions after a positive earnings surprise, and its verdict is rejected. Its surprise compares earnings with the year before. So the one-time gain of 2025 counts as a good surprise, and its absence in 2026 as a bad one. We did not replay its trades in `NRIM`.
- **No portfolio holds that strategy.**
- **Rules on insiders' trades** cover other stocks. `insider-net-buyers` is rejected, and `insider-open-market-buyers` is a candidate. Both trade members of the S&P 100.
- **A rule on stock splits** covers the S&P 100 too: `sp100-post-split-drift` is a candidate. It does not trade `NRIM`, whose own split was in September 2025.
- **Earlier draws.** No earlier draw in `registry/draws/` names `NRIM`, and this is its first report.

## 7. This quarter

### The quarter's news

The first quarter of 2027 began on the day of this report, and no session has traded in it. So this section covers the fourth quarter of 2026. From the close of 2026-09-30 to 2026-12-31, `NRIM` returned -14.0% with dividends, and SPY returned -5.1%. Over the whole of 2026, they returned -20.1% and +6.9%.

The times below are EDGAR's acceptance times, in New York time. A press release can come before its 8-K.

| Session | Event | Return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-01-23 | 8-K Item 2.02, fourth-quarter results, 10:27, during the session | -14.95% | -14.99% |
| 2026-07-23 | 8-K Item 1.01, the agreement to buy PBCO, 08:35, before the open | -1.45% | -0.22% |
| 2026-10-16 | 8-K Items 2.02 and 2.06, third-quarter results and an impairment, 2026-10-15 17:28, after the close | -3.60% | -2.50% |
| 2026-10-22 | 8-K Item 5.07, the shareholders' vote for the purchase, 15:25, during the session | +2.33% | +3.51% |
| 2026-11-02 | 10-Q for the third quarter, 2026-10-30 16:46, after the close | +1.72% | +2.20% |
| 2026-12-16 | The shares trade without the dividend | +1.24% | +0.14% |
| 2026-12-17 | Form 4, the chief executive buys 2,000 shares, 2026-12-16 17:57, after the close | +3.90% | +0.59% |
| 2026-12-21 | 8-K Items 7.01 and 8.01, 15:58, two minutes before the close | +0.44% | -0.13% |
| 2026-12-22 | The first full session after that 8-K | +0.39% | +0.77% |

- **The third-quarter results.** Earnings were USD 0.60 a share, against a consensus of USD 0.71 (`alpha-vantage-earnings`). The company's own diluted figure is USD 0.63. Item 2.06 is a material impairment, and the 10-Q describes the one bad loan of section 5. The market took the two together with a fall much smaller than that of January.
- **Most of the quarter's fall came later.** The close went from USD 24.43 on 2026-10-15 to USD 23.55 the next day. It reached USD 20.20 on 2026-12-15, the lowest of the quarter. We found no filing by the company that explains the fall of December.
- **Small banks fell together.** [The report on another small bank](SPFI.md) took 25 banks of `small-banks`, and their median return was -10.7% from 2026-09-30 to 2026-12-30. So a large part of the fall was not about Northrim.
- **The 8-K of 2026-12-21.** We have its item numbers and not its text. Items 7.01 and 8.01 are for disclosures of any kind, so we can't say whether it is about the purchase.
- **Insiders.** The purchase on 2026-12-15 was made at the quarter's lowest close. A director, Shauna Hegna, bought 47 shares on 2026-12-04. No insider sold on the market in the quarter.
- **Sentiment.** Not applicable: `gdelt` has no mention of this ticker.

### Ahead

The dates of results and filings are guesses from the same filings of earlier years. The company gave no date in what we read, except for the purchase.

- **The purchase of PBCO: expected on or about 2027-01-01.** The sign to look for is an 8-K under Item 2.01. If it closes, the number of shares rises by about 27%. So a figure per share must use the new count.
- **Fourth-quarter results: late January 2027.** They came on 2025-01-27 before the open, and on 2026-01-23 during the session. The figures to read are the loss on the bad loan, and the loans on nonaccrual.
- **The next dividend: ex-date in early March 2027.** The last ones were 2025-03-06 and 2026-03-05.
- **The 10-K: early March 2027.** The last ones were accepted on 2025-03-10 and 2026-03-06.
- **First-quarter results: late April 2027.** They came on 2025-04-23 and 2026-04-22, after the close. They would be the first full quarter with PBCO.
- **Annual meeting: late May 2027.** The last one was on 2026-05-28.
- **Buybacks.** None is in progress. No shares were left in the program on 2026-09-30, and the company planned no purchases in 2026.
- **Delisting risk:** EDGAR's list shows no delisting notice (8-K Item 3.01) for this company.

## 8. Ideas

Each idea needs a group of small banks, such as `small-banks`. One stock can't test any of them.

- **Several insiders who buy after a large fall.** Find a small bank that falls 10% or more in one day. Hold it for six months when three or more insiders buy on the market in the next 10 sessions. Source: section 2, where seven insiders bought in May 2023, and Lakonishok and Lee (2001), #910. It counts as a trial in the family of `insider-net-buyers`. Refuted if the return over an equal-weighted basket is not above zero by two standard errors, net of costs. `data_through: 2026-12-31`.
- **Banks whose bad loans jump.** Each quarter, avoid the small banks whose loans on nonaccrual rose most against equity, and hold the others. Source: section 1, where these loans rose from USD 12.0 million to USD 40.7 million in nine months. It needs a field for these loans in `sec-xbrl`. Refuted if the banks that it avoids do not trail the others by two standard errors after costs. `data_through: 2026-12-31`.
- **Earnings surprises without the one-time gains.** Run `pead-small-banks-sue` with the surprise against the analysts' consensus, in place of the change from a year before. Source: section 5, and the consensus in `alpha-vantage-earnings`, which has no delisted banks. So the test must use the same surviving banks for both rules. It is a trial in the family `pead-sp100-sue`. Refuted if it does not beat the equal-weighted group of those banks by two standard errors after costs. `data_through: 2026-12-31`.
- **Material impairments at small banks.** Avoid a small bank for 60 sessions after an 8-K under Item 2.06. Source: section 7, where the price fell 14.2% from 2026-10-16 to 2026-12-15, while other small banks fell too. It needs Item 2.06 in `sec-edgar`. Refuted if these banks do not trail the basket by two standard errors. `data_through: 2026-12-31`.
