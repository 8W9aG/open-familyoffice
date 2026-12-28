---
ticker: BGR
written: 2026-12-28T15:46:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  BGR is a closed-end energy fund on the NYSE, so its price can differ from the value of its
  holdings. It moves almost one for one with the US energy sector, but XLE has returned more
  since 2005. The discount to net asset value widened in 2026, so a holder earned much less
  than the holdings did.
sources:
  - https://www.cboe.com/us/equities/market_statistics/rule605/
  - ftp://ftp3.interactivebrokers.com/usa.txt
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
  - https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
  - https://doi.org/10.1111/jfir.12122
  - docs/tickers/HO.md
---

## 1. What it is

`BGR` is the BlackRock Energy and Resources Trust, a US closed-end fund that trades on the NYSE in US dollars (`registry/tickers/BGR.yaml`). A closed-end fund has a fixed number of shares. Nobody can swap a share for its part of the holdings each day, as an ETF's dealers can. So the price can stay above or below the net asset value (NAV), which is the value of the holdings for each share.

- **Holdings:** this repo has no list of them. The name says energy and resources, and the returns look like those of the US energy sector (section 4).
- **Fees:** this repo has no source for the expense ratio. The NAV is what is left after the fund's own costs, so the returns here already carry them.
- **Liquidity:** in the 252 sessions to 2026-12-24, the median volume was 94,950 shares a day, or about $1.6 million. That is half of what `HQH`, a healthcare fund of the same kind, trades ([HQH](HQH.md)).
- **Spread:** 21.4 basis points, from Cboe's Rule 605 statistics.
- **Borrow fee:** 0.34% a year, from the broker's list of 2026-12-27. The median of the 220 funds in the basket `closed-end-funds` is 1.4% ([review](../literature/exploiting-closed-end-fund-discounts.md)).
- **Commission:** the broker charges $0.005 a share, with a minimum of $1. At the last close of $16.39, that is about 3 basis points.

**Tax** (`open_familyoffice/costs/tax.py`, `open_familyoffice/offshore_funds/__init__.py`):

- **UK:** HMRC does not take the ordinary shares of a US closed-end fund as an offshore fund. So the project taxes a gain on `BGR` as a capital gain. `XLE` has no reporting status, so the project taxes a gain on it as income.
- **Australia:** the 50% discount applies to a gain on shares held for 12 months.
- **New Zealand:** a gain from trading is income.
- **UAE:** there is no personal tax on the gain.
- **Payouts:** they are taxed as they arrive. Our data doesn't split them into income, gains and returned capital.

## 2. Who runs it

The fund's name shows the BlackRock brand. This repo has no filing or page that names the portfolio managers or the board. So this section gives no names, and it does not say how long the current managers have run the fund.

The project's copies of `sec-edgar` and `sec-insiders` were not used here, because the registry gives `BGR` no filer number.

## 3. The data

The price source is `yahoo-finance`, symbol `BGR`. It has 5,536 daily bars from 2004-12-23 to 2026-12-24. No gap is longer than 7 days.

The NAV is a second series from the same source, `XBGRX`. It has 5,508 values, from 2005-02-03 to 2026-12-24. So the discount is known for almost the whole history.

**Caveat: some net asset values repeat the day before.** On 200 of the 5,508 days, the NAV is the same as the day before. On 60 of those days, the price moved by more than 1%, so the NAV was probably not updated. One case is 2020-04-22, when the price rose 6.5% and the NAV stayed at $7.07. A rule that reads the discount sees a change there that may not exist.

**Survivorship:** `BGR` is here because it still trades. The basket `closed-end-funds` holds only funds that trade in December 2026.

- **Payouts:** Yahoo has 187 of them, from 2005. They came once a quarter up to 2014, and have come once a month since. This repo can't check them against the fund's own notices.
- **Suspect moves:** the record of `closed-end-fund-discounts-within-type` flags two in this series, the first on 2013-12-18. On that day the fund went ex-dividend for $2.905 a share, its largest payout, so that move has a cause.
- **What our copy cannot show:** the holdings, any options that the fund writes, and the split of each payout. It also lacks any borrowing by the fund, rights offers and buybacks.

Better sources to consider:

