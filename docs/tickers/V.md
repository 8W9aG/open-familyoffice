---
ticker: V
written: 2026-12-27T19:20:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  The common stock of Visa, a payments network that earns fees on card spending and lends no
  money itself. On 2026-12-24 it had its highest close in our copy, after a strong fourth quarter
  that Mastercard shared. Our fundamentals have no earnings per share or diluted share count for
  Visa, so many of our stock rules can't score it.
sources:
  - "Registry dataset yahoo-finance, series V (daily bars, dividends and the split, 2008-03-19 to 2026-12-24), and series SPY, MA, AXP, COF and PYPL"
  - "Registry dataset sec-text, the 10-K for the year to 2026-09-30 of CIK 1403161, accepted 2026-11-05 (accession 0001403161-26-000134): the cover, Items 1, 1A, 5, 7 and 9B, Notes 5, 10, 14, 15 and 20, and the signatures"
  - "Registry dataset sec-text, the 10-K for the year to 2025-09-30 of CIK 1403161, accepted 2025-11-06 (accession 0001403161-25-000089): share repurchases"
  - "Registry dataset sec-text, the 10-K for the year to 2024-09-30 of CIK 1403161, accepted 2024-11-13 (accession 0001403161-24-000058): the signatures"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2024-06-30 of CIK 1403161, accepted 2024-07-23 (accession 0001403161-24-000041): trading plans"
  - "Registry dataset sec-text, the 10-K for the year to 2023-09-30 of CIK 1403161, accepted 2023-11-15 (accession 0001403161-23-000099): the signatures"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2023-06-30 of CIK 1403161, accepted 2023-07-25 (accession 0001403161-23-000072): the signatures and the exhibits"
  - "Registry dataset sec-text, the 10-Qs of CIK 1403161 accepted on 2023-01-27 and 2023-04-26: the signatures"
  - "Registry dataset sec-text, the 10-K for the year to 2016-09-30 of CIK 1403161, accepted 2016-11-15: the change of chief executive"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2016-06-30 of CIK 1403161, accepted 2016-07-25: Visa Europe"
  - "Registry dataset sec-text, the 10-K for the year to 2013-09-30 of CIK 1403161, accepted 2013-11-22: the change of leadership"
  - "Registry dataset sec-text, the 10-Q for the quarter to 2011-06-30 of CIK 1403161, accepted 2011-07-29: debit interchange"
  - "Registry dataset sec-text, the 10-K for the year to 2008-09-30 of CIK 1403161, accepted 2008-11-21, and the 10-Q accepted 2008-05-13: the reorganization and the initial public offering"
  - "Registry dataset sec-edgar, series 1403161 (filing events, 2016-01-28 to 2026-12-04), and series 1141391 (Mastercard)"
  - "Registry dataset sec-insiders, series 1403161 (Form 4 daily sums, 2008-03-20 to 2026-12-14)"
  - "Registry dataset sec-insider-owners, series 1403161 (Form 4 trades by owner, 2008-03-25 to 2026-12-04)"
  - "Registry dataset sec-xbrl, series 1403161.* (revenue, operating_income, net_income, operating_cash_flow, assets, equity, shares_outstanding)"
  - "Registry dataset alpha-vantage-earnings, series V"
  - "Registry dataset index-history, series sp100.V"
  - "Registry dataset gdelt, series V@hourly and _all@hourly"
  - registry/tickers/V.yaml
  - "backtests/*.json for the units in section 6"
  - docs/literature/share-repurchase-underreaction.md
  - docs/literature/gross-profitability-premium.md
  - docs/literature/post-earnings-drift.md
  - docs/literature/earnings-announcement-premium.md
  - docs/literature/pairs-trading.md
  - docs/literature/simple-pairs-trading.md
  - docs/literature/weekly-reversal-lehmann.md
---

## 1. What it is

`V` is the class A common stock of Visa Inc. (SEC CIK 1403161). It trades on the NYSE in US dollars (`registry/tickers/V.yaml`). Non-affiliates held class A shares worth about $501.7 billion on 2026-03-31, at a close of $302.24 (the 10-K). The same number of shares would be worth about $743 billion at the close of $447.41 on 2026-12-24. The company has bought back shares since March, so the true value is lower.

An unattended run wrote this report, so it fetched no web page. "The 10-K" is the one for the year to 2026-09-30, accepted on 2026-11-05. Visa's fiscal year ends on 30 September. So "fiscal 2026" ended before the quarter of section 7 began.

**Business.**

