---
ticker: HPR
written: 2027-01-01T22:55:00Z
quarter: 2027Q1
data_through: 2021-04-01
driver: ""
summary: >-
  HPR was HighPoint Resources, an oil producer in Colorado that took the place of Bill Barrett
  Corporation in March 2018. It lost 98% by April 2021, when it went through a planned
  bankruptcy and became shares of Bonanza Creek. In its last five months it closed above the
  value of those shares on every day. The project traded it only as a new stock sold short.
  It was not a new stock, so no strategy trades it now.
sources:
  - https://data.sec.gov/submissions/CIK0001725526.json
  - https://data.sec.gov/api/xbrl/companyfacts/CIK0001725526.json
  - https://www.sec.gov/Archives/edgar/data/1725526/000172552621000016/hpr-20201231.htm
  - https://www.sec.gov/Archives/edgar/data/1725526/000172552621000022/hpr-20201231.htm
  - https://www.sec.gov/Archives/edgar/data/1725526/000172552620000114/hpr-20200930.htm
  - https://www.sec.gov/Archives/edgar/data/1725526/000172552620000057/hpr-20200331.htm
  - https://www.sec.gov/Archives/edgar/data/1725526/000172552618000183/hpr-9302018x10xq.htm
  - https://www.sec.gov/Archives/edgar/data/1509589/000150958921000048/bcei-20210331.htm
  - https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://www.alphavantage.co/documentation/#dailyadj
---

## 1. What it is

`HPR` was the common stock of **HighPoint Resources Corporation**, a Delaware company (SEC CIK 1725526) with its office in Denver. It produced oil and gas in the Denver-Julesburg Basin of Colorado. It traded on the NYSE, and it no longer trades.

**It was an old company with a new symbol.** Bill Barrett Corporation combined with Fifth Creek on 2018-03-19. HighPoint became the successor, and each Bill Barrett share became one HighPoint share (10-K for 2020). Alpha Vantage has the older shares as `BBG`, with bars from 2004-12-10.

| Date | Event | Source |
| --- | --- | --- |
| 2018-03-19 | The merger closes, and `HPR` starts to trade | 10-K for 2020 |
| 2020-03-10 | The NYSE warns that the average close is below USD 1.00 | 10-K for 2020 |
| 2020-10-30 | A 1-for-50 reverse split | 10-K for 2020 |
| 2020-11-04 | The NYSE warns that the market value and the equity are too small | 10-K for 2020 |
| 2020-11-09 | The agreement to merge with Bonanza Creek | 10-K for 2020 |
| 2021-03-18 | A court confirms the prepackaged bankruptcy plan | Bonanza Creek 10-Q, 2021-03-31 |
| 2021-04-01 | The plan takes effect, and the last session | The same 10-Q, and our prices |

**The end.** Each `HPR` share became 0.11464 of a Bonanza Creek share. The former holders got about 487,952 shares in all. The holders of USD 625 million of `HPR`'s notes got 9,314,214 shares and USD 100 million of new notes. So the holders of the notes took most of what the company was worth.

| Item, USD million | 2018 | 2019 | 2020 |
| --- | ---: | ---: | ---: |
| Revenue | 453.0 | 452.7 | 250.3 |
| Net income | 121.2 | -134.8 | -1,164.0 |
| Cash from operations | 231.4 | 278.6 | 129.0 |
| Spending on wells and land | 453.6 | 426.4 | 122.9 |
| Long-term debt at the year's end | 617.4 | 758.9 | 760.4 |
| Equity at the year's end | 1,212.1 | 1,083.3 | -76.7 |

The table comes from the company's XBRL facts.

- **Size.** It produced 30,052 barrels of oil equivalent a day in 2020, and 34,351 in 2019. It had 4,288,087 shares on 2021-03-24.
- **Liquidity.** The median value traded was USD 7.8 million a day over the first 252 bars, and USD 1.7 million over the last 252.
- **Costs.** `registry/tickers/HPR.yaml` gives a spread of 30.72 basis points. The figure comes from a fit to the SEC's spreads of 2013, and not from a measurement. It is probably too low for 2020, when the market value was a few tens of millions of dollars.
- **Tax.** `open_familyoffice/costs/tax.py` treats it as an ordinary US share. The US uses the long-term rate after more than a year. The UK taxes the net gain under its share matching rules, and Australia halves a gain held for 12 months. New Zealand's default profile taxes the gain, and the UAE charges nothing. We did not read the tax rules for the exchange of 2021.

