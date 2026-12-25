---
ticker: IWM
written: 2026-12-10T11:55:30Z
quarter: 2026Q4
data_through: 2026-12-09
driver: ""
summary: >-
  The iShares Russell 2000 ETF, a fund of small US companies on NYSE Arca. Our copy has
  6,674 daily bars from 2000-05-26, and from that day to 2026-12-09 it ended with almost the
  same total return as SPY, at more risk, so the data shows no size premium in this fund.
  The strategies that hold it trade it as one fund among several, or across the night, and
  none of the overnight rules beat bills.
sources:
  - "Registry dataset yahoo-finance, series IWM (daily bars with adjusted closes, 2000-05-26 to 2026-12-09)"
  - "Registry dataset alpha-vantage-intraday, series IWM (hourly bars of the regular session, from 2000)"
  - "Registry dataset macro-calendar, series market.russell (the Russell reconstitution events, from open_familyoffice/data/macro/russell_calendar.py)"
  - registry/tickers/IWM.yaml
  - registry/tickers/MARKET-RUSSELL.yaml
  - open_familyoffice/data/macro/russell_calendar.py
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
---

## 1. What it is

`IWM` is the iShares Russell 2000 ETF (`registry/tickers/IWM.yaml`). It is a US exchange-traded fund that tracks the Russell 2000, an index of small US companies that FTSE Russell builds by rules. It trades on NYSE Arca in US dollars. This unattended run read no page from the issuer, so this report gives no expense ratio, holdings count or assets from outside the repo.

**Index rules in the repo.** `open_familyoffice/data/macro/russell_calendar.py` encodes FTSE Russell's reconstitution calendar from its methodology (v7.4, November 2026):

- Each June, Russell rebuilds its US indexes after the close of a Friday near the end of the month (`russell_june`). Rank day, when Russell reads the market values, is the last session of April from 2023. The preliminary lists come out five Fridays before the reconstitution, and the lock-down starts three weeks before it.
- From 2026 there is a second reconstitution in December, on the Friday a week before the third Friday. Its rank day is the last session of October.
- Russell adds IPOs after the close of the third Friday of March and September (and of December before 2026).

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars in the store traded 26.9 million shares, or about $7.5 billion. The registry gives a quoted spread of 1 basis point from 2001-04-09 (`registry/tickers/IWM.yaml`, checked 2026-11-29). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share with a $1.00 minimum. At the close of $272.44 on 2026-12-09, that is about 0.02 basis points.

**Dividends.** The store's adjusted closes show four distributions a year. The ex-dates in 2026 were 2026-03-17, 2026-06-15 and 2026-09-15, and in 2025 they were in mid-March, mid-June, mid-September and mid-December. Each was 0.18% to 0.34% of the price, so the yield is about 1% a year.

**Tax (`open_familyoffice/costs/tax.py`).** The model treats the fund as a share:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption. The model has no rule for offshore funds. So it does not check whether the UK taxes a gain on a US fund as income.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income. A buy-and-hold book of foreign shares over NZD 50,000 is under the FIF rules (`open_familyoffice/costs/nz_fif.py`).
- **UAE (2026):** no personal tax on gains.

## 2. Who runs it

Not yet researched, see #2434. The next renewal of this report fills in this section.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars and adjusted closes, from 2000-05-26 | No quotes, and no record of the fund's holdings |
| `alpha-vantage-intraday` | Hourly bars of the regular session, from 2000 | The first bar starts at 09:30, so it has no official opening auction price |
| `macro-calendar` (`market.russell`) | The reconstitution events, as known then | Built from rules, not from Russell's lists, so it has no index members |

- **History:** 6,674 bars from 2000-05-26 to 2026-12-09. The longest gap is 7 days, from 2001-09-10 to 2001-09-17, when the US exchanges closed after the attacks of 11 September.
- **Prices:** Yahoo divides old closes by later splits. So a rule that reads the early price level sees a level that no one traded at. The adjusted close adds back the dividends. A rule on closes alone shows a small false fall on each ex-date.
- **Survivorship:** the fund exists for the whole sample, and the index changes its members each year. So the fund's history has no survivorship bias of its own. But the registry has no history of the index's members, so no rule can trade the stocks that join or leave it.
- **Timing:** each daily bar is the regular session's close. The hourly bars are public an hour after their start (`registry/datasets/alpha-vantage-intraday.yaml`).

**What our copy cannot show, and better sources:**

