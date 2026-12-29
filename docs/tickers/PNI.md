---
ticker: PNI
written: 2026-12-28T22:48:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  PNI is a PIMCO closed-end fund of New York municipal bonds, bought with about 41% leverage.
  Its price was above the value of its holdings for most of its life, but has been about 11%
  below it since 2023. It has returned less than an unleveraged municipal bond ETF since 2007,
  with much larger losses.
sources:
  - https://www.sec.gov/Archives/edgar/data/0001170311/000119312526382373/d129194dncsrs.htm
  - https://www.sec.gov/Archives/edgar/data/1170311/000119312526094224/d935087dncsr.htm
  - https://www.sec.gov/Archives/edgar/data/1170311/000119312525118611/d931524d424b3.htm
  - https://www.sec.gov/Archives/edgar/data/1170311/000119312525209052/d79158d8k.htm
  - https://www.sec.gov/Archives/edgar/data/1140411/000119312526445392/d107902ddef14a.htm
  - https://www.sec.gov/Archives/edgar/data/1170311/000141036826126115/0001410368-26-126115-index.htm
  - https://www.sec.gov/Archives/edgar/data/70858/000007085826000559/0000070858-26-000559-index.htm
  - https://www.sec.gov/Archives/edgar/data/1170311/000107261326000885/0001072613-26-000885-index.htm
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=1170311&type=&dateb=&owner=include&count=40
  - https://www.gwkinvest.com/insight/municipal-bond/municipal-bond-snapshot-september-2026/
  - https://www.gwkinvest.com/insight/municipal-bond/municipal-bond-snapshot-october-2026/
  - https://www.gwkinvest.com/insight/municipal-bond/municipal-bond-snapshot-november-2026/
  - https://www.alliancebernstein.com/content/dam/global/insights/insights-external-pdf/2026/muniland/12-14-26-the-week-in-muniland.pdf
  - https://www.nylim.com/assets/documents/perspectives/muni-weekly-121526.pdf
  - https://www.blackrock.com/us/financial-professionals/insights/newyork-muni-commentary
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
  - https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
  - https://ideas.repec.org/a/bla/jfinan/v61y2006i6p3049-3067.html
  - https://ideas.repec.org/a/bla/jfnres/v47y2024i4p1207-1227.html
  - https://www.cboe.com/us/equities/market_statistics/rule605/
  - ftp://ftp3.interactivebrokers.com/usa.txt
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
---

## 1. What it is

`PNI` is the PIMCO New York Municipal Income Fund II, a US closed-end fund that trades on the NYSE in US dollars (`registry/tickers/PNI.yaml`). A closed-end fund has a fixed number of shares. Nobody can swap a share for its part of the holdings each day, as an ETF's dealers can. So the price can stay above or below the net asset value (NAV), which is the value of the holdings for each share.

- **Aim:** the fund seeks "current income exempt from federal, New York State and New York City income tax" (prospectus, May 2025). Some of the income can fall under the federal alternative minimum tax.
- **Holdings:** on 2026-06-30 the largest groups were bonds backed by income tax (15.1%), water revenue (8.7%), colleges (8.3%) and housing (8.3%). Tobacco settlement bonds were 6.6%, and loans were 8.8%.
- **A looser rule from October 2025:** the board cut the least share of New York bonds from 90% to 80% of net assets. The change took effect on 2025-10-20 (8-K of 2025-09-19).
- **Leverage:** 38.9% on 2026-06-30 (semiannual report). The fund borrows through preferred shares and tender option bonds, and it buys more bonds with the money.
- **Costs:** 3.53% of net assets a year in the first half of 2026. Without interest expense, the figure is 1.22%. The NAV is what is left after these costs.
- **A merger doubled the fund.** `PNI` took over two sister funds, PNF and PYN, at the close of 2025-08-01. It issued 12.7 million shares for $93.6 million of net assets, at NAV. Net assets went from $92.7 million at the end of 2024 to $186.8 million at the end of 2025.
- **Liquidity:** in the 252 sessions to 2026-12-24, the median volume was 53,950 shares a day, or about $370,000. `HQH`, a healthcare fund of the same kind, trades about $3.3 million ([HQH](HQH.md)).
- **Spread:** 43.3 basis points, from Cboe's Rule 605 statistics. That is about 27 days of the fund's payouts.
- **Borrow fee:** 5.20% a year, from the broker's list of 2026-12-27. The median of the 220 funds in the basket `closed-end-funds` is 1.4% ([review](../literature/exploiting-closed-end-fund-discounts.md)).
- **Commission:** the broker charges $0.005 a share, with a minimum of $1. At the last close of $6.13, that is about 8 basis points.

