---
ticker: USA
written: 2026-12-29T21:03:00Z
quarter: 2026Q4
data_through: 2026-12-28
driver: ""
summary: >-
  USA is a closed-end fund of large US shares, run by five outside managers. It pays out about
  10% of its net asset value a year, and its price is about 13% below that value. On 2026-12-28
  the activist investor Saba Capital reported a stake of 5.04%, so the discount is now the main
  question.
sources:
  - https://www.sec.gov/Archives/edgar/data/799195/000106299326006686/0001062993-26-006686.txt
  - https://www.sec.gov/Archives/edgar/data/799195/000139834426021280/fp0101937-2_n30b2.htm
  - https://www.sec.gov/Archives/edgar/data/799195/000139834426016662/0001398344-26-016662.txt
  - https://www.sec.gov/Archives/edgar/data/799195/000139834426011257/fp0099418-2_def14a.htm
  - https://www.sec.gov/Archives/edgar/data/0000799195/000139834425005125/fp0091930-1_ncsrixbrl.htm
  - https://www.sec.gov/Archives/edgar/data/799195/000139834423005424/fp0082482-1_ncsrixbrl.htm
  - https://www.sec.gov/Archives/edgar/data/799195/000168299826000001/0001682998-26-000001.txt
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000799195&type=&dateb=&owner=include&count=40
  - https://finviz.com/news/413397/liberty-all-star-equity-fund-declares-distribution
  - https://finviz.com/news/422690/liberty-all-star-equity-fund-october-2026-monthly-update
  - https://finviz.com/news/432808/liberty-all-star-equity-fund-november-2026-monthly-update
  - https://www.all-starfunds.com/usa/
  - https://www.all-starfunds.com/dividends/usa
  - https://www.cboe.com/us/equities/market_statistics/rule605/
  - ftp://ftp3.interactivebrokers.com/usa.txt
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
  - https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
  - https://doi.org/10.2307/3595002
  - https://ideas.repec.org/a/cup/jfinqa/v49y2014i5-6p1311-1337_00.html
---

## 1. What it is

`USA` is Liberty All-Star Equity Fund, a US closed-end fund that trades on the NYSE in US dollars. A closed-end fund has a fixed number of shares. Nobody can swap a share for its part of the holdings each day, as an ETF's dealers can. So the price can stay above or below the net asset value (NAV), which is the value of the holdings for each share.

- **Holdings:** large US shares. The fund's own page calls the style "Large-Cap Core". On 2026-11-30 the largest were Microsoft (4.1%), NVIDIA (4.0%) and Alphabet (4.0%). The top 20 made 37.0% of the equity portfolio. Technology was 26.2% and financials 18.5%.
- **Managers:** five outside firms each run about a fifth of the assets. Three buy value shares and two buy growth shares (section 2).
- **Size:** $2,028.5 million on 2026-11-30, and 311,483,030 shares on 2026-09-30.
- **Payout policy:** about 10% of NAV a year, in four parts of 2.5% each. The payout doesn't depend on what the fund earns.
- **Fees:** total expenses were 0.90% of net assets in 2024. The adviser's fee starts at 0.80% a year and falls in steps to 0.584% above $1.2 billion. The NAV is what is left after these costs.
- **Rights offerings:** the fund has sold new shares to its holders eight times. The years are 1992, 1993, 1994, 1998, 2002, 2004, 2007 and 2021.
- **Liquidity:** in the 252 sessions to 2026-12-24, the median volume was 1.23 million shares a day, or about $7.4 million.
- **Spread:** 14.2 basis points, from Cboe's Rule 605 statistics.
- **Borrow fee:** 0.67% a year, from the broker's list of 2026-12-27.
- **Commission:** the broker charges $0.005 a share, with a minimum of $1. The price is only $5.70, so that is about 8.8 basis points. A low price makes this fund dear to trade often.

**Tax** (`open_familyoffice/costs/tax.py`, `open_familyoffice/offshore_funds/__init__.py`):

- **UK:** HMRC does not take the ordinary shares of a US closed-end fund as an offshore fund. So the project taxes a gain on `USA` as a capital gain.
- **Australia:** the 50% discount applies to a gain on shares held for 12 months.
- **New Zealand:** a gain from trading is income.
- **UAE:** there is no personal tax on the gain.
- **Payouts:** they are taxed as they arrive, and they are large. For US tax, the fund's page splits the payouts of January and July 2025 into 89.13% long-term gains and 10.87% qualified dividends. It had no split for 2026 yet.

