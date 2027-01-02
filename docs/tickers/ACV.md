---
ticker: ACV
written: 2027-01-02T10:46:30Z
quarter: 2027Q1
data_through: 2026-12-31
driver: ""
summary: >-
  Virtus Diversified Income & Convertible Fund borrows to invest in convertible bonds and other securities.
  Its shares lost more than half their value in the 2020 crash.
  Our prices show what shareholders earned but cannot separate changes in the portfolio from changes in the discount to its value.
sources:
  - https://www.sec.gov/Archives/edgar/data/1636289/000119312526417811/d172361dncsrs.htm
  - https://ir.virtus.com/news/news-details/2026/Virtus-Diversified-Income--Convertible-Fund-Announces-Distribution-0b041e380/default.aspx
  - https://ir.virtus.com/news/news-details/2026/Virtus-Closed-End-Funds-Announce-Portfolio-Management-Changes/default.aspx
  - https://ir.virtus.com/news/news-details/2026/Virtus-Diversified-Income--Convertible-Fund-Announces-Special-Year-End-Distribution-and-Discloses-Sources-of-Distribution--Section-19a-Notice/default.aspx
  - https://www.nyse.com/trade/trading-information
---

## 1. What it is

`ACV` is a closed-end fund. Virtus says it normally puts at least 50% of managed assets in convertible securities. It can also hold shares and other income securities and sell covered calls. Its shares trade in dollars on the NYSE. The core session runs from 9:30 am to 4 pm Eastern time.

The July 31, 2026 report shows $105 million of debt against $282.61 million of net assets. Annual net expenses rose from 1.59% to 3.23% when the fund included interest. The ticker record gives a spread of 36.4 basis points and an annual borrow rate of 1.7667%. The spread makes frequent trades costly. Neither figure tells us how many shares can trade at that price.

The model in `open_familyoffice/costs/tax.py` applies US long-term rates after a year and halves eligible Australian gains after at least 12 months. It treats gains as income in New Zealand and charges no personal tax in the UAE. The UK matches purchases by date before it uses pooled cost. Offshore fund status can change UK gains to income. Check that status separately. Virtus says payments can include a return of capital. The US Form 1099-DIV gives the final tax split.

## 2. Who runs it

Virtus Investment Advisers LLC advises the fund. On December 4, 2026, Virtus said the agreement with Voya Investment Management Co. LLC would expire on December 31. The adviser would take over the convertible portfolio by January 1, 2027. Virtus kept the objectives, asset allocation and advisory fees unchanged.

## 3. The data

`yahoo-finance` supplies 2,921 daily bars from May 21, 2015 through December 31, 2026. The longest gap was four days in May 2015. Use the close only after the session ends. Yahoo adjusts closes for known splits and adjusted closes for dividends too. The store applies actions by ex-date as known then. Later corrections can change the history. We lack payment dates and tax categories in these bars.

**Survivorship:** Yahoo omits delisted assets. A comparison among funds that survive today can miss failures. We need daily net asset values with release times from Virtus to measure the discount. Historical quotes and depth would help estimate trade costs.

## 4. How it behaves

Across 2,920 returns the annual return was 10.41% and volatility was 25.10%. Sharpe over `DTB3` was 0.43 ± 0.29. The fund lost 53.61% from February 19 to March 18 in the 2020 pandemic crash. Recovery took 139 days. Prices alone cannot tell us how much came from forced sales or a wider discount.

Skew was −1.56 and kurtosis was 34.65 against 3 for a normal distribution. Hill estimates were 2.18 ± 0.18 for the lower tail and 2.48 ± 0.21 for the upper tail. Large moves tended to come together. At lags of 1, 5 and 21 sessions, absolute returns had correlations of 0.429, 0.357 and 0.065. Raw returns gave 0.027, −0.022 and −0.009.

Mean daily returns ranged from −0.013% on Mondays to 0.137% on Wednesdays and from −0.152% in September to 0.210% in November. In the profile's four `VIXCLS` and `T10Y2Y` groups, daily means were 0.086%, 0.081%, −1.320% and −0.615%. The last two groups had only 34 and 59 days.

| Benchmark | Correlation | Beta |
| --- | ---: | ---: |
| `SPY` | 0.666 | 0.94 |
| `AGG` | 0.244 | 1.17 |
| `GLD` | 0.123 | 0.19 |
| `BTC-USD` | 0.206 | 0.09 |

The latest dependency graph found no usable edge.

## 5. What drives it

A convertible can gain when the issuer's shares rise. Credit losses and the cost of debt can erode that gain. Shareholders also face a change in what buyers will pay for each dollar of assets. In the six months to July 31, 2026, the fund reported a 9.09% return on net assets and a loss of 0.16% at market prices. Shares began above net asset value and ended below it.

[Harvey and colleagues](../literature/impact-of-volatility-targeting.md) studied how to cut exposure when risk rises. The persistence of large moves makes that question relevant here. The spread could absorb the benefit.

## 6. What the project knows

No prior draw names `ACV`. No registered strategy or portfolio uses it, so there is no verdict for this fund.

## 7. This quarter

### The quarter's news

The last bar precedes the start of 2027 Q1. There are no sessions to assess this quarter. Sentiment is not applicable. `ticker_news.py` found no mentions in `gdelt`.

### Ahead

The December 18 notice set January 11 for payment of $1.154 per share. Shares already went ex-distribution on December 29. A buyer in January misses that payment.

The December 2 notice set two payments of $0.215 each. The January 14 and February 11 ex-dates have payment dates of January 28 and February 25. The notice gives no further dates through June. The planned term ends May 22, 2030, subject to a board extension of up to 12 months.

## 8. Ideas

**Hindsight.** These ideas use the full history. Test them on later observations.

- Following Harvey and colleagues, set exposure each month to 15% divided by annual volatility over the last 21 sessions. Cap it at 100% and hold bills with the rest. Reject if Sharpe after costs fails to beat a constant allocation with equal average exposure. data_through: 2026-12-31
- Based on the July report, buy at the next open after Virtus reports a discount of at least 5%. Sell when the discount closes. Reject if returns after costs fail to beat holding the fund over the same period with equal average exposure. data_through: 2026-12-31