| Dataset | Provider | Access | What it adds | Impact |
| --- | --- | --- | --- | --- |
| Fund holdings and annual reports | SEC EDGAR (N-PORT and N-CSR) | free | The holdings, options, expense ratio, managers, and the split of each payout | high |
| Closed-end funds that closed or merged | CRSP | paid | A sample with no survivorship bias, and more energy funds to compare | high |
| Daily borrow fees | A daily archive of the broker's list | paid | The cost of a short in each year | medium |

## 4. How it behaves

**Return and risk.** The fund returned 6.29% a year with 29.18% volatility. Its Sharpe ratio over bills is 0.29 ± 0.21, which is not clearly above zero. The return counts each payout as if it were reinvested.

**One long loss covers most of the history.** The largest was 72.60%, from 2014-07-24 to 2020-03-18, and it took 1,471 days to recover. The main phases are:

| Phase | From | To | Return | Volatility a year |
| --- | --- | --- | ---: | ---: |
| Rise to the 2008 peak | 2004-12-27 | 2008-07-01 | +102.4% | 19.5% |
| Fall in the financial crisis | 2008-07-01 | 2008-11-20 | −69.7% | 87.8% |
| Recovery | 2008-11-20 | 2014-07-24 | +306.1% | 30.8% |
| Long fall | 2014-07-24 | 2020-03-18 | −72.6% | 25.9% |
| Latest rise | 2020-03-18 | 2026-12-24 | +461.3% | 27.4% |

The phases were chosen after the fact, from the chart.

**Extreme days come with market breaks.** The worst days are 2020-03-18 (−19.1%), 2008-11-20 (−17.0%), 2020-03-09 (−14.9%) and 2020-03-12 (−14.3%). The best is 2008-10-13 (+25.6%). The skew is −0.24, and the kurtosis is 22.04 against 3 for a normal distribution. The tail exponents are 2.21 ± 0.13 for losses and 2.64 ± 0.16 for gains. So very large days are much more common than in a normal distribution.

**Yesterday's return says a little.** The autocorrelation at one day is 0.056, with a standard error of 0.013 that assumes independent returns. Large moves cluster here, so the true error is larger. The size of moves persists: the figure for absolute returns is 0.325 at one day and 0.244 at 21 days.

**The calendar.** Friday has the highest mean (0.114% ± 0.048%) and Monday the lowest (−0.094% ± 0.067%). January has the highest monthly mean (0.180% ± 0.080%). With 17 means to look at, a few high ones are expected by chance.

**Market conditions.** The mean day is 0.055% ± 0.029% in the calmest condition and 0.061% ± 0.034% in the next. In condition 3 it is −0.730% ± 0.304%, but that condition holds only 93 days. In condition 4 it is 0.014% ± 0.165%.

**What it moves with.** The profile gives a correlation of 0.631 and a beta of 0.97 ± 0.05 to `SPY`, 0.030 to `AGG`, 0.152 to `GLD` and 0.135 to `BTC-USD`. These are the figures against energy series, on weekly returns since the fund began:

| Series | What it is | Correlation | Beta |
| --- | --- | ---: | ---: |
| `PEO` | A closed-end natural resources fund | 0.905 | 1.05 |
| `XLE` | The US energy sector ETF | 0.879 | 0.96 |
| `CVX` | Chevron | 0.773 | 0.89 |
| `XOM` | ExxonMobil | 0.728 | 0.89 |
| `KYN` | A closed-end energy infrastructure fund | 0.713 | 0.64 |
| `CL` | WTI crude oil | 0.542 | 0.42 |

So the fund is close to a holding of US energy shares, and much less close to oil itself. Its volatility is about the same as `XLE`'s. From 2005-02-03 to 2026-12-24, `BGR` returned 6.4% a year, `PEO` 7.1% and `XLE` 8.5%.

**The discount.** The median is 9.1%. It was widest at 24.1% on 2008-11-21, and the largest premium was 10.3% on 2015-01-29. The fund traded above its NAV on only 2.1% of the days. These are the yearly means:

| Year | 2006 | 2008 | 2010 | 2013 | 2015 | 2017 | 2020 | 2022 | 2024 | 2025 | 2026 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Price over NAV | −11.9% | −14.5% | −3.5% | −10.0% | −3.2% | −9.4% | −9.2% | −11.7% | −11.3% | −5.1% | −9.4% |