**Tax** (`open_familyoffice/costs/tax.py`, `open_familyoffice/offshore_funds/__init__.py`):

- **The exemption is a US one.** It covers the US federal, New York State and New York City income taxes. A holder who pays tax elsewhere gets the low yield of an exempt bond, and this repo has no source that gives them the exemption.
- **UK:** HMRC does not take the ordinary shares of a US closed-end fund as an offshore fund. So the project taxes a gain on `PNI` as a capital gain.
- **Australia:** the 50% discount applies to a gain on shares held for 12 months.
- **New Zealand:** a gain from trading is income.
- **UAE:** there is no personal tax on the gain.

## 2. Who runs it

PIMCO manages the fund. The names below are from the prospectus of May 2025 and the proxy statement of 2026-11-03.

- **Portfolio managers:** David Hammer and Kyle Christine, in May 2025.
  - Hammer rejoined PIMCO in 2015 from Morgan Stanley, where he was head of municipal trading.
  - Christine joined PIMCO in 2017. Before that, he traded high-yield and taxable municipal bonds at Morgan Stanley.
  - The parts of the filings that this report could read don't say when each began to manage `PNI`, or whether both still do.
- **President:** Eric D. Johnson, since July 2026. He is co-head of PIMCO's Americas Funds Business Group.
- **Treasurer:** Bijal Y. Parikh, since 2021. The semiannual report names the treasurer as the principal financial officer.
- **Chief legal officer:** Ryan G. Leshaw, since 2019.
- **Chair of the board:** Alan Rappaport, since January 2026, and a trustee since 2010. He was at U.S. Trust from 2001 to 2008, as chairman and president and then as vice chairman.

**Large holders.** Karpus Management, which City of London Investment Group controls, reported 5.85% of the common shares on 2026-09-30. It says that it doesn't aim to influence control of the fund. Bank of America held all of the preferred shares on 2026-10-30.

The registry gives `PNI` no filer number, so the project's `sec-insiders` has no trades by these people. The Form 4 filings of the quarter that this report read are Bank of America's, on the preferred shares.

## 3. The data

The price source is `yahoo-finance`, symbol `PNI`. It has 6,165 daily bars from 2002-06-26 to 2026-12-24. No gap is longer than 7 days.

The NAV is a second series from the same source, `XPNIX`. It has 5,981 values, from 2003-03-20 to 2026-12-24. So the discount is known for almost the whole history.

**Caveat: many net asset values repeat the day before.** On 1,287 of the 5,981 days, the NAV is the same as the day before. A quiet bond fund can do that with no error, because one cent is 0.15% of the NAV. But on 162 of those days the price moved by more than 1%, and only two of the 162 are since 2025.

**Survivorship:** `PNI` is here because it still trades. Its two sister funds, PNF and PYN, merged into it in 2025. The registry has neither, and the basket `closed-end-funds` holds only funds that trade in December 2026.

- **Payouts are rounded.** Yahoo gives $0.03 a month in 2026. The semiannual report shows $705,000 payable on 23.885 million shares, which is $0.0295. So our copy counts about 1.7% too much for each payout, or 0.1% a year of return.
- **Suspect moves:** the record of `closed-end-fund-discounts-within-type` flags one in this series, on 2020-03-12. The market broke that day, and the NAV fell 6.1%, so the move is probably real.
- **What our copy cannot show:** the holdings, the leverage on each day, and the cost of that leverage.

Better sources to consider:

| Dataset | Provider | Access | What it adds | Impact |
| --- | --- | --- | --- | --- |
| Fund holdings and borrowings (N-PORT) | SEC EDGAR | free | Each bond, the borrowings and the preferred shares, once a quarter | high |
| Closed-end funds that closed or merged | CRSP | paid | A sample with no survivorship bias, with PNF and PYN in it | high |
| Municipal bond yields by maturity | Municipal Market Data or Bloomberg | paid | The yield that drives the NAV, and its gap to Treasuries | high |

## 4. How it behaves

**Return and risk.** The fund returned 2.19% a year with 17.05% volatility. Its Sharpe ratio over bills is 0.11 ± 0.20, which can't be told from zero. The return counts each payout as if it were reinvested.

**It has had two large losses, and it is still in the second.** The largest was 59.92%, from 2007-04-24 to 2008-12-15, and it took 1,117 days to recover. The current one began on 2021-08-04, and the fund is still 33.8% below that peak.

