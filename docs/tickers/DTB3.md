---
ticker: DTB3
written: 2026-12-14T22:40:00Z
quarter: 2026Q4
data_through: 2026-12-10
driver: "agy/gemini-4-neon-high"
summary: >-
  The secondary-market discount rate on three-month US Treasury bills, published on the
  Fed's H.15 release and read from FRED. Nobody can trade it directly, though the harness
  uses it as the risk-free rate for every backtest and our copy holds every business day
  from 1954. Rules that read it as a bond, commodity, trend or prediction-market signal were
  rejected, while term-spread equity timing rules are candidates that still trail holding
  SPY.
sources:
  - "Registry dataset fred, series DTB3 (18,227 daily values, 1954-01-04 to 2026-12-10, with ALFRED's vintages from 2005-06-29)"
  - "Registry dataset macro-calendar, series fomc.statement, release.10 and release.50"
  - registry/tickers/DTB3.yaml
  - registry/datasets/fred.yaml
  - registry/datasets/macro-calendar.yaml
  - registry/graphs/suggested-edges.json
  - open_familyoffice/costs/cash.py
  - open_familyoffice/store/vintages.py
  - open_familyoffice/evaluation/conditions.py
  - "backtests/*.json and backtests/portfolios/*.json for the units in section 6"
  - "scripts/ticker_profile.py DTB3 and scripts/ticker_news.py DTB3, run on 2026-12-14"
  - docs/tickers/DGS10.md
  - docs/tickers/KALSHI-FED.md
  - docs/literature/fred-api-point-in-time.md
  - docs/literature/do-stocks-outperform-treasury-bills.md
  - docs/literature/welch-goyal-equity-premium.md
  - docs/literature/carry.md
  - docs/literature/bond-risk-premia.md
  - docs/literature/time-series-momentum.md
  - docs/literature/pre-fomc-drift.md
  - docs/literature/expected-returns-ilmanen.md
---

## 1. What it is

`DTB3` is the three-month US Treasury bill secondary market rate, quoted in percent a year on a bank-discount basis (`registry/tickers/DTB3.yaml`, `open_familyoffice/costs/cash.py`). FRED, Federal Reserve Bank of St. Louis, serves the series in the registry. It republishes daily US Treasury interest rates from the Federal Reserve Board's H.15 release (`DGS10.md`, `registry/datasets/fred.yaml`). Because it is a rate rather than an asset (`tradable: false`), nobody can trade it directly. It has no venue fee, spread or tax schedule of its own. The registry holds no tradable US Treasury bill ETF yet. Its registered US Treasury instruments are longer maturities (`IEF`, `TLT`, `AGG`, `ZN` and `ZB`).

