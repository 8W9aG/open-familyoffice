---
ticker: ETB
written: 2027-01-02T14:20:00Z
quarter: 2027Q1
data_through: 2026-12-31
driver: ""
summary: >-
  ETB is a US closed-end fund whose name describes its plan: hold shares and sell call options on them.
  Its holdings have moved closely with the S&P 500 with calls sold on it, with about 70% of the market's risk.
  Holders have earned less than the holdings did, because the price went from a premium of 21% in November 2022 to a discount of 12% at the end of 2026.
sources:
  - "Registry dataset yahoo-finance, symbols ETB (price and payouts) and XETBX (net asset value)"
  - "Registry dataset cboe-indices, series BXM (the Cboe S&P 500 BuyWrite Index)"
  - "Registry dataset macro-calendar, series fomc.statement (the FOMC's statements)"
  - https://www.cboe.com/us/equities/market_statistics/rule605/
  - ftp://ftp3.interactivebrokers.com/usa.txt
  - https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
---

## 1. What it is

`ETB` is the Eaton Vance Tax-Managed Buy-Write Income Fund, a US closed-end fund that trades on the NYSE in US dollars. A closed-end fund has a fixed number of shares. Nobody can swap a share for its part of the holdings each day, as an ETF's dealers can. So the price can stay above or below the net asset value (NAV), which is the value of the holdings for each share.

- **Plan:** a buy-write fund holds shares and sells call options on them. It collects the options' price, and gives up part of each large rise. "Tax-managed" in the name says that the fund tries to limit its holders' tax.
- **What the NAV shows:** its weekly returns have a correlation of 0.95 with `SPY` and 0.95 with `CBOE-BXM`, the index that holds the S&P 500 and sells a one-month call each month. Its beta is 0.72 to `SPY` and 1.03 to `CBOE-BXM`. So the fund acts like its name.
- **Payout:** about $0.12 a share each month since November 2026, and $0.106 before. At that rate, a year's payouts are 10.0% of the last price and 8.8% of the NAV.
- **Liquidity:** in the 252 sessions to 2026-12-31, the median volume was 49,700 shares a day, or about $0.76 million.
- **Spread:** 26.3 basis points, from Cboe's Rule 605 statistics (`registry/tickers/ETB.yaml`).
- **Borrow fee:** 3.16% a year, from the broker's list of 2026-12-27.

This run could not read the fund's reports. So it gives no expense ratio, list of holdings, strike or share of the portfolio that the calls cover. The NAV is after the fund's costs.

**Tax** (`open_familyoffice/costs/tax.py`, `open_familyoffice/offshore_funds/__init__.py`):

- **UK:** the project does not take the shares of a US closed-end fund as an offshore fund. So it taxes a gain as a capital gain, not as income.
- **US:** a gain on shares held for more than a year has the long-term rate.
- **Australia:** the 50% discount applies to a gain on shares held for 12 months.
- **New Zealand:** a gain from trading is income.
- **UAE:** there is no personal tax on the gain.
- **Payouts:** most of the return comes as payouts, which are taxed as they arrive. Our copy does not split them into income, gains and returned capital.

## 2. Who runs it

The fund has the name of Eaton Vance, a fund manager. The repo holds no filing of the fund. So this report names no portfolio manager, officer or chair, and gives no history for them. The registry gives `ETB` no filer number, so our `sec-insiders` data can't show trades by insiders.

The next report should take these facts from the fund's annual report (N-CSR) and proxy statement (DEF 14A).

## 3. The data

The price source is `yahoo-finance`, symbol `ETB`. It has 5,455 daily bars from 2005-04-27 to 2026-12-31. No gap is longer than 7 days. It has 198 payouts, for $30.34 a share in all, and no split.

The NAV is a second series from the same source, `XETBX`. It starts on 2005-05-10 and has 5,446 values. Its own list of payouts starts only in 2013 and adds up to about $4.85. So the NAV returns in this report use the payouts of the price series.

