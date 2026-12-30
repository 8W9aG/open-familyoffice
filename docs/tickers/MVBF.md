---
ticker: MVBF
written: 2026-12-30T04:51:32Z
quarter: 2026Q4
data_through: 2026-12-29
driver: ""
summary: >-
  MVB Financial Corp is a small West Virginia bank holding company listed on Nasdaq. Its price
  fell 14.36% on 2026-10-30, the session after it reported a weak third quarter, and it ended
  our data below its book value per share. Our prices before 2017 are too sparse for a daily
  test, and no rule in the project trades the stock today.
sources:
  - https://data.sec.gov/submissions/CIK0001277902.json
  - https://data.sec.gov/api/xbrl/companyfacts/CIK0001277902.json
  - https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets
  - https://www.alphavantage.co/documentation/#earnings
---

## 1. What it is

MVB Financial Corp (`MVBF`, CIK `1277902`) is an operating company that the SEC classes under state commercial banks (SIC 6022). It is incorporated in West Virginia, and its office is in Fairmont, West Virginia. Its fiscal year ends on December 31. EDGAR's submissions file gives these facts, and it lists the shares on Nasdaq.

The figures below come from the company's XBRL facts. The third-quarter 10-Q was accepted on 2026-11-04.

| Item | 2025-09-30 | 2025-12-31 | 2026-06-30 | 2026-09-30 |
| --- | ---: | ---: | ---: | ---: |
| Total assets, USD million | 3,233.0 | 3,308.9 | 3,545.9 | 3,514.2 |
| Loans before the allowance, USD million | 2,259.4 | 2,343.2 | 2,476.4 | 2,520.2 |
| Loans on nonaccrual, USD million | 26.2 | 30.7 | 29.2 | 46.8 |
| Equity, USD million | 327.8 | 334.0 | 344.5 | 329.7 |

- **Size.** The company had 13,003,481 shares on 2026-11-03. At the close of USD 19.83 on 2026-12-29, that is a market value of about USD 258 million. Equity on 2026-09-30 was about USD 25.35 a share, so the price was about 0.78 times book value.
- **Liquidity.** The median daily value traded over the last 252 bars was USD 1.28 million, or about 47,700 shares. A large order would be a large share of a day's volume.
- **Costs.** `registry/tickers/MVBF.yaml` has no quoted spread. So the harness charges its estimate from daily highs and lows ([Abdi and Ranaldo](../literature/abdi-ranaldo-chl-spread.md)), and the usual commission in `open_familyoffice/costs/costs.py`.
- **Tax.** `open_familyoffice/costs/tax.py` treats the shares as an ordinary stock. The US rules tax a gain held for 365 days or less as income. The UK rules tax net gains above GBP 3,000 a year at the gains rate. The Australian rules halve a gain held for more than 12 months. The New Zealand rules tax every gain as income.

## 2. Who runs it

The names and titles below come from Form 4 filings, through the SEC's insider data sets and the XML of recent filings. We read the second quarter of each year from 2014 to 2023, and every quarter from 2024. This run was unattended and read no proxy statement, so it gives no biographies, earlier employers, pay or legal history.

- **Larry F. Mazza, president and chief executive officer.** Mazza is also a director. Form 4 filings name Mazza as an executive officer in 2017, as president and chief executive in 2019, and as president and chief executive again in June 2026. Our copy doesn't show when or how Mazza took the job.
- **Michael R. Sumbs, chief financial officer.** Sumbs first appears with this title in a filing of the third quarter of 2025. The company filed 8-Ks under Item 5.02 (changes of officers and directors) on 2025-06-05 and 2025-07-11. We didn't read their text, so we can't say which one names Sumbs.
- **Donald T. Robinson, the finance chief before Sumbs.** Robinson was chief financial officer in the filings of 2017 to 2021, president in 2022, and president and chief financial officer from 2023 to the second quarter of 2025. Robinson files no Form 4 in the later quarters that we read.
- **Julie A. O'Connor, chief risk and compliance officer.** O'Connor's first Form 4 with this title is for 2026-11-05. The company filed an 8-K under Item 5.02 for the same date. J. Ryan Rodriguez signed as chief risk and legal officer in May 2026. We don't know Rodriguez's present role.
- **The chair.** Form 4 marks a director but not the chair, so our data don't name the present chair.

