---
ticker: RCS
written: 2026-12-31T10:40:00Z
quarter: 2026Q4
data_through: 2026-12-30
driver: ""
summary: >-
  RCS is a PIMCO closed-end bond fund whose price has nearly always been above the value of its
  holdings. That premium reached 80% in December 2024 and is about 5% now. The holdings earned a
  small gain in the quarter to 30 December 2026, but the fund's price lost about 9% with payouts,
  because the premium shrank.
sources:
  - https://www.cboe.com/us/equities/market_statistics/rule605/
  - ftp://ftp3.interactivebrokers.com/usa.txt
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
  - https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
  - https://doi.org/10.1111/jfir.12122
  - https://doi.org/10.1111/j.1540-6261.1995.tb04796.x
  - docs/tickers/PNI.md
---

## 1. What it is

`RCS` is the PIMCO Strategic Income Fund, Inc., a US closed-end fund that trades on the NYSE in US dollars (`registry/tickers/RCS.yaml`). A closed-end fund has a fixed number of shares. Nobody can swap a share for its part of the holdings each day, as an ETF's dealers can. So the price can stay above or below the net asset value (NAV), which is the value of the holdings for each share.

- **Holdings:** this repo has no list of them. The NAV moves most like bonds of emerging markets and high-yield bonds (section 4).
- **Fees and borrowing:** this repo has no source for the expense ratio or for any debt of the fund. The NAV is what is left after the fund's own costs, so the returns here already carry them.
- **Payouts:** one a month, of $0.04 since January 2025. At the last close of $4.50 that is 10.7% a year. On the NAV of $4.27 it is 11.2%.
- **Liquidity:** in the 252 sessions to 2026-12-30, the median volume was about 140,000 shares a day, or about $0.74 million.
- **Spread:** 37.5 basis points, from Cboe's Rule 605 statistics. That is about 13 days of the fund's payouts.
- **Borrow fee:** 0.71% a year, from the broker's list of 2026-12-27. The median of the 220 funds in the basket `closed-end-funds` is 1.4% ([review](../literature/exploiting-closed-end-fund-discounts.md)).
- **Commission:** the broker charges $0.005 a share, with a minimum of $1. At the last close, that is about 11 basis points.

**Tax** (`open_familyoffice/costs/tax.py`, `open_familyoffice/offshore_funds/__init__.py`):

- **UK:** HMRC does not take the ordinary shares of a US closed-end fund as an offshore fund. So the project taxes a gain on `RCS` as a capital gain.
- **Australia:** the 50% discount applies to a gain on shares held for 12 months.
- **New Zealand:** a gain from trading is income.
- **UAE:** there is no personal tax on the gain.
- **Payouts:** they are taxed as they arrive. Our data doesn't split them into income, gains and returned capital.

## 2. Who runs it

The fund carries PIMCO's name. This repo has no filing or page that names its portfolio managers, its officers or its board, and this run could not read external pages. So this section gives no names. [PNI](PNI.md) names the managers and the board of another PIMCO fund. That report does not say that the same people run this one.

The registry gives `RCS` no filer number, so the project's `sec-insiders` has no trades by its insiders. The history starts in 1994, and our data does not show how many teams have run the fund since then.

## 3. The data

The price source is `yahoo-finance`, symbol `RCS`. It has 8,251 daily bars from 1994-03-18 to 2026-12-30. No gap is longer than 7 days.

The NAV is a second series from the same source, `XRCSX`. It has 5,511 values, from 2005-02-03 to 2026-12-30. So the premium is known for the last 22 years, and not for the first 11.

**Now left out: a false net asset value on 2026-12-07.** Yahoo's NAV fell 8.4% that day and rose 8.9% the next, while the price moved 0.2%. The NAV of `PCM`, the PCM Fund, fell 6.4% and returned on the same two days. `PDI`, `PTY`, `PFN`, `PFL`, `PCN` and `PHK`, six other PIMCO funds, showed nothing. The project now leaves out both false values (#5105).