| Phase | From | To | Return | Volatility a year |
| --- | --- | --- | ---: | ---: |
| First years | 2002-06-26 | 2007-04-24 | +44.5% | 10.8% |
| Fall in the financial crisis | 2007-04-24 | 2008-12-15 | −59.9% | 32.3% |
| Long rise as interest rates fell | 2008-12-15 | 2016-07-06 | +311.1% | 18.2% |
| Loss of the premium, then the 2020 crash | 2016-07-06 | 2020-03-18 | −27.6% | 16.4% |
| Rebound | 2020-03-18 | 2021-12-31 | +42.1% | 17.1% |
| Fall as interest rates rose | 2021-12-31 | 2023-10-31 | −41.2% | 16.2% |
| Since then | 2023-10-31 | 2026-12-24 | +18.0% | 10.1% |

The phases were chosen after the fact, from the chart.

**Extreme days come with market breaks.** The worst are 2020-03-18 (−14.8%), 2008-10-10 (−13.9%), 2020-03-12 (−13.5%) and 2008-12-01 (−12.0%). The best is 2008-12-17 (+17.5%). The kurtosis is 51.48 against 3 for a normal distribution, and the skew is −0.26. The tail exponents are 2.08 ± 0.12 for losses and 2.19 ± 0.12 for gains. So a fund that is quiet on most days has a few days as bad as a share's.

**Yesterday's return says nothing.** The autocorrelation at one day is −0.006, with a standard error of 0.013. The size of moves does persist: the figure for absolute returns is 0.363 at one day and 0.153 at 21 days.

**The calendar.** January has the highest monthly mean (0.192% ± 0.053% a day). Over whole months, the price returned 4.0% in the average January, and rose in 19 of 24. The NAV returned 1.6%, so more than half of the gain was a change in the discount. January 2009 alone was +27.8%. No weekday mean is more than 1.3 standard errors from zero. With 17 means to look at, one high one is not proof, but section 5 gives a reason for this one.

**Market conditions.** The mean day is 0.028% ± 0.015% in the calmest condition and −0.007% ± 0.020% in the next. In condition 3 it is −0.365% ± 0.169%, but that condition holds only 93 days. In condition 4 it is 0.097% ± 0.069%.

**What it moves with.** The profile gives a correlation of 0.230 and a beta of 0.21 ± 0.04 to `SPY`. To `AGG` they are 0.284 and 0.96 ± 0.21. The correlation is 0.090 to `GLD` and 0.103 to `BTC-USD`. These are the figures on weekly returns:

| Series | What it is | Correlation | Beta |
| --- | --- | ---: | ---: |
| `PML` | PIMCO's national municipal fund | 0.773 | 0.82 |
| `MYN` | A New York municipal closed-end fund | 0.756 | 1.09 |
| `VTN` | A New York municipal closed-end fund | 0.740 | 0.93 |
| `NAN` | A New York municipal closed-end fund | 0.734 | 1.05 |
| `NRK` | A New York municipal closed-end fund | 0.710 | 0.94 |
| `MUB` | A national municipal bond ETF | 0.590 | 1.95 |
| `TLT` | Long US Treasury bonds | 0.148 | 0.22 |

The beta of 1.95 to `MUB` shows the leverage and the long bonds. That risk was not paid for. From 2007-09-10, when `MUB` began, `PNI` returned 1.2% a year, its NAV 2.1% and `MUB` 2.8%. The four other New York funds in the table returned 2.8% to 3.5%.

**The discount.** Until 2020 the fund mostly traded at a premium. The price was above the NAV on 64% of all days, but on only 4% of the days since 2022. The largest premium was 21.6% on 2016-07-08, and the widest discount was 21.0% on 2008-10-10. These are the yearly means:

| Year | 2005 | 2008 | 2010 | 2012 | 2014 | 2016 | 2018 | 2020 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Price over NAV | +3.1% | +2.7% | +7.1% | +11.1% | +6.2% | +15.7% | +1.6% | −4.1% | −3.0% | −11.5% | −12.1% | −11.2% | −10.9% |

The gap changes very slowly. Its correlation with its own value is 0.91 after 21 trading days and 0.72 after 252. So the mean over the full history, +1.8%, is a poor guide to where the price goes next.

**The dependency graph** has no usable edge for `PNI` in its latest build.

## 5. What drives it

Four things make the return: municipal yields, the leverage, the discount and the payouts.