**Caveat: some net asset values repeat the day before.** The NAV is unchanged on 418 days. On 31 of them `SPY` moved by more than 1%, so those values were not updated. Nine of the 31 are in 2023. On 2026-11-23 `SPY` rose 4.71% and the NAV stayed at $15.38. It then rose 4.2% on the next day, while `SPY` fell. So the discount of 8.1% that the data show for that day is false. The fault is not only in `ETB`: 120 of the 212 funds of `closed-end-funds` with values for that day have the same NAV as on 2026-11-20 (#5284).

**Caveat: the last net asset value may be old.** It is $16.29 on both 2026-12-30 and 2026-12-31, and `SPY` fell 0.85% on the second day. This report takes the discount of 2026-12-30.

**Survivorship:** `ETB` is here because it still trades. The basket `closed-end-funds` holds only funds that trade in December 2026.

- **Payout dates:** Yahoo gives the ex-dividend day, not the day on which the fund declared the payout. So our public data can't show when holders learned of a cut. `alpha-vantage` has declared days from about 2020, but its terms keep them off this site.
- **What our copy cannot show:** the holdings, the options sold, the costs, and the split of each payout.

Better sources to consider:

| Dataset | Provider | Access | What it adds | Impact |
| --- | --- | --- | --- | --- |
| Fund holdings and annual reports | SEC EDGAR (N-PORT and N-CSR) | free | The holdings, the calls sold, the expenses, and the split of each payout | high |
| Closed-end funds that closed or merged | CRSP | paid | A sample with no survivorship bias | high |
| Daily borrow fees | A daily archive of the broker's list | paid | The cost of a short in each year | medium |

## 4. How it behaves

**Return and risk.** The fund returned 7.84% a year with 19.92% volatility. Its Sharpe ratio over bills is 0.39 ± 0.21. The return counts each payout as if it were reinvested.

**The holdings did what a covered call does. The price did not.** These are returns with payouts, from 2005-06-30 to 2026-12-29, when our copy of `CBOE-BXM` ends:

| Series | What it is | Return a year | Volatility | Largest loss |
| --- | --- | ---: | ---: | ---: |
| `ETB` | The fund's price | 7.9% | 20.0% | 50.9% |
| NAV of `ETB` | The holdings, after the fund's costs | 8.5% | 15.2% | 37.8% |
| `CBOE-BXM` | The S&P 500 with a call sold each month, before costs | 6.3% | 13.9% | 40.1% |
| `ETV` | A sister fund | 8.4% | 20.4% | 52.1% |
| `SPY` | The S&P 500 | 10.8% | 19.1% | 55.2% |

- **Selling calls cut risk in the holdings,** to about four fifths of `SPY`'s volatility. The holder of the fund's shares did not get that cut: the price was as volatile as `SPY`.
- **The NAV matches a plain mix of shares and bills.** On 257 monthly returns over bills, its beta to `SPY` is 0.69. What is left over is +0.3% a year, with a standard error of 0.8%. For `CBOE-BXM` it is −1.3% ± 1.1%, and for the price of `ETB` −0.7% ± 2.6%. None is clearly different from zero.

**The calls cap the good months.** These are mean monthly returns from June 2005, by the month's return of `SPY`:

| Month of `SPY` | Months | `SPY` | NAV of `ETB` | `CBOE-BXM` | `ETB` |
| --- | ---: | ---: | ---: | ---: | ---: |
| Below −5% | 24 | −7.9% | −6.0% | −6.1% | −6.6% |
| −5% to 0% | 63 | −2.1% | −1.0% | −0.7% | −2.0% |
| 0% to 3% | 94 | +1.5% | +1.4% | +1.1% | +1.8% |
| 3% to 5% | 41 | +3.8% | +2.3% | +2.1% | +2.5% |
| Above 5% | 37 | +7.2% | +4.6% | +3.7% | +5.6% |

The holdings kept about three quarters of the worst falls and less than two thirds of the best rises.

**The largest loss** was 50.92%, from 2007-06-01 to 2008-11-20, and it took 299 days to recover. The main phases are:

| Phase | From | To | `ETB` | `SPY` | Volatility of `ETB` a year |
| --- | --- | --- | ---: | ---: | ---: |
| First years | 2005-04-27 | 2007-06-01 | +27.2% | +38.1% | 12.0% |
| Financial crisis | 2007-06-01 | 2008-11-20 | −50.9% | −49.6% | 34.8% |
| Recovery | 2008-11-20 | 2009-09-16 | +103.8% | +45.3% | 37.5% |
| Long rise | 2009-09-16 | 2020-02-19 | +165.4% | +289.0% | 15.8% |
| Covid | 2020-02-19 | 2020-03-23 | −45.0% | −33.7% | 77.7% |
| Rebound | 2020-03-23 | 2021-12-31 | +114.6% | +118.7% | 19.5% |
| Fall of 2022 | 2021-12-31 | 2022-10-12 | −12.2% | −24.1% | 25.6% |
| Latest rise | 2022-10-12 | 2026-12-31 | +46.8% | +114.4% | 14.4% |

The phases were chosen after the fact, from the chart.

**Extreme days come with market breaks.** The worst are 2020-03-16 (−13.0%), 2020-03-18 (−12.4%) and 2008-10-09 (−9.4%). The best are 2008-10-13 (+15.2%), 2008-10-28 (+11.0%) and 2020-03-24 (+11.0%). In a break, the discount often moves too: on 2020-03-13 the price did 7.9 points worse than the NAV. The skew is −0.14, and the kurtosis is 21.49 against 3 for a normal distribution. The tail exponents are 2.23 ± 0.14 for losses and 2.31 ± 0.14 for gains.

**Yesterday's return says little.** The autocorrelation is 0.048 at one day, with a standard error of 0.014, and −0.045 at five days. The size of moves persists: the figure for absolute returns is 0.351 at one day and 0.193 at 21 days.

**The calendar.** Tuesday has the highest mean (0.118% ± 0.036%) and Thursday the lowest (−0.025% ± 0.038%). April has the highest monthly mean (0.111% ± 0.054%), and September the lowest (−0.053% ± 0.048%). With 17 means to look at, a few high ones are expected by chance.

**Market conditions.** The mean day is 0.080% ± 0.018% in condition 1 and 0.031% ± 0.023% in condition 2. In condition 3 it is −0.494% ± 0.239%, on only 93 days. In condition 4 it is −0.023% ± 0.118%.

**What it moves with.** The profile gives a daily correlation of 0.723 and a beta of 0.76 ± 0.02 to `SPY`. The correlation is 0.065 to `AGG`, 0.056 to `GLD` and 0.173 to `BTC-USD`. On weekly returns:

| Series | Correlation | Beta |
| --- | ---: | ---: |
| `ETV`, a sister fund | 0.860 | 0.87 |
| `EOI`, a sister fund | 0.840 | 0.83 |
| NAV of `ETB` | 0.768 | 1.22 |
| `SPY` | 0.750 | 0.90 |
| `CBOE-BXM` | 0.736 | 1.27 |

The price follows its sister funds more closely than its own holdings. So part of its risk is the discount of the whole group.

**The discount.** The median is 1.6%. It was widest at 25.8% on 2008-11-21. The largest premium was 21.4% on 2022-11-01. The price was above the NAV on 45% of the days. These are the yearly means:

| Year | 2006 | 2008 | 2010 | 2011 | 2013 | 2015 | 2016 | 2018 | 2020 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Price over NAV | −1.0% | −10.6% | +3.8% | −10.1% | −5.9% | −0.2% | +5.9% | +1.3% | +2.7% | +8.8% | −4.9% | −7.3% | −6.2% | −8.6% |

The gap changes slowly. Its correlation with its own value 21 trading days before is 0.87. It is 0.78 after 63 days and 0.28 after 252. Its correlation with the gap of `ETV` is 0.91.

**The dependency graph** has no usable edge for `ETB` in its latest build.

## 5. What drives it

Three things make the return: the market with its upside sold, the discount, and the payout that moves the discount.

- **The calls give up part of large gains for a premium.** [Covered Calls Uncovered](../literature/covered-calls-uncovered.md) splits such a strategy into shares, short volatility and equity timing. It finds that only the first two earn a premium. Its returns are before all costs. The table of months above shows the cap.
- **The premium for volatility.** [Variance Risk Premiums](../literature/variance-risk-premiums.md) finds that sellers of variance on the S&P 500 earned a large premium on average. In `ETB`'s NAV, what is left after the market's part is too small to tell from zero.
- **The discount cost holders most of the last four years.** From 2022-11-01 to 2026-12-30 the holdings returned 74.0% and the price 29.3%. That start is the day of the largest premium, so it is the worst one to choose.

**The premium fell around both payout cuts.** Yahoo's ex-dividend days show five changes of amount since 2005. One of them, in January 2013, is the change from a payout each quarter to one each month at the same rate. The others are:

| First ex-dividend day | Payout | Change | What the price did |
| --- | --- | ---: | --- |
| 2011-01-20 | $0.45 to $0.324 a quarter | −28% | On 2010-12-15 the price fell 6.3% and the NAV 0.3%. The premium went from +0.1% to −5.9% |
| 2022-11-22 | $0.108 to $0.093 a month | −14% | The premium went from +21.4% on 2022-11-01 to +6.8% on 2022-11-23 and +0.4% on 2022-12-30 |
| 2024-04-22 | $0.093 to $0.106 a month | +14% | The discount went from 8.6% on 2024-03-28 to 6.2% on 2024-06-28 |
| 2026-11-16 | $0.106 to $0.12 a month | +13% | The discount went from 10.7% on 2026-10-30 to 10.3% on 2026-11-16 and 11.8% on 2026-12-30 |

**Sister funds moved on the same days.** On 2010-12-15, `ETV`, `ETW`, `EOI` and `EOS` fell between 4.3% and 7.8%, and each paid less from 2010-12-21. In November 2022, `ETV`, `ETW`, `ETY`, `EXG`, `ETJ` and `EOS` also cut their payouts. So these are one or two events for the group, not many separate ones. Two cuts are not a test, and Yahoo does not show the day of the news.

- **Investors react to a payout, and the reaction can go on.** [Michaely, Thaler and Womack](../literature/dividend-initiations-omissions.md) find that shares fall when a company stops its dividend, and drift down for up to 12 months. They study companies, not funds. The report on [RCS](RCS.md) finds falls of the same kind after three cuts.
- **Private investors like payouts.** [The Dividend Disconnect](../literature/dividend-disconnect.md) says that investors treat dividends and price gains as separate things. But a payout is not a return: the NAV falls by about the same amount on the day.
- **The payout is close to what the holdings earned.** It is now 8.8% of the NAV a year, and the NAV has returned 8.5% a year since 2005. The NAV went from $19.26 to $16.29 over that time, while the fund paid $30.34 a share. So the margin is thin, and a few bad years would bring another cut nearer.
- **The mood of private investors.** [Lee, Shleifer and Thaler](../literature/investor-sentiment-closed-end-fund-puzzle.md) explain why the discounts of many funds move together. The link to `ETV` fits that.
- **The gap returns to a normal level.** [Exploiting closed-end fund discounts](../literature/exploiting-closed-end-fund-discounts.md) finds this in 377 US funds, before all costs.

## 6. What the project knows

One strategy has `ETB` in its universe: `closed-end-fund-discounts-within-type`, through the basket `closed-end-funds`. Its verdict is "paper trade".

- **The rule:** each week it compares 220 funds with others of the same type. It buys those that are cheap against their own history, and sells short those that are dear.
- **The result:** 4.6% a year against bills' 4.1%, from 1980 to 2026. Its [paper](../../papers/closed-end-fund-discounts-within-type/README.md) gives the limits of that result.
- **`ETB`'s own part is not known.** The record doesn't list the profit of each fund. It flags six suspect moves in the series, the first on 2010-12-15. That one is the fall of section 5, and `ETB`'s sister funds fell with it, so it is real.

A second strategy uses the same discount on five property funds, and not on `ETB`: `property-funds-own-discount-pairs`. Its verdict is "rejected".

No portfolio lists `ETB` itself. Four hold the first strategy as a member, so they can hold `ETB` through it. Each has the verdict "candidate": `fifteen-sources-new-listings`, `fourteen-sources-monthly-risk`, `fourteen-sources-past-risk` and `fourteen-sources-serve-first`.

**Tests of the same plan, without the fund.** The project has tested many rules that hold a covered-call index at some times or sizes, and `SPY` or bills otherwise. They bear on `ETB`'s holdings, not on its discount:

| Strategy | Sells calls when | Verdict |
| --- | --- | --- |
| `covered-call-variance-managed` | Always, at a size set by past variance | candidate |
| `covered-call-near-high` | `SPY` is within 10% of its one-year high | candidate |
| `covered-call-when-options-dear` | The VIX is above past volatility | candidate |
| `covered-call-outside-expiry-week` | Every week but the one of expiry | candidate |
| `sell-calls-ordinary-premium` | The option premium is between zero and its median | rejected |
| `covered-call-expiry-week` | Only the week of expiry | rejected |

No earlier draw chose `ETB`. The reports on funds of this kind are [IDE](IDE.md), which also sells calls, [USA](USA.md), [ACV](ACV.md), [BGR](BGR.md) and [RCS](RCS.md).

## 7. This quarter

### The quarter's news

The last bar is from 2026-12-31, before the first session of 2027 Q1. So there is no session of this quarter to report. Sentiment is not applicable: `gdelt` has no mention of `ETB`.

**The quarter before,** for context. From 2026-09-30 to 2026-12-30:

| Return with payouts | `ETB` | NAV of `ETB` | `ETV` | `ETW` | `SPY` |
| --- | ---: | ---: | ---: | ---: | ---: |
| The quarter to 2026-12-30 | −4.1% | −2.1% | −5.1% | −3.8% | −4.0% |
| 2026 to 2026-12-30 | +2.5% | +7.7% | +4.8% | +5.5% | +8.2% |

- **The discount grew,** from 9.8% to 11.8%. It was widest at 12.5% on 2026-12-18. A year before, it was 6.7%.
- **The holdings kept up with the market in 2026.** The holder lost the difference through the discount.
- **The payout rose** from $0.106 to $0.12, first on the ex-dividend day 2026-11-16.

The session returns are from `scripts/ticker_news.py`. This run found no news about the fund for any of these days.

| Session | What happened | Return | Less `SPY` |
| --- | --- | ---: | ---: |
| 2026-10-28 | FOMC statement at 14:00 ET, in the session | +0.00% | −0.34% |
| 2026-11-05 | A fall with the market | −3.60% | +0.80% |
| 2026-11-20 | The quarter's largest fall, with the market | −4.30% | −0.66% |
| 2026-11-23 | The quarter's largest rise, with the market | +4.05% | −0.66% |
| 2026-12-09 | FOMC statement at 14:00 ET, in the session | +0.14% | +0.09% |
| 2026-12-10 | A fall with the market | −1.26% | +1.67% |
| 2026-12-17 | A rise with the market | +2.71% | −0.59% |
| 2026-12-21 | The price rose more than the NAV, which gained 0.5% | +1.62% | +1.06% |

### Ahead

- **Payouts:** the fund has paid each month since 2013. In 2026 the ex-dividend days were between the 14th and the 17th. So the next ones are likely near 2027-01-15, 2027-02-16 and 2027-03-15. This run has no notice from the fund.
- **FOMC statements:** 2027-01-27, 2027-03-17, 2027-04-28 and 2027-06-09 (`macro-calendar`).
- **The discount:** at 11.8% it is 2.0 standard deviations wider than its mean of the last 252 days. Before the last weeks of 2026, it was last wider than 12% in June 2012.
- **Unknown:** this run could not look for a tender offer, a merger, a rights offering or an activist's stake.

## 8. Ideas

**Hindsight.** Each idea comes from the full history to 2026-12-31, and none is evidence of an edge. The first three read the discount or an event that moves it, so each counts as a trial in the family of `closed-end-fund-discounts-within-type`.

- **Hold the fund in place of its own copy when it is cheap.** Hold `ETB` when its discount is wider than its 252-day mean by 1.5 standard deviations. Go back to 70% `SPY` and 30% bills when the discount is at its mean. Source: Patro, Piccotti and Wu (2017), and the beta of 0.69 in section 4. Refuted if it does not beat the mix of `SPY` and bills held at all times, after costs and tax. Days on which the NAV repeats while `SPY` moves by more than 1% must not give a signal. `data_through: 2026-12-31`.
- **Trade the sister funds against each other.** Take `ETB` and `ETV`, whose discounts have a correlation of 0.91. Buy the one that is cheaper and sell the other short when the difference of the discounts is two standard deviations from its 252-day mean. Close at the mean. Source: section 4 and Patro, Piccotti and Wu (2017). Refuted if the mean trade does not beat both spreads and the borrow fee. `property-funds-own-discount-pairs` failed with a rule of this kind, so the bar is high. `data_through: 2026-12-31`.
- **Buy after a payout rise.** Across `closed-end-funds`, buy a fund at the close after its first ex-dividend day with a monthly payout at least 10% higher. Hedge it with the ETF of its type, and hold for 120 sessions. Count funds of one manager with the same ex-dividend day as one event. Source: Michaely, Thaler and Womack (1995) and the rises of 2024 and 2026 in section 5. Refuted if the mean hedged return after costs is not above zero by two standard errors. `data_through: 2026-12-31`.
- **Sell calls only after the market has fallen.** Hold `CBOE-BXM` in the month after `SPY` loses more than 5%, and `SPY` otherwise. Source: the table of months in section 4, and the variance premium of Carr and Wu. Refuted if it does not beat both `SPY` and an equal split of the two after costs and tax. The idea is close to the covered-call rules of section 6, so it counts as a trial of their family. `data_through: 2026-12-31`.
