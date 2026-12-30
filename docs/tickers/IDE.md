---
ticker: IDE
written: 2026-12-30T11:42:00Z
quarter: 2026Q4
data_through: 2026-12-29
driver: ""
summary: >-
  IDE is a small closed-end fund of infrastructure, industrial and materials shares from around
  the world, and it sells call options on part of its portfolio. It has returned about half as
  much a year as US industrial shares since 2010, with a similar beta to the market. Its price
  went from a small premium over its net asset value in July 2026 to a discount of 7.0% at the
  end of December.
sources:
  - https://individuals.voya.com/product/closed-end-fund/profile/voya-infrastructure-industrials-and-materials-fund
  - https://www.sec.gov/Archives/edgar/data/1417802/000110465926056270/tm268462d2_ncsr.htm
  - https://www.sec.gov/Archives/edgar/data/0001417802/000110465926124430/tm2625220d4_ncsrs.htm
  - https://www.sec.gov/Archives/edgar/data/1285890/000133294326000004/f45306d1.htm
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001417802&type=&dateb=&owner=include&count=40
  - https://www.sec.gov/Archives/edgar/data/1417802/000106299323010421/formsc13d.htm
  - https://www.sec.gov/Archives/edgar/data/1417802/000106299323019261/formsc13da.htm
  - https://www.sec.gov/Archives/edgar/data/1417802/000106299324014078/formsc13da.htm
  - https://www.sec.gov/Archives/edgar/data/1417802/000106299324015844/formsc13da.htm
  - https://www.sec.gov/Archives/edgar/data/1184765/000144554626008203/primary_doc.xml
  - https://www.stocktitan.net/news/IDE/voya-equity-closed-end-funds-declare-xy5qgbpp9556.html
  - https://www.chase.com/personal/investments/learning-and-insights/article/november-2026-stock-market-recap
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261112a.htm
  - https://www.cboe.com/us/equities/market_statistics/rule605/
  - ftp://ftp3.interactivebrokers.com/usa.txt
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
---

## 1. What it is

`IDE` is the Voya Infrastructure, Industrials and Materials Fund, a US closed-end fund that trades on the NYSE in US dollars. A closed-end fund has a fixed number of shares. Nobody can swap a share for its part of the holdings each day, as an ETF's dealers can. So the price can stay above or below the net asset value (NAV), which is the value of the holdings for each share.

- **Aim:** total return, from income, capital gains and capital appreciation. The fund began on 2010-01-26.
- **Holdings:** at least 80% of net assets in shares of infrastructure, industrial and materials companies. On 2026-11-30 it had 266 holdings, with 47.3% in the United States, 8.9% in Japan and 6.5% in Canada. The largest were the iShares MSCI ACWI ETF (2.2%), Cisco (1.8%), General Electric (1.6%), Siemens (1.5%) and Union Pacific (1.4%). Aerospace and defense was the largest industry, at 10.1%.
- **Options:** it sells call options on indices and ETFs, not on its own shares. The calls generally cover 15% to 50% of the portfolio's value. In the six months to 2026-08-31 their average notional was $74.2 million, which is about a third of net assets.
- **Size:** net assets of $187.7 million on 2026-11-30, with 15,161,336 shares.
- **Fees:** the management fee is 1.10% of managed assets a year. Expenses were 1.28% before the adviser's limit and 1.23% after it, on 2026-11-30. The NAV is what is left after these costs.
- **Payout policy:** $0.10 a share each month, whatever the fund earns.
- **Liquidity:** in the 252 sessions to 2026-12-29, the median volume was 42,650 shares a day, or about $0.55 million. That is a third of what `BGR` trades ([BGR](BGR.md)).
- **Spread:** 24.9 basis points, from Cboe's Rule 605 statistics (`registry/tickers/IDE.yaml`).
- **Borrow fee:** 2.27% a year, from the broker's list of 2026-12-27.
- **Commission:** the broker charges $0.005 a share, with a minimum of $1. At the last close of $11.76, that is about 4 basis points.

**Tax** (`open_familyoffice/costs/tax.py`, `open_familyoffice/offshore_funds/__init__.py`):

