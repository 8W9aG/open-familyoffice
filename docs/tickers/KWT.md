---
ticker: KWT
written: 2026-12-27T11:16:19Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  A US-listed fund of Kuwaiti shares, quoted in dollars, with daily bars from September 2020. It
  trades so little that many of its closes are one small trade, so its daily returns hold noise
  that no one could have traded. The strategies that name it hold it as one of a list of country
  funds, and none of them tells us much about Kuwait.
sources:
  - registry/tickers/KWT.yaml
  - registry/datasets/yahoo-finance.yaml
  - registry/datasets/macro-calendar.yaml
  - registry/datasets/international-results.yaml
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/spreads.py
  - open_familyoffice/costs/fills.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/offshore_funds/__init__.py
  - "Registry dataset yahoo-finance, series KWT (1,585 daily bars, 2020-09-03 to 2026-12-24), and series SPY, EEM, EFA, KSA, QAT, UAE and USO"
  - "Registry dataset macro-calendar, series fomc.statement and market.msci_review"
  - "Registry dataset international-results, series Kuwait (42 matches, 1976-06-03 to 2015-01-17)"
  - "scripts/ticker_news.py KWT, run on 2026-12-27 for the sessions in section 7"
  - "backtests/*.json for the units in section 6"
  - docs/literature/abdi-ranaldo-chl-spread.md
  - docs/literature/etf-arbitrage-non-fundamental-demand.md
  - docs/literature/extreme-correlation.md
  - docs/literature/index-premium-hidden-cost.md
  - docs/literature/sports-sentiment.md
  - docs/literature/striking-oil-equity-predictability.md
  - docs/literature/time-series-momentum.md
  - docs/literature/value-momentum-everywhere.md
---

## 1. What it is

`KWT` is the iShares MSCI Kuwait ETF (`registry/tickers/KWT.yaml`). It is a US exchange-traded fund, and its name says that it follows an MSCI index of Kuwaiti shares. It trades on Cboe BZX in US dollars, and the registry marks the venue as regulated. The registry gives it the team `Kuwait`, so the football strategies map the Kuwaiti national team to it.

**What this report can't say about the fund.** This run was unattended and read no page from the issuer or from MSCI. So it gives no index rules, holdings, expense ratio or assets.

**Liquidity.** This is the main fact about the ticker. The median day of the last 252 bars traded 1,250 shares, or about $46,000. For comparison, `EWH`'s median day is about $72 million ([EWH](EWH.md)). About half of `KWT`'s days since 2020 traded fewer than 1,000 shares, and 248 days traded 100 shares or fewer. Volume comes in bursts: 727,700 shares on 2025-03-25 and 686,900 on 2023-02-09.

**What an order could fill.** The harness caps a fill at 10% of its bar's volume (`open_familyoffice/costs/fills.py`). On the median day that is 125 shares, or about $4,600. The backtests start with $100,000. A rule that holds 13 funds in equal shares wants about $7,700 of each, so it needs more than one median day to buy `KWT`. On a day like 2026-12-24, with 100 shares, the cap is 10 shares.

**Costs.** The fee model is `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`): $0.005 a share, with a $1.00 minimum. At the close of $36.10, that is about 1.4 basis points, and more for an order under 200 shares. The registry has no quoted spread for `KWT`, so the harness estimates one from the daily range. Section 3 says why that estimate is probably too low. A short pays the model's default borrow fee, because the repo has no borrow rate for this fund.

**Distributions.** The store shows two ex-dates a year, in June and December. The last four were 2025-06-16 ($0.810), 2025-12-16 ($1.256), 2026-06-15 ($0.807) and 2026-12-15 ($0.182). The amounts vary a lot: $2.038 on 2021-12-13, and $0.011 on 2023-12-20.

**Tax (`open_familyoffice/costs/tax.py`).** The model treats the fund as a share of a US company, except in the UK.

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** the fund had no entry on HMRC's list of reporting funds on 2026-12-04 (`open_familyoffice/offshore_funds/__init__.py`). So the model taxes a gain as income, at the holder's marginal rate and with no yearly exemption. A loss is still a capital loss.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income. A book of foreign shares over NZD 50,000 at cost is under the FIF rules.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds 0% for a US holder, 15% for the UK, Australia and New Zealand, and 30% for the UAE. It doesn't see any tax that the fund itself pays on the dividends of its shares.

## 2. Who runs it

