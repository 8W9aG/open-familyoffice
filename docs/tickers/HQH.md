---
ticker: HQH
written: 2026-12-28T13:54:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  HQH is a closed-end healthcare fund on the NYSE, so its price can differ from the value of
  its holdings. It moves with biotechnology shares, and it pays out about 12% of its price a
  year. The usual discount to net asset value has almost closed, so a buyer today gets much
  less of it than in 2023.
sources:
  - https://www.cboe.com/us/equities/market_statistics/rule605/
  - ftp://ftp3.interactivebrokers.com/usa.txt
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
  - https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
  - https://doi.org/10.1111/jfir.12122
---

## 1. What it is

`HQH` is Abrdn Healthcare Investors, a US closed-end fund that trades on the NYSE in US dollars (`registry/tickers/HQH.yaml`). A closed-end fund has a fixed number of shares. Nobody can swap a share for its part of the holdings each day, as an ETF's dealers can. So the price can stay above or below the net asset value (NAV), which is the value of the holdings for each share.

- **Holdings:** this repo has no list of them. The name says healthcare, and the returns look most like a biotechnology fund's (section 4).
- **Fees:** this repo has no source for the fund's expense ratio. The NAV is what is left after the fund's own costs, so the returns here already carry them.
- **Liquidity:** in the 252 sessions to 2026-12-24, the median volume was 166,300 shares a day, or about $3.3 million. That is small. `IHE`, a pharmaceutical ETF, trades about $11 million a day ([VHT](VHT.md)).
- **Spread:** 14.0 basis points, from Cboe's Rule 605 statistics.
- **Borrow fee:** 0.77% a year, from the broker's list of 2026-12-27. The median of the 220 funds in the basket `closed-end-funds` is 1.4% ([review](../literature/exploiting-closed-end-fund-discounts.md)).
- **Commission:** the broker charges $0.005 a share, with a minimum of $1. At the last close of $21.04, that is about 2.4 basis points.

**Tax** (`open_familyoffice/costs/tax.py`, `open_familyoffice/offshore_funds/__init__.py`):

- **UK:** HMRC does not take the ordinary shares of a US closed-end fund as an offshore fund. So the project taxes a gain on `HQH` as a capital gain. `IBB` has no reporting status, so the project taxes a gain on it as income.
- **Australia:** the 50% discount applies to a gain on shares held for 12 months.
- **New Zealand:** a gain from trading is income.
- **UAE:** there is no personal tax on the gain.
- **Payouts:** the large payouts matter more here than for most shares, because they are taxed as they arrive. Our data doesn't split them into income, gains and returned capital.

## 2. Who runs it

The fund's name shows the Abrdn brand, and so do three related funds in the registry: `HQL`, `THQ` and `THW`. This repo has no filing or page that names the portfolio managers or the board. So this section gives no names, and it does not say how long the current manager has run the fund. The history below starts in 1987, and one manager may not have made all of it.

The project's copies of `sec-edgar` and `sec-insiders` were not used here, because the registry gives `HQH` no filer number.

## 3. The data

The price source is `yahoo-finance`, symbol `HQH`. It has 9,995 daily bars from 1987-04-23 to 2026-12-24. No gap is longer than 7 days, and the longest is the market's closure in September 2001.

The NAV is a second series from the same source, `XHQHX`. It has 3,790 values, from 2011-11-28 to 2026-12-24. So the discount is known for 15 of the 40 years.

**Caveat: some net asset values repeat the day before.** On 144 of the 3,790 days, the NAV is the same as the day before. On 29 of those days, the price moved by more than 1%, so the NAV was probably not updated. The clearest case is 2026-11-20. The price fell and the fund went ex-dividend, but the NAV stayed at $20.67. The discount then reads 8.8%, against 1.2% the day before and 1.7% the session after. A rule that reads the discount can see a cheap fund there that does not exist.

**Survivorship:** `HQH` is here because it still trades. The basket `closed-end-funds` holds only funds that trade in December 2026.

- **Payouts:** Yahoo has 119 of them, but only one a year in several years before 2000, and none in 1989, 1990 or 1992 to 1994. This repo can't check whether those years had none or Yahoo lacks them. A missing payout makes the return look too low.
- **What our copy cannot show:** the holdings, the split of each payout, any borrowing by the fund, and rights offers or buybacks. A rights offer below NAV would change the value of each share.

Better sources to consider:

| Dataset | Provider | Access | What it adds | Impact |
| --- | --- | --- | --- | --- |
| Fund holdings and annual reports | SEC EDGAR (N-PORT and N-CSR) | free | The holdings, the expense ratio, the managers, and the split of each payout | high |
| Closed-end funds that closed or merged | CRSP | paid | A sample with no survivorship bias | high |
| Daily borrow fees | A daily archive of the broker's list | paid | The cost of a short in each year | medium |

## 4. How it behaves

