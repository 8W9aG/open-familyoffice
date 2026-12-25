---
ticker: TLT
written: 2026-12-17T15:05:00Z
quarter: 2026Q4
data_through: 2026-12-16
driver: ""
summary: >-
  The iShares 20+ Year Treasury Bond ETF, a fund of long US government bonds that trades on
  Nasdaq. Our copy has daily bars with adjusted closes from 2002, and hourly bars. The fund
  earned little more than bills over that span, with a loss of almost half from its 2020 peak
  that it has not recovered. It mostly moved against stocks, but not in 2022. No rule that
  times it alone has passed the project's tests.
sources:
  - https://www.ishares.com/us/products/239454/ishares-20-year-treasury-bond-etf
  - "Registry dataset yahoo-finance, series TLT (daily bars with adjusted closes, 2002-07-30 to 2026-12-16)"
  - "Registry dataset alpha-vantage-intraday, series TLT (hourly bars of the regular session)"
  - "Registry dataset macro-calendar (fomc.statement, release.10, release.46, release.50, release.9, release.53, auction.bond-30y, auction.bond-20y, auction.note-10y)"
  - "Registry dataset gdelt (no TLT series; registry/datasets/gdelt.yaml)"
  - "scripts/ticker_news.py TLT, run on 2026-12-17 for the sessions in section 7"
  - registry/tickers/TLT.yaml
  - docs/tickers/DGS10.md
  - docs/tickers/DTB3.md
  - docs/tickers/KALSHI-FED.md
  - docs/tickers/AUCTION-BOND-30Y.md
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/offshore_funds/__init__.py
  - open_familyoffice/withholding/__init__.py
---

## 1. What it is

`TLT` is the iShares 20+ Year Treasury Bond ETF (`registry/tickers/TLT.yaml`). It is an exchange-traded fund of US Treasury bonds with 20 years or more to maturity, so it holds the longest part of the curve. The registry gives the issuer's page as the source of its spread. This unattended run read no page of the issuer, so the report gives no index rule, holdings, duration or expense ratio. A fee and the bonds' coupons are both in the adjusted close that the store holds.

**Venue, hours and costs.** The registry gives the venue as Nasdaq, regulated, in US dollars. Our daily bars are the regular session's, and the hourly bars come from `alpha-vantage-intraday`. In the last 252 bars of the store, the median day traded about 32 million shares, or about $2.7 billion. `registry/tickers/TLT.yaml` gives a quoted spread of 1 basis point from 2001-04-09, checked on 2026-11-29. So the harness charges that spread for the whole sample. The fee model is `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`): $0.005 a share with a $1.00 minimum. At the close of $81.64 on 2026-12-16, that is about 0.6 basis point a share. So the spread and the fee are each near 1 basis point, small against the fund's daily volatility of about 0.9%.

**Distributions.** The adjusted close differs from the close on 6,104 of the 6,136 bars. So the fund pays the bonds' interest out often, and a return on the raw close misses that income.

**Tax (`open_familyoffice/costs/tax.py`).**

- **US (2026):** short-term gains are taxed as income, and gains on shares held more than a year at the long-term rate. A buy within 30 days of a loss defers the loss (the wash-sale rule).
- **UK (2026/27):** same-day, 30-day, then Section 104 matching. `TLT` is not on HMRC's list of reporting funds of 2026-12-04 (`open_familyoffice/offshore_funds/__init__.py`). So each gain is an offshore income gain, taxed as income, with no annual exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income. A book of foreign shares over NZD 50,000 at cost is under the FIF rules (`open_familyoffice/costs/nz_fif.py`).
- **UAE (2026):** no personal tax on gains.

`open_familyoffice/withholding/__init__.py` withholds US tax on the fund's distributions at 15% for UK, Australian and New Zealand holders, and 30% for UAE holders. Its source, the IRS treaty table, applies the dividend rate to a regulated investment company such as an ETF. The model has no separate rule for a fund whose income is interest.

