# Long EUR/USD around scheduled FOMC announcements

Draw `draw-1202060203`: an explore draw for an hourly strategy in the fx market. This thesis is committed before any test.

## In brief

- **Claim:** The dollar weakens around FOMC statements, so holding EURUSD then beats bills after costs.
- **Rule:** Hold EURUSD long from 24 hours before each scheduled FOMC statement to 3 hours after it, else bills.
- **Result:** Sharpe -1.11 and +2.5% a year, against bills' +4.4% a year, from 2024 to 2026, with a drawdown of 2%, under decision rule version 6 (#1562); rejected.

## The claim

Hold `EURUSD` long (long euro, short US dollar) from 24 hours before each scheduled Federal Open Market Committee (FOMC) policy statement through 3 hours after the statement (`17:00` New York FX close on FOMC day), and hold three-month US Treasury bills at all other hours.

Following Mueller, Tahbaz-Salehi and Vedolin (2017), short-USD / long-foreign-currency positions earn a monetary-policy uncertainty risk premium around scheduled FOMC announcements. Restricting exposure to the eight scheduled FOMC windows per year keeps trading frequency tiny (~8 round trips a year, avoiding the 1,500-fill cost blow-up of `eurusd-us-hours`), aiming to earn positive net excess return above three-month Treasury bills (`benchmark: cash`) after IBKR costs, FX carry, and UK tax, with trading costs inside Carver's one-third limit.

## The mechanism

Mueller, Tahbaz-Salehi and Vedolin (2017) show that going short the US dollar and long major foreign currencies (including the euro) around scheduled FOMC announcements earns disproportionately large excess returns compared with non-announcement days. Their equilibrium model attributes this premium to financially constrained global intermediaries who absorb US dollar liquidity and currency demand while bearing heightened monetary-policy uncertainty ahead of the Federal Reserve's decision. As uncertainty resolves into and through the announcement, investors who hold foreign currency against the dollar collect compensation for that risk.