- **Municipal yields.** The NAV's weekly return has a correlation of 0.84 with `MUB` since 2008, against 0.32 with `TLT`. So the fund follows its own market much more than it follows Treasuries.
- **The leverage works both ways, and it costs more when short rates rise.** In the first half of 2026 the fund paid $2.1 million of interest, about twice its management fee of $1.1 million. The Federal Reserve raised its rate to between 4% and 4.25% on 2026-12-09.
- **Sales for tax losses at the end of the year.** Starks, Yong and Zheng (2006) find a January effect in municipal bond closed-end funds, but not in the bonds that they hold. They link it to sales for tax losses at the end of the year before. A study of 2024 adds 19 years and finds that the effect has become stronger in these funds. This report read only the two abstracts. The review is open as #4795.
- **The mood of private investors.** [Lee, Shleifer and Thaler](../literature/investor-sentiment-closed-end-fund-puzzle.md) explain the discount this way. Their monthly sample is stock funds only.
- **The discount returns to a normal level.** [Exploiting closed-end fund discounts](../literature/exploiting-closed-end-fund-discounts.md) finds that funds at a large discount go on to earn more. It estimates a half-life of 7.7 months, and its returns are before all costs. The slow gap in section 4 fits that badly: for `PNI`, the normal level itself moved.
- **The payouts have fallen.** The fund paid $0.792 a share a year from 2007 to 2016, and $0.36 a year since 2023 in Yahoo's figures. That is about 5.8% of the last price. In 2025, $0.03 of the $0.35 was a return of capital by the tax rules (semiannual report). From 2003-03-20 to 2026-12-24 the NAV fell from $14.50 to $6.89, and the fund paid $15.96 a share.

## 6. What the project knows

One strategy has `PNI` in its universe: `closed-end-fund-discounts-within-type`, through the basket `closed-end-funds`. Its verdict is "paper trade".

- **The rule:** each week it compares 220 funds with others of the same type. It buys those that are cheap against their own history, and sells short those that are dear. A fund's type is the ETF that its NAV moves with most.
- **The result:** 5.0% a year against bills' 4.1%, from 1980 to 2026. Its [paper](../../papers/closed-end-fund-discounts-within-type/README.md) finds that the edge is weaker from 2023, and that three years of stress give most of the profit.
- **What it says about `PNI`:** nothing on its own. The record gives no separate figure for this fund. The spread and the borrow fee in section 1 make `PNI` one of the dearer members to trade, above all on the short side.
- **Where the fund stands now:** the discount of 11.0% is 0.2 standard deviations wider than its mean of the last 252 days. So by its own history, it is neither cheap nor dear.

No portfolio lists `PNI`, and no earlier draw chose it. This is the project's first report on a municipal bond fund. The nearest are [HQH](HQH.md) and [BGR](BGR.md), on two other closed-end funds, and [TLT](TLT.md), on long Treasury bonds.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-24, `PNI` returned +1.6% with payouts, and its NAV +0.8%. The discount went from 11.6% to 11.0%. The quarter had two halves: the price gained 7.1% in October, then lost 4.4% in December.

| Return with payouts | `PNI` | NAV of `PNI` | `VTN` | `MYN` | `NRK` | `NAN` | `MUB` | `SPY` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| September 2026 | −9.7% | −7.7% | −12.0% | −8.9% | −9.5% | −9.2% | −3.5% | −0.3% |
| The quarter to 2026-12-24 | +1.6% | +0.8% | +5.2% | −0.4% | −6.4% | −6.4% | +1.5% | −2.6% |
| 2026 to 2026-12-24 | −6.2% | −7.6% | −9.6% | −7.7% | −9.1% | −13.7% | −2.1% | +9.8% |

**What came before.** In September 2026 tax-exempt yields rose by 50 to 100 basis points. GW&K names higher oil prices, strong data, a rate rise by the Fed and heavy sales for tax losses.

**The market in the quarter:**

- **October:** yields fell by 32 to 90 basis points, as worry about debt for AI spending led to a flight to safety (GW&K).
- **November:** municipal bonds made modest gains. Open-end funds lost more money than ETFs took in (GW&K).
- **December:** in the week to 2026-12-11, the Bloomberg Municipal Bond Index lost 0.78%, while Treasuries rose (New York Life). AllianceBernstein names outflows, the fifth week in a row, and sales for tax losses. Long bonds, which matter most here, had lost 1.67% in the month by then (New York Life).
- **New York:** BlackRock's note of 2026-10-30 puts the state's index at −4.24% for the year, 0.06 points behind the national one. It says that a large supply of new bonds kept New York yields high. This report found no change of credit rating for the state or the city, but it did not search each agency.

**The fund's own events:**