**Trades on the open market, from 2024 to 2026-12-29:**

| Trade date | Person | Side | Shares | Price, USD |
| --- | --- | --- | ---: | ---: |
| 2025-03-11 | Mazza | bought | 5,818 | not stated |
| 2025-03-11 and 2025-03-14 | Robinson | bought | 2,900 | 17.23 for the second half |
| 2025-03-11 and 2025-03-12 | Directors Herrick, Maculaitis and Becker | bought | 9,030 | 17.08 for Maculaitis's 250 |
| 2025-03-12 | Giorgio, chief information officer | bought | 5,700 | 17.60 |
| 2025-05-01 | Mazza | sold | 6,962 | 17.49 |
| 2025-05-01 | Greathouse, chief administrative officer | sold | 1,285 | 17.49 |
| 2025-05-08 and 2025-05-12 | Rodriguez | bought | 5,250 | 18.00 to 19.15 |
| 2025-11-03 | Sumbs | bought | 2,000 | 26.00 |
| 2025-12-05 | Cordella, a director | bought | 500 | 27.70 |
| 2026-06-12 | Famularo, a director | bought | 1,835 | not stated |

Rodriguez filed three forms in May 2025. Two of them report 1,125 shares on the same date at USD 19.15 and USD 19.20. The table counts that trade once, because the later form can restate the earlier one. No Form 4 reports a purchase after the fall of 2026-10-30.

**Hindsight.** The purchases of March 2025 came before a rise, and this report knows it. They describe these people and don't show an edge.

## 3. The data

`MVBF` reads daily prices from `alpha-vantage-prices` and the times of filings from `sec-edgar`.

- **Sparse early years.** The series has 2,942 bars from 2008-08-22 to 2026-12-29. It has 74 gaps of more than 7 days, and the longest is 233 days, from 2009-12-22 to 2010-08-12. The first year with a bar on almost every session is 2017, with 237. There are 58 bars in 2013 and 118 in 2015. A return across a gap covers weeks or months, but the numbers block counts it as one return.
- **Days with no trade.** 81 bars have a volume of zero.
- **What the block's volatility means.** Its annual figure scales by the bars that exist in a year, about 160. With 252 sessions a year, the volatility from 2018 to 2026 is about 42%. Use this second figure for the stock of today.
- **Dividends.** The adjusted close holds 45 payouts from 2014-12-12 to 2026-12-01. The latest are about USD 0.17 a quarter, which matches the XBRL dividends per share.
- **Survivorship:** the ticker entered the registry with `rights-offering-companies`, whose members were chosen from filings and not from returns. But every member needed prices that we can still get. `alpha-vantage-prices` states that its survivorship is unknown.
- **Filing events are short.** `sec-edgar` reads only recent filings, back to 2013-07-24 for this company.
- **What would help.** `sec-xbrl`, `sec-insiders` and `alpha-vantage-earnings` all answer for this company, and this report uses them. The registry file names none of them, so a rule can't read them for `MVBF` yet. They are free or covered by a key that the project has. A quoted spread would also replace the estimate.

## 4. How it behaves

- **Return and risk.** The annual return is 6.65%, with an annual volatility of 34.48% (see section 3 for its scale). The Sharpe ratio over bills is 0.31 ± 0.23, so it is less than two standard errors from zero.
- **Losses.** The largest loss is 63.70%, from 2019-12-31 to 2020-03-23, recovered in 333 days. The price fell 31.42% on 2020-03-18 alone, in the COVID-19 crash. The highest close is USD 44.98, on 2021-05-17. The year 2022 returned -45.8%, and the price has not returned to that high.
- **Large gains.** The price rose 17.47% on 2021-02-19 and 14.55% on 2021-02-22, while SPY fell a little on both days. The company had filed its results (8-K Item 2.02) on 2021-02-18 at 16:05 New York time, so the first rise is the session after them. It rose 19.02% on 2024-11-06, the session after the US election, when SPY rose 2.49%.
- **Tails.** The skew is 0.99 and the kurtosis is 26.82. The tail exponents are 2.75 ± 0.23 for losses and 2.18 ± 0.18 for gains. Some of the largest gains are returns across long gaps, such as the 33.33% from 2008-08-22 to 2009-04-08.
- **Autocorrelation.** Lag 1 is -0.126, against a standard error of 0.018. In a stock that trades little, closes that jump between the bid and the ask give this sign with no profit to take. The absolute returns have 0.312 at lag 1 and 0.148 at lag 21, so calm and wild periods persist.
- **Calendar.** The highest day is Wednesday, at 0.188% ± 0.132%, and the highest month is July, at 0.338% ± 0.161%. July is just over two standard errors, but it is the best of 12 months, so chance can explain it.
- **Market conditions.** Condition 1 holds on 32.6% of days, with a mean of 0.203% ± 0.088%. Condition 3 has a mean of -1.272% ± 0.523%, but from 34 days only.
- **Other assets.** The correlation with SPY is 0.311, and the beta is 0.76 ± 0.08. The correlation is 0.111 with AGG, -0.021 with GLD and 0.093 with BTC-USD. Stale closes push these figures toward zero.
- **Dependency graph.** The latest build has no usable edge for `MVBF`.