Entering 24 hours before the `14:00` New York statement (matching Lucca & Moench 2015's pre-FOMC window) and holding through `17:00` New York time (`post_hours: 3`, the standard New York FX close) captures both the pre-announcement uncertainty build-up and the announcement resolution in a single trade per meeting. Because the position is long `EURUSD` (no short leg required to short the US dollar), UK tax applies cleanly, and trading only eight times per year prevents hourly FX spread estimates from dominating returns.

Two caveats make this an honest out-of-sample test: (1) Yahoo Finance provides only ~2–3 years of hourly FX bars (~22–23 FOMC meetings), limiting statistical power for `StepM`, and (2) Mueller et al. (2017) note that FOMC short-USD returns are strongest for high-interest-rate currencies and during monetary easing, whereas US short rates exceeded Eurozone short rates during `2024–2026` (negative EUR–USD carry).

## The sources

- Mueller, P., Tahbaz-Salehi, A., & Vedolin, A. (2017). Exchange rates and monetary policy uncertainty. *Journal of Finance*, 72(3), 1213–1252 (<https://doi.org/10.1111/jofi.12499>). Only its citation, abstract, and summary findings were read here; a literature issue will be opened for a full review.
- Lucca, D. O., & Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance*, 70(1), 329–371. Reviewed in `docs/literature/pre-fomc-drift.md` (motivates the 24-hour pre-statement window).
- `eurusd-us-hours` and `fomc-window-tlt` / `fomc-pre-window-tlt` (this registry): establish the hourly `EURUSD` spread constraint (#1175) and the `macro-calendar/fomc.statement` event window.
- Parameters (`pre_hours: 24`, `post_hours: 3`) are fixed before testing from the 24-hour pre-FOMC window and the 3-hour gap between the `14:00` ET FOMC release and the `17:00` ET FX close, with no tuning.

## The exact rule

- Ticker: `EURUSD` (`EURUSD=X`, Yahoo Finance hourly bars).
- Dataset: `macro-calendar` / `fomc.statement` (scheduled FOMC policy statement timestamps, zero backfill delay).
- Horizon: `hourly`.
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).
- Parameters: `pre_hours: 24`, `post_hours: 3`.
- Signal (`score`): `price` (long `EURUSD` whenever the FOMC window holds).
- Condition (`when`): `before(macro-calendar, fomc.statement, pre_hours) or after(macro-calendar, fomc.statement, post_hours)`.
- Sizing: `weights: equal`, `side: long` (+100% `EURUSD` forward exposure inside the `[−24h, +3h]` FOMC window, earning spot return plus EUR–USD short-rate carry alongside `DTB3`; idle in three-month Treasury bills outside the window).

## The result expected, and what refutes it

Expected: a positive mean gross `EURUSD` return across the ~22–23 scheduled FOMC windows in `2024–2026`, very low total trading costs (well below 1% of capital and inside Carver's one-third trading-speed limit), and positive net excess return after costs and UK tax over the `cash` benchmark, passing `DSR` (0.95).

Refuted if mean excess return over `cash` after costs and UK tax is at or below zero, if `DSR` fails 0.95, if trading costs exceed Carver's one-third limit, or if gross `EURUSD` returns across the FOMC `[−24h, +3h]` windows are zero or negative (showing that the short-USD FOMC announcement premium did not hold for `EURUSD` in `2024–2026`).

## The result

**Note, 2026-12-02 (#1189): the verdict is now candidate.** The run below charged each `EURUSD` fill IBKR's stock fee of USD 0.005 a unit, about 46 bp of its value. A currency pair now pays IBKR's spot FX fee (`ibkr-fx`: 0.20 basis point of the value, at least USD 2.00 an order). The rerun (`backtests/fomc-eurusd-dollar-short.json`) costs 1.5% of capital, not 19.1%. Its net return is +2.5% a year (Sharpe ratio 1.53, drawdown −1.6%), and its DSR is 0.989 over 1 trial, which passes 0.95. Trading speed passes too: costs take 17% of the Sharpe ratio before costs. The net return is mostly the bill rate on the 96.6% of capital left idle. StepM and the excess over `cash` still fail (−0.000003 a period), so it doesn't reach paper trade. The thesis stays refuted: the gross `EURUSD` return over the FOMC windows below is negative, whatever the fee. The tables below are from the run before the fix.

The test: `scripts/backtest.py fomc-eurusd-dollar-short`, on Yahoo Finance hourly `EURUSD=X` bars and scheduled `macro-calendar/fomc.statement` releases from 2024-02-15 to 2026-12-02 (17,246 hourly periods, 23 scheduled FOMC meetings). Idle cash earns FRED's three-month bill rate (`DTB3`), `EURUSD` positions earn FRED EUR–USD short-rate carry (#1081), fills pay IBKR costs, and the benchmark is `cash` (`DTB3`). The returns are before UK tax.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/fomc-eurusd-dollar-short.json`) has a DSR of 0.025, against 0.989 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.

**Verdict label: rejected.** Look-ahead oracle, position (3.44% mean gross exposure / time in market), FX carry, and UK tax passed. **Deflated Sharpe ratio** (**DSR 0.001** against 0.95, over 1 trial), **StepM** (does not reject zero alpha at a 10% family-wise error rate), **excess after costs and tax** (−0.000014 a period vs `cash`), **competitor** (`cash`, −0.000014 a period), and **trading speed** (costs took **251%** of gross Sharpe, well over Carver's one-third limit) all failed.

| Metric | Strategy, net | Cash benchmark (`DTB3`) |
| --- | --- | --- |
| Total | −10.9% | +12.8% |
| A year | −4.1% | +4.4% |
| Volatility | 2.4% | 0.2% |
| Sharpe ratio | −1.71 | +24.48 |
| Max drawdown | −12.3% | 0.0% |

Mean gross exposure was 3.4%, turnover was 0.3% an hour, capital efficiency was −244.2%, and total costs summed to **19.1%** of capital.

**The signal before costs (23 scheduled FOMC windows, 2024–2026).** Separating the 23 FOMC windows inside the hourly sample into the pre-statement leg (`[−24h, 0h)`) and announcement/post-statement leg (`[0h, +3h]`) shows that **the thesis failed even before trading costs**:

| Window (before costs, spot `EURUSD`) | Meetings | Mean (bps/meeting) | Cumulative sum | Win rate | `t`-stat |
| --- | --- | --- | --- | --- | --- |
| Pre-statement `[−24h, 0h)` | 23 | −13.01 | −2.99% | 39.1% | −1.21 |
| Post-statement `[0h, +3h]` | 23 | −4.16 | −0.96% | 43.5% | −1.44 |
| Full window `[−24h, +3h]` | 23 | −17.13 | −3.94% | 39.1% | −1.40 |

- Rather than weakening around FOMC statements, the US dollar strengthened in 14 of 23 meetings (60.9%), with both the pre-statement leg (−13.01 bps/meeting) and the post-statement leg (−4.16 bps/meeting) negative. After rising during four early-2024 meetings (`Mar–Jul 2024`: +0.55%, +0.33%, +0.63%, +0.15%), `EURUSD` sold off sharply across hawkish-surprise meetings (`Dec 2024` −1.31%, `Jul 2025` −1.23%, `Jun 2026` −0.93%, `Sep 2026` −0.70%).
- **Hourly FX spread overestimation (#1175):** Although the strategy traded only 23 round trips (~46 fills), the harness's range-based FX spread estimator charged roughly 40–50 bps per one-way fill (~83 bps/round trip = 19.1% total costs), far above institutional interbank `EURUSD` spreads (<1 bp). Just as in `eurusd-us-hours`, however, the **negative gross return (−3.94% cumulative, −17.13 bps/meeting)** refutes the thesis regardless of the cost model.

**The thesis did not hold.** Every refutation condition triggered: mean excess return over `cash` was negative (−0.000014/period), DSR failed (0.001 vs 0.95), costs exceeded Carver's limit, and gross `EURUSD` returns were negative across both the pre-announcement and post-announcement FOMC legs in `2024–2026`. This is consistent with Mueller, Tahbaz-Salehi and Vedolin (2017)'s cross-sectional caveat that short-USD FOMC premia accrue primarily to higher-yielding currencies during easing cycles rather than negative-carry `EURUSD` during a higher-for-longer Federal Reserve regime.

## What it did without

- **High-carry currency cross-section and a longer sample.** Mueller, Tahbaz-Salehi and Vedolin (2017) test a basket of G10 currencies (sorted by interest-rate differential against USD) across decades of daily/intraday data; Yahoo Finance keeps only ~2.8 years of hourly FX bars (23 meetings), and the registry has hourly Yahoo pairs only for `EURUSD` and `USDJPY` (both negative-carry against USD in `2024–2026`).
- **Quoted interbank FX spreads.** Tracked in #1175; the range-based hourly estimator charged ~40–50 bps per fill on `EURUSD`.
- **Full review of Mueller, Tahbaz-Salehi and Vedolin (2017).** Opened as #1234.

## Literature issues opened

- #1234: Mueller, Tahbaz-Salehi & Vedolin (2017), *Journal of Finance* 72(3), 1213–1252.

## Rerun on Dukascopy's history from 2003 (2026-12-18, #3287)

The pairs now read Dukascopy's hourly mid bars (`dukascopy`), not Yahoo's. The test spans 2003-05-04 to 2026-12-18, 147,541 hourly periods. Yahoo's history started on 2024-02-15.

| | Yahoo, from 2024 | Dukascopy, from 2003 |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.6% | +1.4% |
| Sharpe ratio, net | -1.10 | -0.24 |
| Maximum drawdown | -1.6% | -9.1% |
| Costs, of capital | 1.5% | 23.9% |
| Deflated Sharpe ratio | 0.02 | 0.03 |

The longer test agrees with the short one: the rule does not beat bills after costs over 23 years.

## Rerun at the quoted spread (2026-12-20, #3296)

A fill on these pairs now pays the bar's own quoted spread, or the registry's minimum when that is wider (`open_familyoffice/costs/quotes.py`). Before, a fill before 2024 paid an estimate from the bars' ranges, which is mostly volatility. Both runs use the same bars, 2003-05-04 to 2026-12-18, 147,541 hourly periods.

| | Estimated spread before 2024 | Quoted spread |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.4% | +1.6% |
| Sharpe ratio, net | -0.24 | -0.15 |
| Maximum drawdown | -9.1% | -8.2% |
| Costs, of capital | 23.9% | 20.6% |
| Deflated Sharpe ratio | 0.03 | 0.07 |

The costs are lower at the quoted spread, but the verdict does not change. So the high estimate was not the cause of the rejection.

## Rerun with uncapped fills (2026-12-23, #3910)

The harness cut each fill on a Dukascopy bar to 10% of the bank's own volume, read as units of the currency. So a position was built in slices over many hours, and each slice paid the minimum commission. A bank's own volume isn't the market's, so it no longer caps a fill (`open_familyoffice/costs/quotes.py`). Both runs use the same bars and the same rule.

| | Capped fills | Uncapped fills |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.6% | +2.3% |
| Sharpe ratio, net | -0.15 | 0.24 |
| Maximum drawdown | -8.2% | -5.5% |
| Costs, of capital | 20.6% | 13.9% |
| Mean gross exposure | 2.1% | 3.5% |
| Deflated Sharpe ratio | 0.07 | 0.63 |

The verdict does not change.