## 2. Who runs it

`TLT` is a fund, so this section names its issuer. The registry gives iShares, through the issuer's page in `registry/tickers/TLT.yaml`. This unattended run read no prospectus, so it names no adviser, index provider, trustee or portfolio manager. The fund tracks an index of long Treasuries, so its manager chooses little: the Treasury's auctions (`AUCTION-BOND-30Y.md`) set what the fund can hold.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars and adjusted closes, from 2002-07-30 | The adjusted close is rebuilt after each distribution, so a past value can change |
| `alpha-vantage-intraday` | Hourly bars of the regular session | No bars before 09:30 or after 16:00, when much of the Treasury market trades |
| `macro-calendar` | FOMC statements, data releases and Treasury auctions | Gives the time of each event, not its surprise |
| `gdelt` | No series for `TLT` | `gdelt` matches only companies' names |

- **History:** 6,136 daily bars from 2002-07-30 to 2026-12-16, with no gap over 7 days. The longest gap is 5 days, from 2006-12-29 to 2007-01-03, over the New Year holiday.
- **Prices:** the adjusted close holds the distributions, so a return on it is a total return. A rule that reads the raw close sees a fall on each ex-dividend day.
- **Survivorship:** the fund exists for the whole sample, so its own history has no survivorship bias. But the sample starts in 2002, so it has no year of rising inflation before 2021.
- **Timing:** the daily bars are stamped at the start of the day, and each close is the 16:00 close. Data at 08:30 ET and FOMC statements at 14:00 ET fall in the same session.
- **Spreads:** the registry's 1 basis point holds from 2001-04-09, so the harness uses it for the whole sample. A wider spread on days of stress, such as March 2020, is not in the model.

**What our copy cannot show, and better sources:**

