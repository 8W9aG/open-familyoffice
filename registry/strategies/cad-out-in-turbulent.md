# The Canadian dollar, out in turbulent markets

## In brief

- **Claim:** CADUSD falls in turbulent markets, so holding it only in calm ones beats holding it.
- **Rule:** Each day, hold CADUSD long while the fitted market condition is one of the two calmest, else bills.
- **Result:** Sharpe +0.18 against CADUSD's -0.03 from 2003 to 2026, with a drawdown of 11% against 34%; rejected.

## The claim

`CADUSD` falls against the US dollar in turbulent markets and drifts up in calm ones. So a rule that holds `CADUSD` long in the two calm market conditions and holds bills in the two turbulent ones, with the conditions fitted on the past only, earns a higher Sharpe ratio than holding the pair.

## The mechanism

- **The Canadian dollar is a risk currency.** It moves with US stocks: the correlation of its daily return with `SPY` is 0.47, with a beta of 0.21, and almost zero with `AGG` (`docs/tickers/CADUSD.md`, section 4). When investors sell risk, they sell commodity currencies and buy the US dollar.
- **Carry unwinds in volatile markets.** Menkhoff, Sarno, Schmeling and Schrimpf find that currency carry loses when global FX volatility jumps ([review](../../docs/literature/carry-fx-volatility.md)). The same risk that a high-rate currency carries falls on a risk currency.
- **Volatility persists.** The absolute daily return of `CADUSD` has an autocorrelation of 0.21 at one day and 0.17 at 21 days (report, section 4). So a condition that was turbulent yesterday is likely to stay turbulent, and a rule can act on it.
- **Who loses.** Holders of the pair who keep it through the sell-offs of 2008 and 2020, and who pay the larger daily losses of the turbulent days.

## The sources

- **The main source** is the idea "Out in turbulent conditions" in section 8 of the research report on `CADUSD` (`docs/tickers/CADUSD.md`, `data_through: 2026-12-11`, written 2026-12-12). The report reads the full history up to its `data_through`, so this idea carries hindsight. It counts as a trial in its family, and the spec sets `source` with `sample_end: 2026-12-11`. So the span after the source is about zero.
- **The condition means** in section 4 of the report, in sample: the daily mean was +0.007% ± 0.010% in condition 1 (the calmest, 44% of days) and +0.002% ± 0.009% in condition 2 (47%). It was −0.110% ± 0.065% in condition 3 (95 days) and −0.022% ± 0.040% in condition 4 (452 days). Neither turbulent mean is reliably below zero.
- **The carry-volatility review** gives the channel. It does not test a single pair or these conditions.
- **A related rejected unit:** `aud-calm-filter` held `AUDUSD` while the VIX's 20-day mean was below its 1-year median, and was rejected (Sharpe −0.22 against `AUDUSD`'s +0.08). This rule differs in the pair and in the gate: a fitted model of the VIX and the 10-year less 2-year Treasury spread, not a VIX median.

No literature page gives a sample end or a publication date for this rule, so the split is at the report's `data_through`.

## Why this idea, and not the first one

This draw first wrote a thesis on `CADUSD` on Bank of Canada and FOMC decision days, the first idea in section 8. Its backtest could not run: each pull of `macro-calendar/boc.decision` fails with HTTP 403, and the harness stops when a pull fails. No test of that thesis ran. Issue #2898 holds that thesis and asks for the fetcher's fix. This thesis was written after that, and before any test of it.

## What the dependency graph says

Section 4 of the report says that the latest build has no usable edge into `CADUSD`. The 2020-01-01 build that this draw suggests has edges into `JPYUSD` and `CHFUSD` only. So the thesis uses no edge.

## The rule