**Return and risk.** The fund returned 10.61% a year with 27.74% volatility. Its Sharpe ratio over bills is 0.39 ± 0.16. The return counts each payout as if it were reinvested.

**Losses are long.** The largest was 56.17%, from 1992-01-09 to 1994-12-19, and it took 1,830 days to recover. The main phases are:

| Phase | From | To | Return | Volatility a year |
| --- | --- | --- | ---: | ---: |
| First rise, with the 1987 crash in it | 1987-04-23 | 1992-01-09 | +215.1% | 37.6% |
| Early 1990s fall | 1992-01-09 | 1994-12-19 | −56.2% | 31.8% |
| Rise into the 2000 peak | 1994-12-19 | 2000-03-31 | +242.8% | 29.7% |
| Rise after the financial crisis | 2009-03-02 | 2015-07-31 | +523.7% | 22.6% |
| Fall from mid-2015 | 2015-07-01 | 2016-12-30 | −30.5% | 33.9% |
| Latest rise | 2023-10-27 | 2026-12-24 | +120.5% | 21.4% |

The phases were chosen after the fact, from the chart.

**Extreme days come with market breaks.** The worst days include 2000-04-14 (−16.0%), 1987-10-20 (−14.9%), 1997-10-27 (−12.5%), 2020-03-12 (−10.9%) and 2008-11-20 (−9.3%). The skew is near zero (0.05), but the kurtosis is 12.22 against 3 for a normal distribution. The tail exponents are 2.47 ± 0.11 for losses and 2.72 ± 0.12 for gains, so very large days are much more common than a normal distribution allows.

**Yesterday's return says little.** The autocorrelation at one day is 0.018, with a standard error of 0.010. The size of moves does persist: the figure for absolute returns is 0.298 at one day and 0.140 at 21 days.

**The calendar.** Wednesday has the highest mean (0.145% ± 0.036%) and Monday the lowest (−0.067% ± 0.044%). January has the highest monthly mean (0.206% ± 0.067%). With 17 means to look at, a few high ones are expected by chance.

**Market conditions.** The mean day is 0.133% ± 0.030% in the calmest condition and 0.056% ± 0.024% in the next. In conditions 3 and 4 it is −0.024% ± 0.060% and −0.007% ± 0.044%. Neither can be told from zero.

**What it moves with.** The profile gives a correlation of 0.580 and a beta of 0.80 ± 0.02 to `SPY`, 0.063 to `AGG`, 0.045 to `GLD` and 0.174 to `BTC-USD`. These are the figures against healthcare funds, on weekly returns:

| Fund | Weekly returns from | Correlation | Beta |
| --- | --- | ---: | ---: |
| `HQL` | May 1992 | 0.863 | 0.82 |
| `IBB` | February 2001 | 0.785 | 0.76 |
| `XBI` | February 2006 | 0.763 | 0.62 |
| `VHT` | February 2004 | 0.751 | 1.05 |

**The discount.** The median is 6.7% since November 2011. It was widest at 21.4% on 2020-03-18, and the largest premium was 8.8% on 2014-05-23. The fund traded above its NAV on 12.6% of the days. These are the yearly means:

| Year | 2013 | 2015 | 2017 | 2019 | 2020 | 2021 | 2023 | 2024 | 2025 | 2026 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Price over NAV | −1.3% | +1.1% | −3.1% | −10.1% | −12.6% | −2.3% | −14.5% | −11.7% | −8.8% | −5.6% |

The gap changes slowly. Its correlation with its own value 21 trading days before is 0.88, and it is 0.35 after 252 days.

**The dependency graph** has no usable edge for `HQH` in its latest build.

## 5. What drives it

Three things make the return: the holdings, the discount, and the payouts.

- **The holdings follow biotechnology.** [Biopharmaceutical returns](../literature/biopharmaceutical-investment-returns.md) reports that biotechnology portfolios depend on a few extreme winners and have a beta above 1. [Financing biomedical innovation](../literature/financing-biomedical-innovation.md) says that young drug companies need outside money, so they are sensitive to credit and interest rates. How far this applies to `HQH` depends on its holdings, which we don't have.
- **Policy risk.** [Financial health economics](../literature/financial-health-economics.md) finds that healthcare shares earn 4% to 6% a year more after adjusting for risk. It reads this as pay for the risk of government action on profits.
- **The discount returns to a normal level.** [Exploiting closed-end fund discounts](../literature/exploiting-closed-end-fund-discounts.md) finds that funds at a large discount go on to earn more than funds at a premium. It estimates a half-life of 7.7 months. Its returns are before all costs.
- **The mood of private investors.** Lee, Shleifer and Thaler (1991) explain the discount this way. The review is open as #4728. [Baker and Wurgler](../literature/baker-wurgler-investor-sentiment.md) use the mean discount as one part of their index of sentiment.
- **The payouts.** The last four total $2.58, or 12.3% of the last price. In 2023 the four came to $1.60. A payout is not a return: the NAV falls by about the same amount on the day. From 2011-11-28 to 2026-12-24 the NAV rose from $14.93 to $21.54, and the fund paid $30.91 a share.