## 5. What drives it

- **The lending margin.** Net interest income was USD 32.6 million in the third quarter of 2026, against USD 26.6 million a year before (XBRL facts). [Banking on Deposits](../literature/banking-on-deposits-maturity-transformation.md) finds that US banks match the rate sensitivity of their income and their costs, so margins move less than rates do. [The Deposits Channel](../literature/deposits-channel-monetary-policy.md) finds that deposits leave when the policy rate rises.
- **Rate surprises.** [Interest Rate Risk and Bank Equity Valuations](../literature/interest-rate-risk-bank-equity.md) finds that bank stocks fall after surprise rises in the level or the slope of rates, and more so for banks that rely on core deposits. Deposits were USD 3,087.8 million on 2026-09-30, or 88% of assets.
- **Bond losses in equity.** Other comprehensive income was a loss of USD 14.5 million in the third quarter of 2026. That is close to the fall in equity of USD 14.9 million in the same quarter.
- **Credit losses.** The provision for loans was USD 9.9 million in the third quarter of 2026, against USD 4.7 million in the second. Loans on nonaccrual rose from USD 29.2 million to USD 46.8 million.
- **Income that doesn't repeat.** Noninterest income was USD 34.6 million in the third quarter of 2025. In that quarter the company also reported a gain of USD 34.1 million on the sale of a business. It was USD 7.8 million a year later. So reported earnings per share of USD 1.32 and USD 0.03 don't compare the same business.
- **Size.** [Size Anomalies in U.S. Bank Stock Returns](../literature/bank-size-anomalies.md) finds that small and medium-sized banks earned higher risk-adjusted returns than the largest ones from 1970 to 2005. The authors link this to the state's implicit guarantee of large banks. [Size Matters, if You Control Your Junk](../literature/size-matters-control-junk.md) finds a size premium only after a control for quality. Neither paper says anything about one stock.

## 6. What the project knows

- **One strategy lists it.** `rights-offering-companies-short` names `MVBF` through its basket, and its verdict is rejected. It sells companies short while they sell rights to their holders.
- **Why it lists it.** The series `RIGHTS-OFFERINGS` holds a final prospectus of 2017-03-13 for this company. The record date was 2017-03-10, the rights expired on 2017-03-31, and the subscription price was USD 11.50. The close was USD 13.00 on 2017-03-14 and USD 12.75 on 2017-03-31.
- **Why it should not have traded it.** The rule needs a mean of USD 1 million traded a day over 60 sessions. By our count, the mean over the 60 bars before 2017-03-15 was about USD 0.77 million.
- **Warnings in that record.** The data-quality check flags 1,846 expected days missing and 2 suspect moves for `MVBF`. They don't change the verdict.
- **Related rules on other stocks.** `insider-net-buyers` is rejected, and `insider-open-market-buyers` is a candidate. Both trade members of the S&P 100, so they say nothing about a bank of this size.
- **Earlier draws.** No earlier draw in `registry/draws/` names `MVBF`, and this is its first report.

## 7. This quarter

### The quarter's news

From the close of 2026-09-30 to 2026-12-29, `MVBF` returned -31.3% with dividends, and SPY returned -3.5%. The times below are EDGAR's acceptance times, in New York time. The first five filings came after the close, so each belongs to the next session. The Form D came during the session of 2026-12-10.

