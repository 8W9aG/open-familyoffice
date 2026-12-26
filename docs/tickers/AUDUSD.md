---
ticker: AUDUSD
written: 2026-12-26T21:40:00Z
quarter: 2026Q4
data_through: 2026-12-25
driver: ""
summary: >-
  The price of one Australian dollar in US dollars, quoted in the interbank market through Yahoo
  Finance daily from May 2006 and Dukascopy Bank hourly from August 2003. Over two decades the
  spot price drifted lower with heavy tails, peaked in July 2011, and still sits far below that
  peak, moving closely with US stocks and metals. A long position currently earns positive carry
  because the Australian three-month interbank rate sits above the US rate.
sources:
  - https://www.tastyfx.com/help-and-support/product-details/what-are-tastyfxs-forex-product-details/
  - https://www.rba.gov.au/media-releases/2026/mr-26-30.html
  - https://www.rba.gov.au/media-releases/2026/mr-26-33.html
  - https://www.rba.gov.au/schedules-events/calendar/
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
  - "Registry dataset yahoo-finance, series AUDUSD=X (5,364 daily bars, 2006-05-16 to 2026-12-25)"
  - "Registry dataset dukascopy, series AUDUSD (145,184 hourly bars, 2003-08-03 to 2026-12-23)"
  - "Registry dataset fred, series IR3TIB01AUM156N and IR3TIB01USM156N (OECD three-month interbank rates)"
  - "Registry dataset macro-calendar, series fomc.statement and rba.decision"
  - "Registry dataset gdelt (no AUDUSD series; registry/datasets/gdelt.yaml)"
  - registry/tickers/AUDUSD.yaml
  - registry/README.md
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/storage/false_bars.py
  - open_familyoffice/evaluation/conditions.py
  - "backtests/*.json and backtests/portfolios/*.json for the units in section 6"
  - "scripts/ticker_news.py AUDUSD --benchmark DXY, run on 2026-12-26 for the sessions in section 7"
---

## 1. What it is

`AUDUSD` is the price of one Australian dollar in US dollars (`registry/tickers/AUDUSD.yaml`). It is a spot currency pair, not a fund or a future, so it has no issuer, no fee, and no index rules. A long position holds Australian dollars against US dollars. Daily bars come from Yahoo Finance (`AUDUSD=X`), and hourly bars come from Dukascopy Bank (`AUDUSD`).