## 2. Who runs it

**The adviser** is ALPS Advisors, Inc., of Denver. It hires and replaces the managers, under the board's oversight.

**The officers and the chair**, from the proxy statement of 2026-06-25:

| Person | Job | Since | Before |
| --- | --- | ---: | --- |
| Mark T. Haley | President | 2023 | Senior vice president of the fund from 1999. He has worked on it since 1994. |
| Erich Rettinger | Treasurer | 2021 | Fund controller at ALPS from 2013 |
| Thomas W. Brock | Independent chairman | 2015 | A trustee since 2005 |

The proxy statement names no separate chief financial officer. Haley was promoted when William Parmentier retired in early 2023, as the 2022 annual report says. The trustees are all independent. This run searched for no lawsuits or enforcement actions against these people, so it can't say that there are none.

**What they own.** At the end of 2025, Haley held 159,071 shares and Brock 85,000. The trustees and officers together held 266,211, which is less than 0.1% of the fund.

**What they traded.** The project's `sec-insiders` store has no series for this fund. EDGAR shows one Form 4 from August to December 2026. The fund's secretary, Sareena Khwaja-Dixon, bought 500 shares at $5.67 on 2026-11-17. That is about $2,800, so it says little.

**The five managers:**

| Manager | Style |
| --- | --- |
| Aristotle Capital Management | Value |
| Fiduciary Management | Value |
| Pzena Investment Management | Value |
| Loomis, Sayles & Company | Growth |
| TCW Investment Management | Growth |

Loomis Sayles replaced Sustainable Growth Advisers on 2026-06-15, for the same fee. The board asked holders to approve the contract at the meeting of 2026-08-26. EDGAR's list of the fund's filings showed no result of that vote. The updates of October and November 2026 still name Loomis Sayles as a manager.

So the price history below comes from many different managers. It doesn't describe the current five.

## 3. The data

The price source is `yahoo-finance`, symbol `USA`. It has 10,120 daily bars from 1986-10-24 to 2026-12-28. No gap is longer than 7 days, and the longest is the market's closure in September 2001.

The NAV is a second series from the same source, `XUSAX`. It has 6,950 values, from 1999-05-11 to 2026-12-24. So the discount is known for 27 of the 40 years.

**Caveat: some net asset values repeat the day before.** That is so on 531 of the 6,950 days. On 57 of them the price moved by more than 1%, so the NAV was probably not updated. The latest is 2026-06-25. A low NAV per share, rounded to a cent, also makes true repeats more likely here.

**Caveat: one payout is missing.** Yahoo has no payout for 2005-08-03. Alpha Vantage has one of $0.15, about 1.6% of the price. The price fell from $9.53 to $9.28 that day. So the return in section 4 is a little too low. Yahoo has at least four payouts in every other year from 1987.

**Survivorship:** `USA` is here because it still trades. The basket `closed-end-funds` holds only funds that trade in December 2026.

- **Rights offerings:** the `sec-edgar` series `rights-offerings` has the offerings of 2007 and 2021, with their dates. Its price for 2007 is $10.05, but the fund's own table gives $6.51. The figure of $10.05 is the price of the 1992 offering. The fault is #4906. The project's rules read the dates and not this price.
- **What our copy cannot show:** the holdings on each day, the value of each right, and who owns the fund.

Better sources to consider:

| Dataset | Provider | Access | What it adds | Impact |
| --- | --- | --- | --- | --- |
| Large holders' reports (Schedules 13D and 13G) | SEC EDGAR | free | The day that an activist reports a stake in a fund | high |
| Fund holdings (N-PORT) | SEC EDGAR | free | The holdings, so that the NAV can be hedged | medium |
| Closed-end funds that closed or merged | CRSP | paid | A sample with no survivorship bias | high |

## 4. How it behaves

**Return and risk.** The fund returned 8.75% a year with 22.61% volatility. Its Sharpe ratio over bills is 0.35 ± 0.16. The return counts each payout as if it were reinvested.

**Losses.** The largest was 69.18%, from 2007-07-13 to 2009-03-09, and it took 1,604 days to recover. The main phases are:

