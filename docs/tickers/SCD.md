---
ticker: SCD
written: 2026-12-30T17:18:00Z
quarter: 2026Q4
data_through: 2026-12-29
driver: ""
summary: >-
  SCD is a small closed-end fund on the NYSE that moves with US shares, and in part with energy
  and utility shares. It has returned less than the S&P 500 since 2004, with a deeper loss in
  2008. Its price was above the value of its holdings in June 2025, just before it sold rights
  to its holders, and is about 9% below it now.
sources:
  - https://www.cboe.com/us/equities/market_statistics/rule605/
  - ftp://ftp3.interactivebrokers.com/usa.txt
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
  - https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
  - https://doi.org/10.1111/jfir.12122
  - docs/tickers/USA.md
---

## 1. What it is

`SCD` is the LMP Capital and Income Fund Inc., a US closed-end fund that trades on the NYSE in US dollars (`registry/tickers/SCD.yaml`). A closed-end fund has a fixed number of shares. Nobody can swap a share for its part of the holdings each day, as an ETF's dealers can. So the price can stay above or below the net asset value (NAV), which is the value of the holdings for each share.

- **Holdings:** this repo has no list of them. The NAV moves like US shares, with some extra weight in energy and utilities (section 4).
- **Fees and borrowing:** this repo has no source for the expense ratio or for any debt of the fund. The NAV is what is left after the fund's own costs, so the returns here already carry them.
- **Payouts:** one a month since October 2023. The latest is $0.1325, up from $0.12.
- **Liquidity:** in the 252 sessions to 2026-12-29, the median volume was about 56,000 shares a day, or about $0.86 million. That is about half of what `BGR` trades ([BGR](BGR.md)).
- **Spread:** 42.1 basis points, from Cboe's Rule 605 statistics. That is about two weeks of the fund's payouts.
- **Borrow fee:** 1.89% a year, from the broker's list of 2026-12-27. The median of the 220 funds in the basket `closed-end-funds` is 1.4% ([review](../literature/exploiting-closed-end-fund-discounts.md)).
- **Commission:** the broker charges $0.005 a share, with a minimum of $1. At the last close of $14.80, that is about 3 basis points.

**Tax** (`open_familyoffice/costs/tax.py`, `open_familyoffice/offshore_funds/__init__.py`):

- **UK:** HMRC does not take the ordinary shares of a US closed-end fund as an offshore fund. So the project taxes a gain on `SCD` as a capital gain.
- **Australia:** the 50% discount applies to a gain on shares held for 12 months.
- **New Zealand:** a gain from trading is income.
- **UAE:** there is no personal tax on the gain.
- **Payouts:** they are taxed as they arrive. Our data doesn't split them into income, gains and returned capital.

## 2. Who runs it

This repo has no filing or page that names the fund's adviser, its portfolio managers or its board. This run could not read external pages. So this section gives no names, and it does not say how long the current managers have run the fund.

The registry gives `SCD` a filer number for `sec-edgar`, 1270131. That dataset holds dates and terms of events, and not the text about managers. It shows that the fund changed its name in filings of 2003-11-14 and 2006-10-05. So the price history can come from more than one team.

**What the insiders traded** (`sec-insiders`, pulled for this report):

- **Since 2020** there are seven days with buys on Form 4 and one with a sale. The buys total 17,450 shares, for about $210,000.
- **The latest** is of 2025-07-15, four days after the rights expired. A director bought 2,580 shares at about $15.59.
- **This quarter** has none.

These sums are small, and the dataset gives no names.

## 3. The data

The price source is `yahoo-finance`, symbol `SCD`. It has 5,748 daily bars from 2004-02-25 to 2026-12-29. No gap is longer than 7 days.

The NAV is a second series from the same source, `XSCDX`. Our copy has 5,746 values, from 2004-02-25 to 2026-12-24. So the discount is known for the whole life of the price series.

**Caveat: some net asset values repeat the day before.** That is so on 361 of the 5,746 days. On 84 of them the price moved by more than 1%, so the NAV was probably not updated. One case is 2026-11-23, when `SPY` rose 4.7% and the NAV stayed at $15.72. The gap of 7.7% on that day is therefore false. The newest value, of 2026-12-24, is also a repeat.