**Now added: eleven missing payouts.** Yahoo has none for 2022-12-09, where Alpha Vantage and PIMCO's schedule have $0.051 (Yahoo also lacks $0.080 for `PCM` on the same day). Yahoo also has none from 1994-10-05 to 1995-09-13. SEC Form NSAR-B filings (CIK 0000916183) give $0.7460 a share for the fiscal year to January 1995. They give $0.8880 (twelve payments of $0.074) for the year to January 1996. That leaves three payouts in late 1994 and January 1995 ($0.074, $0.154 with a $0.080 extra, and $0.074). It also leaves seven payouts of $0.074 from February to August 1995. The project now adds all eleven payouts (#5105), bringing the yearly return since 1994 from 6.4% to about 6.8%. The tables in sections 4 to 7 are from before these changes.

- **The payout of 2001-12-05:** Yahoo has $0.258 and Alpha Vantage has $0.184. The 2002 annual report (Form N-30D and Form NSAR-B) gives $0.9980 for the fiscal year to January 2002. That is twelve regular payouts of $0.074 plus a $0.110 year-end special. Yahoo lists ten regular payouts to November 2001 ($0.741) and no January 2002 entry. Its $0.258 combines December's $0.074, the $0.110 special and January's $0.074 (#5105).
- **Repeated values:** the NAV is the same as the day before on 1,344 of the 5,511 days. One cent is 0.23% of the NAV, so a quiet day can do that with no error. On 404 of them the price moved by more than 1%.
- **Persistent premiums now pass the harness filter.** Previously `fund_reads.WIDEST` left out any day when the price was more than 65% above the NAV (`RCS` was above that on 82 days from 2024-09-11 to 2025-10-08). The harness now keeps a value outside `WIDEST` when it is positive and moves by no more than `WIDEST` from the last true value (#5105).
- **What our copy cannot show:** the holdings, any debt, the split of each payout, and who owns the fund.

**Survivorship:** `RCS` is here because it still trades. The basket `closed-end-funds` holds only funds that trade in December 2026.

Better sources to consider:

| Dataset | Provider | Access | What it adds | Impact |
| --- | --- | --- | --- | --- |
| Fund holdings and annual reports | SEC EDGAR (N-PORT and N-CSR) | free | The holdings, debt, expenses, managers, and the split of each payout | high |
| Closed-end funds that closed or merged | CRSP | paid | A sample with no survivorship bias | high |
| Daily borrow fees | A daily archive of the broker's list | paid | The cost of a short in each year | medium |

## 4. How it behaves

**Return and risk.** The fund returned 6.44% a year with 21.97% volatility. Its Sharpe ratio over bills is 0.28 ± 0.17, which is not clearly above zero. The return counts each payout as if it were reinvested.

**The holdings did better than the shares.** These are returns a year with payouts, to 2026-12-30:

| From | `RCS` | NAV of `RCS` | `PTY` | `PCM` | `AGG` | `HYG` | `SPY` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005-02-03 | 5.3% | 7.8% | 8.7% | 5.6% | 2.9% | not yet trading | 10.6% |
| 2007-04-12 | 5.6% | 8.1% | 8.8% | 6.2% | 2.9% | 4.7% | 10.6% |
| 2019-03-29 | −1.9% | 5.0% | 3.2% | −0.4% | 1.2% | 3.8% | 14.7% |

`PTY` is another PIMCO fund, and `PCM` is the PCM Fund, whose NAV moves much like this one's. The holder of `RCS` earned less than the holdings for two reasons. The premium fell from 15.4% to 5.4%. And a payout that is reinvested at a premium buys less than its worth of holdings.

**It has had two losses of more than a third, and it is in the second.** The largest was 46.66%, from 2019-03-29 to 2020-03-23, and it took 1,568 days to recover. The current one began on 2025-10-02, and the fund is 36.9% below that peak. The main phases are:

| Phase | From | To | `RCS` | NAV | `HYG` | Premium at the end |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| First years | 1994-03-18 | 2005-11-08 | +170.9% | not known | not yet trading | +25.1% |
| Loss of the premium | 2005-11-08 | 2007-08-16 | −24.3% | +9.0% | not yet trading | −12.2% |
| Long rise | 2007-08-16 | 2019-03-29 | +337.8% | +223.8% | +92.0% | +48.9% |
| Payout cut, then Covid | 2019-03-29 | 2020-03-23 | −46.7% | −15.7% | −16.5% | −3.4% |
| Second rise | 2020-03-23 | 2024-10-18 | +124.4% | +44.3% | +47.6% | +65.0% |
| Payout cut, then the fall of April 2025 | 2024-10-18 | 2025-04-22 | −26.3% | +1.9% | +0.1% | +21.7% |
| Rebound | 2025-04-22 | 2025-10-02 | +55.1% | +12.2% | +7.4% | +70.8% |
| Loss of the premium again | 2025-10-02 | 2026-12-30 | −36.9% | +4.8% | +0.8% | +5.4% |

The phases were chosen after the fact, from the chart. In six of the seven that have a NAV, the premium made most of the move.

**Extreme days.** The worst is 2025-01-03 (−24.2%), the session after a payout cut (section 5). The next are all in market breaks: 2020-03-12 (−12.5%), 2020-03-16 (−12.1%) and 2008-09-17 (−11.5%). The best are 2020-03-13 (+19.4%) and 2008-10-13 (+14.9%). The skew is −0.59, and the kurtosis is 29.29 against 3 for a normal distribution. The tail exponents are 2.44 ± 0.12 for losses and 2.72 ± 0.13 for gains. So very large days are much more common than in a normal distribution.

**Some of each move goes back the next day.** The autocorrelation at one day is −0.071, with a standard error of 0.011 that assumes independent returns. A price that jumps between the bid and the ask gives such a figure. So it is not a sign of a profit after costs. The size of moves persists: the figure for absolute returns is 0.350 at one day and 0.095 at 21 days.

**The calendar.** January has the highest monthly mean (0.157% ± 0.062% a day). Over whole months from 2006, the price returned 3.7% in the average January and rose in 18 of 21. The NAV returned 1.6%, so more than half of the gain was a change in the premium. January 2023 alone was +15.7%, and January 2025 was −14.7%. With 17 means to look at, one high one is not proof, but section 5 gives a reason for this one.

**Market conditions.** The mean day is 0.061% ± 0.020% in the calmest condition and 0.027% ± 0.028% in the next. It is −0.061% ± 0.056% in condition 3 and 0.045% ± 0.038% in condition 4. Only the first is clearly above zero.

**What it moves with.** The profile gives a correlation of 0.294 and a beta of 0.34 ± 0.04 to `SPY`. To `AGG` they are 0.154 and 0.72 ± 0.15. The correlation is 0.036 to `GLD` and 0.107 to `BTC-USD`. Weekly returns of the NAV show more about the holdings:

| Weekly correlation with | NAV, 2005 to 2013 | NAV, 2014 to 2019 | NAV, 2020 to 2023 | NAV, 2024 to 2026 | Price, 2024 to 2026 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `EMB`, bonds of emerging markets | 0.46 | 0.40 | 0.82 | 0.82 | 0.24 |
| `HYG`, high-yield bonds | 0.57 | 0.31 | 0.73 | 0.72 | 0.29 |
| `AGG`, US bonds | 0.32 | 0.23 | 0.56 | 0.68 | 0.12 |
| `TLT`, long US Treasury bonds | −0.03 | 0.05 | 0.19 | 0.54 | 0.07 |
| `SPY`, US shares | 0.41 | 0.18 | 0.67 | 0.33 | 0.33 |

Since 2024 the price has had a correlation of only 0.27 with the fund's own NAV. So a buyer of `RCS` has mostly held the premium, and not the bonds.

**The premium.** The price was above the NAV on 98% of all days. The median premium is 16.2%. The largest was 79.9% on 2024-12-05, and the widest discount was 12.2% on 2007-08-16. The price was last below the NAV on 2022-06-21. These are the yearly means:

| Year | 2005 | 2007 | 2009 | 2012 | 2015 | 2017 | 2019 | 2020 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `RCS` | +13.5% | +5.0% | +15.7% | +24.2% | +6.5% | +24.0% | +38.6% | +11.7% | +10.2% | +25.9% | +50.4% | +46.8% | +17.8% |
| `PCM` | +14.4% | +1.1% | +4.8% | +8.6% | −3.9% | +8.6% | +11.3% | +11.6% | +19.3% | +33.0% | +26.7% | +6.7% | −0.9% |
| `PTY` | +5.1% | +4.8% | +10.3% | +20.0% | +5.2% | +11.3% | +24.7% | +26.4% | +14.9% | +23.1% | +25.6% | +18.7% | +3.6% |

The gap changes slowly. Its correlation with its own value 21 trading days before is 0.91, and it is 0.39 after 252 days.

**The dependency graph** has no usable edge for `RCS` in its latest build.

## 5. What drives it

Four things make the return: the premium, the payouts, credit and interest rates.

**A cut in the payout breaks the premium.** Alpha Vantage gives the day on which the fund declared each payout since 2019. The three cuts since then are:

| Declared | Payout a month | Cut | Next session | Return that day | Premium before | Premium after |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| 2019-04-01 | $0.072 to $0.061 | −15% | 2019-04-02 | −8.9% | 48.0% | 34.9% |
| 2020-06-01 | $0.061 to $0.051 | −16% | 2020-06-02 | −3.6% | 19.5% | 14.8% |
| 2025-01-02 | $0.051 to $0.040 | −22% | 2025-01-03 | −24.2% | 70.9% | 29.3% |

The NAV did not fall on any of the three days. The larger the premium, the larger the fall was. `PCM` cut its payout from $0.080 to $0.064 in the same month as the last of these, and fell 13.8% on 2025-01-03. `PDI`, `PTY`, `PFN`, `PFL`, `PCN` and `PHK` kept theirs, and none fell that day.

- **Investors react to a payout, and the reaction can go on.** [Michaely, Thaler and Womack](../literature/dividend-initiations-omissions.md) find that shares fall when a company stops its dividend, and drift down for up to 12 months. Here, the premium went back to 71% within nine months of the cut of 2025, and then fell. Three cuts are not a test.
- **Private investors like payouts.** [The Dividend Disconnect](../literature/dividend-disconnect.md) says that investors treat dividends and price gains as separate things. That can explain why some pay $1.80 for $1.00 of bonds.
- **The payout is more than the holdings earn.** It is 11.2% of the NAV a year. The NAV returned 5.0% a year since 2019-03-29, and 0.8% in 2026 to 2026-12-30. What is paid above that comes out of the NAV, which fell from $4.71 to $4.27 in 2026. It was $11.01 in February 2005, and the fund has paid about $19.70 a share since then.
- **The mood of private investors.** [Lee, Shleifer and Thaler](../literature/investor-sentiment-closed-end-fund-puzzle.md) explain the gap this way. Their monthly sample is stock funds only.
- **The gap returns to a normal level.** [Exploiting closed-end fund discounts](../literature/exploiting-closed-end-fund-discounts.md) finds this in 377 US funds, before all costs. For `RCS` the normal level itself has moved a lot, as the yearly means show.
- **Sales for tax losses at the end of the year.** [Starks, Yong and Zheng](../literature/tax-loss-selling-january-effect-muni-cefs.md) find a January effect in municipal bond closed-end funds. `RCS` is not one, but the last two Decembers look similar. The price lost 16.1% in December 2025 while the NAV gained 1.3%. It then rose 6.4% in January 2026.

## 6. What the project knows

One strategy has `RCS` in its universe: `closed-end-fund-discounts-within-type`, through the basket `closed-end-funds`. Its verdict is "paper trade".

- **The rule:** each week it compares 220 funds with others of the same type. It buys those that are cheap against their own history, and sells short those that are dear. A fund's type is the ETF that its NAV moves with most.
- **The result:** 5.0% a year against bills' 4.1%, from 1980 to 2026. Its [paper](../../papers/closed-end-fund-discounts-within-type/README.md) finds that the edge is weaker from 2023.
- **What it says about `RCS`:** nothing on its own. The record gives no separate figure for this fund. It flags three suspect moves in the series, the first on 2019-04-02. That one is the payout cut of section 5, so it is real.
- **Where the fund stands now:** the premium of 5.4% is 2.4 standard deviations below its mean of the last 252 days, which is 17.8%. So by its own history it is cheap, although it still costs more than its holdings. The rule also compares it with its type, which this report did not do.

Three portfolios hold that strategy: `fourteen-sources-past-risk`, `fourteen-sources-serve-first` and `fifteen-sources-new-listings`. Each has the verdict "paper trade".

`property-funds-own-discount-pairs` tried the same idea on five property funds, and it was rejected.

No earlier draw chose `RCS`. This is the project's first report on a taxable bond closed-end fund. The nearest are on [PNI](PNI.md), a PIMCO municipal bond fund, and on [SCD](SCD.md), [BGR](BGR.md), [USA](USA.md) and [HQH](HQH.md).

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-30, `RCS` returned −8.9% with payouts, and its NAV +1.6%. The premium went from 17.1% to 5.4%, the lowest since June 2022. So the bonds did not cause the loss. The highest close was $5.09 on 2026-11-10, and the lowest was $4.50 on the last two days.

| Return with payouts | `RCS` | NAV of `RCS` | `PCM` | `PDI` | `PTY` | `PFN` | `HYG` | `AGG` | `SPY` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| The quarter to 2026-12-30 | −8.9% | +1.6% | −0.4% | −0.2% | −4.1% | −0.6% | +0.0% | +1.8% | −4.0% |
| December to 2026-12-30 | −8.0% | +0.2% | −1.1% | −5.4% | −3.0% | −1.6% | −0.2% | −0.7% | −0.1% |
| 2026 to 2026-12-30 | −11.6% | +0.8% | −10.7% | −11.2% | −10.6% | −9.3% | −0.3% | −1.0% | +8.2% |

**The whole group lost its premium in 2026.** At the end of 2025 `RCS`, `PCM` and the six other PIMCO funds of section 3 were all above their NAV, by 4% to 18%. On 2026-12-30 `RCS` was the only one still above. The other seven were 4% to 7% below.

**The payout did not change.** The shares went ex-dividend for $0.04 on 2026-10-13, 2026-11-13 and 2026-12-11.

This run read no news. So the table gives the largest moves and the scheduled events, and it does not say why the price moved. The returns are from `scripts/ticker_news.py`. The FOMC's statements came at 14:00 ET, during the session.

| Session | What our data shows | Return | Less `SPY` |
| --- | --- | ---: | ---: |
| 2026-10-13 | Ex-dividend day, $0.04 | +0.00% | +0.01% |
| 2026-10-14 | A fall with the market | −2.20% | −1.11% |
| 2026-10-28 | FOMC statement | −0.61% | −0.95% |
| 2026-10-30 | The quarter's largest rise, while the market fell | +3.04% | +4.82% |
| 2026-11-12 | `AGG` fell 0.65% and `HYG` 0.48% | −1.57% | −1.22% |
| 2026-11-13 | Ex-dividend day, $0.04 | −0.20% | +0.16% |
| 2026-11-30 | A rise with the market | +2.28% | +1.65% |
| 2026-12-03 | A fall with a flat market | −2.21% | −2.25% |
| 2026-12-09 | FOMC statement and projections | −0.21% | −0.26% |
| 2026-12-11 | Ex-dividend day, $0.04 | −0.21% | −0.46% |
| 2026-12-15 | A fall with the market | −2.52% | −1.25% |
| 2026-12-17 | The quarter's largest fall, while the market rose 3.3% | −3.21% | −6.51% |
| 2026-12-18 | A rise with the market | +1.77% | +0.30% |
| 2026-12-29 | The second-largest fall, on high volume | −2.81% | −2.50% |
| 2026-12-30 | The last day, on high volume | +0.00% | +0.90% |

On the days of the largest falls, the NAV moved by less than 0.3%. So those falls were in the premium.

Volume was high at the end: about 498,500 shares on 2026-12-29 and 445,000 on 2026-12-30, more than three times the median. Only 2026-01-09 was busier than 2026-12-29 in 2026.

Sentiment: not applicable. `gdelt` has no mention of `RCS`.

### Ahead

- **The January notice:** the fund declared its January payout on 2024-01-02 and on 2025-01-02, and the second of these was the cut. The ex-dividend day was 2025-01-13 and 2026-01-13. So a notice in the first days of January 2027 is likely, with an ex-dividend day near the middle of the month. Our data has no notice for it yet.
- **FOMC statements:** 2027-01-27 and 2027-03-17, at 14:00 ET. The March meeting also has projections.
- **The premium:** at 5.4% there is much less of it to lose than before the cut of 2025. But the other seven funds show that it can go below zero.

This run found no notice of a merger, a rights offer or an end date in the project's data. It could not read the fund's filings.

## 8. Ideas

**Hindsight.** Each idea comes from the full history to 2026-12-30, and none is evidence of an edge. The first and the third read the premium, so each counts as a trial in the family of `closed-end-fund-discounts-within-type`.

- **Sell the fund whose premium is far above its sisters'.** Take the eight similar funds `RCS`, `PCM`, `PDI`, `PTY`, `PFN`, `PFL`, `PCN` and `PHK`. Each week, sell short the one with the highest premium when it is more than 20 points above the group's median. Hold the other seven against it in equal weights, and close when the gap is under 10 points. Source: Patro, Piccotti and Wu (2017) and section 4. Refuted if the return after costs and the borrow fee is not above bills, or if `RCS` and `PHK` give all of it. `data_through: 2026-12-30`.
- **Trade the days after a payout cut.** Take each fund in `closed-end-funds` that cuts its monthly payout by 10% or more, at the declared day of `alpha-vantage`. Sell it short at the close of the next session, hedge it with the ETF of its type, and hold for 60 sessions. Source: Michaely, Thaler and Womack (1995) and section 5. Refuted if the mean hedged return after costs and the borrow fee is not above zero by two standard errors. The rule sells after the first fall, so the −24.2% of 2025-01-03 can't help it. `data_through: 2026-12-30`.
- **Leave out a fund that pays more than it earns.** Add a filter to `closed-end-fund-discounts-within-type`. Compare each fund's yearly payout over its NAV with the NAV's return a year over the last three years. Buy no fund where the first is more than 5 points higher. Source: section 5, on a payout that the NAV can't support. Refuted if the monthly Sharpe ratio after costs does not rise in the harness. `data_through: 2026-12-30`.
- **Buy the year's losers among taxable bond funds before January.** Rank the basket's funds of the types `HYG` and `LQD` by price return for the year, five trading days before the end of December. Buy the worst fifth and sell at the end of January. Source: Starks, Yong and Zheng (2006) and section 5. The project has an open issue for the test on municipal funds, #4826. Refuted if it does not beat all such funds held over the same weeks, after costs and tax. There is one trade a year, so the test will be weak. `data_through: 2026-12-30`.