- **The fund's holdings, duration and shares outstanding each day** (the issuer's daily files, free, medium): flows would show who buys duration. The duration would size a rule in yield terms.
- **Zero-coupon Treasury yields from 1961** (the Federal Reserve's Gurkaynak, Sack and Wright curve, free, high): `bonds-daily-curve-carry-two-equity-rules-hrp` already asks for them in its `wanted`. They would give long-bond returns before 2002, through the 1970s and 1980s, when bonds and stocks moved together.
- **Treasury futures with a continuous back-adjustment** (Norgate Data, paid, medium): `futures-monthly-trend-sides-equal` asks for them. They would give long-bond exposure outside the fund's session.
- **The surprise of each release** (a consensus survey, paid, medium): `macro-calendar` gives when news came, not whether it was better or worse than expected.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py TLT` through 2026-12-16, and the yearly returns and largest days from the same store. They describe the past and test nothing.

- **Return and risk:** the fund returned 3.50% a year, at a volatility of 14.22%. Its Sharpe ratio over bills was 0.19 ± 0.20, so it was not reliably above bills.
- **Largest loss:** 48.35%, from the peak of 2020-08-04 to the low of 2023-10-19. It is not recovered: on 2026-12-16 the adjusted close was 41.9% below its peak.
- **Shape:** the skew is 0.05 and the kurtosis 6.49, against 3 for a normal distribution. The tail exponents are 3.69 ± 0.21 for losses and 3.22 ± 0.18 for gains. So the tails are heavy on both sides, and the gain tail is a little heavier.
- **Autocorrelation:** at lags 1, 5 and 21 the daily return shows −0.028, −0.003 and +0.002, against a standard error of 0.013. The lag-1 value is about two standard errors below zero, a small reversal. Absolute returns show 0.225, 0.189 and 0.135, so the volatility clusters strongly.
- **Calendar:** Friday has the highest daily mean (+0.057% ± 0.027%) and Monday the lowest (−0.009% ± 0.025%). August has the highest monthly mean (+0.087% ± 0.039%) and October the lowest (−0.059% ± 0.036%). These are the extremes of 17 means, so they are not evidence of a pattern.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y`. The daily mean was +0.001% ± 0.016% in condition 1 (43% of days) and +0.016% ± 0.016% in condition 2 (45%). It was +0.170% ± 0.143% in condition 3 (93 days) and +0.065% ± 0.049% in condition 4 (687 days). So the fund earned most of its return in turbulent days, though neither mean is more than about 1.3 standard errors above zero.
- **Benchmarks:** the correlation with `SPY` is −0.299, with a beta of −0.23 ± 0.02. With `AGG` it is 0.720, with a beta of 1.99 ± 0.24, so the fund moves about twice as much as the broad bond market. With `GLD` it is 0.155, and with `BTC-USD` −0.006.
- **Dependency graph:** the latest build has no usable edge into `TLT`. So no series in the graph predicts it, and this report's ideas rest on no edge.

**Regimes and the largest moves.** The years split into four regimes:

- **2002 to 2008, falling rates and the crash:** the fund rose in every full year. In 2008 it rose 34.0% while `SPY` fell 36.8%. Its best day of that year was +5.17% on 2008-11-20.
- **2009 to 2019, low rates with swings:** the fund fell 21.8% in 2009, as stocks recovered, and 13.4% in 2013, when `SPY` rose 32.3%. It rose 34.0% in 2011, when `SPY` rose 1.9%, and 27.3% in 2014. On 2011-08-11 it fell 5.04%, and on 2016-11-09 it fell 4.24%.
- **2020, the pandemic:** the fund rose 18.2%. March 2020 holds 4 of its 10 best days and 4 of its 10 worst. The best were +7.52% on 2020-03-20, +6.48% on 2020-03-16 and +5.20% on 2020-03-06. The worst were −6.67% on 2020-03-17, −5.64% on 2020-03-18 and −5.13% on 2020-03-10. The fund peaked on 2020-08-04.
- **2021 to 2026, the fall and the range:** the fund lost 4.6% in 2021 and 31.2% in 2022. In 2022 `SPY` fell 18.2% too, so the fund was not a hedge that year. It reached its low on 2023-10-19. Since then it has stayed in a range: +2.8% in 2023, −8.1% in 2024, +4.2% in 2025 and −2.7% in 2026 to 2026-12-16.

The fund beat `SPY` most in 2008, 2011 and 2014, and lagged most in 2009, 2013 and 2021. In most years the two moved apart, which fits the negative beta above.

## 5. What drives it

- **The level of long yields.** The fund's price moves against the yield on long Treasuries, so the path of `DGS10` and the 30-year yield sets most of its return (`DGS10.md`). A fall in yields after 2002 gave the gains to 2020. The rise from 2021 gave the loss of 2022.
- **The term premium.** The yield on a long bond is the expected path of short rates plus a premium for the risk of holding duration. Cochrane and Piazzesi find one factor of forward rates that forecasts the excess return on bonds, and that longer bonds load more on it ([review](../literature/bond-risk-premia.md)). `bond-risk-premia` tested that factor on `TLT` and was rejected (section 6).
- **The sign of the stock–bond covariance.** Campbell, Sunderam and Viceira show that the covariance of Treasuries with stocks changes sign over time. It was positive in the early 1980s and negative in the 2000s ([review](../literature/campbell-sunderam-viceira-bonds.md)). The fund's beta to `SPY` of −0.23 is the 2000s regime. The year 2022, when both fell, is the case where the sign changed. #3085 plans a test on `IEF`.
- **Flight to quality.** Long Treasuries may rise when stocks crash. Longin and Solnik find that correlations between equity markets rise in bear markets ([review](../literature/extreme-correlation.md)). So in a crash, diversification across stocks fails, and long bonds are one of the few assets left to hold. The fund's best days in 2008 and 2020, and its rise on 2026-11-20 (section 7), are such days. `tlt-vix-flight-to-quality` and `tlt-flight-after-spy-shock-hourly` tested this and were rejected.
- **The Fed and the data.** FOMC statements and the 08:30 releases move the fund in the session that takes them. Lucca and Moench find a drift in stocks before FOMC statements, but not in Treasuries ([review](../literature/pre-fomc-drift.md)). The FOMC-window units on `TLT` agree: none passed.
- **Supply.** The Treasury's auctions of 20-year and 30-year bonds add to what the fund can hold (`AUCTION-BOND-30Y.md`). The auction-cycle units tested the price pattern around them and were rejected.
- **Trend.** Moskowitz, Ooi and Pedersen find that the past year's return predicts the next month's in bond futures too ([review](../literature/time-series-momentum.md)). Many trend units hold `TLT` as one asset, and all of them were rejected (section 6).

## 6. What the project knows

Every unit that trades or reads `TLT`, with its recorded verdict from `backtests/`, grouped by idea. No rule that trades `TLT` alone passed. In the harness's records, `TLT` bought and held scored a Sharpe ratio of about +0.12 to +0.15, with a drawdown of 49%.

- **The FOMC (`fomc-window-tlt` family and others):** `fomc-window-tlt`, `fomc-window-tlt-trend`, `fomc-pre-window-tlt`, `fomc-pre-window-tlt-macro`, `fomc-post-window-tlt`, `fomc-tokyo-london-tlt`, `fomc-tokyo-london-zn`, `tlt-announcement-day` and `tlt-announcement-day-high-vol` were all rejected. Some held the fund only for a few days, so their drawdowns were small, but they earned little more than bills.
- **Auctions:** `tlt-post-auction`, `tlt-long-bond-post-auction`, `tlt-auction-cycle` and `tlt-auction-intraday-pressure` were rejected (`AUCTION-BOND-30Y.md` gives the detail).
- **Month end and the Fed's purchases:** `tlt-month-end-last-session`, `tlt-month-end-penultimate-session`, `treasury-month-end-tlt`, `tlt-fed-purchase-flow` and `ief-fed-purchase-flow` were rejected.
- **Macro gates:** `tlt-curve-inversion`, `tlt-unemployment-trend`, `tlt-unemployment-or-disinflation`, `tlt-payroll-week-trend`, `tlt-cross-asset-momentum`, `tlt-two-cross-asset-votes`, `tlt-unless-both-cross-asset-signals-bearish`, `bond-risk-premia` and `treasury-curve-carry` were rejected. Most cut the drawdown, but gave up more return than they saved.
- **Stock shocks and fear:** `tlt-vix-flight-to-quality` and `tlt-flight-after-spy-shock-hourly` were rejected.
- **Hours:** `tlt-daytime-session` was rejected, with a Sharpe of −0.33 against the fund's +0.15. So the fund's return came from the hours outside the session, in this test.
- **Bond fund rotations and trend:** `bond-etf-intraday-momentum`, `bond-etf-risk-adj-momentum`, `bond-etf-risk-adj-momentum-tr`, `bond-etf-risk-adj-rotation`, `bond-etf-tsmom-12m`, `bond-etf-tsmom-6m-sign`, and the `time-series-momentum` units on bonds or across assets, such as `time-series-momentum-bonds` and `time-series-momentum-long-capped`, were all rejected.
- **Units that hold `TLT` with other assets:** `etf-momentum`, which holds the two of five funds with the best past year, is a **candidate**.
- **Portfolios:** `bonds-hourly-events-credit-equal` is a **paper trade**. It weights `fomc-window-tlt`, `tlt-auction-intraday-pressure` and `vwehx-lending-standards-level` equally. It scored +0.42 against +0.25, with a drawdown of 9% against 29%. `bonds-daily-curve-carry-two-equity-rules-hrp` and `futures-monthly-trend-sides-equal` are **candidates**. `bonds-daily-four-founders-equal`, `bonds-hourly-events-credit-minvar` and `gold-shock-fomc-hourly-hrp` were rejected. So `TLT` rules that fail alone may still add to a portfolio, where they hold bills on most days.

**Earlier draws.** This is the first research draw on `TLT`. In `registry/draws/`, 14 earlier draws revised a unit on `TLT`, and each revised unit is rejected. The research draws on `DGS10` and `BAMLH0A0HYM2` covered the same market. The common result is that a gate on `TLT` cuts its drawdown. But the fund's return is close to that of bills, so the gate gives up about as much return as it saves in risk. None passed the deflated Sharpe test.

## 7. This quarter

### The quarter's news

From 2026-10-01 to 2026-12-16 `TLT` rose 5.8%, from an adjusted close of $77.14 on 2026-09-30 to $81.64. Its low was $76.79 on 2026-10-05 and its high $82.34 on 2026-12-14. The store holds 54 sessions of the quarter. From the end of September to 2026-12-10, `DGS10` fell 36 basis points and `DTB3` rose 22, so the curve flattened (`DTB3.md`).

The dates and times come from `macro-calendar`. The returns come from `uv run python scripts/ticker_news.py TLT` with one `--event` for each session. Each return is the whole session's, so it holds all the day's other news too.

| Date | Event (time ET) | `TLT` that session | Less `SPY` |
| --- | --- | ---: | ---: |
| 2026-10-02 | September payrolls (08:30) | −0.30% | −1.04% |
| 2026-10-08 | 30-year reopening (13:00) | +0.93% | +1.36% |
| 2026-10-14 | September CPI (08:30) | +0.66% | +1.74% |
| 2026-10-15 | PPI and retail sales (08:30) | +1.37% | +1.08% |
| 2026-10-21 | 20-year auction (13:00) | +0.14% | −0.39% |
| 2026-10-22 | No scheduled event in `macro-calendar` | +1.87% | +3.05% |
| 2026-10-28 | FOMC holds the range at 3-3/4 to 4% (14:00) | −0.78% | −1.13% |
| 2026-10-29 | GDP (08:30) | +0.62% | +1.00% |
| 2026-11-06 | October payrolls (08:30) | −0.01% | −0.32% |
| 2026-11-10 | October CPI (08:30) and 10-year auction (13:00) | −1.32% | −0.95% |
| 2026-11-12 | New 30-year bond (13:00) | −1.48% | −1.13% |
| 2026-11-18 | 20-year auction (13:00) | +0.84% | +1.15% |
| 2026-11-20 | No scheduled event in `macro-calendar` | +1.37% | +5.01% |
| 2026-12-01 | No scheduled event in `macro-calendar` | −2.00% | −2.84% |
| 2026-12-04 | November payrolls (08:30) | +0.80% | +2.30% |
| 2026-12-09 | FOMC raises the range to 4 to 4-1/4% (14:00) | +0.86% | +0.80% |
| 2026-12-10 | November CPI (08:30) and 30-year reopening (13:00) | +0.59% | +3.52% |
| 2026-12-15 | November PPI (08:30) | −0.01% | +1.26% |

- **The Fed.** On 2026-10-28 the FOMC held its range, by 10 votes to 2, and on 2026-12-09 it raised it by 1/4 point (`DGS10.md`, `KALSHI-FED.md`). Each statement came at 14:00 ET, in the session. The fund fell 0.78% on the hold and rose 0.86% on the rise. `KALSHI-FED.md` shows the December rise at 98c a week before, so the market knew it. The fund rose after it, as long yields fell while the short rate rose.
- **Data.** The two CPI days split: the fund fell 1.32% on 2026-11-10, the October CPI and a 10-year auction, and rose 0.59% on 2026-12-10. This run read no release, so it gives no figure from them.
- **Supply.** The new 30-year bond on 2026-11-12 came with a fall of 1.48%. The two reopenings came with rises (`AUCTION-BOND-30Y.md`).
- **The largest days.** The largest fall was −2.00% on 2026-12-01, and the largest rise +1.87% on 2026-10-22. Neither day has an event in `macro-calendar`, and no source that this run read gives their cause. On 2026-11-20 the fund rose 1.37% while `SPY` fell about 3.6%. That is the flight to quality of section 5, on a day with no scheduled event.
- **Sentiment:** not applicable. `gdelt` has no series for `TLT` (`scripts/ticker_news.py TLT`).

### Ahead

From 2026-12-16 to the end of 2027Q1 (2027-03-31):

- **The Fed.** `macro-calendar` gives FOMC statements on 2027-01-27 and 2027-03-17, the second with projections (`DTB3.md`). `KALSHI-FED.md` gives thin last trades of 78c for "above 4.25%" in January and 88c in March, on 2026-12-14.
- **Data.** Payrolls on 2027-01-08, 2027-02-05 and 2027-03-05, and CPI on 2027-01-13, 2027-02-11 and 2027-03-10, each at 08:30 ET (`DGS10.md`).
- **Supply.** 30-year auctions on 2027-01-13 (a reopening), 2027-02-11 (a new bond) and 2027-03-11 (a reopening). The refunding statement of 2027-02-03 sets the size of the new bond (`AUCTION-BOND-30Y.md`).
- **The fund.** It pays distributions often (section 1), so the adjusted close of past bars will change at each one. This run read no notice of a change to the fund.
- **The report.** This report goes stale after 2026Q4, and a later research draw renews it.

## 8. Ideas

Each idea is from this report's history, which runs to 2026-12-16. So each is in sample, and a strategy built from one counts as a trial in its family (section *Hindsight caution* of the `research-ticker` skill). None of these is evidence of an edge.

- **Hold long bonds as a hedge only while the hedge works.** Source: Campbell, Sunderam and Viceira ([review](../literature/campbell-sunderam-viceira-bonds.md)), and the year 2022 in section 4. Hold a book of 60% `SPY` and 40% `TLT`. The `TLT` part goes to bills while the 252-day correlation of the two funds' daily returns is above zero. Rebalance monthly. Refuted if its Sharpe ratio is not above that of the fixed 60/40 book, or if its drawdown is not smaller. Also refuted if the deflated Sharpe ratio fails. #3085 plans the opposite-sign rule on `IEF`, so the two are one family. data_through: 2026-12-16.
- **Size the fund to its own volatility.** Source: the absolute-return autocorrelation of 0.225 at lag 1 in section 4. Hold `TLT` at a weight of a 10% volatility target over its 63-day volatility, capped at 1, with the rest in bills. Refuted if the net Sharpe ratio is not above that of `TLT` bought and held over the same span, or if the deflated Sharpe ratio fails. The capped, risk-sized units of the `time-series-momentum` family are related, so it counts as a trial there. data_through: 2026-12-16.
- **Hold the fund only in turbulent conditions.** Source: the market conditions in section 4, where conditions 3 and 4 held most of the mean. Hold `TLT` while the rule's expanding-window `regime` input is one of the two most turbulent conditions, else bills. Refuted if its Sharpe ratio is not above that of `TLT`, or if the result after 2026-12-16 is not above bills. It is close to `tlt-vix-flight-to-quality`, which used the VIX alone, so it is a trial in that unit's family. data_through: 2026-12-16.
- **Long bonds for the overnight hours.** Source: `tlt-daytime-session` (section 6), whose loss says the fund's return came outside the session. Hold `TLT` from the close to the next open, and bills in the session. Refuted if the net Sharpe ratio, after the spread on each side, is not above that of `TLT`. Also refuted if the deflated Sharpe ratio fails. It is the opposite side of `tlt-daytime-session`, so it counts in that unit's family. data_through: 2026-12-16.