**Now left out: two false net asset values.** Yahoo's NAV fell 8.6% on 2010-10-01 and rose 9.7% on the next session. It fell 5.5% on 2012-04-02 and rose 6.5% on the next. The price barely moved, and like funds rose on both days. So the project now leaves these two values out (#5012).

**Now added: two missing payouts.** Yahoo has 152 payouts, for $27.31 a share. It has none for 2005-02-11 or 2006-12-20. The fund's annual reports give $1.20 a share for the year to October 2005 and $1.55 for the year to October 2007. That leaves $0.10 and $0.25 for the two days, and the project now adds them (#5012). Alpha Vantage is not a clean check. It has $0.20 for 2005, because it doubles each payout of that year. It also has a payout of $4.00 on 2014-04-25, when the price fell by only $0.03 and the NAV by $0.11.

**Now counted: the right of June 2025.** On 2025-06-12 the shares began to trade without the right to buy new ones. Alpha Vantage puts its value at 1.9%. Yahoo cuts each earlier payout by the same 1.9%, but it leaves the closes as they were. So the return of that day was −5.6%, as if the right were worth nothing. The project now divides the earlier closes too, and the return is −3.8% (#5012). The price levels in this report are those that traded.

**What these three changes do here.** On 2026-12-31 the project calculated the returns of `SCD` in sections 4 and 5 again. The return a year since 2004 went from 7.5% to 7.9%. Three figures explain it: the two payouts, the right, and the 1.9% that each earlier payout lacked. The figures for the calendar, the market conditions and the correlations are from before the changes. The changes move few days by more than a small amount.

- **What our copy cannot show:** the holdings, any debt, the split of each payout, and who owns the fund.
- **The bars are thin.** With about 56,000 shares a day, a close can be one small trade.

Better sources to consider:

| Dataset | Provider | Access | What it adds | Impact |
| --- | --- | --- | --- | --- |
| Fund holdings and annual reports | SEC EDGAR (N-PORT and N-CSR) | free | The holdings, debt, expenses, managers, and the split of each payout | high |
| Closed-end funds that closed or merged | CRSP | paid | A sample with no survivorship bias | high |
| Daily borrow fees | A daily archive of the broker's list | paid | The cost of a short in each year | medium |

## 4. How it behaves

**Return and risk.** The fund returned 7.9% a year with 22.3% volatility. Its Sharpe ratio over bills is about 0.37 ± 0.21, which is not clearly above zero. The return counts each payout as if it were reinvested.

**It has trailed plain funds.** These are returns a year with payouts, to December 2026:

| From | `SCD` | NAV of `SCD` | `SPY` | `XLE` | `SCHD` |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2004-02-26 | 7.9% | 7.1% | 10.5% | 9.6% | not yet trading |
| 2011-10-20 | 11.2% | 9.8% | 14.6% | 7.9% | 13.5% |

The price and the NAV earned about the same. So the gap to `SPY` comes from the holdings and the costs, and not from the discount.

**The largest loss** was 64.0%, from 2007-12-26 to 2008-11-20, and it took 1,334 days to recover. The main phases are:

| Phase | From | To | `SCD` | NAV | `SPY` | Gap at the end |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| First years | 2004-02-25 | 2007-12-26 | +34.1% | +43.3% | +40.1% | −7.9% |
| Financial crisis | 2007-12-26 | 2008-11-20 | −64.0% | −53.0% | −48.8% | −30.9% |
| Recovery | 2008-11-20 | 2014-09-19 | +330.6% | +210.5% | +202.0% | −9.1% |
| Fall while energy fell | 2014-09-19 | 2016-02-11 | −35.6% | −30.2% | −6.5% | −17.5% |
| Second rise | 2016-02-11 | 2020-02-20 | +123.4% | +86.0% | +99.3% | −5.6% |
| Covid | 2020-02-20 | 2020-03-18 | −60.0% | −50.3% | −28.8% | −24.0% |
| Latest rise | 2020-03-18 | 2026-12-29 | +370.1% | +257.5% | +238.7% | −9.5% |

The phases were chosen after the fact, from the chart. The NAV and the last gap end on 2026-12-24. In both crises the holdings lost more than `SPY`, and then the discount widened and made it worse.

**Extreme days come with market breaks.** The worst days are 2020-03-18 (−22.3%), 2020-03-12 (−20.1%) and 2008-10-06 (−13.4%). The best is 2008-10-13 (+23.0%). The skew is −0.90, and the kurtosis is 44.67 against 3 for a normal distribution. The tail exponents are 2.13 ± 0.13 for losses and 2.45 ± 0.14 for gains. So very large days are much more common than in a normal distribution.

**Yesterday's return says a little.** The autocorrelation at one day is 0.056, with a standard error of 0.013 that assumes independent returns. Large moves cluster here, so the true error is larger. The size of moves persists: the figure for absolute returns is 0.410 at one day and 0.201 at 21 days.

**The calendar.** Tuesday has the highest mean (0.110% ± 0.037%) and Monday the lowest (−0.044% ± 0.050%). December has the highest monthly mean (0.115% ± 0.056% a day). With 17 means to look at, a few high ones are expected by chance.

**Market conditions.** The mean day is 0.084% ± 0.019% in the calmest condition and 0.044% ± 0.026% in the next. In condition 3 it is −0.847% ± 0.294%, but that condition holds only 93 days. In condition 4 it is −0.061% ± 0.130%.

**What it moves with.** The profile gives a correlation of 0.721 and a beta of 0.86 ± 0.04 to `SPY`, 0.136 to `AGG`, 0.064 to `GLD` and 0.188 to `BTC-USD`. Weekly returns of the NAV show more about the holdings. XLU is a utilities ETF that the project doesn't register, and our copy of it ends on 2026-12-03.

| Weekly correlation of the NAV with | 2004 to 2013 | 2014 to 2019 | 2020 to 2023 | 2024 to 2026 |
| --- | ---: | ---: | ---: | ---: |
| `SPY` | 0.88 | 0.87 | 0.92 | 0.83 |
| `XLE`, energy | 0.74 | 0.71 | 0.72 | 0.48 |
| XLU, utilities | 0.69 | 0.40 | 0.79 | 0.49 |
| `XLF`, financials | 0.74 | 0.71 | 0.86 | 0.73 |
| `GDV`, a closed-end dividend fund | 0.78 | 0.86 | 0.95 | 0.86 |

A regression of the NAV on `SPY`, `XLE` and XLU since 2021 gives betas of 0.71, 0.14 and 0.22, and explains 86% of the weekly variance. In 2004 to 2010 the last two were about 0.05 and 0.06. So the fund has leaned to energy and utilities since about 2011, and less so before.

**The discount.** The median is 10.9%. It was widest at 36.6% on 2008-10-10, and the largest premium was 7.5% on 2004-03-24. The fund was above its NAV on 45 days. That is 34 in its first year, five in 2024 and six in 2025. These are the yearly means:

| Year | 2005 | 2007 | 2009 | 2012 | 2014 | 2016 | 2018 | 2020 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Price over NAV | −12.5% | −12.2% | −21.3% | −5.7% | −10.3% | −15.2% | −9.8% | −11.4% | −11.3% | −13.5% | −6.5% | −6.2% | −10.0% |

The gap changes slowly. Its correlation with its own value 21 trading days before is 0.87, and it is 0.25 after 252 days.

**The dependency graph** has no usable edge for `SCD` in its latest build.

## 5. What drives it

Four things make the return: the holdings, the discount, the payouts, and the sale of new shares.

- **The holdings follow US shares, and energy when oil breaks.** From September 2014 to February 2016 the NAV lost 30.2% while `SPY` lost 6.5%. [Oil price shocks and the US stock market](../literature/oil-shocks-stock-market.md) finds that the cause of an oil move decides how shares respond.
- **Private investors like payouts.** [The Dividend Disconnect](../literature/dividend-disconnect.md) says that investors treat dividends and price gains as separate things. The mean discount narrowed from 13.5% in 2023 to 6.5% in 2024, the first full year after the change from quarterly to monthly payouts. That is one case, and other things changed too.
- **The mood of private investors.** [Lee, Shleifer and Thaler](../literature/investor-sentiment-closed-end-fund-puzzle.md) explain the discount this way. It fits the wide gaps of 2008 and 2020.
- **The discount returns to a normal level.** [Exploiting closed-end fund discounts](../literature/exploiting-closed-end-fund-discounts.md) finds this in 377 US funds, before all costs.
- **The payouts.** At $0.1325 a month, a year's payouts are $1.59, or 10.7% of the last price and 9.7% of the NAV. A payout is not a return: the NAV falls by about the same amount on the day. The NAV has returned 7.1% a year, so a payout of 9.7% is more than the fund has earned in the past. The NAV went from $19.06 to $16.36 since 2004.
- **Rights offerings.** Khorana, Wahal and Zenner (2002) say that funds announce them at a premium on average, and that the premium becomes a discount during the offering. The review is open as #4904, and only the abstract was read.

This fund's one offering in our data looks like that. The final prospectus came at 17:29 New York time on 2025-06-12, which was also the record date. The rights expired on 2025-07-11.

| Close of | Price | NAV | Price over NAV |
| --- | ---: | ---: | ---: |
| 2025-06-10 | $16.77 | $16.50 | +1.6% |
| 2025-06-11 | $16.49 | $16.49 | 0.0% |
| 2025-06-12 | $15.57 | $16.61 | −6.3% |
| 2025-07-11 | $15.53 | $16.89 | −8.1% |

From 2025-06-11 to 2025-07-11, `SCD` returned −3.3%, its NAV +3.2% and `SPY` +4.0%. The return counts the right, which was worth about 1.9% on Alpha Vantage's figure. So the right covers only part of the gap. One case is not a test.

## 6. What the project knows

Two strategies trade `SCD`, each through a basket. Both have the verdict "paper trade".

- **`closed-end-fund-discounts-within-type`**, through `closed-end-funds`. Each week it compares 220 funds with others of the same type, buys the cheap ones and sells short the dear ones.
- **`rights-offering-funds-short`**, through `rights-offering-funds`. It sells a fund short from two sessions after the record date until the rights expire, with a hedge. `SCD` is in the basket for the offering of 2025. Most of its fall came on 2025-06-12, before the rule could sell: it enters at the close of 2025-06-16 at the earliest, at $15.65. The expiry close was $15.53, after a payout of $0.12.

Neither record gives a separate figure for this fund.

Three portfolios hold both strategies: `fourteen-sources-past-risk`, `fourteen-sources-serve-first` and `fifteen-sources-new-listings`. Each has the verdict "paper trade".

`property-funds-own-discount-pairs` tried the same discount idea on five property funds, and it was rejected.

No earlier draw chose `SCD`. The nearest reports are on [BGR](BGR.md), [IDE](IDE.md), [USA](USA.md) and [HQH](HQH.md).

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-29, `SCD` returned +3.0% with payouts while `SPY` lost 3.1%. To 2026-12-24, the NAV returned +1.6%. The discount went from 10.6% to 9.5%, and that made most of the difference. The highest close was $15.42 on 2026-10-29, and the lowest $14.09 on 2026-12-15.

| Return with payouts | `SCD` | `SPY` | `XLE` | `SCHD` | `GDV` | `EVT` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| The quarter to 2026-12-29 | +3.0% | −3.1% | +3.3% | +8.4% | +2.7% | −1.4% |
| 2026 to 2026-12-29 | +10.0% | +9.2% | +44.9% | +31.7% | +9.6% | +15.5% |

**The payout rose.** The shares went ex-dividend for $0.1325 on 2026-12-23, against $0.12 in each month since March 2025. That is a rise of 10%. Our data has the ex-dividend dates and not the date of the announcement.

This run read no news. So the table gives the largest moves and the scheduled events, and it does not say why the price moved. The returns are from `scripts/ticker_news.py`. The FOMC's statements came at 14:00 ET, during the session.

| Session | What our data shows | Return | Less `SPY` |
| --- | --- | ---: | ---: |
| 2026-10-23 | Ex-dividend day, $0.12 | +0.40% | +0.92% |
| 2026-10-28 | FOMC statement | +0.60% | +0.25% |
| 2026-10-29 | The quarter's highest close | +1.78% | +2.16% |
| 2026-11-05 | A fall with the market | −2.05% | +2.36% |
| 2026-11-20 | Ex-dividend day, $0.12, and a fall with the market | −1.77% | +1.87% |
| 2026-11-23 | A rise with the market | +1.61% | −3.10% |
| 2026-11-27 | The quarter's largest rise | +2.29% | +0.66% |
| 2026-12-09 | FOMC statement and projections | +1.43% | +1.37% |
| 2026-12-10 | A fall with the market | −1.81% | +1.12% |
| 2026-12-15 | The quarter's lowest close | −1.61% | −0.34% |
| 2026-12-18 | A rise with the market | +2.25% | +0.78% |
| 2026-12-23 | Ex-dividend day, $0.1325 | −0.32% | −1.10% |

The fund fell much less than `SPY` on the market's worst days of the quarter, and rose less on its best.

**One volume pattern stopped.** The three busiest sessions of 2026 were 2026-01-16, 2026-04-17 and 2026-07-17, each the third Friday of the first month of a quarter. Each had more than 500,000 shares, seven to nine times the median. The same Friday of this quarter, 2026-10-16, had 28,400. Our data does not say what caused it.

Sentiment: not applicable. `gdelt` has no mention of `SCD`.

### Ahead

- **Payouts:** the first ex-dividend days of 2025 and 2026 were 2025-01-24 and 2026-01-23, and one came each month after. So late January 2027 is likely. The fund's own notices are not in our data.
- **FOMC statements:** 2027-01-27 and 2027-03-17, at 14:00 ET. The March meeting also has projections.
- **The discount:** 9.5% is a little narrower than its median of 10.9%, and close to its mean of the last 252 days. So it is neither cheap nor dear for itself.
- **Another rights offering:** the last came when the price was at the NAV. At a discount of 9.5% that condition doesn't hold.

This run found no notice of a merger, a rights offer or an end date in the project's data. It could not read the fund's filings.

## 8. Ideas

**Hindsight.** Each idea comes from the full history to 2026-12-29, and none is evidence of an edge. The first and the third read the discount, so each counts as a trial in the family of `closed-end-fund-discounts-within-type`. The second belongs to the family of `rights-offering-funds-short`.

- **Sell a fund at a premium that has sold rights before.** Sell short a fund in `rights-offering-funds` when its price goes above its NAV and it has already made an offer. Hedge it with `SPY`, `HYG`, `MUB` and `LQD`, and close when the price is 5% below the NAV or after 126 sessions. Source: section 5, where most of the fall came before the present rule could sell, and Khorana, Wahal and Zenner (2002), #4904. Refuted if the return after costs and the borrow fee is not above bills across all such funds. `data_through: 2026-12-29`.
- **Skip an offer whose fall has already happened.** In `rights-offering-funds-short`, make no trade when the fund has lost more than 5% against its hedge from the session before the record date to the entry. Source: section 5. Refuted if the monthly Sharpe ratio after costs does not rise in the harness. `data_through: 2026-12-29`.
- **Buy after a change from quarterly to monthly payouts.** Take the closed-end funds that paid quarterly for at least two years and then changed. Buy at the close of the second monthly ex-dividend day, when the discount is wider than 10%. Hedge it with an ETF of its type, and hold for 252 sessions. Source: Hartzmark and Solomon (2019) and section 5. Refuted if the hedged return after costs and tax is not above zero across all funds in `closed-end-funds` that made the change. `data_through: 2026-12-29`.
- **Hold the parts in place of the fund.** Hold `SPY`, `XLE` and XLU, which needs registering first, at the betas of a rolling 252-day regression of the NAV, and bills with the rest. Source: section 4, where the three explain 86% of the NAV's variance since 2021. Refuted if its Sharpe ratio over bills does not beat holding `SCD` at all times after costs and tax. A pass would say that the fund's costs matter, and not that the mix has an edge. `data_through: 2026-12-29`.