- **Ticker:** `CADUSD`, at the daily horizon.
- **When:** hold the pair long while `regime(markov)` is below 2, that is in condition 0 or 1, the two calmest. In condition 2 or 3, hold bills. `regime(markov)` is the hidden Markov model of `open_familyoffice/evaluation/conditions.py` on FRED's `VIXCLS` and `T10Y2Y`, fitted on an expanding window, with each bar's condition from the forward filter only.
- **Sizing:** the whole book in the one pair. A held pair earns its carry, the Canadian three-month rate less the US one (#1081).
- **Benchmark:** `CADUSD` bought and held.
- **Parameters:** the threshold 2 and the model `markov`. Both are fixed before the test, and no other value is tried.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above that of holding the pair, from a smaller drawdown in 2008 and 2020 and about the same return in calm years.
- **Refuted** if the rule's Sharpe is not above the Sharpe of holding `CADUSD`, after spreads and carry, over the whole sample. Also refuted if the harness's verdict is not a pass.

## The test

`uv run python scripts/backtest.py cad-out-in-turbulent`, one run, on daily bars from 2003-09-19 to 2026-12-12 (6,042 bars), with spreads, the `ibkr-fx` commission, carry and UK tax. The record is `backtests/cad-out-in-turbulent.json`.

## The result

| | The rule | `CADUSD` bought and held |
| --- | --- | --- |
| Return a year | +2.1% | +1.2% |
| Volatility | 4.4% | 8.5% |
| Sharpe ratio | +0.10 | −0.03 |
| Largest drawdown | 9.9% | 33.9% |

- **Verdict: rejected.** The deflated Sharpe ratio is 0.689, against the level 0.95, over 1 trial. StepM at a family-wise error of 10% does not reject a zero alpha. The excess over the benchmark after costs and tax is positive but small, 0.002% a day.
- **Time in the market: 38%.** The Markov model put only 38% of the days in its two calmest conditions. The report's section 4 put 91% of days in conditions 1 and 2. So the rule's split of days is not the split that the report's means describe, and the rule holds bills on many days that the report counts as calm.
- **The exposure test.** Random exposure of the same size did as well as the rule on 26% of draws (null p 0.257). On its held days the rule earns what the pair earns, as it must, less the cost of its exits: +0.004% a day, with an in-market PSR of 0.69. So the gain on Sharpe comes from holding the pair less, and the harness can't tell it from holding the pair at random on 38% of days.
- **After the source:** one bar after the report's `data_through` of 2026-12-11, under the 36 needed, so the check can't judge.
- **Costs** take 7% of the Sharpe ratio before costs.

**Did the thesis hold?** In part. The Sharpe ratio and the drawdown beat holding the pair, as expected. But the refutation also asked for a pass, and the harness can't tell the gain from chance, so the thesis is refuted as a strategy. The lower drawdown mostly comes from being out of the pair 62% of the time, and a pair with a Sharpe near zero loses little when it is held less.

## What it had to do without

- **Global FX volatility.** The model reads the VIX and the US yield curve, not a measure of currency-market stress. The carry-volatility review's factor is global FX volatility.
- **A threshold fixed before the test.** The cut at condition 2 came from the report's in-sample means, so it carries hindsight. The Markov model's conditions are not the report's, as the time in the market shows.
- **No span after the source.** The idea comes from a report written on 2026-12-12, so the test is all in sample to the report.

## Literature

No literature issue was opened. The carry-volatility review (`docs/literature/carry-fx-volatility.md`) covers the main source of the mechanism, and the research report is in the repo.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.15% | +2.14% |
| Sharpe ratio, net | +0.102 | +0.100 |
| Maximum drawdown | -9.9% | -9.9% |
| Costs, of capital | 5.7% | 6.1% |
| Deflated Sharpe ratio | 0.689 | 0.685 |

The verdict does not change.

## Rerun with the regime model fixed (2026-12-28, #4620)

`regime(markov)` kept its probabilities as plain floats, and a small transition between two conditions became exactly 0. It could never grow again, so the fit was wrong. The model now keeps logarithms. Of 8,982 days from 1990, 1,264 get another condition. Both runs are on the same days, prices and costs, so only the model differs.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.14% | +2.50% |
| Volatility | 4.45% | 4.25% |
| Sharpe ratio, net | +0.100 | +0.185 |
| Maximum drawdown | -9.9% | -10.6% |
| Time in the market | 37.9% | 37.6% |
| Costs, of capital | 6.1% | 6.1% |
| Deflated Sharpe ratio | 0.685 | 0.813 |
| Random exposure of the same size, p | 0.27 | 0.14 |

The verdict does not change. The rule does better with the correct fit, but the deflated Sharpe ratio is still under 0.95. The harness still can't tell the rule from holding the pair at random on the same share of days.
