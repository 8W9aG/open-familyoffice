---
ticker: SPYD
written: 2026-12-11T15:32:25Z
quarter: 2026Q4
data_through: 2026-12-10
driver: ""
summary: >-
  A US fund of high-dividend shares from the S&P 500, on NYSE Arca. Our copy has daily bars
  from 2015-10-22, and over that span it grew less than SPY, at about the same volatility, with
  a deeper fall in the Covid crash. The strategies that hold it trade it inside the day, and
  costs took more than any gain that they found.
sources:
  - "Registry dataset yahoo-finance, series SPYD (daily bars with adjusted closes, 2015-10-22 to 2026-12-10)"
  - "Registry dataset alpha-vantage-intraday, series SPYD (hourly bars of the regular session, from 2015-10-22)"
  - "Registry dataset macro-calendar, series fomc.statement (the FOMC's statements, from open_familyoffice/data/macro/fomc.py)"
  - "Registry dataset gdelt (no SPYD series; registry/datasets/gdelt.yaml)"
  - registry/tickers/SPYD.yaml
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/costs/dividend_tax.py
  - open_familyoffice/withholding/__init__.py
---

## 1. What it is

`SPYD` is the SPDR Portfolio S&P 500 High Dividend ETF (`registry/tickers/SPYD.yaml`). It is a US exchange-traded fund whose name says that it holds high-dividend shares from the S&P 500. It trades on NYSE Arca in US dollars, and the registry marks the venue as regulated. This unattended run read no page from the issuer or the index provider. So this report gives no index rules, member count, weighting, expense ratio or assets from outside the repo. The registry's spread entry cites the issuer's page, but that entry backs only the spread.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars in the store traded about 1.19 million shares, or about $56 million. That is a small fraction of what large index funds trade, such as `IWM`'s $7.5 billion (see [IWM](IWM.md)). `registry/tickers/SPYD.yaml` gives a quoted spread of 2 basis points from 2024-01-01. The registry checked it on 2026-12-01. It has no quoted spread before 2024, so the harness estimates earlier spreads from the bars' ranges. The fee model is `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`). An order pays $0.005 a share, with a $1.00 minimum. At the close of $47.93 on 2026-12-10, that is about 1.0 basis point. So the fee is about half the quoted spread, and an order under 200 shares pays the minimum.

**Dividends.** The store's adjusted closes show four distributions a year, in the third or fourth week of March, June, September and December. Each was 0.95% to 1.27% of the price from 2024. So the yield is about 4% to 5% a year, about four times `IWM`'s. The ex-dates in 2026 were 2026-03-23, 2026-06-22 and 2026-09-21. In December the ex-dates were 2024-12-20 and 2025-12-22, and those were the largest of each year. A strategy that reads closes, not adjusted closes, sees a false fall of about 1% on each ex-date.

**Tax (`open_familyoffice/costs/tax.py`, `open_familyoffice/costs/dividend_tax.py`).** The model treats the fund as a share. For this fund, the tax on the dividends matters more than for most funds, because the dividends are most of its return (section 4).

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate. The model takes every dividend as qualified, at the long-term rate. It does not check the 60-day holding rule. So the model charges too little tax on a rule that holds the fund for a few days at a time.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption. Dividends pay 10.75%, 35.75% or 39.35% after a GBP 500 allowance. The US withholds 15% (`open_familyoffice/withholding/__init__.py`), which the UK credits. The model has no rule for offshore funds.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months. Dividends are income, with a credit for the 15% that the US withholds.
- **New Zealand (2026-27):** trading gains are income, and dividends are income with a credit for the 15% withheld. A book of foreign shares over NZD 50,000 at cost is under the FIF rules (`open_familyoffice/costs/nz_fif.py`).
- **UAE (2026):** no personal tax on gains or dividends. The US withholds 30%, and nothing credits it. So a UAE holder of `SPYD` loses about 1.2% to 1.5% a year of return to the withholding.

## 2. Who runs it

`SPYD` is a fund, so this section names its manager and its index provider. The registry's spread entry cites the issuer's page on ssga.com (`registry/tickers/SPYD.yaml`), and the fund's name puts it in the SPDR family. This unattended run read no prospectus and no page from the index provider. So it gives no portfolio managers, no board, no index provider by name, and no history of the index's rules. The next renewal, in an interactive run, can fill these in from the prospectus.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars and adjusted closes, from 2015-10-22 | No quotes, no holdings, and no dividend amounts of their own |
| `alpha-vantage-intraday` | Hourly bars of the regular session, from 2015-10-22 | The first bar starts at 09:30, so it has no official opening auction price |
| `gdelt` | No series for `SPYD` | No news count or emotion for the fund |