`KWT` is a fund, so this section names its manager and its index provider. Its registered name puts it in the iShares family and names MSCI as the index provider (`registry/tickers/KWT.yaml`). This unattended run read no prospectus, so it names no portfolio managers. The next renewal in an interactive run can take them from the prospectus.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` (`KWT`) | 1,585 daily bars from 2020-09-03, with distributions | No quotes, net asset value or holdings |
| `gdelt` | No series for `KWT` | No news count or sentiment for the fund |

**Stale prices:** on 351 of the 1,585 days (22%), the high equals the low, so the day shows one price. Five more facts follow from the thin trade:

- **A close can be old.** The close is the last trade, and that trade can come long before 16:00 ET. `SPY` closes with the market, so a comparison of the two on one day has some error.
- **A close can be one odd trade.** On 2025-12-19 the fund closed at $40.22, its high of the day, after a low of $38.52. It opened at $38.35 on the next session and closed 4.29% lower. The day's 4.24% gain was gone. The store's highest value in total return is that one close.
- **The noise shows in the statistics.** The lag-1 autocorrelation is −0.077. Without four days (2022-11-30, 2022-12-01, 2025-12-19 and 2025-12-22) it is about −0.040.
- **The spread estimate is probably too low.** Its median over the last 12 months is 22 basis points. The estimator multiplies by the distance of the close from the middle of the day's range ([review](../literature/abdi-ranaldo-chl-spread.md)). On a day with one price that distance is zero, so the day adds a spread of zero. For `USO` the same estimate errs the other way ([USO](USO.md)).
- **It is not on the project's list of stale series.** `open_familyoffice/research/stale_prices.py` holds series that answer the stock market days late. `KWT` doesn't: its correlation with the `SPY` return of the day before is −0.034. So its closes are noisy, but they are not late by a day.

**The rest of the record:**

- **Gaps:** the longest is 4 days, over Labor Day of 2020. Five days have no volume, and the last is 2024-07-03.
- **Splits:** none in the store.
- **A short history:** the bars start after the crash of March 2020. So the fund's record has no global crash in it, and its largest loss understates what it could lose.
- **Survivorship:** the fund still trades, so its own history is whole. A study of country funds would miss the ones that closed.
- **Currency:** the fund's price is in dollars. The registry has no series for the Kuwaiti dinar, so this report doesn't split the currency part from the share part.

**What our copy can't show, and better sources:**

- **Net asset value and premium** (the issuer's daily files, free, high): a return from net asset values would have no noise from odd trades. It is the best fix for this ticker.
- **A quoted spread** (the issuer's page, free, high): it would give a true cost in place of the estimate.
- **Closing quotes** (Polygon.io or NYSE TAQ, paid, high): the midpoint at the close would replace a stale last trade.
- **The Kuwaiti index at its own close** (MSCI or the local exchange, paid, medium): it would give a history before 2020.
- **The fund's holdings** (the issuer's daily files, free, medium): they would show how much of the fund is in a few companies.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py KWT` through 2026-12-24. The yearly returns, the comparisons with other funds and the review days come from the same store. They describe the past and test nothing.