The gap changes slowly, but it does not last for a year. Its correlation with its own value 21 trading days before is 0.81, and it is 0.07 after 252 days.

**The dependency graph** has no usable edge for `BGR` in its latest build.

## 5. What drives it

Three things make the return: the holdings, the discount, and the payouts.

- **The holdings follow energy shares, which follow oil.** [Oil and the stock markets](../literature/oil-and-stock-markets.md) explains the reaction of US shares to oil by the change in companies' cash flows. A producer gains from a higher oil price, while most other companies lose.
- **The cause of an oil move matters.** [Oil price shocks and the US stock market](../literature/oil-shocks-stock-market.md) finds that demand moves shares more than supply does. When the world economy grows, oil and shares rise together. That fits a fund with a beta near 1 to both `SPY` and `XLE`.
- **What the companies do with oil.** [Vertical integration](../literature/vertical-integration-oil-valuation.md) reports that refining smooths the earnings of an integrated company. How much this helps `BGR` depends on its holdings, which we don't have.
- **The discount returns to a normal level.** [Exploiting closed-end fund discounts](../literature/exploiting-closed-end-fund-discounts.md) finds that funds at a large discount go on to earn more than funds at a premium. It estimates a half-life of 7.7 months. Its returns are before all costs.
- **The mood of private investors.** Lee, Shleifer and Thaler (1991) explain the discount this way. The review is open as #4728. [Baker and Wurgler](../literature/baker-wurgler-investor-sentiment.md) use the mean discount as one part of their index of sentiment.
- **The payouts.** The fund pays $0.097 a month, or $1.164 a year. That is 7.1% of the last price and 6.2% of the NAV. A payout is not a return: the NAV falls by about the same amount on the day. From 2005-02-03 to 2026-12-24 the NAV fell from $24.70 to $18.73, and the fund paid $33.77 a share.

From February 2005, the price and the NAV each returned 6.3% a year with payouts. So over the full history the discount added nothing. In one year it can matter much more, as 2026 shows (section 7).

## 6. What the project knows

One strategy has `BGR` in its universe: `closed-end-fund-discounts-within-type`, through the basket `closed-end-funds`. Its verdict is "paper trade".

- **The rule:** each week it compares 220 funds with others of the same type. It buys those that are cheap against their own history, and sells short those that are dear. A fund's type is the ETF that its NAV moves with most, and a type needs at least eight funds.
- **The result:** 5.0% a year against bills' 4.1%, from 1980 to 2026. Its [paper](../../papers/closed-end-fund-discounts-within-type/README.md) finds that the edge is weaker from 2023, and that three years of stress give most of the profit.
- **The energy type is often too small to trade.** This report repeated the rule's choice of type outside the harness, for each month from late 2004. `BGR` was of the `XLE` type in every month in which it had enough history. But that type had eight funds or more in only 104 of 266 months, and the last was November 2025. In December 2026 it has six: `BGR`, `KYN`, `NML`, `PEO`, `SRV` and `TYG`. So the rule probably holds no position in `BGR` now, however cheap it is. The harness's own record doesn't list each fund's type, so this is an estimate.

No portfolio lists `BGR`, and no earlier draw chose it. Earlier research draws chose other energy tickers, with reports on [XOM](XOM.md), [SLB](SLB.md), [APA](APA.md) and [USO](USO.md). The nearest report on a fund of this kind is [HQH](HQH.md).

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-24, `BGR` returned −1.3% with payouts, and its NAV +1.5%. The discount widened from 9.8% to 12.5%, and that made the difference. It was widest at 13.2% on 2026-12-17. The price peaked at $18.95 on 2026-10-30, its highest close of the year, and fell to $15.02 on 2026-12-16.

| Return with payouts | `BGR` | NAV of `BGR` | `PEO` | `XLE` | `XOM` | `SPY` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| The quarter to 2026-12-24 | −1.3% | +1.5% | +0.2% | +1.6% | −1.0% | −2.6% |
| 2026 to 2026-12-24 | +30.0% | +41.0% | +34.7% | +42.5% | +36.6% | +9.8% |

**The year's gap opened in February.** On 2026-02-02 the price fell 6.9% while the NAV fell 1.6%. The discount went from 2.3% to 7.5% in that session, and to 9.1% by the end of the month. Our data has no event for that day. A holder lost most of a year's payouts in one session, with little change in the holdings.