- **It swapped preferred shares for loans.** The preferred shares went from $131.9 million at the end of 2025 to $105.9 million on 2026-06-30 and $76.0 million on 2026-09-30. On 2026-09-30 it also had $38.4 million of borrowings. The two together were 41% of total assets, so the leverage had not fallen. The fund redeemed another $20.0 million of preferred shares on 2026-10-30.
- **Annual meeting on 2026-12-15:** the vote was on trustees only. The filings that this report read don't give the result.
- **No tender offer, buyback notice or rights offer** is in the SEC's list of the fund's filings for the quarter.

The returns below are from `scripts/ticker_news.py`. The FOMC's statements came at 14:00 ET, during the session.

| Session | What happened | Return | Less `SPY` | Less `MUB` |
| --- | --- | ---: | ---: | ---: |
| 2026-10-07 | No dated event in our sources | −1.64% | −1.40% | −1.14% |
| 2026-10-15 | The quarter's largest rise. `MUB` also rose 0.8% | +2.13% | +1.85% | +1.31% |
| 2026-10-28 | The FOMC held its rate at 3.75% to 4% | −0.46% | −0.81% | −0.36% |
| 2026-10-30 | The fund redeemed 200 preferred shares. The holder reported it on 2026-11-03 | +0.93% | +2.70% | +0.62% |
| 2026-11-12 | The quarter's largest fall. `MUB` also fell 0.8% | −1.82% | −1.47% | −0.99% |
| 2026-12-01 | `MUB` also fell 0.6% | −1.24% | −2.08% | −0.60% |
| 2026-12-09 | The FOMC raised its rate to between 4% and 4.25% | −0.64% | −0.69% | −0.63% |
| 2026-12-15 | Annual meeting | −0.16% | +1.11% | −0.17% |

On each of the large days, `PNI` moved the same way as `MUB` and further. That is what a beta near 2 gives.

Sentiment: not applicable. `gdelt` has no series for `PNI`.

### Ahead

- **Payouts:** the last 12 each came once a month, with an ex-date between the 11th and the 13th. So the middle of January 2027 is likely. This report could not open PIMCO's notices.
- **FOMC statements:** 2027-01-27 and 2027-03-17, at 14:00 ET. The March meeting also has projections. AllianceBernstein expects a rise of 25 basis points at each. A rise would add to the cost of the leverage.
- **January's cash:** New York Life expects about $32.7 billion of tax-exempt principal and interest to return to investors in January. AllianceBernstein expects sales for tax losses to fade in 2027.
- **The annual report:** the one for 2025 was filed on 2026-03-05. The next should give the new mix of loans and preferred shares.
- **Merger risk is low but real.** PIMCO merged two sister funds into this one in 2025. This report found no notice of another merger, or of an end date.

## 8. Ideas

**Hindsight.** Each idea comes from the full history to 2026-12-24, and none is evidence of an edge. The first three read the discount or trade the same funds, so each counts as a trial in the family of `closed-end-fund-discounts-within-type`.

- **Buy the year's losers among municipal funds before January.** Rank the basket's municipal funds by their price return of the year, five trading days before the end of December. Buy the worst fifth, in equal weights. Sell them at the end of January, and hold bills for the rest of the year. Source: Starks, Yong and Zheng (2006) and section 4. Refuted if it does not beat all of the municipal funds held over the same weeks, after costs and tax. Also refuted if it does no better than `MUB` once January 2009 is left out. There is one trade a year, so the test will be weak. `data_through: 2026-12-24`.
- **Hold the cheapest of the New York funds.** Each week, score `PNI`, `NRK`, `NAN`, `MYN` and `VTN` by the discount less its own 252-day mean, in standard deviations. Hold the one with the lowest score, and switch only when the scores differ by more than one. Source: Patro, Piccotti and Wu (2017) and section 7, where the five returned between −6.4% and +5.2% in one quarter. Refuted if it does not beat 1/N of the five after costs and tax, or if it fails StepM. `data_through: 2026-12-24`.
- **Sell the fund for the ETF when it trades at a premium.** Hold `PNI` when its price is below its NAV, and `MUB` when it is above. Source: section 4, where the fund lost its premium after 2016. Refuted if it does not beat `MUB` held at all times after costs and tax. The rule comes from the chart, so also run it on `PML`, `PCQ` and `MYN`. If it fails on two of the three, `PNI` was luck. `data_through: 2026-12-24`.
- **Hold leverage only when short rates aren't rising.** Hold `PNI` when the three-month bill rate `DTB3` is at or below its level of 126 days before, and `MUB` otherwise. Source: section 5, on the cost of the leverage. Refuted if its Sharpe ratio over bills does not beat `MUB`'s after costs and tax. Also refuted if the same rule fails on `PML`. `data_through: 2026-12-24`.