- **UK:** HMRC does not take the ordinary shares of a US closed-end fund as an offshore fund. So the project taxes a gain on `IDE` as a capital gain.
- **Australia:** the 50% discount applies to a gain on shares held for 12 months.
- **New Zealand:** a gain from trading is income.
- **UAE:** there is no personal tax on the gain.
- **Payouts:** they are taxed as they arrive. For US tax, the payouts of 2025 were mostly long-term gains: $0.86 of $1.20 a share. Another $0.19 was returned capital.

## 2. Who runs it

**The adviser** is Voya Investments, LLC. **The sub-adviser**, Voya Investment Management Co. LLC, picks the shares and sells the options.

**The portfolio managers** are Susanna Jacob, Russell Shtern and Kai Yee Wong. Shtern and Wong joined on 2025-10-31, when Justin Montminy was removed. The annual report gives no reason. This run found no start date for Jacob. The fund's page lists Shtern under "Voya Machine Intelligence", Wong as head of portfolio implementation, and Jacob as head of strategy research.

So the current team has run the fund for 14 months of its 17 years. The price history below is mostly the work of others.

**The officers and the chair**, from the proxy statement for the meeting of 2026-08-04:

| Person | Job | Since | Before |
| --- | --- | ---: | --- |
| Christian G. Wilson | President and chief executive officer | September 2024 | Head of global client portfolio management at Voya Investment Management, 2023 to 2024 |
| Todd Modic | Chief financial officer | November 2007 | Also president of Voya Funds Services, 2018 to 2022 |
| Joseph E. Obermeyer | Independent chairman | January 2025 | A trustee since 2013, and president of Obermeyer & Associates to 2024 |

This run searched for no lawsuits or enforcement actions against these people, so it can't say that there are none. It did not read the project's `sec-insiders` store for their trades, because the registry gives `IDE` no filer number.

**The large holders have changed.**

- **Saba Capital**, an activist, reported 5.07% on 2023-05-08 and 7.31% on 2023-10-12. It said that the shares were undervalued, and that it might name candidates for the board. It then sold in the market, to 6.20% in July 2024 and 4.73% in August 2024. EDGAR lists no later Schedule 13D.
- **First Trust** reported 607,135 shares, or 4.00%, on 2026-10-30. The proxy statement gave it 6.92%, from a filing of September 2024. It says that it doesn't seek control.

## 3. The data

The price source is `yahoo-finance`, symbol `IDE`. It has 4,253 daily bars from 2010-02-02 to 2026-12-29. No gap is longer than 7 days.

The NAV is a second series from the same source, `XIDEX`. It has a value for each of the 4,253 sessions. The fund's page gives a NAV of $12.69 for 2026-12-28.

**Caveat: some net asset values repeat the day before.** On 249 of the 4,253 days, the NAV is the same as the day before. On 54 of those days the price moved by more than 1%, so some of those values were probably not updated. A rule that reads the discount sees a change there that may not exist.

**Caveat: the NAV and the price can be hours apart.** About half of the holdings are outside the United States, and many of those markets close before New York does. So part of a one-day change in the discount can be a matter of timing.

**Survivorship:** `IDE` is here because it still trades. The basket `closed-end-funds` holds only funds that trade in December 2026.

- **Payouts:** Yahoo has 89 of them, for $22.59 a share in all. They came once a quarter up to April 2024, and have come once a month since.
- **What our copy cannot show:** the holdings, the options, and the split of each payout.
- **The bars are thin.** With about 43,000 shares a day, a close can be one small trade.

Better sources to consider:

| Dataset | Provider | Access | What it adds | Impact |
| --- | --- | --- | --- | --- |
| Fund holdings and annual reports | SEC EDGAR (N-PORT and N-CSR) | free | The holdings, the options sold, the expenses, and the split of each payout | high |
| Closed-end funds that closed or merged | CRSP | paid | A sample with no survivorship bias | high |
| Daily borrow fees | A daily archive of the broker's list | paid | The cost of a short in each year | medium |

## 4. How it behaves

**Return and risk.** The fund returned 6.95% a year with 20.41% volatility. Its Sharpe ratio over bills is 0.36 ± 0.24, which is not clearly above zero. The return counts each payout as if it were reinvested.

**It has trailed plain funds of the same shares.** These are returns a year with payouts, from 2010-03-01 to 2026-12-29:

| Series | What it is | Return a year |
| --- | --- | ---: |
| `IDE` | The fund's price | 7.0% |
| NAV of `IDE` | The fund's holdings, after its costs | 6.7% |
| `XLI` | US industrial shares | 13.1% |
| `XLB` | US materials shares | 9.4% |
| `ACWI` | World shares | 10.2% |
| `IGF` | World infrastructure shares | 7.6% |
| `SPY` | The S&P 500 | 13.9% |

The holdings are global, so `XLI` alone is not a fair benchmark. The price and the NAV earned about the same. So the gap to the ETFs comes from the holdings, the options and the costs, not from the discount.

**The largest loss** was 52.38%, from 2018-01-04 to 2020-03-23, and it took 374 days to recover. The main phases are:

| Phase | From | To | Return | Volatility a year |
| --- | --- | --- | ---: | ---: |
| First years | 2010-02-02 | 2014-07-01 | +41.3% | 20.6% |
| Fall | 2014-07-01 | 2016-01-20 | −32.5% | 17.5% |
| Recovery | 2016-01-20 | 2018-01-04 | +96.9% | 17.0% |
| Long fall | 2018-01-04 | 2020-03-23 | −52.4% | 24.0% |
| Rebound | 2020-03-23 | 2021-12-31 | +120.0% | 27.4% |
| Fall of 2022 | 2021-12-31 | 2022-10-12 | −24.6% | 21.2% |
| Latest rise | 2022-10-12 | 2026-12-29 | +109.7% | 16.5% |

The phases were chosen after the fact, from the chart.

**Extreme days come with market breaks, with one exception.** The worst days are 2020-03-12 (−15.7%), 2020-03-18 (−12.0%) and 2011-08-08 (−11.1%). The best is 2020-03-24 (+15.4%). The skew is −0.72, and the kurtosis is 21.48 against 3 for a normal distribution. The tail exponents are 2.55 ± 0.17 for losses and 2.52 ± 0.17 for gains.

The exception is 2021-06-04. The price fell 10.3% while the NAV rose, and 741,800 shares traded against a median of 69,450 in the year before. The fund went from a premium of 2.6% to a discount of 8.3% in one session. This run found no cause.

**Yesterday's return says little.** The autocorrelation at one day is 0.023, with a standard error of 0.015. The size of moves persists: the figure for absolute returns is 0.296 at one day and 0.088 at 21 days.

**The calendar.** Tuesday has the highest mean (0.132% ± 0.043%) and Thursday the lowest (−0.057% ± 0.046%). January has the highest monthly mean (0.122% ± 0.057%). With 17 means to look at, a few high ones are expected by chance.

**Market conditions.** The mean day is 0.070% ± 0.023% in the calmest condition and 0.052% ± 0.025% in the next. In condition 3 it is −1.107% ± 0.514%, but that condition holds only 34 days. In condition 4 it is −0.263% ± 0.207%.

**What it moves with.** The profile gives a correlation of 0.702 and a beta of 0.84 ± 0.03 to `SPY`, 0.075 to `AGG`, 0.117 to `GLD` and 0.201 to `BTC-USD`. Thin trading and the holdings' other time zones pull daily figures down. On weekly returns, the correlations are higher:

| Series | Correlation | Beta |
| --- | ---: | ---: |
| NAV of `IDE` | 0.816 | 1.08 |
| `ACWI`, world shares | 0.796 | 1.04 |
| `XLI`, US industrial shares | 0.782 | 0.87 |
| `EFA`, developed markets outside North America | 0.776 | 0.96 |
| `IGD`, another Voya closed-end fund | 0.773 | 0.98 |
| `SPY`, the S&P 500 | 0.763 | 1.00 |
| `XLB`, US materials shares | 0.750 | 0.79 |
| `IGF`, world infrastructure shares | 0.735 | 0.96 |

So the fund behaves like world shares more than like infrastructure. The calls that it sells have not made it a low-beta holding.

**The discount.** The median is 8.6%. It was widest at 23.4% on 2020-03-18, and the largest premium was 8.9% on 2010-02-08, in the fund's first weeks. The fund traded above its NAV on only 2.9% of the days. These are the yearly means:

| Year | 2010 | 2012 | 2014 | 2016 | 2018 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Price over NAV | −5.2% | −5.3% | −7.7% | −13.1% | −4.2% | −15.2% | −4.8% | −12.5% | −15.0% | −10.1% | −5.5% | −3.9% |

The gap changes slowly, but it does not last for a year. Its correlation with its own value 21 trading days before is 0.85. It is 0.68 after 63 days and 0.10 after 252.