- **The Russell 2000's members as known then** (FTSE Russell, paid, high): a rule on additions and deletions at the reconstitution needs them. `market.russell` gives only the dates.
- **Quotes and the official open** (Polygon.io intraday, paid, high): the overnight rules buy at the 16:00 close and sell at 10:30. Quoted spreads and the opening auction would replace the estimates. The hourly portfolios already list this as `polygon-us-etf-intraday` under `wanted`.
- **Fund flows and shares outstanding** (issuer's daily files, free, medium): they would show creations and redemptions around the reconstitution.
- **Short interest** (exchange files, free, low): it would show when hedgers are short the fund.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py IWM` through 2026-12-09. They describe the past and test nothing.

- **Return and risk:** the fund returned 8.34% a year, at a volatility of 23.78%. Its Sharpe ratio over bills was 0.38 ± 0.19. From 2000-05-26 to 2026-12-09, the adjusted close of `IWM` and that of `SPY` each grew about 8.4 times. So over the whole sample the small-company fund ended where the large-company fund did, with more risk.
- **Largest loss:** 58.63%, from 2007-07-13 to 2009-03-09. The recovery took 701 days from that low. The fall from 2021-11-08 to 2022-06-16 was 31.9%, and the fund passed its 2021 high again only on 2024-11-06.
- **Shape:** the skew is −0.26 and the kurtosis 8.35, against 3 for a normal distribution. The tail exponents are 2.94 ± 0.16 for losses and 2.98 ± 0.16 for gains.
- **Autocorrelation:** at lag 1 the daily return is −0.069, against a standard error of 0.012. So a day's move partly reverses the next day. At lags 5 and 21 the values are −0.012 and −0.014, within noise. Absolute returns show 0.255, 0.265 and 0.184 at lags 1, 5 and 21, so volatility clusters.
- **Calendar:** Tuesday has the highest daily mean (+0.092% ± 0.040%) and Thursday the lowest (+0.013% ± 0.042%). November has the highest monthly mean (+0.144% ± 0.071%) and September the only negative one (−0.069% ± 0.061%). These are the extremes of 17 means, so they are not evidence of a pattern.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y`. The daily mean was +0.106% ± 0.022% in condition 1 and +0.042% in condition 2. It was −0.195% ± 0.117% in condition 3 and −0.083% ± 0.078% in condition 4, where the daily standard deviation was 2.243%.
- **Benchmarks:** the correlation with `SPY` is 0.886, with a beta of 1.10 ± 0.02. With `AGG` it is −0.025, with `GLD` 0.076 and with `BTC-USD` 0.263.
- **Dependency graph:** the latest build has no usable edge.

**Year by year against SPY.** In total return from the store, `IWM` beat `SPY` by most in 2003 (+47.9% against +28.2%), 2010 (+26.9% against +15.1%) and 2016 (+21.6% against +12.0%). It lagged by most in 2021 (+14.5% against +28.7%) and 2024 (+11.4% against +24.9%). In 2026 through 2026-12-09 it is up 11.4% against 7.1%. Its high was on 2026-08-14. It then fell 15.7% to 2026-11-20 and stood 10.5% below the high on 2026-12-09.

**The largest moves.** The table has the ten worst days and the four best. The events happened at the same time as the moves. This report did not test that they caused them. "Not checked" means that this report read no source for that day.

| Date | IWM | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2020-03-16 | −13.27% | −10.94% | The Covid crash |
| 2008-12-01 | −11.24% | −8.86% | The financial crisis |
| 2020-03-12 | −11.05% | −9.57% | The Covid crash |
| 2020-03-09 | −9.72% | −7.81% | The Covid crash |
| 2008-10-15 | −8.97% | −9.84% | The financial crisis |
| 2011-08-08 | −8.71% | −6.51% | Not checked |
| 2008-10-09 | −8.21% | −6.98% | The financial crisis |
| 2008-11-19 | −8.15% | −6.41% | The financial crisis |
| 2008-09-29 | −7.90% | −7.84% | The financial crisis |
| 2020-03-18 | −7.75% | −5.06% | The Covid crash |
| 2020-03-24 | +9.15% | +9.06% | A rebound in the Covid crash |
| 2008-10-13 | +8.64% | +14.52% | A rebound in the financial crisis |
| 2009-03-23 | +8.50% | +7.18% | Two weeks after the low of 2009-03-09 |
| 2025-04-09 | +8.50% | +10.50% | Not checked |

Every one of these days was a large move in `SPY` too. Unlike a single stock's, the fund's largest days are market days. On most of the falls it fell more than `SPY`, as a beta of 1.10 implies.

## 5. What drives it

1. **The US equity market.** The correlation with `SPY` is 0.886 and the beta 1.10. Most of the fund's risk is the market's.
2. **The size effect, and its absence here.** The classic reason to hold small companies is that they earned more than large ones (Banz 1981, #2546). Over this sample the fund earned the same total return as `SPY`, with more volatility. Asness and coauthors (2018, #2547) argue that the size premium comes back when a rule removes small companies of low quality. The project reviews the quality side in [Quality Minus Junk](../literature/quality-minus-junk.md). Neither paper has a review yet.
3. **Credit and turbulence.** Small companies borrow more like high-yield issuers. The fund's mean daily return was negative in the two turbulent conditions of section 4. Huang and Kong (2003, #2298) tie high-yield spreads to the Russell 2000's volatility in the same month. `hyg-small-cap-calm` tested a weekly lead from it, and the harness rejected it. The report on [BAMLH0A0HYM2](BAMLH0A0HYM2.md) covers the credit side.
4. **The reconstitution.** Twice a year from 2026, Russell rebuilds the index by rules from market values (`open_familyoffice/data/macro/russell_calendar.py`). The new members take effect after that day's close, so a fund that tracks the index must change its holdings then. Madhavan (2003, #1367) studies the price effects, and has an open review issue.
5. **Night and day.** Lou, Polk and Skouras report that size earns its return in the day, not across the night ([A Tug of War](../literature/overnight-intraday-tug-of-war.md)). Their size result is weak (t = 1.85). The family `equity-etf-overnight` held `IWM` across the night and lost (section 6), which agrees with them.

**Literature.** Reviews that the project has:

- [A Tug of War: Overnight versus Intraday Expected Returns](../literature/overnight-intraday-tug-of-war.md): night returns persist, day returns persist, and each reverses the other.
- [Time Series Momentum](../literature/time-series-momentum.md): the past year's excess return predicts the next month's, across futures markets.
- [Volatility-Managed Portfolios](../literature/volatility-managed-portfolios.md): scaling by last month's variance raises the Sharpe ratio of the market. Their size factor shows no alpha (−0.58, standard error 0.91).
- [Market Intraday Momentum](../literature/market-intraday-momentum.md): SPY's first half-hour predicts its last half-hour.
- [A Taxonomy of Anomalies and Their Trading Costs](../literature/trading-costs-anomalies.md): costs remove most of the return of rules that trade often.

Open issues with no review yet: #2546 (Banz 1981), #2547 (Asness and coauthors 2018) and #1367 (Madhavan 2003). Also #1314 (McConnell and Xu 2008, the turn of the month) and #2298 (Huang and Kong 2003). This report opened #2546 and #2547.

## 6. What the project knows

Eight strategies have `IWM` in their tickers. None trades it alone. The table gives the net results recorded in `backtests/`.

| Strategy | Start | Net return a year | Net Sharpe | Comparison | Verdict |
| --- | --- | ---: | ---: | --- | --- |
| `etf-momentum` | 1994 | 8.3% | 0.38 | buy and hold 0.48, 1/N 0.47 | candidate |
| `time-series-momentum-long-nofut-sized` | 1994 | 5.0% | 0.56 | bills 2.6% a year | **rejected** |
| `time-series-momentum-long-nofut` | 1994 | 6.2% | 0.50 | bills 2.6% a year | **rejected** |
| `time-series-momentum-equity-excess` | 1994 | 7.6% | 0.46 | bills 2.6% a year | **rejected** |
| `equity-etf-overnight-turn-of-month` | 2000 | 3.1% | 0.20 | bills 1.9% a year | **rejected** |
| `hyg-small-cap-calm` | 2007 | 1.8% | 0.07 | HYG 0.25 | **rejected** |
| `equity-etf-overnight-daytime-selloff` | 2000 | 1.0% | −0.08 | bills 1.9% a year | **rejected** |
| `equity-etf-overnight` | 2000 | −6.4% | −0.44 | bills 1.9% a year | **rejected** |

- **`etf-momentum`:** each month it holds the two of `SPY`, `QQQ`, `IWM`, `EEM` and `TLT` with the highest 252-day return. It passed the deflated Sharpe ratio (0.985), but failed StepM and the excess after costs and tax. Its Sharpe ratio is below both its buy-and-hold benchmark and 1/N.
- **The time-series momentum family:** long-only trend rules on five to nine funds, with `IWM` one of them. Each beat bills, and the harness rejected each.
- **The overnight family (`family: equity-etf-overnight`):** each holds `IWM` and `EEM` from the 16:00 close to 10:30. Every night, the rule lost 6.4% a year over 26 years, with a drawdown of 86%, and its return was negative before costs. Only on the four nights at each month's turn, it earned 3.1% a year, above bills, but its deflated Sharpe ratio failed. Only after a large daytime fall, it earned 1.0% a year, below bills. The summaries of the first two write-ups give an earlier test on Yahoo's two years of hourly bars, from 2024. Their records in `backtests/` now run from 2000 on `alpha-vantage-intraday`.
- **`hyg-small-cap-calm`:** it reads `IWM`'s volatility to time `HYG`, and never holds `IWM`. The gate cut the largest loss, but it left late in 2008 and chose the wrong weeks in 2014 and 2015.

**Portfolios.** `equities-hourly-clock-hrp` and `equities-hourly-three-rules-equal` hold `equity-etf-overnight` with two hourly momentum rules. Both are **rejected**. Their records in `backtests/portfolios/` run from 2000 and show a total loss. This report did not check why.

**Earlier draws.** `draw-1203042645` (equities, hourly) suggested `IWM` and led to `equity-etf-overnight`. `draw-1210083444` (bonds, weekly) took an idea from the `BAMLH0A0HYM2` report and led to `hyg-small-cap-calm`. `draw-1210115217`, this one, is the first research draw on `IWM`.

## 7. This quarter

Known events from 2026-12-10 to the end of 2027Q1 (2027-03-31). The dates come from the rules in `open_familyoffice/data/macro/russell_calendar.py`, not from an announcement that this run read:

- **2026-12-11, after the close: the first December reconstitution.** Its rank day was 2026-10-30, the preliminary lists came on 2026-11-13, and the lock-down began on 2026-11-30. It is the first test of a second reconstitution in a year, so the project has no earlier December one to compare.
- **Mid-December 2026: the quarterly distribution.** The ex-dates in December 2024 and 2025 were 2024-12-17 and 2025-12-16, so the next is probably in the week of 2026-12-14. The store has no declaration of it.
- **2027-03-19, after the close: IPO additions.** Russell adds new listings on the third Friday of March.
- **Mid-March 2027: the next distribution,** if the pattern of 2025 and 2026 holds.
- **After the quarter:** rank day 2027-04-30, the preliminary lists on 2027-05-21, the lock-down from 2027-06-07, and June's reconstitution after the close of 2027-06-25.

**Fund risk.** The store shows no split or change of index. This run read no announcement from the issuer, so it does not know of any planned change to the fund.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`.

- **Hold `IWM` against `SPY` over the reconstitution window.** From the preliminary lists to the reconstitution day, hold `IWM` and short `SPY` at a beta of 1.10, and bills otherwise. `market.russell` dates the window as known then, from 2004, and no strategy reads it yet. Source: Madhavan (2003, #1367), which needs its review first. Refuted if the mean excess return of the window is not above zero after costs, or if it fails the deflated Sharpe ratio. Count each year as one event. About 22 June events and one December event are too few for StepM, so the test has little power. `data_through: 2026-12-09`.
- **Scale `IWM` by last month's variance.** Each month, hold `IWM` with a weight of a constant over the last 21 days' variance, capped at 1.5, and bills for the rest. Source: Moreira and Muir ([Volatility-Managed Portfolios](../literature/volatility-managed-portfolios.md)), who report an alpha for the market factor and none for the size factor. `IWM` is mostly market risk (a beta of 1.10 to `SPY`), and its mean return was negative in the two turbulent conditions of section 4. Refuted if the net Sharpe ratio is not above `IWM`'s own (0.38), or if the largest loss is not smaller. It shares the mechanism of the registry's variance-managed rules, so it counts as a trial in their family. `data_through: 2026-12-09`.
- **Hold small companies of high quality, not the whole index.** Rank a small-company universe by gross profitability from `sec-xbrl`, and hold the top third in equal shares. Source: Asness and coauthors (2018, #2547) and the [Quality Minus Junk](../literature/quality-minus-junk.md) review. It needs a registered universe of small companies with their index membership as known then, which the registry does not have. Refuted if it does not beat `IWM` after costs and tax, or if it fails StepM. `data_through: 2026-12-09`.