- **History:** 2,800 bars from 2015-10-22 to 2026-12-10, with no gap over 7 days. The longest gap is 4 days, from 2015-12-24 to 2015-12-28, a holiday.
- **The first days:** the bars of October 2015 traded a few thousand shares a day. So the first weeks' closes can be stale and their moves are not reliable.
- **Prices:** the adjusted close adds back the dividends. A rule on closes alone shows a false fall of about 1% on each ex-date (section 1). The split of night and day in `smh-night-spyd-day-rotation` used closes, so the dividends were not in it.
- **Survivorship:** the fund exists for the whole sample, so its own history has no survivorship bias. But the registry has no history of the fund's holdings. So no rule can trade the shares that join or leave it at a rebalance.
- **Timing:** each daily bar is the regular session's close. The hourly bars are public an hour after their start (`registry/datasets/alpha-vantage-intraday.yaml`).
- **Spreads:** the registry's 2 basis points hold only from 2024-01-01. Before that the harness estimates the spread from the hourly bars' ranges, which is mostly volatility, not cost (#1871).

**What our copy cannot show, and better sources:**

- **The fund's holdings and their weights, as known then** (the issuer's daily files, free, high). A rule on the stocks that enter or leave at a rebalance needs them. A test of the fund's sectors needs them too.
- **Dividend amounts and declaration dates** (the issuer's distribution history, free, medium): the store infers ex-dates from the adjusted close, and it has no declaration date. A rule around the ex-date needs the date that the amount was known.
- **Quotes and the official open** (Polygon.io or NYSE TAQ, paid, medium): `smh-night-spyd-day-rotation` already lists them under `wanted`.
- **Fund flows and shares outstanding** (the issuer's daily files, free, medium): they would show whether income buyers add to the fund when rates fall. Section 5 gives this channel.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py SPYD` through 2026-12-10. They describe the past and test nothing.

- **Return and risk:** the fund returned 8.97% a year, at a volatility of 19.34%. Its Sharpe ratio over bills was 0.42 ± 0.30. From 2015-10-22 to 2026-12-10, the adjusted close of `SPYD` grew 2.60 times, and that of `SPY` 4.10 times. So the fund lagged the market by a wide margin, with about the same volatility.
- **Largest loss:** 46.38%, from 2020-01-16 to 2020-03-23. The recovery took 338 days from that low. In the same crash `SPY` fell on each of the worst days, but less.
- **Shape:** the skew is −0.61 and the kurtosis 23.34, against 3 for a normal distribution. Most of that kurtosis comes from March and April 2020, which hold eight of the ten worst days. The tail exponents are 2.49 ± 0.21 for losses and 2.56 ± 0.22 for gains, so both tails are heavy.
- **Autocorrelation:** at lag 1 the daily return is −0.068, against a standard error of 0.019. So a day's move partly reverses the next day. At lag 5 it is +0.061, and at lag 21 +0.020. Absolute returns show 0.440, 0.363 and 0.214 at lags 1, 5 and 21. So volatility clusters strongly, more than in `IWM`.
- **Calendar:** Friday has the highest daily mean (+0.110% ± 0.048%) and Wednesday the lowest (−0.005% ± 0.050%). November has the highest monthly mean (+0.212% ± 0.082%) and September the lowest (−0.079% ± 0.064%). These are the extremes of 17 means, so they are not evidence of a pattern.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y`. The daily mean was +0.083% ± 0.036% in condition 1 and +0.059% ± 0.023% in condition 2, which hold 97% of the days. It was −1.150% ± 0.533% in condition 3 (34 days) and −0.556% ± 0.694% in condition 4 (45 days), where the daily standard deviation was 4.656%.
- **Benchmarks:** the correlation with `SPY` is 0.759, with a beta of 0.83 ± 0.05. With `AGG` it is 0.137 (beta 0.50 ± 0.17), with `GLD` 0.060 and with `BTC-USD` 0.167. The correlation with bonds is small but positive, where `IWM`'s is about zero.
- **Dependency graph:** the latest build has no usable edge.

**Year by year against SPY.** In total return from the store, `SPYD` beat `SPY` by most in 2022 (−1.2% against −18.2%), 2016 (+24.6% against +12.0%) and 2026 to 2026-12-10 (+14.5% against +4.0%). It lagged by most in 2020 (−11.6% against +18.3%), 2023 (+3.9% against +26.2%) and 2025 (+4.6% against +17.7%). It lagged in seven of the eleven full or part years. So the fund's path is not the market's path at a lower beta. It wins in some years and loses in others by more than 10 points.

**The largest moves.** The table has the ten worst days and the four best. "Not checked" means that this report read no source for that day.

| Date | SPYD | SPY | At the time |
| --- | ---: | ---: | --- |
| 2020-03-16 | −13.93% | −10.94% | In the largest loss of the numbers block |
| 2020-03-12 | −12.16% | −9.57% | In the largest loss of the numbers block |
| 2020-03-09 | −10.53% | −7.81% | In the largest loss of the numbers block |
| 2020-03-18 | −8.13% | −5.06% | In the largest loss of the numbers block |
| 2020-06-11 | −7.31% | −5.76% | Not checked |
| 2020-04-01 | −6.34% | −4.50% | Not checked |
| 2020-03-11 | −6.23% | −4.87% | In the largest loss of the numbers block |
| 2020-03-23 | −5.87% | −2.56% | The low of the largest loss |
| 2025-04-04 | −5.08% | −5.85% | Not checked |
| 2020-04-15 | −4.95% | −2.12% | Not checked |
| 2020-04-06 | +7.35% | +6.72% | Not checked |
| 2020-03-13 | +9.45% | +8.55% | In the largest loss of the numbers block |
| 2020-11-09 | +10.18% | +1.26% | Not checked |
| 2020-03-24 | +11.32% | +9.06% | The day after the low |

Eleven of the fourteen days are in March and April 2020, and on most of them the fund fell more than `SPY`. That is the opposite of a beta of 0.83. So in that crash the fund was not a defensive holding. On 2020-11-09 it rose 10.18% when `SPY` rose 1.26%. That is the largest move of the fund against the market in the sample, and this report did not check its cause.

## 5. What drives it

1. **The US equity market.** The correlation with `SPY` is 0.759 and the beta 0.83. The market is the largest part of the fund's risk, but less of it than for `IWM` (0.886).
2. **Value and the size of the dividend.** A fund that picks shares by their dividend yield leans toward cheap shares, so it should move with the value factor. Asness, Moskowitz and Pedersen find value premia in eight markets ([Value and Momentum Everywhere](../literature/value-momentum-everywhere.md)). The years in section 4 agree with that in outline: the fund beat `SPY` most in 2016 and 2022 and lagged most in 2020 and 2023. This report did not test the fund against a value factor.
3. **Interest rates and income buyers.** Investors who want income may treat high-dividend shares as a substitute for bonds. Then the fund should rise when yields fall, and the positive correlation with `AGG` (0.137, section 4) agrees in sign. Daniel, Garlappi and Xiao (2021, #2707) argue that cuts in the policy rate push income buyers into high-dividend stocks. Hartzmark and Solomon (2019, #2706) argue that investors treat dividends as free income, apart from the price change. Neither has a review yet. This report opened both issues.
4. **Low beta, not low risk.** Frazzini and Pedersen find that low-beta assets earn more for their risk ([Betting Against Beta](../literature/betting-against-beta.md)). The project also reviews a critique ([Betting Against Betting Against Beta](../literature/betting-against-betting-against-beta.md)). The fund's beta of 0.83 is low, but its volatility is near the market's and its crash in 2020 was deeper. So the low beta does not make it a safe holding.
5. **Quality.** Asness, Frazzini and Pedersen find that profitable, safe companies beat junk ([Quality Minus Junk](../literature/quality-minus-junk.md)). A high yield can mean a cheap and safe company or a company whose price fell before a dividend cut. The fund's name does not say whether its rules screen out the second kind.
6. **Night and day.** Lou, Polk and Skouras report that value and low-beta stocks earn their returns in the day, not across the night ([A Tug of War](../literature/overnight-intraday-tug-of-war.md)). `smh-night-spyd-day-rotation` held `SPYD` by day on that basis. On closes, `SPYD`'s day part (+2.4% a year in log terms) was larger than its night part (+1.7%). But the dividend falls overnight on each ex-date, so with the dividend the night part is likely the larger (section 6).

**Literature.** Reviews that the project has, other than those above:

- [Market Intraday Momentum](../literature/market-intraday-momentum.md): SPY's first half-hour predicts its last half-hour. `etf-rod-intraday-momentum` tried a version on `SPYD`.
- [Volatility-Managed Portfolios](../literature/volatility-managed-portfolios.md): scaling by last month's variance raises the Sharpe ratio of the market.

Open issues with no review yet: #2706 (Hartzmark and Solomon 2019) and #2707 (Daniel, Garlappi and Xiao 2021), which this report opened. Also #1371 (Hartzmark and Solomon 2013, the dividend month premium) and #1370 (Michaely, Thaler and Womack 1995, dividend initiations and omissions).

## 6. What the project knows

Three strategies have `SPYD` in their tickers. Each trades it inside the day. The table gives the net results recorded in `backtests/`.

| Strategy | Span of the record | Net return a year | Net Sharpe | Comparison | Verdict |
| --- | --- | ---: | ---: | --- | --- |
| `smh-night-spyd-day-rotation` | 2015 to 2026 | −97.3% | −9.60 | buy and hold +22.9% a year, Sharpe 0.82 | **rejected** |
| `etf-rod-intraday-momentum` | 2000 to 2026 | −99.0% | −22.89 | bills 1.9% a year | **rejected** |
| `etf-rod-intraday-momentum-timed` | 2000 to 2026 | −98.9% | −22.64 | bills 1.9% a year | **rejected** |

- **`smh-night-spyd-day-rotation`:** it holds `SMH` from the 16:00 close to 10:30 and `SPYD` from 10:30 to 16:00, after Lou, Polk and Skouras. Before costs, the split held on closes: the rule's two parts summed to about 23.9% a year in log terms, against about 14.5% for 1/N. But it made about 1,000 fills a year, so its gross gain was under 1 basis point a fill. The fee alone is about 1 basis point of the price of a `SPYD` share, so the rule lost to 1/N at any plausible spread. The harness's estimate of `SMH`'s spread made the net loss larger, but the verdict does not depend on it.
- **The rest-of-day family (`family: etf-rod-intraday-momentum`):** each holds `VNQ`, `SMH` and `SPYD` long or short from 15:30 to 16:00, by the sign of the day's move. On the first test, on Yahoo's two years of hourly bars, `SPYD` showed +0.77 basis points a trade of continuation, too small to pay any spread. The records in `backtests/` now run from 2000 on `alpha-vantage-intraday`, so `SPYD` joins them in October 2015. The harness's trading-speed check says that costs take far more than the Sharpe ratio before costs. The summaries of both write-ups still give the earlier test from 2024.

**Portfolios.** `equities-hourly-clock-hrp` and `equities-hourly-three-rules-equal` hold `etf-rod-intraday-momentum-timed` as one of three sleeves. Both are **rejected** (`backtests/portfolios/`).

**Earlier draws.** Eleven explore draws on equities, from `draw-1201220726` to `draw-1210191731`, suggested `SPYD`. Two led to strategies that hold it: `draw-1201220726` (hourly) to `etf-rod-intraday-momentum`, and `draw-1210191731` (hourly) to `smh-night-spyd-day-rotation`. Both failed on costs, not on a reversed sign alone. No strategy holds `SPYD` at a daily or slower horizon, where the fee is small against the move. `draw-1211152902`, this one, is the first research draw on `SPYD`.

## 7. This quarter

### The quarter's news

This unattended run read no external page, so it gives no event about the fund itself, such as a change of rules or a rebalance. The registered datasets give the following, from 2026-10-01 to 2026-12-10.

- **The fund against the market.** From the close of 2026-09-30 to 2026-12-10, `SPYD` rose 5.64% in total return and `SPY` fell 7.75%. In October `SPYD` rose 8.13% and `SPY` fell 0.91%. In November `SPYD` rose 0.90% and `SPY` fell 3.02%. To 2026-12-10, December was down 3.17% for `SPYD` and 4.01% for `SPY`. The fund's high in total return was on 2026-11-04, and on 2026-12-10 it was 5.1% below that high.
- **The largest days.** The best were 2026-10-22 (+3.04%, with `SPY` −1.18%), 2026-11-04 (+2.89%, `SPY` +1.65%) and 2026-10-20 (+1.80%, `SPY` +0.34%). The worst were 2026-12-10 (−2.30%, `SPY` −2.93%), 2026-11-19 (−1.70%, `SPY` −1.96%) and 2026-11-17 (−1.67%, `SPY` −1.01%). This report read no source for these days.
- **The FOMC.** `macro-calendar` gives two scheduled statements in the quarter, on 2026-10-28 and 2026-12-09. Each came during the session, at 14:00 Eastern Time, so the same session took it. `scripts/ticker_news.py` gives `SPYD` −0.58% on 2026-10-28, or −0.92% less `SPY`. It gives −0.33% on 2026-12-09, or −0.38% less `SPY`. The store has no record of what each statement decided. So this report does not say whether the fund's moves agree with the rate channel of section 5.
- **The distribution.** The store shows no ex-date in the quarter yet. In 2024 and 2025 the December ex-date was in the week before Christmas.
- **Sentiment:** not applicable. `gdelt` has no series for `SPYD` (`scripts/ticker_news.py`), so the report has no mentions or emotions for the quarter.

### Ahead

Known or likely events from 2026-12-11 to the end of 2027Q1 (2027-03-31):

- **About 2026-12-21: the December distribution.** The December ex-dates were 2024-12-20 and 2025-12-22, and each December payment was the largest of its year (1.27% and 1.26% of the price). The store has no declaration of it.
- **2027-01-27 and 2027-03-17: the FOMC's statements,** from `macro-calendar`. The March meeting has a Summary of Economic Projections.
- **About 2027-03-22: the March distribution,** if the pattern of 2024 to 2026 holds.

**Fund risk.** The store shows no split and no gap. This run read no announcement from the issuer or the index provider. So it does not know of a planned change to the fund or to its index's rules. It also does not know the dates of the rebalances.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`.

- **Hold `SPYD` in place of `SPY` after a cut in the policy rate.** Hold `SPYD` for the 60 sessions after an FOMC statement that lowers the target rate, and `SPY` otherwise. Take the statement dates from `macro-calendar` and the rate from `fred` (DFF), both as known then. Source: Daniel, Garlappi and Xiao (2021, #2707), which needs its review first. Refuted if the book's net Sharpe ratio is not above `SPY`'s, or if it fails the deflated Sharpe ratio. There are few cuts since 2015, so the test has little power. `data_through: 2026-12-10`.
- **Hold `SPYD` across its ex-date.** Buy `SPYD` five sessions before each expected ex-date, predicted from the same quarter's ex-date a year before, and sell five sessions after, and hold bills otherwise. Source: Hartzmark and Solomon (2013, #1371), the dividend month premium. It needs dividend dates as known then (section 3), and it must count the tax on the dividend under each regime. Refuted if the mean excess return over bills is not above zero after costs and tax, or if it fails StepM. About 44 events are too few for much power. `data_through: 2026-12-10`.
- **Hold `SPYD` against `SPY` by the market's turbulence.** Hold `SPYD` in conditions 1 and 2 of section 4 and bills in conditions 3 and 4, read from `VIXCLS` and `T10Y2Y` as known the day before. The fund's mean was negative in the two turbulent conditions, but they hold only 79 days, most of them in 2020. Source: the numbers block of this report, a description in sample, and [Volatility-Managed Portfolios](../literature/volatility-managed-portfolios.md). Refuted if the net Sharpe ratio is not above `SPYD`'s own (0.42), or if the largest loss is not smaller. It shares the mechanism of the registry's variance-managed rules, so it counts as a trial in their family. `data_through: 2026-12-10`.
- **Hold `SPYD` across the night only, with its dividends.** The night part of `SPYD` holds the ex-date's fall. So on adjusted prices it may earn more by night than by day. That is against the tug of war's claim for value stocks. Test the split on adjusted daily open and close from `yahoo-finance`, not hourly closes. Source: [A Tug of War](../literature/overnight-intraday-tug-of-war.md) and the result of `smh-night-spyd-day-rotation`. This is a diagnostic, not a strategy. A rule that holds only the night pays two fills a day, and section 6 shows that the fund can't pay them. Refuted if the night part on adjusted prices is not above the day part. `data_through: 2026-12-10`.