**The dependency graph** has no usable edge for `IDE` in its latest build.

## 5. What drives it

Four things make the return: the holdings, the options, the discount and the payouts.

- **The holdings follow the world economy.** The fund's shares are industrial, utility, materials and communications companies. [Institutional Investors and Infrastructure Investing](../literature/institutional-infrastructure-investing.md) finds that private infrastructure funds pay out like cyclical private equity, not like stable bonds. It studies private funds, not listed shares, but `IDE`'s beta near 1 to `ACWI` also shows no bond-like behaviour.
- **The calls give up part of large gains for a premium.** [Covered Calls Uncovered](../literature/covered-calls-uncovered.md) splits such a strategy into shares, short volatility and equity timing. It finds that only the first two earn a premium. Its returns are before all costs. The fund's calls are on indices and ETFs, so they can also lose when the index rises and the fund's own shares don't.
- **The options are a small part of the result.** In the six months to 2026-08-31, the fund booked a realized gain of $0.4 million on them and an unrealized gain of $2.4 million. Its whole result from operations was a loss of $1.6 million.
- **The discount returns to a normal level.** [Exploiting closed-end fund discounts](../literature/exploiting-closed-end-fund-discounts.md) finds that funds at a large discount go on to earn more than funds at a premium. Its returns are before all costs.
- **The mood of private investors.** [Investor Sentiment and the Closed-End Fund Puzzle](../literature/investor-sentiment-closed-end-fund-puzzle.md) explains why the discounts of many funds move together. Its link to small shares fades in the second half of its own sample.
- **The payouts.** $1.20 a year is 10.2% of the last price and 9.5% of the NAV. A payout is not a return: the NAV falls by about the same amount on the day. Since 2010-02-02 the NAV has gone from $19.53 to $12.65, and the fund has paid $22.59 a share. The review of Cherkes, Sagi and Wang (2014), on such payout policies and activists, is open as #4905.

## 6. What the project knows

One strategy has `IDE` in its universe: `closed-end-fund-discounts-within-type`, through the basket `closed-end-funds`. Its verdict is "paper trade".

- **The rule:** each week it compares 220 funds with others of the same type. It buys those that are cheap against their own history, and sells short those that are dear.
- **The result:** 5.0% a year against bills' 4.1%, from 1980 to 2026. Its [paper](../../papers/closed-end-fund-discounts-within-type/README.md) gives the limits of that result.
- **`IDE`'s own part is not known.** The record in `backtests/` doesn't list the profit or the type of each fund.

A second strategy uses the same discount on five property funds, and not on `IDE`: `property-funds-own-discount-pairs`. Its verdict is "rejected".

No portfolio lists `IDE` itself. Three hold the first strategy as one of their members, so they can hold `IDE` through it. Each has the verdict "paper trade": `fifteen-sources-new-listings`, `fourteen-sources-past-risk` and `fourteen-sources-serve-first`.

No earlier draw chose `IDE`. The reports on funds of this kind are [BGR](BGR.md), [HQH](HQH.md), [PNI](PNI.md) and [USA](USA.md).

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-29, `IDE` returned −1.1% with payouts, and its NAV −1.6%. The discount hardly changed, from 7.4% to 7.0%. It was widest at 10.7% on 2026-10-05. The highest close was $12.33 on 2026-10-13, and the lowest $10.80 on 2026-11-20.

| Return with payouts | `IDE` | NAV of `IDE` | `IGD` | `XLI` | `ACWI` | `SPY` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| The quarter to 2026-12-29 | −1.1% | −1.6% | +4.2% | +1.6% | −4.3% | −3.2% |
| 2026 to 2026-12-29 | +4.1% | +7.4% | +20.2% | +10.3% | +8.1% | +9.2% |

**The year's story is the lost premium.** The price stood within 1.1% of the NAV at most month-ends from January to June. It was 1.9% above the NAV on 2026-07-16. By the end of September the discount was 7.4%. So a holder earned 4.1% in the year, while the holdings earned 7.4%.

The session returns are from `scripts/ticker_news.py`.