| Phase | From | To | Return | Volatility a year |
| --- | --- | --- | ---: | ---: |
| The 1987 crash | 1987-08-25 | 1987-12-04 | −43.5% | 58.6% |
| The long rise | 1987-12-04 | 2000-09-01 | +858.8% | 21.5% |
| The fall after the technology boom | 2000-09-01 | 2002-10-09 | −45.6% | 26.7% |
| The financial crisis | 2007-07-13 | 2009-03-09 | −69.2% | 39.3% |
| The rise of the 2010s | 2009-03-09 | 2020-02-19 | +655.5% | 17.6% |
| The start of the pandemic | 2020-02-19 | 2020-03-23 | −45.8% | 113.7% |
| The rebound | 2020-03-23 | 2021-11-15 | +177.1% | 27.6% |
| Rising interest rates | 2021-11-15 | 2022-10-12 | −31.7% | 29.4% |
| Latest rise | 2022-10-12 | 2026-12-24 | +57.8% | 16.9% |

The phases were chosen after the fact, from the chart.

**Extreme days come with market breaks.** The worst days include 2020-03-18 (−20.9%), 2020-03-12 (−13.8%), 1987-10-19 and 1987-10-20 (−12.5% each), and 2008-11-20 (−10.3%). One is different: on 2002-03-27 the price fell by 12.5%, the day after its largest premium. The skew is −0.43 and the kurtosis is 17.69, against 3 for a normal distribution. The tail exponents are 2.37 ± 0.11 for losses and 2.46 ± 0.11 for gains.

**Yesterday's return points the other way, slightly.** The autocorrelation at one day is −0.070, with a standard error of 0.010. A price that jumps between the bid and the ask also gives a negative figure, so this is not proof of anything to trade. The size of moves persists: the figure for absolute returns is 0.305 at one day and 0.136 at 21 days.

**The calendar.** Tuesday has the highest mean (0.103% ± 0.029%) and Thursday the lowest (−0.026% ± 0.032%). April has the highest monthly mean (0.095% ± 0.049%) and September the lowest (−0.036% ± 0.048%). With 17 means to look at, a few high ones are expected by chance.

**Market conditions.** The mean day is 0.113% ± 0.018% in the calmest condition. In conditions 2, 3 and 4 it is 0.029% ± 0.024%, −0.028% ± 0.041% and 0.007% ± 0.039%. None of those three can be told from zero.

**What it moves with.** On daily returns, the profile gives a correlation of 0.748 and a beta of 0.87 ± 0.02 to `SPY`. The correlation is 0.045 to `AGG`, 0.064 to `GLD` and 0.223 to `BTC-USD`. These are the figures on weekly returns:

| Fund | Weekly returns from | Correlation | Beta |
| --- | --- | ---: | ---: |
| `SPY` | February 1993 | 0.823 | 1.02 |
| `IWM` | June 2000 | 0.818 | 0.82 |
| `SCHD` | October 2011 | 0.815 | 1.14 |
| `GAM`, another closed-end share fund | October 1986 | 0.770 | 0.81 |
| `ASG`, from the same family | October 1986 | 0.700 | 0.66 |
| `QQQ` | March 1999 | 0.676 | 0.62 |

**The discount.** The median is 7.9% since May 1999. It was widest at 26.7% on 2008-12-09, and the largest premium was 20.4% on 2002-03-26. The fund traded above its NAV on 22.1% of the days. These are the yearly means:

| Year | 2000 | 2004 | 2009 | 2013 | 2016 | 2019 | 2021 | 2023 | 2024 | 2025 | 2026 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Price over NAV | −14.7% | +5.0% | −19.3% | −11.0% | −15.8% | −4.1% | +3.2% | −0.7% | −1.7% | −4.2% | −11.0% |

The gap changes slowly. Its correlation with its own value 21 trading days before is 0.95, and it is 0.55 after 252 days. So a wide discount can last for years, as it did from 2008 to 2017.

**The dependency graph** has no usable edge for `USA` in its latest build.

## 5. What drives it

Three things make the return: the holdings, the discount, and the payouts.