| Session | Filing before it | Return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-10-30 | 8-K Item 2.02, third-quarter results, 2026-10-29 16:02 | -14.36% | -12.58% |
| 2026-11-05 | 10-Q for the third quarter, 2026-11-04 16:16 | -1.69% | +2.72% |
| 2026-11-10 | 8-K Item 5.02, a change of officers or directors, 2026-11-09 16:14 | -0.66% | -0.29% |
| 2026-11-19 | 8-K Item 7.01, a voluntary disclosure, 2026-11-18 16:30 | -2.38% | -0.42% |
| 2026-12-01 | 8-K Items 1.01 and 2.03, a material agreement and a new financial obligation, 2026-11-30 16:51 | -0.43% | -1.27% |
| 2026-12-10 | Form D, a private sale of securities, 2026-12-10 13:51 | -3.49% | -0.55% |
| 2026-12-11 | The session after the Form D | -4.47% | -4.72% |

- **The results.** `alpha-vantage-earnings` gives adjusted earnings of USD 0.04 a share, against a consensus of USD 0.41. The 10-Q gives diluted earnings of USD 0.03 a share. The provision and the nonaccrual loans in section 5 came from the 10-Q, six days after the results. We didn't read the results release, so we can't say how much of this it gave.
- **The fall went on.** The close was USD 29.74 on 2026-10-29, USD 25.47 on 2026-10-30 and USD 19.18 on 2026-12-16, the lowest of the quarter. SPY fell far less over the quarter. The filings that we list give no clear cause for the fall from the middle of November to the middle of December.
- **The new obligation.** We have the items of the 8-K of 2026-11-30, and not its text. So we don't know the amount or the lender. The company also filed Items 1.01 and 2.03 on 2026-02-26, and its subordinated debt fell from USD 74.0 million to USD 34.0 million in that quarter.
- **The Form D.** This form reports a sale of securities with no public offering, here under Rule 506(b). We have the entry in EDGAR's list, and not its amount or its buyers.
- **The dividend.** The shares went ex-dividend on 2026-12-01, for about USD 0.17.
- **Sentiment.** Not applicable: `gdelt` has no mention of this ticker.

### Ahead

These dates are guesses from the same filings of the last two years. The company has not confirmed them in the data that we read.

- **Fourth-quarter results: about the middle of February 2027.** They came on 2025-02-13 and 2026-02-12, both after the close. The provision and the nonaccrual loans are the figures to read.
- **The next dividend: ex-date near the end of February 2027.** The last ones were 2025-02-28 and 2026-02-27.
- **The 10-K: about the middle of March 2027.** The last ones were accepted on 2025-03-12 and 2026-03-12.
- **Delisting risk:** EDGAR's events show no delisting notice (8-K Item 3.01) for this company.

## 8. Ideas

Each idea needs a basket of small banks, chosen by a rule that uses no later returns. One stock can't test any of them. The registry has a start, because `rights-offering-companies` holds several other banks.

- **Drift after a bank's earnings surprise.** Hold small banks for 60 sessions after a positive surprise in `alpha-vantage-earnings`, and none after a negative one. Source: [Bernard and Thomas](../literature/post-earnings-drift.md), and the fall of `MVBF` after 2026-10-30. Refuted if the return over an equal-weighted basket is not above zero by two standard errors, net of the estimated spread. `data_through: 2026-12-29`.
- **Insiders who buy together at a small bank.** Hold a bank for six months after three or more insiders buy on the open market within a week. Source: the purchases of March 2025 in section 2, and the family of `insider-net-buyers`, in which it counts as a trial. Refuted if it does not beat the equal-weighted basket after costs, with the events of `MVBF` left out. `data_through: 2026-12-29`.
- **Banks below book value, with sound loans.** Each quarter, hold the banks with the lowest price to book value whose nonaccrual loans did not rise in the last filing. Source: [Size Matters, if You Control Your Junk](../literature/size-matters-control-junk.md), and section 1. It needs a nonaccrual field in `sec-xbrl`. Refuted if the control for loan quality adds nothing over price to book value alone. `data_through: 2026-12-29`.
- **Small banks after a rate surprise.** Hold small banks against SPY for the month after a Federal Reserve meeting at which the two-year yield fell, and bills otherwise. Source: [English, Van den Heuvel and Zakrajšek](../literature/interest-rate-risk-bank-equity.md). Refuted if the return after falls is not above the return after rises by two standard errors. `data_through: 2026-12-29`.