| Session | Event | When it was known | Return | Less `SPY` |
| --- | --- | --- | ---: | ---: |
| 2026-10-05 | No dated event found. The NAV rose 0.2% | — | −2.06% | −2.74% |
| 2026-10-06 | No dated event found. The price recovered | — | +3.11% | +2.56% |
| 2026-10-28 | The Fed held its rate at 3.75% to 4% | 14:00 ET, in the session | +0.25% | −0.09% |
| 2026-10-29 | No dated event found. The NAV fell 0.1% | — | +2.03% | +2.41% |
| 2026-11-05 | US shares fell on doubts about AI spending, after the midterm elections of 2026-11-03 | In the session | −3.76% | +0.65% |
| 2026-11-20 | Seventh fall in a row of the S&P 500 | In the session | −3.49% | +0.16% |
| 2026-11-23 | US shares rebounded, led by AI shares | In the session | +3.98% | −0.73% |
| 2026-12-09 | The Fed raised its rate to 4% to 4.25% | 14:00 ET, in the session | +1.30% | +1.24% |
| 2026-12-16 | The fund had declared its payout of January at 16:04 ET on 2026-12-15 | After the close | +0.45% | −0.65% |

**Two kinds of move.** The falls and the rebound of November were the market's: less `SPY`, little is left. The moves of October were in the price alone, while the NAV hardly changed. In a fund that trades about half a million dollars a day, one order can do that.

**The fund's own filings** were routine. It reported First Trust's stake on 2026-10-30, and its half-year report came on 2026-11-09. That report gives a return of −0.63% on the NAV and −3.90% on the price for the six months to 2026-08-31. It also says that the fund bought back no shares. EDGAR's list shows no filing for a merger, a tender offer or a contest for the board in 2025 or 2026.

**Where the payouts came from.** For January to November 2026, the fund estimates 79% long-term gains, 13% short-term gains, 8% income and no returned capital. The final split comes after the year's end.

Sentiment: not applicable. `gdelt` has no mention of `IDE`.

### Ahead

- **Payouts:** $0.10 a share goes ex-dividend on 2026-12-30 and is paid on 2027-01-15. In 2026 the later ones went ex-dividend on the first session of the month, so the same is likely on 2027-02-01 and 2027-03-01.
- **FOMC statements:** 2027-01-27 and 2027-03-17, at 14:00 ET, from the Federal Reserve's revised calendar.
- **The limit on expenses** runs to at least 2027-03-01. The adviser can propose a new one.
- **The buyback programme** ends on 2027-03-31. It allows the fund to buy up to 10% of its shares. The fund bought none in the two fiscal years to 2026-02-28, or in the half-year after them.
- **The fiscal year** ends on 2027-02-28. The last annual report came in early May.
- **The discount:** at 7.0% it is narrower than its median of 8.6%. But it is 1.2 standard deviations wider than its mean of the last 252 days. So the two measures disagree on whether the fund is cheap.

## 8. Ideas

**Hindsight.** Each idea comes from the full history to 2026-12-29, and none is evidence of an edge. The first two read the discount, so each counts as a trial in the family of `closed-end-fund-discounts-within-type`.

- **Fade a jump in the price that the NAV doesn't share.** Across the basket `closed-end-funds`, buy a fund after its price falls by more than 2% in a session and its NAV by less than 0.5%. Hold it for five sessions. Source: 2026-10-05 and 2026-10-06 in section 7, and Lee, Shleifer and Thaler (1991). Refuted if the mean trade does not beat the spread and the commission, about 29 basis points for `IDE`. Also refuted if it fails without the days on which the NAV repeats. The NAV comes out after the close, so the entry must wait for the next session. `data_through: 2026-12-29`.
- **Compare the sister funds.** `IGA`, `IGD` and `IDE` are Voya funds with one board. Each month, hold the one with the widest discount against its own 252-day mean, in standard deviations. Switch only when the scores differ by more than one. Source: Patro, Piccotti and Wu (2017) and section 4. Refuted if it does not beat an equal split of the three after costs and tax. `data_through: 2026-12-29`.
- **Avoid funds that pay out more than they earn.** Rank the funds of `closed-end-funds` by the payouts of the last year over the NAV, less the NAV's return over the last three years. Hold the lowest fifth against an equal split of all. Source: section 5, where the payout is 9.5% of the NAV and the NAV has returned 6.7% a year. Cherkes, Sagi and Wang (2014) study such policies (#4905). Refuted if it does not beat the equal split after costs, or if the result comes only from bond funds. `data_through: 2026-12-29`.