- **The holdings follow the US market.** The mix is half value and half growth, so no single style explains the fund.
- **The holdings have trailed the index.** From 1999-12-31 to 2026-12-24, the NAV returned 6.3% a year with payouts, and `SPY` 8.0%. The fund's price returned 7.2%, because its discount went from 21.4% to 12.7%.
- **The mood of private investors.** [Lee, Shleifer and Thaler](../literature/investor-sentiment-closed-end-fund-puzzle.md) explain the discount this way. [Baker and Wurgler](../literature/baker-wurgler-investor-sentiment.md) use the mean discount as one part of their index of sentiment.
- **The discount returns to a normal level.** [Exploiting closed-end fund discounts](../literature/exploiting-closed-end-fund-discounts.md) finds this in 377 US funds. The normal level can itself move, as the table in section 4 shows.
- **The payouts.** The four of 2026 total $0.67, or 11.8% of the last price. A payout is not a return: the NAV falls by about the same amount on the day. From the end of 1999 the NAV went from $14.07 to $6.53, while the fund paid out about $18.11 a share. A fund that pays more than it earns shrinks, unless it sells new shares.
- **A fixed payout and activists.** Cherkes, Sagi and Wang (2014) say that funds adopt such a policy when activists are present, and that activists challenge these funds less often. The review is open as #4905.
- **Rights offerings.** Khorana, Wahal and Zenner (2002) study 120 offerings from 1988 to 1998. They say that funds announce them at a premium on average, and that the premium becomes a discount during the offering. The review is open as #4904.

The last two lines come from the papers' abstracts only.

This fund's two offerings in our data don't agree with each other. The returns run from the record date to the expiry date:

| Record date | Expiry date | `USA` | `SPY` | Gap at the start | Gap at the end |
| --- | --- | ---: | ---: | ---: | ---: |
| 2007-11-09 | 2007-12-19 | −5.1% | +0.5% | −10.0% | −14.1% |
| 2021-10-15 | 2021-11-22 | +1.0% | +4.9% | +3.9% | +2.9% |

`USA` trailed `SPY` in both. Two cases are not a test. Holders also received the rights, and these returns don't count their value.

## 6. What the project knows

Two strategies trade `USA`, each through a basket. Both have the verdict "paper trade".

- **`closed-end-fund-discounts-within-type`**, through `closed-end-funds`. Each week it compares 220 funds with others of the same type, buys the cheap ones and sells short the dear ones. It returned 5.0% a year against bills' 4.1%, from 1980 to 2026.
- **`rights-offering-funds-short`**, through `rights-offering-funds`. It sells a fund short while its rights are on sale, with a hedge. It returned 5.1% a year against bills' 4.1%, from 1980 to 2026.

Neither record gives a separate figure for this fund.

Three portfolios hold both strategies: `fourteen-sources-past-risk`, `fourteen-sources-serve-first` and `fifteen-sources-new-listings`. Each has the verdict "paper trade".

`property-funds-own-discount-pairs` tried the same discount idea on five property funds, and it was rejected. So the idea doesn't work in every small group.

`crypto-junk-rally` and `crypto-quality-flight-exit` read a series called `qmj.USA`. That is the country, and not this fund.

No earlier draw chose `USA`. The nearest reports are on two other closed-end funds, [HQH](HQH.md) and [PNI](PNI.md).

## 7. This quarter

### The quarter's news

**An activist reported a stake.** On 2026-12-28 Saba Capital Management filed a Schedule 13D. It owns 15,687,066 shares, or 5.04% of the fund.

- **The cost:** about $91.2 million, or $5.81 a share. Saba bought 3.59 million of the shares between 2026-10-29 and 2026-12-24. Its largest day was 2026-12-16, with 702,616 shares at $5.35.
- **The aim:** the filing calls the shares undervalued. It says that Saba may propose nominees for the board, and may seek buybacks, tender offers, a liquidation or another manager.
- **What it doesn't say:** it includes no letter to the board and no demand. Its words on aims are permissions, and not a plan.
- **The market's answer:** EDGAR accepted the filing at 08:31, before the open. The price closed unchanged that day, on 2.6 million shares, about twice the median volume.

From 2026-09-30 to 2026-12-28, `USA` returned +1.7% with payouts while `SPY` lost 2.8%. To 2026-12-24, the NAV returned +1.5%. So the holdings explain the quarter, and not the discount. It was 12.6% at the start and 12.7% on 2026-12-24. In between it ranged from 10.8% on 2026-12-03 to 13.4% on 2026-10-05.

| Return with payouts | `USA` | `SPY` | `SCHD` | `IWM` | `QQQ` | `GAM` | `ASG` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| The quarter to 2026-12-28 | +1.7% | −2.8% | +8.2% | −3.4% | −8.1% | −1.3% | −3.0% |
| 2026 to 2026-12-28 | +1.5% | +9.5% | +31.5% | +9.7% | +11.0% | +6.6% | −1.2% |