## 2. Who runs it

Nobody runs it now. This run was unattended, so it read the 10-K, the 10-K/A and the Form 4 data, and not the text of an 8-K. It did not search for lawsuits or enforcement against a person.

- **R. Scot Woodall, chief executive and president.**
  - Woodall rose from inside: senior vice president from April 2007, chief operating officer from July 2010, and chief executive from January 2013. Earlier jobs were at Amoco, Snyder Oil and Forest Oil (10-K/A, 2021-03-31).
  - Woodall's Form 4 filings show no purchase on the market. They show sales of about USD 278,000 in December 2020 and March 2021, at USD 8.31 to USD 12.97.
- **William M. Crawford, chief financial officer.** Crawford joined in 2004 from Schlumberger, and took this post in May 2018. Crawford bought four times from May to August 2019, for about USD 57,000.
- **Jim W. Mogg, chair from January 2013.** Mogg led DCP Midstream before, and also sat on the board of ONEOK (10-K/A).
- **Paul W. Geiger III, chief operating officer.** Geiger left on 2021-02-23, five weeks before the end. Geiger bought seven times in 2018 and 2019, for about USD 304,000.
- **The largest owner.** Fifth Creek Energy Company, which the investment firm NGP controls, held 46.6% of the shares. Two NGP partners, Scott A. Gieselman and Craig S. Glick, were directors.

**Nine insiders bought before the fall.** From May 2018 to August 2019, officers and directors made 25 purchases on the market, for about USD 1.45 million. They paid USD 1.15 to USD 6.38 a share. That is USD 57.50 to USD 319 after the reverse split, and the last close was USD 4.73. The data shows no purchase after August 2019. One officer sold in May 2018. All the other sales came from 2020-11-16 on, when the price rose 85.64%.

**Hindsight.** This account knows how the company ended. It describes these people, and shows no edge.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `alpha-vantage-prices` | 766 daily bars, 2018-03-19 to 2021-04-01 | No value for the exchange at the end |
| `alpha-vantage-listing-fees` | One fee to borrow, for 2018-06-26 | It counts the days from a false listing date |
| `sec-edgar`, `sec-text`, `sec-xbrl` | Filings and accounts of CIK 1725526 | Before March 2018, filings are under CIK 1172139 |
| `sec-insiders` | Form 4 trades | Share counts are as filed, before the split |
| `gdelt` | Nothing | No mention of the ticker |

Only the first two are in the ticker's registry file.