- **Return and risk:** the fund returned 10.79% a year, at a volatility of 13.79%. Its Sharpe ratio over bills was 0.58 ± 0.40, so 6 years can't tell it well from zero.
- **Largest loss:** 25.31%, from 2022-05-06 to 2023-10-27. The recovery took 490 days from that low. On 2026-12-24 the fund was 7.9% below the odd close of 2025-12-19.
- **Shape:** the skew is −0.07 and the kurtosis 7.84, against 3 for a normal distribution. The tail exponents are 2.20 ± 0.25 for losses and 2.86 ± 0.32 for gains, so both tails are heavy. Some of the largest moves are odd closes, so the tails partly measure the thin trade.
- **Autocorrelation:** −0.077 at lag 1, against a standard error of 0.025, and 0.014 at lags 5 and 21. Section 3 gives the likely cause. Absolute returns show 0.177 at lag 1 and 0.056 at lag 5, so volatility clusters only for a short time.
- **Day of the week:** Tuesday has the highest mean (+0.105% ± 0.048%) and Monday the lowest (−0.044% ± 0.067%).
- **Month of the year:** July (+0.142% ± 0.059%), February (+0.142% ± 0.071%) and January (+0.151% ± 0.077%) are about two standard errors above zero. September is the lowest (−0.080% ± 0.063%). These are the extremes of 17 means from 6 years, so they are not evidence of a pattern.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y`. The mean was +0.136% ± 0.046% in condition 1 and +0.025% ± 0.025% in condition 2. These two hold 97% of the days. Conditions 3 and 4 have 41 days together, too few to say anything.
- **Benchmarks:** the correlation is 0.385 with `SPY`, with a beta of 0.31 ± 0.02. It is 0.083 with `AGG`, 0.112 with `GLD` and 0.172 with `BTC-USD`.
- **Dependency graph:** the latest build has no usable edge.

**It moves more with other markets over longer spans.** That fits a price that holds daily noise.

| Fund | Daily | Weekly | Monthly (74 months) |
| --- | ---: | ---: | ---: |
| `SPY` | 0.385 | 0.424 | 0.519 |
| `UAE` | 0.350 | 0.470 | 0.507 |
| `QAT` | 0.322 | 0.419 | 0.496 |
| `EEM` | 0.338 | 0.384 | 0.419 |
| `KSA` | 0.362 | 0.493 | 0.377 |
| `USO` | 0.010 | 0.056 | 0.098 |

**It hardly moves with oil.** The last row may surprise a reader who thinks of Kuwait as an oil market. The daily correlation with `USO` was 0.172 from 2020 to 2022, and −0.100 since 2023. This report doesn't know why. It has no data on the companies in the fund.

**Year by year**, in total return:

| Year | `KWT` | `SPY` | `EEM` | `KSA` | `QAT` | `UAE` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2020, from 2020-09-03 | +9.0% | +10.1% | +17.7% | +9.0% | +6.5% | +8.9% |
| 2021 | +30.8% | +28.7% | −3.6% | +33.6% | +14.4% | +44.1% |
| 2022 | +3.8% | −18.2% | −20.6% | −6.1% | −7.2% | −5.3% |
| 2023 | −4.7% | +26.2% | +9.0% | +15.1% | +2.7% | +2.9% |
| 2024 | +11.3% | +24.9% | +6.5% | −0.2% | +5.2% | +15.3% |
| 2025 | +25.4% | +17.7% | +34.0% | −8.2% | +8.8% | +21.3% |
| 2026, to 2026-12-24 | −3.2% | +9.8% | +6.4% | −4.2% | +2.7% | +26.1% |

In 2022 it was the only one of the six that gained. The four Gulf funds are not one trade: in 2025 `KWT` gained 25.4% and `KSA` lost 8.2%.

**The largest moves.** This run read no outside source, so it names no cause. The note says only what the project's data show.

| Session | `KWT` | `SPY` | Note |
| --- | ---: | ---: | --- |
| 2022-12-01 | −4.46% | −0.07% | It undid most of the day before |
| 2026-03-02 | −4.30% | +0.06% | `UAE` fell 4.87% and `QAT` 3.03%, and `USO` rose 6.39%. `KWT` rose 2.84% the session before |
| 2025-12-22 | −4.29% | +0.62% | It undid the day before |
| 2020-10-26 | −4.29% | −1.85% | `KSA` fell 3.75% |
| 2020-10-19 | −4.10% | −1.52% | |
| 2025-04-04 | −3.88% | −5.85% | All the funds in the table above fell, by 4% to 6% |
| 2026-11-04 | +3.78% | +1.65% | `UAE` rose 5.05% and `QAT` 3.21% |
| 2020-10-05 | +4.11% | +1.77% | |
| 2025-12-19 | +4.24% | +0.90% | An odd close (section 3) |
| 2022-11-30 | +5.58% | +3.15% | An MSCI review day, with 116,400 shares |

**MSCI's review days stand out.** Several odd closes fall on the day of MSCI's index review, the last business day of February, May, August and November (`macro-calendar`, `market.msci_review`). The dataset leaves out the reviews on an early close. On the other 23 since 2020, `KWT` returned +0.65% ± 0.37% on the day and −0.48% ± 0.33% on the next session. The median volume was 14,700 shares, about twelve times a normal day.

- **Three reviews make most of it.** They are 2022-11-30 (+5.58%, then −4.46%), 2025-02-28 (+3.56%, then −2.48%) and 2026-02-27 (+2.84%, then −4.30%). The last one also met a fall across the region.
- **`UAE` looks the same, and the others don't.** `UAE` returned +0.62% ± 0.27% and then −0.49% ± 0.34%. `KSA` and `QAT` show nothing on either day.
- **It is a pattern found by looking.** The report looked because of the three large days, so the averages are not a test. Section 8 has one.

## 5. What drives it

1. **Its own thin trading.** Over a day, one order can set the close (section 3). Brown, Davies and Ringgenberg find that demand for a fund that isn't news pushes prices, and that they later reverse ([review](../literature/etf-arbitrage-non-fundamental-demand.md)). They study flows into US equity funds over months, not one close.
2. **Index trades.** Petajisto finds that index funds' trades moved the prices of shares that joined or left the S&P 500 and the Russell 2000 ([review](../literature/index-premium-hidden-cost.md)). The review days in section 4 could be a small case of this. The store has no list of what MSCI changed.
3. **World shares.** The monthly correlation with `SPY` is 0.519, more than with `EEM`. Longin and Solnik find that the correlation between markets rises in bear markets ([review](../literature/extreme-correlation.md)). Kuwait isn't in their sample, and this fund has not yet lived through a crash.
4. **The Gulf.** The monthly correlation is about 0.5 with `UAE` and `QAT`, and 0.377 with `KSA`.
5. **Oil, but not in the daily return.** Driesprong, Jacobsen and Maat find that a rise in oil predicts lower stock returns the next month, in developed and emerging markets ([review](../literature/striking-oil-equity-predictability.md)). The review warns that the sign can differ for a producer. Section 4 finds almost no link on the same day, week or month, and didn't look at the month after.
6. **Trend and value across countries.** Moskowitz, Ooi and Pedersen find trends in equity index futures ([review](../literature/time-series-momentum.md)). Asness, Moskowitz and Pedersen find momentum and value across country indices ([review](../literature/value-momentum-everywhere.md)). Their countries are developed markets. The project's tests are in section 6.
7. **Football.** Edmans, García and Norli find that a country's index falls after its team loses ([review](../literature/sports-sentiment.md)). It can't have touched this fund (section 6).

**Open reviews that bear on it.** #2225 is on MSCI's moves of a country between its indexes. #2226 is on country funds that overreact to the US market. This report opened no issue, because an unattended run can't check a new source.

## 6. What the project knows

Five strategies name `KWT`, each as one of the same 39 country funds. No portfolio names it. The numbers come from `backtests/` on 2026-12-27. Returns are net of costs and before UK tax.

| Strategy | Rule | Return a year | Sharpe | Comparison | Largest loss | Verdict |
| --- | --- | ---: | ---: | --- | ---: | --- |
| `country-etf-five-year-value` | Each quarter, hold the 13 funds that are cheapest against their price of five years ago | +7.1% | +0.38 | the funds held, +0.43 | 62% | **candidate** |
| `time-series-momentum-countries` | Each month, hold each fund with a positive 252-day return, else bills | +5.0% | +0.30 | the funds held, +0.34 | 31% | **rejected** |
| `country-etf-momentum-12-1` | Each month, hold the 13 funds with the best return from 12 months to 1 month before | +5.6% | +0.27 | the funds held, +0.33 | 62% | **rejected** |
| `soccer-loss-short` | Short a losing team's fund for one session | −3.8% | −1.01 | bills, +2.4% a year | 74% | **rejected** |
| `soccer-loss-both-short` | Short both teams' funds for one session after a match | −7.0% | −1.36 | bills, +2.4% a year | 90% | **rejected** |

**`KWT` has little weight in any of these results:**

- **The football rules never traded it.** `international-results` keeps the final tournaments of the cups. Kuwait's last match there is 2015-01-17, more than five years before the fund's first bar.
- **The value rule could reach it only this year.** Its score needs 1,386 bars, and `KWT` reached that on 2026-03-12. So the first quarter in which it could be chosen starts in April 2026.
- **The momentum rules could reach it from September 2021.** Both records start in 1997, so that is less than a fifth of their span. The records don't list the holdings by fund, so this report doesn't say when they held it.

The lesson for `KWT` is about the universe. A list of 39 funds with equal weights treats a fund that trades $46,000 a day like one that trades $72 million. No rule here filters on volume.

**Earlier draws.** No earlier draw names `KWT`. `draw-1227111255`, this one, is the first.

## 7. This quarter

### The quarter's news

This unattended run read no outside page, so it gives no event about Kuwait, the fund or its index. The registered datasets give the following, from 2026-10-01 to 2026-12-24.

**The fund stood still while its neighbours moved.** Total returns from the close of 2026-09-30:

| Fund | October | November | December, to 2026-12-24 | Quarter |
| --- | ---: | ---: | ---: | ---: |
| `KWT` | −4.29% | +2.95% | +0.39% | −1.07% |
| `UAE` | −5.33% | +19.16% | +3.04% | +16.23% |
| `QAT` | −0.77% | +11.60% | +3.60% | +14.73% |
| `KSA` | −5.78% | +3.57% | −3.07% | −5.42% |
| `SPY` | −0.91% | −3.02% | +1.32% | −2.63% |
| `EEM` | −8.61% | −2.10% | −3.07% | −13.27% |

**The sessions that stand out.** The returns come from `scripts/ticker_news.py KWT`:

| Session | What the project's data show | Return | Less `SPY` |
| --- | --- | ---: | ---: |
| 2026-10-26 | No dated event. 6,900 shares | +2.91% | +2.20% |
| 2026-10-28 | The FOMC's statement, 14:00 ET, during the session. The fund traded 100 shares | −0.61% | −0.96% |
| 2026-11-04 | The quarter's best day, with 80,500 shares. `UAE` rose 5.05%, and `USO` fell 8.07% | +3.78% | +2.13% |
| 2026-11-30 | MSCI's semi-annual review, as of the close | +1.40% | +0.77% |
| 2026-12-09 | The FOMC's statement, 14:00 ET, during the session. The fund traded 700 shares | −0.17% | −0.23% |
| 2026-12-15 | The distribution's ex-date, $0.182. 37,500 shares | +1.49% | +2.76% |

- **The FOMC days say nothing here.** With 100 shares traded in the day, the close may be older than the statement.
- **The worst day** was 2026-10-14, at −1.99%, with `SPY` −1.08%.
- **Trading was even thinner than usual.** The median day of the quarter had 800 shares.
- **After the review**, the fund rose 0.30% on 2026-12-01. So this review had no reversal.
- **Sentiment:** not applicable. `gdelt` has no series for `KWT`.

### Ahead

From 2026-12-24 to the end of 2027Q1 (2027-03-31):

- **2027-01-27 and 2027-03-17:** the FOMC's statements (`macro-calendar`).
- **2027-02-26:** MSCI's quarterly review, as of the close, by the rule in `macro-calendar`. The February reviews of 2025 and 2026 had two of the three odd closes in section 4.
- **The distribution:** past ex-dates were in June and December, so this window likely has none.
- **Football:** the store has no match for Kuwait after 2015.

**Fund risk:** a fund that trades this little can be closed by its issuer. The project's data hold no notice of a closure or a change of index, and this run could not check for one.

## 8. Ideas

None of these is evidence of an edge. Each comes after a read of the whole history, so a test counts as a trial and splits at `data_through`.

- **Rerun the country rules without the funds that hardly trade.** At each rebalance, drop a fund whose median dollar volume over the past 63 days is under $1 million, and change nothing else. It joins the family of the rule that it revises, starting with `country-etf-five-year-value`. Source: sections 1 and 6. Refuted, as a concern, if the net Sharpe ratio changes by less than 0.02. `data_through: 2026-12-24`.
- **Fade the close of an MSCI review day in thin country funds.** On each `market.msci_review` day, take each fund's return less its past beta to `SPY`. For the next session, short the funds that rose most and buy those that fell most. Use all 39 funds from 2007, when the calendar starts, and not only `KWT` and `UAE`, which gave the idea. Cap each fill at 10% of the day's volume. Source: section 4, and [the index premium](../literature/index-premium-hidden-cost.md). Refuted if the mean return after costs is not above zero in the 37 funds that didn't give the idea. For `KWT` itself the capacity is a few thousand dollars, so a pass there would be of no use. `data_through: 2026-12-24`.
- **Oil's lag in the Gulf funds.** Each month, hold `KSA`, `QAT`, `UAE` and `KWT` in equal shares after a month when `USO` fell, else bills. Source: [Striking Oil](../literature/striking-oil-equity-predictability.md), whose sign may be the opposite for producers, so the thesis must fix the sign first. Refuted if the net Sharpe ratio is not above that of the four funds held, or if it fails the deflated Sharpe ratio. The three older funds start in 2014 and 2015, so the test has about 140 months. `data_through: 2026-12-24`.
- **Hold the four Gulf funds as one.** Each quarter, hold them in equal weights, against `EEM`. The four differ a lot from year to year (section 4), so the mix could have a lower risk than each one. Source: the yearly table in section 4. Refuted if the mix's net Sharpe ratio is not above that of `EEM` after `data_through`. `data_through: 2026-12-24`.