- **Visa runs a payments network.** It authorizes, clears and settles payments between the cardholder's bank and the merchant's bank. In fiscal 2026 it processed 281 billion transactions, and its total volume was $18 trillion (the 10-K).
- **It lends nothing.** Visa does not issue cards, extend credit or set the cardholder's rates and fees. So a rise in unpaid card debt hurts the banks first, not Visa.
- **It earns fees on spending.** Service revenue follows the dollar volume of payments. Data processing revenue follows the number of transactions. Payments across a border earn an extra fee. Visa pays part of this back to its clients as incentives.
- **Services are a growing part.** Revenue from value-added services was $14.2 billion in fiscal 2026, up 31%. That was about 31% of net revenue.
- **A few clients matter much.** One client gave 11% of net revenue in each of the last three years. The 10-K does not name it.
- **Rivals** include Mastercard, American Express, JCB, UnionPay, and Discover, which Capital One owns.
- **Purchases.** Visa bought Prisma and Newpay in Argentina for $1.5 billion in February 2026. In August 2026 it agreed to buy BioCatch, which detects fraud, for $2.4 billion in cash. That deal still needs regulators.

**How it became a public company.** Visa was a group of companies owned by their member banks. They joined into Visa Inc. in October 2007 (the 10-K for 2008). The initial public offering of March 2008 sold 446.6 million class A shares at $44 (the 10-Q of May 2008). It bought Visa Europe on 2016-06-21. The stock split four for one in March 2015 (`yahoo-finance`).

**The class B shares pay for the old US lawsuits.** This is the unusual part of the share structure. Class B shares do not trade, and convert into class A at a rate that can fall. When Visa pays money into escrow for the US merchant cases, that rate falls. So the class B holders bear the cost, and the class A holders mostly do not. In May 2026, Visa let holders exchange class B shares, partly for class C shares that they can sell freely (the 10-K).

**Results, as filed.** `sec-xbrl` gives these yearly values:

| Fiscal year | Net revenue | Operating income | Net income | Operating cash flow |
| --- | ---: | ---: | ---: | ---: |
| 2022 | $29.3 billion | $18.8 billion | $15.0 billion | $18.8 billion |
| 2023 | $32.7 billion | $21.0 billion | $17.3 billion | $20.8 billion |
| 2024 | $35.9 billion | $23.6 billion | $19.7 billion | $20.0 billion |
| 2025 | $40.0 billion | $24.0 billion | $20.1 billion | $23.1 billion |
| 2026 | $45.9 billion | $28.1 billion | $23.5 billion | $23.7 billion |

So operating income was about 61% of net revenue in fiscal 2026. The table has no earnings per share, because our copy has none (section 3).

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 6.78 million shares, or about $2.4 billion (`yahoo-finance`). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum. At $447.41 a share, that is about 0.11 basis points. The registry gives `V` a quoted spread of 2.73 bp from 2013, from the SEC's market data (`registry/tickers/V.yaml`). So the spread is the larger cost.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE) (`open_familyoffice/withholding/`). The dividend is $0.78 a quarter, up from $0.67. That is $3.12 a year, about 0.7% at $447.41, so the tax on it matters little.

## 2. Who runs it

The 10-K has no table of executive officers, and sends the reader to the proxy statement. Our copy has no proxy statement, and no 8-K Item 5.02 event for Visa. So the facts here come from signatures, exhibit lists and short passages in the filings. This report gives no ages, no pay and few earlier jobs.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| Chief executive | Ryan McInerney | Between 2023-01-27 and 2023-04-26 | Promoted. President from 2013-06-03 |
| Chief financial officer | Chris Suh | Between 2023-07-25 and 2023-11-15 | Hired from outside. Offer letter of 2023-06-13 |
| Chair of the board | John F. Lundgren | Between 2023-11-15 and 2024-11-13 | Lead independent director before |

The dates in "Since" are the last filing that the earlier person signed and the first that the new one signed.

**Ryan McInerney** joined Visa as president on 2013-06-03 (the 10-K for 2013). So he was second in command for almost ten years before he took the top job. From 2023-04-26 to 2026-12-24, the stock returned 102% with dividends, against 92% for SPY and 91% for Mastercard. A history written today knows this result (*Hindsight caution*). Our filings do not give his earlier jobs.

**Chris Suh** followed Vasant Prabhu, who first signed a 10-K as chief financial officer in November 2015. Our filings do not say where Chris Suh worked before.

**John F. Lundgren** followed Alfred F. Kelly, Jr., who signed the 10-K of November 2023 as executive chairman. Since then the chair and the chief executive are different people, and the chair is not a manager.

**Earlier chief executives.** Alfred F. Kelly, Jr. took the job on 2016-12-01, from Charles Scharf, who had joined on 2012-11-01 (the 10-Ks for 2016 and 2013). Both changes had a handover: Charles Scharf stayed as an adviser for some months, and Alfred F. Kelly, Jr. stayed as executive chairman.

**Other officers** that the 10-K names are Peter Andreski, the chief accounting officer, and Paul D. Fabara, the chief risk and client services officer.

**Lawsuits against the officers.** A shareholder sued Visa and some current and former officers in November 2024. The claim was that they hid the conduct in the US Department of Justice's case (section 5). A court dismissed it on 2026-06-29, with no leave to amend. Three related suits on behalf of the company were closed on 2026-09-21, after the plaintiffs withdrew them (the 10-K). They may be filed again. The filings that this report read name no restatement.