**Measurement and role in the harness.** `open_familyoffice/costs/cash.py` uses `DTB3` as the project's risk-free rate (`RISK_FREE`). It uses a 360-day year (`BASIS = 360`) to match the discount-basis quote. Over `d` calendar days, idle cash in each backtest accrues `rate / 100 * d / 360` at the latest `DTB3` value public at the period's start. The harness computes excess Sharpe ratios over those bill returns (#461). Borrowed cash above 1x gross exposure pays `DTB3` plus the venue's margin spread (#554).

**Seasonal adjustment and release calendar.** The series is daily on US business days and is not seasonally adjusted. As `DGS10.md` records for H.15, the Federal Reserve Board posts daily rates on business days at 4:15 p.m. Eastern Time, skipping federal holidays. FRED then republishes them. In our store since 2010, Monday-through-Thursday values carry a median release lag of two calendar days, and Friday values carry four days (section 3).

**Revisions.** H.15 interest rates on FRED are subject to revision (`DGS10.md`). Revisions in our copy of `DTB3` are rare and small. Thirty-six dates in 72 years hold a second vintage, and none falls after January 2005 (section 3).

## 2. Who runs it

Not applicable. The series is untradable. The Board of Governors of the Federal Reserve System publishes the H.15 selected interest rates release (`DGS10.md`). FRED, Federal Reserve Bank of St. Louis, republishes `DTB3` (`registry/tickers/DTB3.yaml`, `registry/datasets/fred.yaml`).

## 3. The data

The one registered source is `fred`, symbol `DTB3`: 18,227 daily values (18,263 stored records including revisions) from 1954-01-04 to 2026-12-10. The fetcher queries ALFRED for every vintage and marks each value known from the day after its vintage date (`registry/datasets/fred.yaml`, `../literature/fred-api-point-in-time.md`).

- **Point in time before mid-2005.** ALFRED's first vintage of `DTB3` in our store is 2005-06-29, holding 12,858 observations back to 1954-01-04. Because `DTB3` comes from `fred`, `open_familyoffice/store/vintages.py` (#1102, #1130, #2321) does not hide pre-2005 values. Instead it estimates each earlier release by adding the post-vintage weekday median lag: two days for Monday through Thursday, four days for Friday. That estimate models past release timing rather than recording primary releases. It governs both `cash.known_rates` and every strategy that reads `DTB3`.
- **Release lag.** Across the 4,238 values from 2010-01-01 to 2026-12-10, 2,839 became known two calendar days after their observation date. Another 377 became known after three days, 656 after four, 309 after five, 47 after six, and 7 after seven. Two became known after one day (2015-04-01 and 2015-04-02), and one after eleven days (2011-04-22, known 2011-05-03). Lags of four to seven days reflect weekends and federal holidays. A daily rule reading `DTB3` acts on a rate at least two calendar days old.
- **Revisions.** Thirty-six dates hold two vintages, and all 36 predate 2005-06-29. One is a no-change entry on 1982-12-31 at 7.92%. One rounds a third decimal place on 1997-09-08 from 5.023% to 5.02% on 2005-12-07. The other 34 are 1- to 3-basis-point edits on dates from 2002-01-07 to 2005-01-07 in one 2017-11-14 vintage. The largest edits are −0.03 points on 2002-01-28, 2002-03-11 and 2002-03-25. Our copy holds no revision after 2005-01-07.
- **Gaps.** The numbers block reports zero gaps longer than seven days, with a longest spacing of five calendar days (1971-02-11 to 1971-02-16). Federal holidays have no observation (in 2026Q4 through 2026-12-10: 2026-10-12, 2026-11-11 and 2026-11-26).
- **Discount quote versus realised cash return.** `DTB3` is a bank-discount quote on a 360-day year, not the total return of a rolled bill portfolio. `open_familyoffice/costs/cash.py` accrues `rate / 100 * d / 360` with no price mark-to-market, expense ratio or spread. Eight days in our copy printed negative: six in September–October 2015 (low −0.02% on 2015-10-01) and two in March 2020 (low −0.05% on 2020-03-26). Thirteen days printed 0.00%. Also, trend rules such as `bond-etf-tsmom-12m` approximate 12-month bill returns by a 252-day rate average rather than a compounded cash index.
- **Related registered series.** The registry also holds `FEDFUNDS`, `T3MFF` (three-month Treasury minus fed funds), and `T10Y3M` (ten-year minus three-month yield). It also holds `DGS1` through `DGS10` and `IR3TIB01USM156N` (OECD monthly US three-month interbank rate).

**What our copy cannot show, and better sources:**

- **Tradable US Treasury bill ETF** (such as `BIL` or `SGOV`, Yahoo Finance or Alpha Vantage, free, medium): adds realised total returns, fund expenses and spreads. It would audit the frictionless bill accrual in `open_familyoffice/costs/cash.py`.
- **30-day federal funds futures** (CME Group, paid, high): prices single-meeting FOMC expectations rather than a three-month rate mixing multiple meetings and bill supply (`kalshi-fed-bill-lead` notes this).
- **13-week Treasury bill auction results** (`macro-calendar` `auction.bill-13w` and `result.bill-13w`, US Treasury Fiscal Data and TreasuryDirect, free, medium): `registry/datasets/macro-calendar.yaml` defines these series, though our local cache holds zero bars for `bill-13w`. Populating them would separate primary-auction supply shocks from secondary-market moves.
- **Federal Reserve policy or discount rate** (FRED `DFEDTARU`, `DFEDTARL` or `DPCREDIT`, free, medium): lets monetary-cycle rules test Jensen, Mercer and Johnson (1996) directly. It removes the need to proxy policy turns with `DTB3` (`agg-easing-cycle` and `commodity-futures-bill-yield-cycle` note this gap).

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py DTB3` through 2026-12-10. They describe the history and test nothing. Changes are in percentage points of the discount rate from one business day to the next.

- **History:** 18,227 daily bars and 18,226 changes from 1954-01-04 to 2026-12-10, median spacing 1.0 day. There are zero gaps over seven days, and the longest spacing is five days (1971-02-11 to 1971-02-16).
- **Changes:** the mean daily change is +0.0002 percentage points, with a period standard deviation of 0.0836 points (about 8.4 basis points, untradable series).
- **Largest fall:** 17.1900 percentage points, from the high of 17.14% on 1980-12-11 to the low of −0.05% on 2020-03-26, unrecovered. For an interest-rate series, this "loss" measures a secular fall in short rates rather than a capital loss on bills.
- **Shape:** skew is +0.18 and kurtosis is 39.42 against 3 for a normal distribution. Both tails are very heavy and nearly symmetric, with Hill tail exponents of 1.80 ± 0.06 (lower) and 1.82 ± 0.06 (upper). That is much heavier than `DGS10`'s kurtosis of 12.08 and Hill exponents near 2.8.
- **Autocorrelation:** raw daily changes correlate at +0.141 (lag 1), +0.056 (lag 5) and +0.028 (lag 21), with Bartlett IID standard error 0.007. Absolute changes correlate at +0.428 (lag 1), +0.431 (lag 5) and +0.368 (lag 21). Both turbulent and near-zero rate regimes persist for weeks.
- **Day of week and month:** Monday (+0.012 ± 0.002) and Tuesday (+0.009 ± 0.001) have positive mean changes. Wednesday (−0.005 ± 0.001), Thursday (−0.010 ± 0.001) and Friday (−0.004 ± 0.001) have negative mean changes. Monthly means run from −0.005 ± 0.002 in September to +0.004 ± 0.002 in August. These are 17 descriptive slices on one history, not a hypothesis test.
- **Market conditions:** conditions come from `VIXCLS` and `T10Y2Y` (`open_familyoffice/evaluation/conditions.py`), covering 8,993 overlapping days since 1990. Condition 1 (32.2% of days, calmest) has mean +0.001 ± 0.000 and standard deviation 0.025. Volatility rises to 0.053 in condition 2 (33.0%, mean +0.001 ± 0.001) and 0.065 in condition 3 (12.9%, mean −0.004 ± 0.002). Condition 4 (21.9%) has mean −0.003 ± 0.001 and standard deviation 0.034. On average, short bill rates fell during stressed conditions 3 and 4.
- **Benchmarks:** daily `DTB3` changes correlate weakly with `SPY` (+0.088, n = 8,457, Newey–West beta +0.33 ± 0.09). They correlate negatively with `AGG` (−0.104, n = 5,792, beta −1.40 ± 0.62) and `GLD` (−0.058, n = 5,508, beta −0.22 ± 0.13). Correlation with `BTC-USD` is −0.014 (n = 2,848, beta −0.01 ± 0.02). Because `DTB3` tracks three-month policy expectations, its same-day `AGG` correlation is far weaker than `DGS10`'s (−0.756 in `DGS10.md`).
- **Dependency graph:** the latest build reports no usable edge. The 2020-01-01 build (`registry/graphs/suggested-edges.json`) lists one suggested Granger edge from `DTB3` onto `AEP` (American Electric Power). It has lag 1 day, negative sign, and `q = 1.13e-07`, fitted on data through 2019 only.

**Level and volatility by era.** From the store across all 18,227 days, the median level is 4.10%. The 2026-12-10 reading of 4.25% stands above 52.1% of historical days. Daily change standard deviation was 0.0734 points in 1954–1978 and jumped to 0.1813 in 1979–1987. It then fell to 0.0505 in 1988–2007, 0.0417 in 2008–2019, and 0.0344 in 2020–2026.

**Regimes behind the chart.** This unattended run read no external historical accounts. The milestones below give dates and levels from the store and repo files without asserting unverified causes.

- **1954 to 1982, the climb and extreme daily swings.** Starting at 1.33% on 1954-01-04, `DTB3` peaked at 17.14% on 1980-12-11. All ten largest daily rises fell between October 1979 and February 1982, led by +1.34 points on 1981-05-04 (14.67% to 16.01%). Seven of the ten largest daily falls came in the same span, led by −1.27 points on 1980-12-19 (16.20% to 14.93%).
- **1982 to 2008, lower cycles and the September 2008 shock.** Short rates stepped lower across successive cycles. The largest daily fall since 1987 was −0.81 points on 2008-09-17 (0.84% to 0.03%). Two sessions later came the largest post-1987 rise, +0.74 points on 2008-09-19 (0.23% to 0.97%).
- **2009 to 2021, near-zero rates and negative prints.** The rate stayed near zero through most of 2009–2015 and 2020–2021. It dipped negative on six days in September–October 2015 (low −0.02% on 2015-10-01) and hit −0.05% on 2020-03-26.
- **2022 to 2026, rapid hikes, cuts, and a 2026 turn higher.** From 0.08% on 2022-01-04, `DTB3` climbed to 5.36% on 2023-10-06. It fell through 2024 and 2025 to 3.53% on 2025-12-18 and a 2026 low of 3.52% on 2026-01-07. It then climbed to 4.26% on 2026-12-07 and stood at 4.25% on 2026-12-10. `KALSHI-FED.md` records that the FOMC target upper bound rose from 3.75% to 4.00% in September 2026 and 4.25% in December 2026.

## 5. What drives it

Three forces described in the project's files and literature reviews move short Treasury bill yields:

1. **The expected policy rate over the next three months.** A three-month bill spans one to two scheduled FOMC meetings. Its yield tracks expected federal funds rate decisions and the macro releases (payrolls and CPI) that shift them (`kalshi-fed-bill-lead`, `DGS10.md`, `KALSHI-FED.md`). Section 7 tracks `DTB3` across the quarter's releases.
2. **Safe-asset demand during market stress.** Sharp drops (such as −0.81 on 2008-09-17 and −0.05% on 2020-03-26) and negative mean changes in conditions 3 and 4 reflect flights into bills. #1250 tracks Baele, Bekaert, Inghelbrecht and Wei (2020) on flights to safety.
3. **Bill supply, term premia and money-market liquidity.** `kalshi-fed-bill-lead` and `commodity-futures-bill-yield-cycle` note that three-month bill rates also respond to Treasury bill issuance, term premia and debt-ceiling dates rather than policy expectations alone.

**What the reviews in `docs/literature/` say about Treasury bills and short rates:**

- **The hurdle for equities.** `../literature/do-stocks-outperform-treasury-bills.md` reviews Bessembinder (2018) on 25,967 US common stocks (1926–2016). Only 42.6% of stocks beat one-month Treasury bills over their lives, and 4.31% of companies created all net wealth above bills.
- **Equity premium predictors.** `../literature/welch-goyal-equity-premium.md` reviews Welch and Goyal (2008), where the bill rate (`tbl`) and term spread (`tms`) are standard predictors. Most univariate regressions fail to beat the historical mean out of sample, though Campbell and Thompson's sign restrictions improve results.
- **Bond carry and term premia.** `../literature/carry.md` reviews Koijen, Moskowitz, Pedersen and Vrugt (2018), defining 10-year bond carry as the spread over the short rate plus roll-down (gross Sharpe 0.52). `../literature/bond-risk-premia.md` reviews Cochrane and Piazzesi (2005) on countercyclical bond risk premia. `../literature/expected-returns-ilmanen.md` reviews Ilmanen (2011) on the risk-free rate and term premium across asset classes.
- **Excess-return trend signals.** `../literature/time-series-momentum.md` reviews Moskowitz, Ooi and Pedersen (2012), whose 12-month trend signal uses each asset's return in excess of the bill rate.
- **FOMC announcements.** `../literature/pre-fomc-drift.md` reviews Lucca and Moench (2015), who find pre-FOMC drift in stocks but not in Treasuries or money-market futures.
- **Point-in-time FRED data.** `../literature/fred-api-point-in-time.md` documents ALFRED's vintages and release-date conventions.

**Literature still to review.** Each key unreviewed paper already has an open review issue:

- **#1739:** Jensen, Mercer and Johnson (1996), business conditions, monetary policy and expected security returns.
- **#1957:** Jensen, Johnson and Mercer (2000), commodity futures across restrictive and expansive monetary policy.
- **#1908:** Rapach, Strauss and Zhou (2010), combination forecasts of the equity premium.
- **#1333:** Fama and Bliss (1987), forward rates and bond returns.
- **#1332:** Campbell and Shiller (1991), yield spreads and interest rate movements.
- **#2316:** Piazzesi and Swanson (2008), futures prices as risk-adjusted forecasts of monetary policy.
- **#1139:** Brooks, Katz and Lustig (2018), post-FOMC announcement drift in US bond markets.
- **#1084:** Hillenbrand (2025), the Fed and the secular decline in interest rates.

This report opened no new literature issue.

## 6. What the project knows

`DTB3` plays two roles in the project. First, every strategy and portfolio backtest reads `DTB3` through `open_familyoffice/costs/cash.py` to credit idle cash, price margin borrowing and compute excess Sharpe ratios. Second, fourteen strategies read `DTB3` directly as a signal or return hurdle. The figures below come from `backtests/<id>.json` on 2026-12-14, net of costs and UK tax.

| Strategy | Rule using `DTB3` | Span | Net a year | Net Sharpe | Benchmark | Largest loss | Verdict |
| --- | --- | --- | ---: | ---: | --- | ---: | --- |
| `equity-premium-timing` | Quarterly: hold `SPY` when 10y OLS on term spread (`DGS10` − `DTB3`) beats bills | 2003–2026 | +9.3% | +0.60 | `SPY` +0.62 | −39.5% | **candidate** |
| `equity-premium-combination` | Quarterly: hold `SPY` when mean of four forecasts (term spread, `DTB3`, `DGS10`, CPI) beats bills | 2003–2026 | +9.4% | +0.59 | `SPY` +0.62 | −44.6% | **candidate** |
| `equity-premium-timing-sized` | Quarterly: term-spread forecast sized to 12% vol target up to 1.5x | 2003–2026 | +7.9% | +0.52 | `SPY` +0.62 | −49.8% | **candidate** |
| `treasury-curve-carry` | Monthly: hold `IEF` and `TLT` 50/50 while `DGS10` > `DTB3`, else bills | 2002–2026 | +3.7% | +0.26 | `IEF`/`TLT` +0.17 | −34.4% | **rejected** |
| `agg-easing-cycle` | Quarterly: hold `AGG` while `DTB3` is below its value 126 bars earlier, else bills | 2003–2026 | +2.7% | +0.25 | `AGG` +0.16 | −12.9% | **rejected** |
| `bond-etf-tsmom-12m` | Weekly: hold `AGG`, `IEF`, `HYG`, `TLT` whose 252d return beats 252d mean `DTB3` | 2003–2026 | +2.9% | +0.20 | 4-ETF BH +0.23 | −16.5% | **rejected** |
| `time-series-momentum-bonds` | Monthly: long/short four bond ETFs by 252d return less 252d mean `DTB3` | 2003–2026 | +2.4% | +0.14 | 4-ETF BH +0.24 | −12.7% | **rejected** |
| `time-series-momentum-bonds-long-excess` | Monthly: long four bond ETFs when 252d return beats 252d mean `DTB3`, inv-vol capped 25% | 2003–2026 | +2.8% | +0.27 | cash +1.8%/yr | −9.3% | **rejected** |
| `time-series-momentum-bonds-vote` | Monthly: long four bond ETFs when 2 of 3 windows (21/63/252d) beat `DTB3` | 2003–2026 | +3.0% | +0.28 | cash +1.8%/yr | −10.0% | **rejected** |
| `time-series-momentum-bonds-capped` | Monthly: long five bond funds (with `VWEHX`) when 252d return beats `DTB3`, capped 1/3 | 1981–2026 | +5.1% | +0.35 | cash +4.0%/yr | −11.4% | **rejected** |
| `time-series-momentum-equity-excess` | Monthly: long five equity ETFs when 252d return beats 252d mean `DTB3`, capped 25% | 1994–2026 | +7.5% | +0.49 | cash +2.6%/yr | −22.9% | **rejected** |
| `commodity-futures-rising-bill-yield` | Quarterly: hold 8 CME futures while `DTB3` rose > 0.125 points over 63 bars | 2000–2026 | +0.3% | −0.17 | 8-futures +0.27 | −30.7% | **rejected** |
| `commodity-futures-bill-yield-cycle` | Quarterly: hold 8 CME futures while `DTB3` is > 0.25 above 504d low and within 0.25 of 252d high | 2000–2026 | +1.3% | −0.04 | 8-futures +0.27 | −18.6% | **rejected** |
| `kalshi-fed-bill-lead` | Daily: after 28d `DTB3` move >= 0.15, trade far `KALSHI-FED` contracts (30–100d out) | 2021–2026 | +4.1% | +0.23 | cash +3.7%/yr | −1.8% | **rejected** |

What these tests found, and why most failed:

- **Term-spread equity timing is the only candidate family, yet trails `SPY`.** `equity-premium-timing` and its two revisions (`equity-premium-combination` and `equity-premium-timing-sized`) pass as **candidate** on their absolute scores. `equity-premium-timing` also cuts `SPY`'s worst drawdown (−39.5% against −55.4%). Still, none beats `SPY` buy-and-hold on net Sharpe (+0.52 to +0.60 against +0.62).
- **Monetary-cycle filters on bonds and commodities failed.** `agg-easing-cycle` raised `AGG`'s net Sharpe (+0.25 against +0.16) and cut drawdown (−12.9% against −18.9%). Four rate cycles over 2003–2026 left it short of the deflated Sharpe and StepM gates. In commodities (`commodity-futures-restrictive-policy` family), `commodity-futures-rising-bill-yield` misread 2006–2007 pauses as easing and a 2008 rebound as tightening. Revising to a range rule (`commodity-futures-bill-yield-cycle`) cut drawdown from −30.7% to −18.6% yet still posted a negative net Sharpe (−0.04 against +0.27).
- **Yield-curve carry and excess-return trend filters failed.** `treasury-curve-carry` stayed invested in `IEF` and `TLT` on 86% of days and failed significance gates despite a higher Sharpe (+0.26 against +0.17). Every trend rule using `DTB3` as the excess-return hurdle (`bond-etf-tsmom-12m` and five `time-series-momentum` members) received a rejected verdict. `bond-etf-tsmom-12m` also notes under `wanted` that averaging `DTB3` over 252 days only approximates futures excess returns.
- **Cross-market bill lead into Kalshi failed on fills and excess.** `kalshi-fed-bill-lead` filled only 65 of 1,292 orders in thin far-dated `KALSHI-FED` contracts and earned little above idle cash.
- **Portfolios.** Nine registered portfolios hold a strategy that reads `DTB3`. Eight hold `equity-premium-timing`: seven are **candidate** (`cross-asset-daily-invvol-earning-sleeves`, `equities-quarterly-invvol`, `hierarchical-risk-parity`, `hrp-long-trend-four-sleeves`, `inverse-volatility`, `inverse-volatility-four-assets` and `shrunk-min-variance`) and one is **rejected** (`fx-daily-cross-asset-invvol`). One holds `kalshi-fed-bill-lead`: `kalshi-quarterly-far-fed-equal` (**rejected**).

**Earlier draws.** Earlier strategy and portfolio draws tied to units reading `DTB3` are `draw-1202113702` (`treasury-curve-carry`), `draw-1203170900` (`agg-easing-cycle`), `draw-1204001427` (`time-series-momentum-bonds`), `draw-1204060537` (`equity-premium-combination`), `draw-1204142747` (`kalshi-fed-bill-lead`), `draw-1204205322` (`time-series-momentum-equity-excess`), `draw-1208193600` (`commodity-futures-rising-bill-yield`), `draw-1209051627`, `draw-1209203316` (`bond-etf-tsmom-12m`), `draw-1210133341`, `draw-1211232253` (`time-series-momentum-bonds-long-excess`), `draw-1212215502` (`commodity-futures-bill-yield-cycle`), `draw-1213124606` (`time-series-momentum-bonds-vote`) and `draw-1213134042` (`time-series-momentum-bonds-capped`). This draw, `draw-1214223240`, is the first research draw for `DTB3`.

## 7. This quarter

### The quarter's news

From 2026-10-01 to 2026-12-10, our store holds 48 daily observations of `DTB3` (federal holidays 2026-10-12, 2026-11-11 and 2026-11-26 have no bars). `DTB3` ended September at 4.03% (2026-09-30) and opened the quarter at 4.00% on 2026-10-01. It dipped to the quarter's low of 3.99% on 2026-10-30 after the October FOMC hold. From early November it climbed to a 2026 high of 4.26% on 2026-12-07 through 2026-12-09. On 2026-12-10 it stood at 4.25%, 22 basis points above the end of September.

Daily H.15 Treasury rates reflect afternoon market quotes (`DGS10.md`). So 8:30 a.m. macro releases and 2:00 p.m. FOMC statements enter that same session's observation (`registry/datasets/macro-calendar.yaml`). The table pairs every scheduled FOMC, payroll and CPI session in our `macro-calendar` dataset with the quarter's three largest daily moves in `DTB3`.

| Date | Event (session) | `DTB3` level | Daily change |
| --- | --- | ---: | ---: |
| 2026-10-02 | September payrolls (`release.50`, 08:30 ET) | 4.01% | +0.01 |
| 2026-10-14 | September CPI (`release.10`, 08:30 ET) | 4.10% | +0.01 |
| 2026-10-28 | FOMC holds range at 3-3/4 to 4% (`fomc.statement`, 14:00 ET) | 4.01% | −0.04 |
| 2026-11-06 | October payrolls (`release.50`, 08:30 ET) | 4.01% | +0.01 |
| 2026-11-09 | Monday, no scheduled release in our `macro-calendar` data | 4.06% | +0.05 |
| 2026-11-10 | October CPI (`release.10`, 08:30 ET) — quarter's largest daily move | 4.12% | +0.06 |
| 2026-11-23 | Monday, no scheduled release in our `macro-calendar` data | 4.18% | +0.05 |
| 2026-12-04 | November payrolls (`release.50`, 08:30 ET) | 4.23% | +0.01 |
| 2026-12-09 | FOMC raises range to 4 to 4-1/4% (`fomc.statement`, 14:00 ET) | 4.26% | 0.00 |
| 2026-12-10 | November CPI (`release.10`, 08:30 ET) | 4.25% | −0.01 |

- **The Fed.** On 2026-10-28 the FOMC held its target range at 3-3/4 to 4% by 10 votes to 2 (`DGS10.md`, `KALSHI-FED.md`). `DTB3` fell 4 basis points to 4.01% that day and touched 3.99% two sessions later. On 2026-12-09 the FOMC raised the range by 1/4 point to 4 to 4-1/4% (`DGS10.md`, `KALSHI-FED.md`). `DTB3` had already reached 4.26% on 2026-12-07 and stayed flat on the decision day. That matches `KALSHI-FED.md`, where the December hike traded at 98c a week before the meeting.
- **Data releases and busiest moves.** The quarter's largest daily change was +0.06 percentage points on 2026-11-10 (October CPI day), lifting `DTB3` from 4.06% to 4.12%. This unattended run did not read the BLS release text and reports no CPI figure. Two other large rises (+0.05 on 2026-11-09 and +0.05 on 2026-11-23) fell on Mondays with no scheduled release in our `macro-calendar` copy. This report assigns no cause to those two moves.
- **Curve flattening.** Across the quarter to 2026-12-10, `DTB3` rose 22 basis points while `DGS10` fell 36 basis points (`DGS10.md`). The `DGS10` minus `DTB3` spread narrowed from +1.27 points on 2026-10-02 to +0.66 on 2026-12-09 and +0.68 on 2026-12-10.
- **Sentiment:** Not applicable. `gdelt` has no series for `DTB3` (`scripts/ticker_news.py DTB3`).

### Ahead

From 2026-12-10 to the end of 2027Q1 (2027-03-31):

- **Daily releases.** `DTB3` publishes each US business day via the H.15 release and FRED, skipping federal holidays (`DGS10.md`, `registry/datasets/fred.yaml`). This unattended run read no external 2027 Board holiday calendar and lists no closure dates.
- **Scheduled FOMC meetings.** `macro-calendar` `fomc.statement` schedules two decisions in 2027Q1: 2027-01-27 (14:00 ET / 19:00 UTC) and 2027-03-17 (14:00 ET / 18:00 UTC, with Summary of Economic Projections). `KALSHI-FED.md` notes that thin last trades on "above 4.25%" stood at 78c for January and 88c for March on 2026-12-14.
- **Scheduled macro releases.** `DGS10.md` records 2027Q1 BLS release dates for payrolls (2027-01-08, 2027-02-05 and 2027-03-05) and CPI (2027-01-13, 2027-02-11 and 2027-03-10), each at 8:30 a.m. Eastern Time.
- **Rebalances of rules reading `DTB3`.** In early January 2027, `treasury-curve-carry` checks whether `DGS10` exceeds `DTB3` (positive all of 2026Q4 by 0.66 to 1.27 points). The quarterly rules (`equity-premium-timing`, `agg-easing-cycle`, `commodity-futures-bill-yield-cycle`) also rebalance on the values known then. With `DTB3` at 4.25% against its 2026-01-07 low of 3.52%, six-month and cycle-level bill filters currently read a rising short-rate regime.

No notice of a methodology change or benchmark revision appears in the project's files.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the full history to `data_through`, so a test counts as a trial in its family and splits at `data_through`. Fourteen strategies already read `DTB3` and eleven received a rejected verdict, so any new rule adds to that search.

- **Test the suggested graph edge from `DTB3` to `AEP`.** The 2020-01-01 dependency graph (`registry/graphs/suggested-edges.json`) lists a negative lag-1 daily Granger edge from `fred/DTB3` onto `AEP` (`q = 1.13e-07`), a utility stock. Rule: hold `AEP` long for one session after `DTB3` falls by more than one trailing 252-day standard deviation, else bills. Name `graph: all-2020-01-01` and `published: 2020-01-01`, and check the two-day FRED release lag. Source: `registry/graphs/suggested-edges.json` and section 4 here. Refuted if net excess return after costs and tax after 2020-01-01 is at or below zero, or if the deflated Sharpe ratio fails. `data_through: 2026-12-10`.
- **Add Campbell–Thompson sign restrictions to `equity-premium-timing`.** `../literature/welch-goyal-equity-premium.md` reports that zeroing wrong-signed slopes and negative premium forecasts improves out-of-sample forecasts for rate predictors including `tbl` (`DTB3`) and `tms`. Rule: revise `equity-premium-timing` as the fourth trial in its family. Constrain the rolling 40-quarter slope on `DTB3` or `DGS10` − `DTB3` to its theoretical sign and floor negative excess forecasts at zero. Source: `../literature/welch-goyal-equity-premium.md` and `equity-premium-timing`. Refuted if net Sharpe fails to beat both `equity-premium-timing` (+0.60) and `SPY` buy-and-hold (+0.62), or if DSR fails across four trials. `data_through: 2026-12-10`.
- **Filter bond duration by short-rate volatility.** Section 4 shows strong persistence in absolute daily `DTB3` changes (lag-1 autocorrelation 0.428, lag-21 autocorrelation 0.368) and higher `DTB3` volatility in stressed conditions. Rule: each month, scale `IEF` or `AGG` inversely to the trailing 63-day standard deviation of daily `DTB3` changes. Or hold bills when that volatility exceeds its trailing 252-day 75th percentile. Source: section 4 here and `../literature/expected-returns-ilmanen.md`. Refuted if net Sharpe does not beat buy-and-hold `IEF` or `AGG` over the same span, or if DSR fails. `data_through: 2026-12-10`.
- **Audit frictionless `DTB3` cash accrual against a tradable bill ETF.** `open_familyoffice/costs/cash.py` accrues idle cash at `DTB3 / 100 * d / 360` with zero spread or expense ratio. Rule: register a free 1-to-3-month US Treasury bill ETF (such as `BIL` or `SGOV`). Compare annualised cash returns and verdicts of cash-benchmarked rules (`time-series-momentum-bonds-capped`, `kalshi-fed-bill-lead`) under ETF cash versus `DTB3` accrual. Source: `open_familyoffice/costs/cash.py` and section 3 here. Refuted as a material distortion if annualised net returns differ by under 15 basis points a year and no verdict changes. `data_through: 2026-12-10`.