From November 2011, the price returned 13.0% a year with payouts, and the NAV 12.0%. Part of the difference is the discount, which went from 9.8% to 2.3%. That gain can't be repeated from here, because little of the discount is left.

## 6. What the project knows

One strategy trades `HQH`: `closed-end-fund-discounts-within-type`, through the basket `closed-end-funds`. Its verdict is "paper trade".

- **The rule:** each week it compares 220 funds with others of the same type. It buys those that are cheap against their own history, and sells short those that are dear.
- **The result:** 5.0% a year against bills' 4.1%, from 1980 to 2026. Its [paper](../../papers/closed-end-fund-discounts-within-type/README.md) finds that the edge is weaker from 2023, and that three years of stress give most of the profit.
- **What it says about `HQH`:** nothing on its own. The result comes from 220 funds, and the record gives no separate figure for this one.

No portfolio lists `HQH`. No earlier draw chose it. The nearest reports are [IBB](IBB.md) and [VHT](VHT.md).

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-24, `HQH` returned +4.2% with payouts. The NAV returned +1.3%, so most of the gain came from the discount. It went from 4.9% to 2.3%, and the price closed above the NAV on one day, 2026-12-08.

| Return with payouts | `HQH` | `IBB` | `XBI` | `VHT` | `SPY` |
| --- | ---: | ---: | ---: | ---: | ---: |
| The quarter to 2026-12-24 | +4.2% | +5.5% | −0.3% | +7.3% | −2.6% |
| 2026 to 2026-12-24 | +25.7% | +31.8% | +29.0% | +19.0% | +9.8% |

This run read no news, so the table gives the largest moves and the scheduled events, and it does not say why the price moved. The returns are from `scripts/ticker_news.py`. The FOMC's statements came at 14:00 ET, during the session.

| Session | What our data shows | Return | Less `SPY` |
| --- | --- | ---: | ---: |
| 2026-10-28 | FOMC statement | +0.72% | +0.38% |
| 2026-11-05 | The quarter's largest fall, on a day when `SPY` also fell | −6.45% | −2.04% |
| 2026-11-20 | Ex-dividend day, $0.68 a share, the largest payout since 2015 | −4.36% | −0.72% |
| 2026-11-23 | Rebound with the market | +4.93% | +0.23% |
| 2026-12-09 | FOMC statement and projections | −3.31% | −3.36% |
| 2026-12-10 | A second fall | −4.00% | −1.07% |

Sentiment: not applicable. `gdelt` has no series for `HQH`.

### Ahead

- **FOMC statements:** 2027-01-27 and 2027-03-17, at 14:00 ET, from the Federal Reserve's calendar. The March meeting also has projections.
- **The next payout:** the last three first-quarter payouts went ex-dividend on 2024-02-21, 2025-02-21 and 2026-02-20. So late February 2027 is likely. The fund's own announcement is not in our data.
- **The discount:** at 2.3% it is well inside its median of 6.7%. A return to the median would cost a holder about 4.5% before any change in the NAV.

## 8. Ideas

**Hindsight.** Each idea comes from the full history to 2026-12-24. The first three read the discount, so each counts as a trial in the family of `closed-end-fund-discounts-within-type`.

- **Hold the cheapest of the four healthcare funds.** Each week, score `HQH`, `HQL`, `THQ` and `THW` by the discount less its own 252-day mean, in standard deviations. Hold the one with the lowest score, with no short side and so no borrow fee. Source: Patro, Piccotti and Wu (2017) and section 4. Refuted if it does not beat 1/N of the four after costs and tax, or if it fails StepM. `data_through: 2026-12-24`.
- **Switch between the fund and an ETF on the discount.** Hold `HQH` when its discount is wider than its 252-day mean by one standard deviation, and `VHT` when it is narrower by one. Keep the position in between. Both are taxed as capital gains in the UK. Source: section 4, where the gap changes slowly. Refuted if it does not beat an equal split of `HQH` and `VHT` after costs and tax. `data_through: 2026-12-24`.
- **Ignore a net asset value that was not updated.** In `closed-end-fund-discounts-within-type`, skip a fund's score on a day when its NAV repeats and its price moved by more than 1%. Source: section 3. Refuted if the monthly Sharpe ratio does not rise in the harness. A fall would mean that part of the recorded edge came from false discounts. `data_through: 2026-12-24`.
- **Hold the fund only in calm markets.** Hold `HQH` in market conditions 1 and 2 of `conditions.py`, and bills otherwise. Source: the condition means in section 4, which describe the same history. Refuted if its Sharpe ratio over bills does not beat holding `HQH` at all times after costs and tax. `data_through: 2026-12-24`.