**Insiders' trades.** `sec-insiders` holds daily sums of Form 4 filings. `sec-insider-owners` holds each owner's number, not the name.

- **They sell, and do not buy.** Insiders sold $116.1 million in 2026 to 2026-12-14, against $145.9 million in 2025. The last open-market purchase was $84,096, filed on 2023-02-17.
- **The largest seller of 2026** is one officer, who sold $46.5 million. Of this, $14.7 million was filed on 2026-11-05 with no Rule 10b5-1 plan marked. Our copy does not name this person.
- **The chief executive sells often.** One owner is both an officer and a director, which fits only Ryan McInerney today. That owner sold $36.6 million in 2026. All of those filings are marked as under a Rule 10b5-1 plan. He had adopted an earlier plan in April 2024 (the 10-Q of July 2024).
- **In the fourth quarter** insiders sold $53.2 million, or 46% of the year's total. Most of it came after the results of 2026-10-27.
- **One plan ends soon.** Paul D. Fabara adopted a plan on 2026-07-31 to sell up to 26,200 shares by 2026-12-31 (the 10-K).

Officers who are paid in shares sell them as a matter of course. So these sales are a description, not a signal.

## 3. The data

The price source is `yahoo-finance`, symbol `V`: 4,723 daily bars from 2008-03-19, the first day of trading, to 2026-12-24.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, dividends and the 2015 split | No quotes |
| `sec-edgar` | Earnings releases (8-K Item 2.02) | Starts on 2016-01-28 (#2762) |
| `alpha-vantage-earnings` | 75 quarters of adjusted EPS, all with a consensus | The consensus is as the provider shows it today |
| `sec-xbrl` | Fundamentals as filed | No EPS and no diluted shares (below) |
| `sec-text` | The text of 10-K, 10-Q and S-1 filings from 2007 to 2026-11-05 | The tables of numbers are dropped. No 8-K or proxy text |
| `sec-insiders`, `sec-insider-owners` | Form 4 trades, by day and by owner | Numbers for owners, not names |
| `index-history` | S&P 100 membership | Not a member on the page of 2008-12-02, and a member on the page of 2012-09-23 |
| `sec-13f-filers`, `sec-13f-filer-sizes` | Funds' positions | Only quarterly, and known weeks later |
| `gdelt` | News mentions and emotions, from 2023Q1 | A match on the name |

- **No EPS and no diluted shares.** `sec-xbrl` has no `eps_diluted`, `eps_diluted_q` or `shares_diluted` for `V`. Of the S&P 100 tickers, only `BRK-B` has the same gap. Both have several classes of stock, so the likely cause is a value that is filed for each class (#4565). This report did not check that.
- **Equity and the share count are out of date.** `equity` stops at 2011-09-30, and `shares_outstanding` has two values, the last from January 2010. A rule that reads either one sees a number from another age.
- **No cost of goods sold.** Visa reports no such line, so there is no `cogs` series. The same is true of `MA`.
- **Results come after the close.** In 2026, each Item 2.02 8-K was accepted about five minutes after the close. So the next session takes the news, and `8-K 2.02 close` and `alpha-vantage-earnings` both use that session.
- **Two events in `sec-edgar` are not news about the stock.** The `25-NSE` of 2026-06-15 is a removal from listing. It fits the euro notes due June 2026 that Visa repaid, and the class A stock still trades. The `name change` of 2026-12-04 is probably the false event that #2851 describes.
- **Gaps:** none longer than five days.
- **Survivorship:** `V` is in the registry because it is an S&P 100 member. It is one of the best large US stocks since 2008, so a study of `V` alone says little about stocks in general.

**What our copy cannot show, and better sources:**

- **Diluted EPS and shares for class A** (`sec-xbrl`, free, high): needed by the rules in section 6.
- **Payments volume by region and by month** (the 10-K's tables and Visa's monthly reports, free, high): volume drives the fees. `sec-text` drops the tables.
- **Proxy statement and 8-K Item 5.02** (`sec-edgar`, free, medium): the officers' history, pay and exact dates.
- **Names on Form 4** (`sec-insiders`' source files, free, low): to name the largest seller.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py V` through 2026-12-24. They describe the past and test nothing.

- **Return and risk:** the stock returned 21.07% a year, at a volatility of 28.23%. Its Sharpe ratio over bills was 0.77 ± 0.23.
- **Largest loss:** 51.90%, from 2008-05-07 to 2009-01-20. It recovered in 332 days.
- **Shape:** the skew is 0.29 and the kurtosis 12.36, against 3 for a normal distribution. The tail exponents are 2.55 ± 0.17 for losses and 2.27 ± 0.15 for gains. So both tails are heavy.
- **Autocorrelation:** returns have −0.105 at lag 1, about 7 standard errors below zero. They have about zero at lags 5 and 21. Absolute returns have 0.292, 0.256 and 0.172, so volatility clusters. The standard error assumes equal volatility on all days, so it is too small here.
- **Calendar:** Wednesday has the highest daily mean (+0.158% ± 0.058%) and Monday the lowest (−0.034% ± 0.062%). April has the highest monthly mean (+0.235% ± 0.099%) and September the lowest (−0.095% ± 0.078%). These are the extremes of 17 means, so some large values are expected by chance.
- **Market conditions:** in condition 1 (calm) the daily mean is +0.141% ± 0.031%, with a standard deviation of 1.47%. In condition 4 it is −0.046% ± 0.140%, with a standard deviation of 2.90%.
- **Benchmarks:** the correlation with SPY is 0.667, with a beta of 0.96 ± 0.03. With AGG (−0.009) and GLD (−0.017) it is about zero, and with BTC-USD 0.158.
- **Dependency graph:** the latest build has no usable edge.

The rest of this section comes from the daily bars in `yahoo-finance`, not from the profile.

**Mastercard is almost the same bet.** The correlation of daily returns is 0.83 since 2008, and 0.88 in 2026. From the first close of `V` to 2026-12-24, both stocks returned about 3,520% with dividends, against 703% for SPY. With SPY the correlation in 2026 is only 0.24, the lowest of any year. So the two networks moved apart from the market this year.

**The largest moves.** The table has the ten worst and the ten best days. "Results" means that `alpha-vantage-earnings` dates a quarter's report to that session. "Not checked" means that this report found no source for that day.

| Date | V | SPY | MA | Event at the time |
| --- | ---: | ---: | ---: | --- |
| 2008-10-15 | −13.64% | −9.84% | −11.79% | Not checked. The market fell too |
| 2020-03-16 | −13.55% | −10.94% | −12.73% | The market's fall in the pandemic |
| 2010-12-16 | −12.67% | +0.58% | −10.32% | Not checked. Both networks fell alone (below) |
| 2009-01-20 | −10.53% | −5.28% | −7.05% | Not checked. The market fell too |
| 2010-05-14 | −9.88% | −1.81% | −8.55% | Not checked. Both networks fell |
| 2008-11-06 | −8.75% | −5.54% | −8.06% | Not checked. The market fell too |
| 2008-12-01 | −8.58% | −8.86% | −9.85% | Not checked. The market fell too |
| 2025-04-04 | −7.74% | −5.85% | −7.69% | Not checked. The market fell too |
| 2008-10-07 | −7.64% | −4.48% | −5.20% | Not checked. The market fell too |
| 2020-03-23 | −7.55% | −2.56% | −3.84% | The market's fall in the pandemic |
| 2011-06-29 | +15.00% | +0.86% | +11.31% | The Federal Reserve set the cap on debit interchange (below) |
| 2008-11-04 | +13.95% | +3.40% | +18.31% | Mastercard's results |
| 2008-03-20 | +13.89% | +1.84% | +5.75% | The second day of trading |
| 2020-03-24 | +13.84% | +9.06% | +16.61% | The market's recovery |
| 2008-10-13 | +13.21% | +14.52% | +14.43% | Not checked. The market rose too |
| 2020-04-06 | +11.58% | +6.72% | +12.20% | The market's recovery |
| 2022-01-28 | +10.60% | +2.48% | +9.12% | Results: EPS 6% above the consensus |
| 2014-10-30 | +10.24% | +0.64% | +9.40% | Results: EPS 4% above |
| 2020-03-13 | +9.84% | +8.55% | +11.81% | The market's recovery |
| 2009-02-05 | +9.38% | +1.49% | +14.05% | Results: EPS 25% above |

**Rules on fees explain some of the largest moves.** On 2011-06-29, the Federal Reserve set the cap on US debit interchange at 21 cents a transaction, plus 0.05% (the 10-Q of July 2011). `V` rose 15.00%. On 2010-12-16 both networks fell more than 10% while SPY rose. The filings say that the Federal Reserve had proposed caps by then, but give no day. So this report does not tie that fall to it.

**The US Department of Justice sued on 2024-09-24** over Visa's debit business. The stock fell 5.49% that day and 1.15% the next, while SPY changed by +0.29% and −0.22%. Mastercard fell 1.96% on the first day.

**Results days move the stock more than others.** On 75 results days since 2008, the average move less SPY's was 2.7% in either direction, against 0.8% on other days. On the 28 since 2020 it was 2.4%. The company beat the consensus in 69 of 75 quarters and missed by one cent in three. So a beat alone is no surprise. The consensus is as the provider shows it now, so this count may flatter the company.

**2026.** The stock returned 28.6% to 2026-12-24, against 9.8% for SPY and 20.8% for Mastercard. It first fell. From 2025-06-11 to 2026-03-27 it lost 20.4% with dividends, to a close of $295.52. Then it rose 51% in price. The largest move was +8.26% on 2026-04-29 (results). The largest falls were −4.50% on 2026-02-23 and −4.46% on 2026-01-13. Mastercard fell 5.77% and 3.76% on those days, so they were not about Visa alone. This report found no source for them.

## 5. What drives it

1. **Consumer spending in dollars.** In fiscal 2026, payments volume grew 10% and processed transactions grew 9%. Net revenue grew 15%, helped by services and by prices (the 10-K). A weaker dollar added about one point.
2. **Travel and purchases abroad.** Volume across borders grew 15%, without transactions inside Europe. It earns more than volume at home. That explains why the pandemic hurt: from 2020-02-19 to 2020-03-23 the stock lost 36%.
3. **Services.** They grew 31%, twice as fast as total net revenue. Part of this came from events: the Olympic Winter Games and the FIFA World Cup were both in fiscal 2026. That part may not repeat.
4. **The price of keeping clients.** Incentives to banks and merchants also grew, mainly with volume.
5. **Law on fees.** The main matters in the 10-K are:
   - **US Department of Justice.** Its case of 2024-09-24 says that Visa monopolizes US debit networks. A court refused to dismiss it on 2025-06-23. It asks for an order to stop the practices.
   - **US merchants.** Visa has settled with merchants that hold about 96% of the volume of those who left the 2018 settlement. A settlement on the network's rules got preliminary approval on 2026-06-09. The class B shares cover money damages in these cases, but not a forced change of rules.
   - **US debit cap.** Federal courts disagree on the Federal Reserve's cap. It could fall much lower. A bill in Congress would make large banks offer a choice of network on credit cards.
   - **UK and Europe.** A UK tribunal found in June 2025 that certain interchange fees restrict competition, and Visa has appealed. Claims in Europe add up to several billion euros. The European Commission opened a preliminary investigation of fees to merchants' banks in August 2024.
6. **Buybacks.** Visa bought 61 million shares for $20.5 billion in fiscal 2026, or about $336 each. In fiscal 2025 it bought 54 million for $18.2 billion. With $5.1 billion of dividends, it paid out more than its operating cash flow of $23.7 billion.
7. **New ways to pay.** The 10-K names stablecoins, real-time payments between bank accounts and AI, both as products and as sources of new competition.

**Literature.** Reviews that the project has:

- [Buybacks and underreaction](../literature/share-repurchase-underreaction.md): prices rise too little after a company announces a buyback. `share-count-shrink-sp100` tests it, but can't score `V` (section 6).
- [Gross profitability](../literature/gross-profitability-premium.md): profitable firms earn more. The measure needs a cost of goods sold, which `V` does not report.
- [Post-earnings drift](../literature/post-earnings-drift.md): prices keep moving in the direction of a surprise.
- [The earnings announcement premium](../literature/earnings-announcement-premium.md): stocks earn more in months when they report.
- [Pairs trading](../literature/pairs-trading.md) and [whether it still works](../literature/simple-pairs-trading.md): two stocks that move together can part and then meet again. The second paper finds that the profit shrank. `V` and `MA` are such a pair.
- [Weekly reversal](../literature/weekly-reversal-lehmann.md): last week's losers do better in the next week, before costs.
- [Earnings news and linked companies](../../papers/event-spillovers-sp100/README.md): the project's paper finds no tradable move in S&P 100 companies whose returns are most alike. So Mastercard's results give no known rule for `V`.

This report cites no paper that lacks a review or an open issue.

## 6. What the project knows

The strategies below have `V` in their universe. None trades it alone, so no verdict is about `V` itself. Most hold S&P 100 members as known at the time, and our copy has `V` as a member from the page of 2012-09-23. This report did not check how often each held it.

The table gives the strategies' results in `backtests/`, net of costs and before UK tax. It sets them against buy and hold of the same universe where the record has it.

| Strategy | Start | Net return a year | Net Sharpe | Buy and hold Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009 | 21.9% | 1.01 | 0.96 | candidate |
| `sp100-buyback-capex-discipline` | 2010 | 14.0% | 0.88 | 0.95 | candidate |
| `sp100-gross-profitability-capex` | 2010 | 12.9% | 0.85 | 0.95 | candidate |
| `fund-net-sellers-skipped` | 2008 | 17.5% | 0.83 | 1.00 | candidate |
| `fund-net-sellers-kept` | 2008 | 16.3% | 0.81 | 1.00 | candidate |
| `share-count-shrink-sp100` | 2010 | 13.4% | 0.80 | 0.93 | candidate |
| `quality-profit-safety-sp100` | 2009 | 17.0% | 0.79 | 0.97 | candidate |
| `gross-profitability-sp100` | 2010 | 13.2% | 0.78 | 0.93 | candidate |
| `sp100-attention` | 2016 | 15.2% | 0.77 | 0.92 | candidate |
| `insider-open-market-buyers` | 2008 | 13.0% | 0.69 | 1.00 | candidate |
| `asset-growth-sp100` | 2010 | 13.0% | 0.68 | 0.93 | candidate |
| `fund-breadth-top-fifth` | 2008 | 10.9% | 0.67 | 1.00 | candidate |
| `pead-sp100-sue` | 2011 | 12.2% | 0.67 | 0.97 | candidate |
| `sp100-post-split-drift` | 2009 | 9.8% | 0.67 | 0.98 | candidate |
| `sp100-attention-spike-skip` | 2016 | 11.5% | 0.66 | 0.92 | candidate |
| `fund-copy-weighted-hashed` | 2008 | 8.8% | 0.63 | 0.99 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.3% | 0.63 | 0.96 | candidate |
| `fund-copy-amended-hashed` | 2008 | 8.2% | 0.59 | 0.99 | candidate |
| `fund-copy-amended-skilled` | 2008 | 8.1% | 0.59 | 0.99 | candidate |
| `fund-copy-hashed` | 2008 | 8.1% | 0.58 | 0.99 | candidate |
| `sp100-announcement-month` | 2009 | 11.0% | 0.58 | 0.97 | candidate |
| `fund-copy-weighted-skilled` | 2008 | 8.1% | 0.58 | 0.99 | candidate |
| `fund-copy-skilled` | 2008 | 8.0% | 0.58 | 0.99 | candidate |
| `insider-buyers-in-uptrend` | 2008 | 9.6% | 0.56 | 1.00 | candidate |
| `financial-comps-sp100` | 2010 | 10.8% | 0.53 | 0.96 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.6% | 0.45 | 0.91 | candidate |
| `emotion-sadness-tail-drop-21d` | 2023 | 20.3% | 1.02 | 0.94 | **rejected** |
| `har-news-hold-vol-managed-open-wide` | 2024 | 13.0% | 0.80 | 0.95 | **rejected** |
| `insider-copy-hashed` | 2008 | 17.0% | 0.80 | 1.00 | **rejected** |
| `graham-defensive-eight` | 2016 | 16.4% | 0.78 | 0.91 | **rejected** |
| `graham-defensive-count` | 2016 | 14.5% | 0.74 | 0.91 | **rejected** |
| `emotion-disgust-jump-21d` | 2023 | 13.8% | 0.69 | 0.94 | **rejected** |
| `graham-record-yield-momentum` | 2016 | 10.4% | 0.59 | 0.91 | **rejected** |
| `emotion-sadness-jump-21d` | 2023 | 12.6% | 0.58 | 0.94 | **rejected** |
| `fund-copy-resized-skilled` | 2008 | 7.7% | 0.56 | 0.99 | **rejected** |
| `insider-copy-purchases-hashed` | 2008 | 11.6% | 0.55 | 1.00 | **rejected** |
| `emotion-surprise-jump-21d` | 2023 | 11.8% | 0.55 | 0.94 | **rejected** |
| `fund-copy-resized-hashed` | 2008 | 7.4% | 0.53 | 0.99 | **rejected** |
| `insider-copy-opportunistic-hashed` | 2008 | 10.4% | 0.47 | 1.00 | **rejected** |
| `emotion-fear-jump-21d` | 2023 | 10.4% | 0.46 | 0.94 | **rejected** |
| `insider-copy-purchases-skilled` | 2008 | 9.3% | 0.44 | 1.00 | **rejected** |
| `insider-net-buyers` | 2008 | 8.7% | 0.42 | 1.00 | **rejected** |
| `har-hold-vol-managed-open` | 2024 | 8.2% | 0.42 | 0.95 | **rejected** |
| `har-news-hold-vol-managed-open` | 2024 | 8.2% | 0.41 | 0.95 | **rejected** |
| `insider-copy-opportunistic-skilled` | 2008 | 8.8% | 0.41 | 1.00 | **rejected** |
| `insider-copy-skilled` | 2008 | 8.3% | 0.39 | 1.00 | **rejected** |
| `har-news-vol-managed-open` | 2024 | 7.9% | 0.38 | 0.95 | **rejected** |
| `har-vol-managed-open` | 2024 | 7.9% | 0.38 | 0.95 | **rejected** |
| `sp100-calm-conditions` | 2008 | 5.8% | 0.38 | 0.98 | **rejected** |
| `emotion-anger-jump-21d` | 2023 | 9.0% | 0.36 | 0.94 | **rejected** |
| `emotion-anger-jump-5d` | 2023 | 8.7% | 0.34 | 1.00 | **rejected** |
| `emotion-disgust-jump-5d` | 2023 | 8.2% | 0.33 | 1.00 | **rejected** |
| `emotion-sadness-jump-5d` | 2023 | 7.4% | 0.25 | 1.00 | **rejected** |
| `sp100-gdelt-attention-exhaustion` | 2023 | 7.0% | 0.22 | 0.93 | **rejected** |
| `sp100-earnings-price-divergence` | 2010 | 2.7% | 0.17 | 0.96 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.17 | 0.99 | **rejected** |
| `emotion-surprise-jump-5d` | 2023 | 5.9% | 0.16 | 1.00 | **rejected** |
| `emotion-fear-jump-5d` | 2023 | 5.4% | 0.13 | 1.00 | **rejected** |
| `pead-sp100-next-announcement` | 2011 | −0.9% | 0.01 | 0.97 | **rejected** |
| `graham-defensive` | 2016 | 2.0% | −0.05 | 0.91 | **rejected** |
| `lazy-prices-sp100` | 2009 | 0.2% | −0.24 | 0.97 | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010 | −4.7% | −0.32 | none | **rejected** |
| `emotion-anticipation-jump-21d` | 2023 | −18.6% | −1.74 | 0.94 | **rejected** |
| `emotion-joy-jump-21d` | 2023 | −18.8% | −1.75 | 0.94 | **rejected** |
| `emotion-anticipation-jump-5d` | 2023 | −25.3% | −2.22 | 1.00 | **rejected** |
| `emotion-joy-jump-5d` | 2023 | −25.3% | −2.22 | 1.00 | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010 | 1.6% | none | nan | **rejected** |
| `sp100-post-inclusion-fade` | 1962 | 4.6% | none | nan | **rejected** |
| `sp100-weekly-reversal` | 2008 | −42.8% | −5.10 | none | **rejected** |

- **Rules on share counts skip `V`.** `share-count-shrink-sp100`, `sp100-buyback-capex-discipline` and `financial-comps-sp100` read `shares_diluted`, which our copy lacks (#4565). So a rule that looks for large buybacks can't choose a company that bought $20.5 billion in a year.
- **Rules on filed EPS skip it too.** These are the four `graham-` strategies, `sp100-earnings-price-divergence`, and `pead-sp100-sue`, which needs quarterly diluted EPS.
- **Rules on gross profit skip it.** `gross-profitability-sp100` and `sp100-gross-profitability-capex` need `cogs`.
- **`quality-profit-safety-sp100`** reads equity as filed. For `V` that is the value of 2011.
- **`insider-net-buyers`** compares insiders' purchases with their sales. For `V` there is almost never a purchase, so the rule would seldom choose it.

**Portfolios.** Nine hold one of these strategies. `eight-sources-equal-risk` and `eight-sources-past-risk` are paper trades and hold `gross-profitability-sp100`. `eight-sources-traded-bonds`, `equities-weekly-four-sources-minvar`, `equities-quarterly-invvol`, `crypto-monthly-paper-trades-hrp` and `bonds-daily-curve-carry-two-equity-rules-hrp` are candidates. `all-kinds-climbed-pool` is **rejected**, and so is `equities-daily-four-rules-hrp`.

**Earlier draws.** No earlier draw names `V`. `draw-1227184621`, this one, is its first research draw. The nearest company with a report is [MA](MA.md), of the same day.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-24. It is the first quarter of Visa's fiscal 2027. In unattended mode, this report read only the project's datasets, so it gives the events that they hold. The returns come from `scripts/ticker_news.py`, against SPY.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-09 | No company event in our data. MA rose 2.65% | — | +2.76% | +2.16% |
| 2026-10-22 | A UK class action for consumers over interchange fees was filed (the 10-K) | Our data does not give the time | +1.59% | +2.77% |
| 2026-10-28 | Results for the quarter to September (8-K accepted 2026-10-27 at 20:05 UTC), and a higher dividend | After the close, so this session | −0.31% | −0.66% |
| 2026-10-29 | Mastercard's results (8-K accepted 12:04 UTC). MA rose 4.16% | Before the open, so the same session | +2.48% | +2.86% |
| 2026-11-02 | No company event in our data. MA, AXP, COF and PYPL rose about 3% too | — | +2.88% | +3.36% |
| 2026-11-04 | No company event in our data. MA rose 3.94% | — | +3.84% | +2.19% |
| 2026-11-06 | The 10-K (accepted 2026-11-05 at 21:07 UTC) | After the close, so this session | +0.01% | −0.30% |
| 2026-11-10 | Ex-dividend date of the $0.78 dividend | Declared on 2026-10-27 (the 10-K) | +0.38% | +0.75% |
| 2026-11-20 | No company event in our data. SPY fell 3.64% | — | −0.09% | +3.55% |
| 2026-11-23 | No company event in our data. SPY rose 4.71% | — | +1.87% | −2.83% |
| 2026-11-24 | No company event in our data. MA rose 1.88% | — | +1.80% | +2.29% |
| 2026-12-17 | No company event in our data. SPY rose 3.30% | — | +1.12% | −2.19% |

- **The quarter's results.** Adjusted EPS was $3.48, against a consensus of $3.43 (`alpha-vantage-earnings`). The stock hardly moved.
- **The dividend** rose 16%, to $0.78 a quarter (the 10-K).
- **What else the 10-K told the market.** China's central bank approved Visa's application to prepare a domestic card clearing business in October 2026. Visa needs more approvals before it can start. Three merchants appealed on 2026-10-01 against a ruling that upheld the 2018 settlement's release of future claims. Visa also settled a case with Cardtronics over fees at cash machines.
- **Insiders** sold $53.2 million and bought nothing (section 2).
- **The stock** closed at $359.33 on 2026-09-30 and at $447.41 on 2026-12-24, a total return of 24.7%, while SPY lost 2.6%. The last close is its highest in our copy.
- **The rise was not Visa's alone, but it was not every card company's either.** Mastercard returned 24.5% in the same time. American Express returned 1.2% and Capital One lost 10.6%. Those two lend to cardholders, and the networks do not. That fits a market that worried about credit and not about spending. Our data does not show that this was the reason.

**News and emotions.** `gdelt` gives 11,760 mentions in 2026Q4 to 2026-12-08, on 69 days, or about 170 a day. The share was 18.1 per 10,000 articles, equal to the quarter before. Until 2026Q1 the share was never above 10.0.

**The name match is not sure.** The match is on the word "Visa", which is also a travel document. The share rose from 10.0 in 2026Q1 to 16.4 in 2026Q2, and our data does not say why. This report read no articles, so it can't say how many are about the company. Use the emotions with care: anger 4.66 words per 1,000, fear 2.53 and sadness 7.37, each inside its earlier range. The busiest days were 2026-11-20 (452 mentions), 2026-11-24 (387), 2026-10-09 (386), 2026-11-19 (386) and 2026-11-16 (335). None matches a company event in our data. The results day is not among them.

### Ahead

Known events from 2026-12-25 to the end of 2027Q1 (2027-03-31). Where a filing gives no date, the date below is a pattern of the store's past dates.

- **Results for the quarter to December 2026:** the last two came after the close on 2025-01-30 and 2026-01-29. So the next will probably come in late January 2027.
- **The dividend:** the last February ex-date was 2026-02-10. The next should be the second at $0.78, if the board declares it.
- **The proxy statement:** the 10-K says that it comes within 120 days of 2026-09-30, so by late January 2027. It will name the officers and directors, and give their pay.
- **BioCatch:** the purchase needs regulators. The 10-K gives no closing date.
- **Debt:** $2.75 billion of notes are due between April and September 2027, after this window (the 10-K).
- **Buybacks:** $24.4 billion was left to buy on 2026-09-30, a little more than a year at the last pace.
- **Courts:** the merchants' motion for final approval of the settlement on network rules was filed on 2026-07-15. The 10-K gives no date for a decision. It gives no trial date for the Department of Justice's case either.
- **Index:** `V` is an S&P 100 member as `index-history` knows it.
- **Data:** #4565 may add diluted EPS and shares.

**Company risk.** The store shows no announced split, spin-off or merger of Visa itself, and no sign of a delisting. The lawsuits of section 5 are the main known risk. Visa set aside $1.6 billion more for the US merchant cases in fiscal 2026.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`. One company gives too few events to test, so each idea uses many stocks.

- **Rerun the buyback rule when it can see every buyer.** `share-count-shrink-sp100` can't score `V` or `BRK-B` (section 6). Rule: after #4565, run the same rule with no other change. Source: [buybacks and underreaction](../literature/share-repurchase-underreaction.md). It is a trial in that strategy's family. Two more companies of about 100 should change little, so the null result is likely. Refuted if its net Sharpe ratio does not beat the old record's by more than the standard error, or if the DSR is under 0.95. `data_through: 2026-12-24`.
- **Buy a large member after a fall that no results day explains.** `V` fell 5.49% on the day of the Department of Justice's case, and 12.67% on 2010-12-16. Rule: find an S&P 100 member that falls 5% or more below SPY in a session that is not its results day. Buy it at the next close. Hold it for 21 sessions, and hold bills when there is no such stock. Source: [weekly reversal](../literature/weekly-reversal-lehmann.md). It is a trial in the family of `sp100-weekly-reversal`, which is rejected with a large loss after costs. This rule trades far less often. The benchmark is the S&P 100 in equal shares over the same sessions. Refuted if the net return is not above the benchmark, or if the DSR is under 0.95. `data_through: 2026-12-24`.
- **Trade the closest pairs inside one industry.** `V` and `MA` have a correlation of 0.83, and the same total return since 2008. Rule: each month, pair S&P 100 members of the same industry by the smallest distance over 12 months. Open a pair at two standard deviations, long the loser and short the winner, and close it when the prices cross or after six months. Source: [pairs trading](../literature/pairs-trading.md), and [a later test](../literature/simple-pairs-trading.md) of it. The one-sided rules `ko-pep-cola-pairs-reversion` and `xom-cvx-pairs-reversion` are both rejected, so expect little. Refuted if its net return over bills is not above zero by two standard errors, or if the DSR is under 0.95. `data_through: 2026-12-24`.