This run read no news. So the table gives the largest moves and the scheduled events, and it does not say why the price moved. The returns are from `scripts/ticker_news.py`. The FOMC's statements came at 14:00 ET, during the session.

| Session | What our data shows | Return | Less `SPY` | Less `XLE` |
| --- | --- | ---: | ---: | ---: |
| 2026-10-28 | FOMC statement | +0.60% | +0.26% | +0.25% |
| 2026-11-02 | First session after the quarter's high | −4.17% | −3.69% | −0.21% |
| 2026-11-04 | The day of the EIA's weekly oil report. Crude oil fell 8.3% ([CL](CL.md)) | −4.47% | −6.12% | +0.27% |
| 2026-11-18 | No dated event in our data | −3.15% | −2.85% | +0.11% |
| 2026-11-30 | First session after OPEC+ put off its decision on 2027 production, on 2026-11-29 ([HO](HO.md)) | +0.85% | +0.22% | −0.04% |
| 2026-12-09 | FOMC statement and projections | −1.76% | −1.81% | −2.01% |
| 2026-12-11 | The quarter's largest fall. Crude oil also fell | −4.77% | −5.03% | +0.03% |
| 2026-12-15 | No dated event in our data | −3.09% | −1.82% | −0.82% |

Most of the large falls were moves of the whole energy sector: less `XLE`, almost nothing is left.

Sentiment: not applicable. `gdelt` has no series for `BGR`.

### Ahead

- **Payouts:** the fund went ex-dividend on 2026-01-20, 2026-02-13 and 2026-03-13. So a payout near the middle of each month is likely. The fund's own notices are not in our data.
- **FOMC statements:** 2027-01-27 and 2027-03-17, at 14:00 ET, from the Federal Reserve's calendar. The March meeting also has projections.
- **OPEC+:** talks with its consultants should end by the end of March 2027, before the decision of 2027-06-06 ([HO](HO.md)).
- **The discount:** at 12.5% it is wider than its median of 9.1%, and 1.4 standard deviations wider than its mean of the last 252 days. A return to the median would give a holder about 4% before any change in the NAV. It could also widen: it was wider than 12% on 17% of the days.

This run found no notice of a merger, a rights offer or an end date in the project's data. It could not read the fund's filings.

## 8. Ideas

**Hindsight.** Each idea comes from the full history to 2026-12-24, and none is evidence of an edge. The first three read the discount, so each counts as a trial in the family of `closed-end-fund-discounts-within-type`.

- **Let small types trade.** In `closed-end-fund-discounts-within-type`, lower the fewest funds in a type from eight to five, so that the six energy funds can trade. Source: section 6. Refuted if the monthly Sharpe ratio after costs does not rise in the harness. One long and one short in a group of six carry more risk of a single fund, so a fall is quite possible. `data_through: 2026-12-24`.
- **Hold the cheaper of two similar funds.** `BGR` and `PEO` have a weekly correlation of 0.905. Each week, score both by the discount less its own 252-day mean, in standard deviations. Hold the one with the lower score, and switch only when the scores differ by more than one. There is no short side and so no borrow fee. Source: Patro, Piccotti and Wu (2017) and section 4. Refuted if it does not beat an equal split of the two after costs and tax, or if it fails StepM. The measured spreads of 21.4 and 24.7 basis points make each switch expensive. `data_through: 2026-12-24`.
- **Switch between the fund and the ETF on the discount.** Hold `BGR` when its discount is wider than its 252-day mean by one standard deviation, and `XLE` when it is narrower by one. Keep the position in between. Source: section 4, where the gap returns to its mean within a year. Refuted if it does not beat holding `XLE` at all times after costs and tax. `XLE` has the higher return since 2005, so that is the test to pass, not `BGR`. `data_through: 2026-12-24`.
- **Hold energy only when oil and shares rise together.** Hold `BGR` when the 63-day returns of `CL` and `SPY` are both above zero, and bills otherwise. Source: Kilian and Park (2009), who find that shares rise with oil when demand causes the rise. Refuted if its Sharpe ratio over bills does not beat holding `BGR` at all times after costs and tax. Also refuted if the same rule does no better on `XLE`. `data_through: 2026-12-24`.