**Venue.** The registry lists the venue as "Interbank FX (Yahoo Finance)". Spot foreign exchange has no central exchange, and the registry marks the ticker `regulated: false`. Each daily close is the price at 00:00 UTC on the next day (#933, #2314). A daily bar therefore does not end at a Sydney or New York close.

**Costs.** The registry sets a quoted spread of 2 basis points from 2024-01-01, checked on 2026-12-02 on tastyfx's forex product page. Every fill on a currency pair routes to the `ibkr-fx` venue in `open_familyoffice/costs/costs.py`: 0.20 basis point of trade value, with a minimum of USD 2.00. On a USD 100,000 order, the commission is USD 2.00, so the spread makes up most of the trading cost. On hourly bars from `dukascopy`, a fill pays the bar's quoted spread (`Spread`, ASK close less BID close). It pays the ticker's 2 basis points when that is wider (#3296).

**Carry.** A long position earns the base currency's short rate less the quote currency's short rate each day, and a short position pays it (`registry/README.md`, #1081). For `AUDUSD`, the base rate is the OECD Australian three-month interbank rate (`IR3TIB01AUM156N`) and the quote rate is the US rate (`IR3TIB01USM156N`). Their latest values in the store are for November 2026, known from 2026-12-16: 4.93% for Australia and 4.19% for the United States. A long position therefore earns about 0.74 percentage points a year in carry now, and a short position pays it. The profile numbers in section 4 measure the spot price alone, without carry.

**Tax (`open_familyoffice/costs/tax.py`).** The tax model has no separate rule for foreign-exchange gains. It taxes a currency gain like a share gain, by holding period:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held over a year pay the long-term rate. Shorter gains pay the income rate.
- **UK (2026/27):** same-day, 30-day, and Section 104 matching, with net gains over the GBP 3,000 exemption taxed at the gains rate.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** every gain and loss counts as ordinary income.
- **UAE (2026):** no personal tax on gains.

This report did not check local tax statutes on spot currency gains, so it cannot say where the model differs from the law.

## 2. Who runs it

Not applicable. An exchange rate has no manager, issuer, or index provider. Interbank trading sets the spot price, as section 1 describes. Two central banks set the short rates behind its carry. The Reserve Bank of Australia (RBA) Monetary Policy Board sets the Australian cash rate target. The Federal Reserve's FOMC sets the US federal funds rate target range. The `macro-calendar` dataset tracks both calendars (`rba.decision`, `fomc.statement`).

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` (`AUDUSD=X`) | Daily bars from 2006-05-16, and hourly bars for about 730 days | No high or low from 2010-08-04, and weekday labels shift in August 2010 |
| `dukascopy` (`AUDUSD`) | 145,184 hourly mid-price bars and spreads from 2003-08-03 | Quotes from one Swiss ECN, not a market-wide interbank composite |
| `fred` (`IR3TIB01AUM156N`, `IR3TIB01USM156N`) | Monthly OECD three-month interbank rates for carry | Monthly frequency, released with a lag |
| `gdelt` | No series for `AUDUSD` | `gdelt` tracks company names only |

- **Daily history:** 5,364 daily bars from 2006-05-16 to 2026-12-25, with no gap over 7 days. The longest gap is 5 days, from 2025-04-16 to 2025-04-21.
- **Hourly history:** `dukascopy` supplies 145,184 hourly bars from 2003-08-03 21:00 UTC to 2026-12-23 01:00 UTC (#3287). Each bar averages Dukascopy's BID and ASK candles, drops zero-volume weekend hours, and records the closing spread.
- **Weekday label shift in 2010:** through 2010-08-03, Yahoo stamps bars Monday through Friday. From 2010-08-04 onward, it stamps them Sunday through Thursday, with only 4 Friday bars in over 16 years. In section 4, the Friday row therefore reflects 2006 to 2010, while the Sunday row reflects 2010 to 2026.
- **No daily range from 2010-08-04:** daily bars from 2010-08-04 carry no `High` or `Low` fields. Rules or spread estimators that require a daily range cannot run on them (#933).
- **No false bars recorded:** `open_familyoffice/storage/false_bars.py` lists no false bars for `AUDUSD=X`. It explicitly notes that the sharp drop on 2008-10-10 was real, and FRED's H.10 series backs it up.
- **Splits, dividends, and survivorship:** spot currencies have no splits or dividends, so `Close` equals `Adj Close`. The harness adds carry from the OECD short rates. The pair exists across the full span, so it has no survivorship bias.

**What our copy cannot show, and better sources:**

- **Iron ore prices** (SGX or a price-reporting agency, paid, high): iron ore is a core Australian export. The registry lacks an iron ore series (#2059), so strategies fall back on copper (`HG`).
- **CFTC Commitments of Traders for Australian dollar futures (`6A`)** (CFTC, free, medium): the registry holds COT data for euro futures (`COT-6E`), not for the Australian dollar.
- **Australian CPI and terms of trade** (Australian Bureau of Statistics, free, medium): real exchange rate and purchasing-power-parity rules need Australian price data.
- **FRED H.10 noon buying rate (`DEXUSAL`)** (FRED, free, low): registered in `registry/tickers/DEXUSAL.yaml`, useful as an independent cross-check against Yahoo closes, though not tradable.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py AUDUSD` through 2026-12-25, along with yearly returns and extreme days from the same store. They describe the past and test nothing.

- **Return and risk:** the spot price fell 0.78% a year at an annual volatility of 12.43%, giving a Sharpe ratio over `DTB3` of −0.14 ± 0.22. From 2006-05-16 to 2026-12-25, the close moved from 0.7671 to 0.6526 USD.
- **Largest loss:** 47.96%, from the sample peak of 1.1035 USD on 2011-07-27 to the trough of 0.5743 USD on 2020-03-19. The pair has not recovered that peak and remains more than 40% below it.
- **Shape:** daily returns have skew −0.21 and kurtosis 16.31 (against 3 for a normal distribution). Hill tail exponents are 2.72 ± 0.17 for losses and 2.83 ± 0.17 for gains, both below 3, indicating heavy tails on both sides.
- **Autocorrelation:** against a Bartlett standard error of 0.014, raw daily returns show −0.055 at lag 1, −0.026 at lag 5, and +0.007 at lag 21. Absolute returns show 0.230, 0.249, and 0.189 at lags 1, 5, and 21, reflecting strong volatility clustering.
- **Calendar:** day-of-week means mix two eras because of the 2010 timestamp shift (section 3). Across months, April has the highest mean (+0.056% ± 0.037%) and August the lowest (−0.049% ± 0.032%). As extremes of 12 monthly means, neither is evidence of a calendar effect.
- **Market conditions:** `open_familyoffice/evaluation/conditions.py` classifies days from calmest (condition 1) to most turbulent (condition 4) using `VIXCLS` and `T10Y2Y`. Daily means were +0.005% ± 0.013% in condition 1 (43.2% of days) and −0.001% ± 0.016% in condition 2 (46.7%). Means fell to −0.041% ± 0.099% in condition 3 (1.8%) and −0.015% ± 0.059% in condition 4 (8.3%). Daily volatility doubled from 0.623% in condition 1 to 1.239% in condition 4.
- **Benchmarks:** daily correlation with `SPY` is 0.572 (beta 0.36 ± 0.02), higher than `CADUSD`'s 0.468 ([CADUSD](CADUSD.md)). Correlation is 0.326 with `GLD` (beta 0.22 ± 0.02), 0.153 with `AGG` (beta 0.36 ± 0.11), and 0.165 with `BTC-USD` (beta 0.03 ± 0.00). `EWA` shares a 0.84 monthly correlation with `AUDUSD` ([EWA](EWA.md)).
- **Dependency graph:** the latest build reports no usable edge into `AUDUSD`.

**Regimes and largest moves.** Yearly spot returns fall into five broad stretches:

- **2007 to 2008, pre-crisis rise and crash:** `AUDUSD` rose 10.8% in 2007, then fell 19.3% in 2008. Six of its ten worst daily drops and nine of its ten largest gains fell between September and December 2008. Those moves include −7.47% on 2008-10-24, −7.26% on 2008-10-06, +9.42% on 2008-10-13, and +7.46% on 2008-10-28.
- **2009 to 2012, rebound past parity:** the pair surged 27.3% in 2009 and 13.1% in 2010. It peaked at 1.1035 USD on 2011-07-27, then held near parity in 2011 (−0.2%) and 2012 (+2.5%).
- **2013 to 2015, commodity downturn:** three consecutive annual declines (−14.3%, −8.3%, and −11.0%) erased the post-2009 rally.
- **2016 to 2020, range and pandemic trough:** yearly moves alternated between −9.7% (2018) and +9.8% (2020). The pair touched its sample low of 0.5743 USD on 2020-03-19 before rebounding through year-end.
- **2021 to 2026, lower range:** annual returns ranged from −8.8% (2024) to +7.7% (2025). The sixth-worst day in the sample fell on 2025-04-06 (−5.31%, close 0.5988). Through 2026-12-25, the pair is down 2.6% for 2026.

## 5. What drives it

- **Short-rate differentials and carry.** High-yielding currencies earn a carry premium on average, as Koijen, Moskowitz, Pedersen, and Vrugt document across asset classes ([review](../literature/carry.md)). Menkhoff, Sarno, Schmeling, and Schrimpf show that carry trades suffer sharp drawdowns when global FX volatility jumps ([review](../literature/carry-fx-volatility.md)). With Australia's three-month rate above the US rate in November 2026 (section 1), carry currently favors a long position.
- **Global risk appetite.** `AUDUSD` shows a 0.572 daily correlation with `SPY` and twice the daily volatility during turbulent market conditions (section 4). Ranaldo and Söderlind (2010, #1082) examine safe-haven currency flows during risk-off episodes, when investors sell high-beta currencies like the Australian dollar.
- **Commodity prices and terms of trade.** Australia exports iron ore, coal, natural gas, and base metals. Chen and Rogoff (2003, #2059) study real exchange rates of commodity exporters, including Australia. Chen, Rogoff, and Rossi (2010, #1587) test whether commodity currencies forecast global commodity prices.
- **Momentum and value across currencies.** Menkhoff and co-authors find cross-sectional currency momentum before costs, though developed-market net returns shrink after spreads ([review](../literature/currency-momentum.md)). Asness, Moskowitz, and Pedersen document value and momentum across eight asset classes including currencies ([review](../literature/value-momentum-everywhere.md)), and Moskowitz, Ooi, and Pedersen study 12-month time-series momentum ([review](../literature/time-series-momentum.md)).
- **Intraday order flow and trading sessions.** Breedon and Ranaldo (2013, #1176) report that currencies tend to weaken during local business hours as domestic customers buy foreign currency. Evans and Lyons (2002, #3330) link daily exchange-rate moves to interdealer order flow.
- **Monetary policy announcements and liquidity.** Eichenbaum and Evans (1995, #4265) study how monetary policy shocks move exchange rates, and Lucca and Moench document equity drift ahead of FOMC statements ([review](../literature/pre-fomc-drift.md)). Mancini, Ranaldo, and Wrampelmeyer show that FX liquidity dries up across pairs together during crises ([review](../literature/fx-liquidity.md)).

This report opens no new literature issues because existing reviews in `docs/literature/` and open issues `#1082`, `#1176`, `#1587`, `#2059`, `#3330`, and `#4265` already cover every cited paper.

## 6. What the project knows

Every strategy in `registry/strategies/` that trades or reads `AUDUSD` was **rejected** in `backtests/`. Two multi-strategy portfolios that include one `AUDUSD` strategy reached **candidate** status.

**Single-pair daily strategies on `AUDUSD`:**

- `aud-calm-filter` held `AUDUSD` when VIX sat below its one-year median, else bills. It scored Sharpe −0.15 against `AUDUSD`'s +0.08 (rejected).
- `aud-copper-trend` held `AUDUSD` when front-month copper rose over 63 days, else bills. It reached Sharpe +0.25 against `AUDUSD`'s +0.08 and 31% max drawdown against 39%, but failed trial and excess-return checks (rejected).
- `aud-copper-own-trend` required both copper and `AUDUSD` to rise over 63 days. It scored Sharpe +0.04 (rejected).

**Sydney-hours hourly family (`AUDUSD` alone or with `NZDUSD`):**

- `aud-nzd-sydney-hours-short` shorted `AUDUSD` and `NZDUSD` during Sydney hours (09:00 to 17:00). Gross moves were positive, but round-trip costs overwhelmed them (Sharpe −0.76, rejected).
- Four revisions tried filtering sessions or extending the hold: `aud-nzd-sydney-hours-fade` (Sharpe −2.77), `aud-nzd-sydney-hours-follow` (Sharpe −0.77), `aud-nzd-sydney-monday-short` (Sharpe −2.18), and `aud-sydney-to-london-short` (Sharpe −0.83). The harness rejected all four.
- `aud-nzd-sydney-session-votes` replaced daily round trips with a four-week majority vote of Sydney sessions. It cut turnover but still lost money (Sharpe −0.18, rejected).

**Cross-asset and G10 multi-currency strategies:**

- **Commodity-currency signal:** `commodity-currencies-lead-commodities` used a basket including `AUDUSD` to time commodity funds (Sharpe +0.01, rejected).
- **Carry and dollar funding:** `g10-fx-carry`, `g10-fx-carry-high-vix`, `fx-carry-calm-dollar`, `fx-carry-change`, `fx-carry-dollar-vol-rising`, `fx-carry-lending-standards`, `fx-carry-to-volatility`, `fx-dollar-carry`, `fx-dollar-carry-seven`, `fx-dollar-funding`, `fx-dollar-funding-band`, `fx-dollar-industrial-production`, `fx-dollar-industrial-production-trend`, and `fx-dollar-money-growth` were all rejected.
- **Trend, momentum, and value:** `fx-majors-tsmom`, `fx-majors-tsmom-band`, `fx-majors-tsmom-carry-agree`, `fx-majors-tsmom-confirmed`, `fx-dollar-index-trend-band`, `time-series-momentum-fx-long-short`, `time-series-momentum-long-capped-fx`, `time-series-momentum-long-capped-fx-both`, `time-series-momentum-long-capped-fx-excess`, `g10-fx-momentum-3m`, `fx-g10-momentum-1m-sort`, `fx-g10-value-band`, `fx-g10-value-carry-agree`, `fx-g10-value-expected-return`, `fx-g10-value-momentum`, `fx-g10-value-sort`, and `fx-g10-value-turn` were all rejected.
- **Risk, liquidity, calendar, and reversal:** `fx-betting-against-beta`, `fx-illiquid-minus-liquid`, `fx-liquidity-spread-stock-uptrend`, `fx-negative-skew-side`, `fx-negative-skew-sort`, `fx-majors-weekly-reversal`, `fx-weekend-gap-reversal`, `fx-month-end-equity-hedge`, `fx-month-end-hedge-reversal`, `fomc-week-dollar-short`, and `fomc-week-carry-dollar-short` were all rejected.

**Portfolios containing an `AUDUSD` strategy:**

- **Rejected:** `fx-carry-value-momentum`, `fx-daily-risk-regime-invvol` (Sharpe −0.21), `fx-hourly-event-clock-invvol` (Sharpe −1.48), and `fx-monthly-five-rules-invvol`.
- **Candidate:** `fx-weekly-positive-rules-gold-value-invvol` (includes `fx-illiquid-minus-liquid`) and `sports-weekly-afl-credit-dollar-hrp` (includes `fx-dollar-funding-band`).

**Earlier draws.** `draw-1226213028` is the first research draw on `AUDUSD`. Nine earlier FX explore draws touched `AUDUSD`, starting with `draw-1202104519` and `draw-1202125039`. Daily filters and multi-currency sorts failed to clear costs and trial penalties. Intraday session rules paid more in spreads than the gross pattern delivered.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-25, `AUDUSD` fell 6.05%, from 0.6946 to 0.6526. It reached its quarter high of 0.7058 on 2026-10-28 and its quarter low of 0.6392 on 2026-12-16. Four scheduled central-bank decisions shaped the quarter's policy backdrop:

- **2026-10-28, FOMC held rates:** the FOMC released its statement at 14:00 EDT (18:00 UTC), during the trading day. It held the federal funds target range at 3.75% to 4.00% (Federal Reserve statement, 2026-10-28). On the 2026-10-28 bar, `AUDUSD` rose 0.39% (+0.52% less `DXY`) to its quarter high.
- **2026-11-03, RBA hiked 25 basis points:** the RBA Monetary Policy Board announced at 14:30 AEDT (03:30 UTC), during the trading day. It raised the cash rate target by 25 basis points to 4.85%, citing elevated, broadly based inflation (RBA Media Release 2026-30, 2026-11-03). On 2026-11-03, `AUDUSD` fell 0.45% (−0.57% less `DXY`), then rebounded +0.52% (+0.87% less `DXY`) on 2026-11-04.
- **2026-12-08, RBA held at 4.85%:** the RBA announced at 14:30 AEDT (03:30 UTC), during the trading day. It left the cash rate target unchanged at 4.85% (RBA Media Release 2026-33, 2026-12-08). On 2026-12-08, `AUDUSD` finished nearly flat at −0.05% (−0.14% less `DXY`).
- **2026-12-09, FOMC hiked 25 basis points:** the FOMC released its statement at 14:00 EST (19:00 UTC), during the trading day. It voted 12–0 to raise the federal funds target range by 25 basis points to 4.00% to 4.25% (Federal Reserve statement, 2026-12-09). On 2026-12-09, `AUDUSD` rose 0.36% (+0.45% less `DXY`). On 2026-12-10, it dropped 1.64% (−2.61% less `DXY`), the largest daily loss of the quarter.
- **Short-rate gap:** from August to November 2026, Australia's OECD three-month rate rose from 4.51% to 4.93%. Over the same span, the US rate rose from 3.82% to 4.19% (November values known from 2026-12-16). The carry advantage for a long `AUDUSD` position widened slightly from 0.69 to 0.74 percentage points.
- **Other large daily moves:** `AUDUSD` fell 1.05% (−1.08% less `DXY`) on 2026-11-05 and 1.07% (−1.46% less `DXY`) on 2026-12-14, and gained 0.84% (+1.38% less `DXY`) on 2026-12-17. This report read no external source for those three sessions.

Session returns above come from `uv run python scripts/ticker_news.py AUDUSD --benchmark DXY --event 2026-10-28 --event 2026-11-03 --event 2026-11-04 --event 2026-11-05 --event 2026-12-08 --event 2026-12-09 --event 2026-12-10 --event 2026-12-14 --event 2026-12-17`. **Sentiment:** not applicable. `gdelt` has no series for `AUDUSD`, because it matches company names only.

### Ahead

Scheduled events from 2026-12-26 through the end of 2027Q1 (2027-03-31):

- **FOMC statements:** 2027-01-27 and 2027-03-17 (`macro-calendar`, `fomc.statement`).
- **RBA Monetary Policy Board decisions:** 2027-02-09 (with the quarterly Statement on Monetary Policy) and 2027-03-23, each at 14:30 AEDT (RBA 2027 calendar). In `macro-calendar`, each year's scheduled RBA dates become known on 1 January of that year.
- **OECD short rates:** monthly updates for December 2026 through February 2027 adjust the carry rate applied to held positions.
- **Report renewal:** this report goes stale after 2026Q4, when a later research draw will renew it.

## 8. Ideas

These are hypotheses to test, not edges. Each reflects the history up to `data_through` and must count as a trial in its family with an out-of-sample split at `data_through`.

- **Post-RBA rate-surprise drift on hourly bars.** Read `dukascopy` hourly bars and `macro-calendar` `rba.decision`. Hold `AUDUSD` for 24 to 72 hours after a scheduled RBA decision in the direction of the first hour's post-release move, and bills otherwise. Source: Eichenbaum and Evans (1995, #4265) and `macro-calendar`. Refuted if net Sharpe after Dukascopy spreads fails to beat bills or fails the permutation test against random entry hours from `data_through` onward. `data_through: 2026-12-25`.
- **Single-pair carry-direction filter.** Hold `AUDUSD` long when `IR3TIB01AUM156N` exceeds `IR3TIB01USM156N` and its three-month change is non-negative, else hold bills. Unlike the rejected multi-currency sorts (`fx-carry-change`), this tests whether carry sign plus direction avoids prolonged negative-carry drawdowns on one pair with minimal turnover. Source: [Carry](../literature/carry.md) and `fx-carry-change`. Refuted if net Sharpe after carry and costs does not beat buying and holding `AUDUSD` over the full sample and from `data_through` onward. `data_through: 2026-12-25`.
- **Volatility-scaled `AUDUSD` over multi-week holds.** Scale `AUDUSD` exposure inversely to trailing 20-day realized volatility (capped at 1.0) so exposure drops automatically during condition-4 turbulence. Rebalance only when target weight shifts by more than 15 percentage points, avoiding binary VIX switching (`aud-calm-filter`). Source: [Carry Trades and Global Foreign Exchange Volatility](../literature/carry-fx-volatility.md) and section 4's volatility clustering. Refuted if net Sharpe fails to beat buying and holding `AUDUSD` after spreads and carry, or fails the deflated Sharpe check in the `aud-calm-filter` family. `data_through: 2026-12-25`.
- **Metal-basket confirmation with iron ore.** Once the registry adds an iron-ore series (#2059), pair it with copper (`HG`) and hold `AUDUSD` long when both metals trend up over 63 days, else bills. Source: Chen and Rogoff (2003, #2059) and `aud-copper-trend`. Refuted if adding iron ore fails to raise net Sharpe above `aud-copper-trend` or fails the deflated Sharpe check in the `aud-calm-filter` family from `data_through` onward. `data_through: 2026-12-25`.