Over the year the fund trailed `SPY` by 8 points. In 2025 the mean discount was 4.2%, and in 2026 it was 11.0%.

The events and the largest moves were:

| Session | What happened | When | Return | Less `SPY` |
| --- | --- | --- | ---: | ---: |
| 2026-10-28 | FOMC statement | 14:00 ET, in the session | −0.17% | −0.51% |
| 2026-11-02 | The fund declared a payout of $0.17 | 12:00, in the session | +0.67% | +1.15% |
| 2026-11-05 | The quarter's largest fall, with the market | No fund news found | −4.22% | +0.19% |
| 2026-11-12 | Ex-dividend day, $0.17 a share | Before the open | −1.31% | −0.96% |
| 2026-11-13 | The October update: discount 12.1% | 11:41, in the session | +0.68% | +1.05% |
| 2026-11-20 | A fall with the market | No fund news found | −2.53% | +1.11% |
| 2026-11-23 | The quarter's largest rise, with the market | No fund news found | +3.52% | −1.19% |
| 2026-12-09 | FOMC statement and projections | 14:00 ET, in the session | +0.17% | +0.12% |
| 2026-12-10 | A fall with the market | No fund news found | −3.14% | −0.21% |
| 2026-12-11 | The November update: discount 11.5% | 11:35, in the session | −0.54% | −0.79% |
| 2026-12-28 | Saba's Schedule 13D | 08:31, before the open | +0.00% | +0.22% |

The pages that carry the fund's press releases show no time zone. This report takes their times as New York time. The returns are from `scripts/ticker_news.py`.

Sentiment: not applicable. `gdelt` has no mention of `USA`.

### Ahead

- **The payout of $0.17:** payable on 2027-01-04, to holders of record on 2026-11-12. Holders in the reinvestment plan get new shares.
- **Saba's next step:** it may file an amendment with a changed stake or aim, or do nothing. No date is known.
- **The next payout:** the first payouts of 2025 and 2026 went ex-dividend on 2025-01-24 and 2026-01-22. So late January 2027 is likely. The fund has not declared it in the sources read here.
- **FOMC statements:** 2027-01-27 and 2027-03-17, at 14:00 ET. The March meeting also has projections.
- **The annual report:** the one for 2025 came on 2026-03-06, so early March 2027 is likely. It will give the expenses of 2026.
- **The annual meeting:** the last was on 2026-08-26. A contest for board seats would probably come at the next one, after this window.

## 8. Ideas

**Hindsight.** Each idea comes from the full history to 2026-12-28. The first three read the discount or an event that moves it, so each counts as a trial in the family of `closed-end-fund-discounts-within-type`.

- **Buy a fund when an activist reports a stake.** Buy a closed-end fund at the close of the session that takes a first Schedule 13D, when its discount is wider than 10%. Hedge it with an ETF of its type, and hold for 126 sessions. It needs the 13D filings as a dataset first. Source: section 7, and Cherkes, Sagi and Wang (2014), #4905. Refuted if the hedged return after costs and tax is not above zero across all such filings, with the funds that later closed counted. `data_through: 2026-12-28`.
- **Hold the fund in place of `SPY` when it is cheap for itself.** Hold `USA` when its discount is wider than its 252-day mean by one standard deviation, and `SPY` when it is narrower by one. Keep the position in between. Source: Patro, Piccotti and Wu (2017) and section 4. Refuted if it does not beat `SPY` after costs and tax. The slow NAV growth in section 5 works against it. `data_through: 2026-12-28`.
- **Avoid funds with a large premium and a fixed payout.** Sell short a share fund whose price is more than 10% above its NAV, with `SPY` as the hedge, until the premium is gone. Source: the premium of 20.4% on 2002-03-26, and Khorana, Wahal and Zenner (2002), #4904. Refuted if the return after the borrow fee and tax is not above bills across all share funds in `closed-end-funds`. `data_through: 2026-12-28`.
- **Hold the fund only in the calmest market.** Hold `USA` in market condition 1 of `conditions.py`, and bills otherwise. Source: the condition means in section 4, which describe the same history. Refuted if its Sharpe ratio over bills does not beat holding `USA` at all times after costs and tax. `data_through: 2026-12-28`.