> **`HPR` was not a new stock on 2018-03-19.** The last close of `BBG` and the first close of `HPR` are the same: USD 4.84, or USD 242 after the split. So it left the basket `new-listings` on 2027-01-02, with 71 other old companies (#5221).

- **The split.** The vendor multiplies all bars before 2020-10-30 by 50. The high close of USD 370.50 was USD 7.41 on the day. A rule with a price floor must undo the split.
- **Accounts on two bases.** Filings before the split count about 212 million shares in 2018, and later filings count about 4.2 million for the same year. Diluted earnings a share change in the same way. So a rule that uses share data must put the filings on one basis.
- **The end.** The vendor gives no return for the exchange. At the last closes, 0.11464 of a Bonanza Creek share was worth USD 4.38, which is 7% below `HPR`'s USD 4.73. A backtest that sells at the last close is a little too good.
- **Gaps.** There is none over 7 days, and no bar has zero volume.
- **Survivorship:** the dataset's survivorship is `unknown` (`registry/datasets/alpha-vantage-prices.yaml`).

**Better sources:**

- **Daily fees to borrow** (paid, high impact): section 4 shows a price that only the cost or the risk of a short can explain.
- **CRSP** (paid, medium impact): one identifier for Bill Barrett and HighPoint, and a delisting return.

## 4. How it behaves

- **Return and risk.** The annual return is -72.64%, with a volatility of 154.51%. The Sharpe ratio over bills is -0.21 ± 0.57. The ratio is not lower because a few very large gains lift the mean.
- **Largest loss.** It lost 99.18% from 2018-05-21 to 2020-11-12, and never recovered.
- **Year by year.** It returned -48.6% in 2018 from the first close, -32.1% in 2019, -89.2% in 2020, and -48.4% in 2021.
- **Against the sector.** From the first close to the last, it returned -98.0%. The exploration fund XOP returned -32.6%, and crude oil futures (`CL`) returned -1.0%. So most of the loss was the company's own.
- **Shape.** The skew is 4.91 and the kurtosis 52.30. The tail exponent of the gains is 1.51 ± 0.25. A figure below 2 means that the volatility itself is not stable, so read it with care.
- **Autocorrelation.** Lag 1 is 0.019, within its error of 0.036. The absolute returns have 0.244, so wild days cluster.
- **Calendar.** No weekday or month is clear. November has the highest mean, +2.102% ± 2.073%. Without two days of 2020 it is -0.38%. October is the lowest, at -1.857% ± 0.762%, but it is the worst of 12 months.
- **Market conditions.** Condition 3 has a mean of -5.097% ± 2.755%, from only 20 days.
- **Other assets.** The correlation with `SPY` is 0.264, and the beta is 1.80 ± 0.25. The correlation is 0.022 with `AGG`, 0.023 with `GLD` and 0.044 with `BTC-USD`. With XOP, by this report's own count, it is 0.38.
- **Dependency graph.** The latest build has no usable edge for `HPR`.

**The largest moves.** We have the times and item numbers of the 8-Ks, and not their text.

| Session | Return | Less SPY | What our data shows |
| --- | ---: | ---: | --- |
| 2019-09-16 | +32.37% | +32.68% | `CL` rose 14.68%, and XOP rose 10.80% |
| 2020-03-09 | -31.71% | -23.90% | `CL` fell 24.59%, and XOP fell 36.87% |
| 2020-06-08 | +88.57% | +87.36% | XOP rose 12.71%. No 8-K that day |
| 2020-11-09 | -36.38% | -37.64% | 8-K Item 1.01 at 08:21, before the open: the merger |
| 2020-11-16 | +85.64% | +84.39% | No 8-K. 17.7 million shares traded, four times the number in issue |
| 2020-11-19 | +65.16% | +64.74% | An owner's Schedule 13D at 06:01. No 8-K |
| 2021-03-24 | +118.79% | +119.30% | 8-K Item 1.03 (bankruptcy) at 06:09, before the open |

**The price stayed above the value of the deal.** The merger agreement fixed the number of Bonanza Creek shares (10-K for 2020). We multiplied 0.11464 by Bonanza Creek's close, which Alpha Vantage has under its later symbol, `CIVI`.

| Session | `HPR` close | Value of the exchange | `HPR` above it |
| --- | ---: | ---: | ---: |
| 2020-11-09 | 3.48 | 2.26 | 54% |
| 2020-11-12 | 3.05 | 2.35 | 30% |
| 2020-12-10 | 13.00 | 2.80 | 365% |
| 2021-03-12 | 8.08 | 4.00 | 102% |
| 2021-03-23 | 4.95 | 3.57 | 39% |
| 2021-03-24 | 10.83 | 3.89 | 178% |
| 2021-04-01 | 4.73 | 4.38 | 8% |

`HPR` closed above that value on all 99 sessions from 2020-11-09. The median gap was 279%. The holder of a share on 2021-03-24 paid USD 10.83 for about USD 3.89 of Bonanza Creek, six days after the court confirmed the plan. The company itself warned that retail buyers and the closing of short positions could lift its price for a time (10-K, 2021-02-24).

**This gap is not a free profit.** A short at the close of 2020-11-09 lost more than twice its starting value by 2020-12-10. We have no fee to borrow for these days.

## 5. What drives it

- **The price of oil, but less than it seems.** Hedges covered 91% of its oil in 2020. It sold oil at USD 34.62 a barrel, and got USD 53.25 after the hedges. So the hedges softened the fall in cash. They did not protect the value of wells that were not yet drilled. Our reviews of oil cover the whole stock market, and not one producer. See [Oil and the Stock Markets](../literature/oil-and-stock-markets.md) and [The Impact of Oil Price Shocks on the U.S. Stock Market](../literature/oil-shocks-stock-market.md).
- **Wells that cost more than they earned.** In 2018 and 2019 it spent USD 880.0 million on wells and land, and its operations brought in USD 510.1 million.
- **The write-down.** In the first quarter of 2020 it took a charge of USD 1,265.4 million on its properties. Equity fell from USD 1,083.3 million to USD 68.5 million in that quarter. Proved reserves fell from 127.4 to 50.8 million barrels of oil equivalent in the year, because it no longer counted any undrilled wells.
- **The bank's limit.** The lenders cut the borrowing base from USD 500 million to USD 250 million in May 2020, and to USD 185 million in November 2020. The limit depends on the reserves and the hedges, so it fell when the company needed it most.
- **Colorado's rules.** A ballot measure of November 2018, Proposition 112, would have affected more than two-thirds of its planned well pads (10-Q, 2018-09-30). Later, the state's law SB 19-181 let local governments set stricter limits (10-K for 2020).
- **The value of a share behind large debts.** The shares were like an option on the company. [Investing in Chapter 11 Stocks](../literature/review-5043.md) finds that old shares keep trading in bankruptcy, with severe average losses. The losses are larger where short sales are harder.
- **The deal.** [Risk arbitrage](../literature/merger-arbitrage-risk.md) buys a target below the value of an offer. `HPR` was the other way round. #5222 proposes a review of a paper on such gaps.

## 6. What the project knows

- **No strategy trades it now.** Until 2027-01-02, `new-listings-short` and `new-listings-short-drift` could, through the basket `new-listings`. They sell a new stock short from day 100 to day 200.
- **They had probably gained from `HPR` for a wrong reason.** At day 100, 2018-06-27, it met the limits on price, value traded, volatility and fee. It then returned -32.4% to 2018-10-05, and `IWM` returned -0.1%. The claim is about new stocks, and this was not one. We did not replay the trade. One position is 5% of the capital, so the effect on the record is small (#5221).
- **One portfolio holds the second strategy:** `fifteen-sources-new-listings`, with the verdict candidate. It could trade `HPR` through it until the same day.
- **No rule on insiders' trades covers it.** `insider-net-buyers` and `insider-open-market-buyers` trade the S&P 100.
- **Earlier draws.** No earlier draw in `registry/draws/` names `HPR`, and this is its first report.

## 7. This quarter

### The quarter's news

There is none. `HPR` stopped trading on 2021-04-01, and the company filed a Form 15 on 2021-04-19 to end its reports to the SEC. So no event of 2027Q1 can move the series. Section 4 gives the events of its last months.

**Sentiment:** not applicable. `scripts/ticker_news.py HPR` finds no `gdelt` mention of the ticker.

### Ahead

Nothing is scheduled up to 2027-06-30. The record can change only if Alpha Vantage changes its old bars.

## 8. Ideas

Nobody can trade `HPR` now. These ideas are for groups of companies, and each was formed with the full history in view.

- **Sell a target that trades above its exchange value, and buy the acquirer.** Take mergers paid only in shares. Enter when the target closes more than 20% above the value of the exchange, and hold to the close of the deal. Keep each position small, because the gap in `HPR` grew first. Source: section 4, and [Mitchell and Pulvino](../literature/merger-arbitrage-risk.md) for the usual trade. Refuted if the net return after the real fee to borrow is not above zero by two standard errors. `data_through: 2021-04-01`.
- **Test the new-stock short without successors.** Remove each company that only took the place of a listed one, and rerun the rule unchanged. Source: section 3, #5221. Refuted if, without them, the net return over bills is not above zero by two standard errors. `data_through: 2021-04-01`. **Done on 2027-01-02, and refuted:** the t from 2010 is 1.7 for `new-listings-short` and 1.8 for `new-listings-short-drift`.
- **Split insiders' purchases by the company's debt.** Nine insiders bought `HPR` far above its last close. Compare the 120-session return after purchases in companies with high and low debt to assets, from `sec-insiders` and `sec-xbrl`. Source: section 2. Refuted if the two groups do not differ by two standard errors. `data_through: 2021-04-01`.
- **Avoid a stock after a notice from its exchange.** The signal is an 8-K Item 3.01 in `sec-edgar` from a company that still trades. `HPR` filed one on 2020-03-13, at USD 12.50, and fell to USD 3.05 by 2020-11-12. But it also reached USD 33.00 in between. Hold a small-company fund without these stocks for 120 sessions. Source: section 1. Refuted if the stocks with a notice do not return less than the fund by two standard errors, delisted ones included. `data_through: 2021-04-01`.
