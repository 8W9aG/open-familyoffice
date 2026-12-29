# Long-only time-series momentum without continuous futures

Draw `draw-1201233229`: a revise draw for `time-series-momentum` (monthly strategy including FX). This revision keeps `time-series-momentum` published unchanged and addresses the four documented failures in its backtest and in `papers/time-series-momentum/README.md`. This thesis is committed before any test.

## In brief

- **Claim:** Long-only trend following works without continuous futures, in ETFs and spot FX.
- **Rule:** Each month, hold each of nine ETFs and FX pairs long if its 252-day return is positive, weighted by inverse volatility with a 25% cap, else bills.
- **Result:** Sharpe +0.51 and +6.2% a year, against bills' +2.6% a year, from 1994 to 2026, with a drawdown of 15%; rejected.

## What failed in `time-series-momentum`

`time-series-momentum` (`SPY`, `TLT`, `GC`, `CL`, `EURUSD`, `BTC-USD`, `side: sign`, unlevered gross 1, default 1/N benchmark) reached verdict `candidate` (DSR 0.990, StepM pass) but failed on four concrete points:

1. **Continuous-futures roll and spread drag.** Yahoo's unadjusted front-month futures (`GC`, `CL`) triggered the `futures roll` warning and pushed total costs to 61% of gross Sharpe (`trading speed` fail, above Carver's one-third limit). `papers/time-series-momentum` measured an 8.75%/yr trading and roll drag on Yahoo's four-futures sleeve.
2. **Negative short leg and uncovered tax.** Both Huang et al. (2020, `docs/literature/time-series-momentum-is-it-there.md`) and `papers/time-series-momentum` found that all net TSMOM profit comes from the long leg (+12.43%/yr, 0.60 Sharpe), while the short leg loses money (−1.95%/yr, −0.20 Sharpe) and leaves UK capital-gains tax out of scope (`tax` fail).
3. **Unregulated crypto distorting the 1/N benchmark.** Including `BTC-USD` under the default 1/N benchmark pitted a multi-asset trend rule against a 1/N basket dominated by Bitcoin's multi-thousand-percent rise, giving −0.000192 excess return per period (`excess after costs and tax` fail) and +0.40 net Sharpe against +0.63 for 1/N.
4. **Narrow six-asset cross-section.** `papers/time-series-momentum` uses eight free non-futures instruments across equities, bonds and FX (`SPY`, `QQQ`, `IWM`, `EEM`, `TLT`, `HYG`, `EURUSD`, `USDJPY`).

## The claim

At the start of each month, evaluate nine free non-futures instruments across equities, bonds, gold and FX (`SPY`, `QQQ`, `IWM`, `EEM`, `TLT`, `HYG`, `GLD`, `EURUSD`, `USDJPY`). Hold long each instrument whose trailing 252-weekday-bar return (about 12 months) is above zero, weighted inversely by its trailing 63-bar volatility and capped at 25% per instrument so sidelined slots rest in three-month Treasury bills (`DTB3`). This revision eliminates continuous-futures roll drag and short-leg losses, brings UK tax into scope, cuts cost drag well below Carver's one-third limit, and earns a positive net excess return above `cash` with a lower drawdown than equity or 60/40 passive benchmarks.

## The mechanism

Moskowitz, Ooi and Pedersen (2012, `docs/literature/time-series-momentum.md`) attribute 12-month trend persistence to investor under-reaction to macro and fundamental shifts followed by delayed herding. Huang et al. (2020) show that this return accrues overwhelmingly on the long side, where assets also earn risk premia, while shorting rising-drift assets incurs negative carry, borrow fees and squeeze risk. Stepping into Treasury bills when an instrument's 12-month trend turns negative avoids prolonged bear markets (such as 2000–2002, 2008 and 2022) without paying short borrow costs or continuous-futures roll drag.

Those who lose to the rule are passive holders who absorb deep bear-market drawdowns and short-horizon traders who pay repeated turnover costs on noisy signals.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (`docs/literature/time-series-momentum.md`, already reviewed).
- Huang, D., Li, J., Wang, L. and Zhou, G. (2020). Time series momentum: Is it there? *Journal of Financial Economics* 135(3), 774–794 (`docs/literature/time-series-momentum-is-it-there.md`, already reviewed).
- `papers/time-series-momentum/README.md` (#652, #1091), which diagnosed the 8.75%/yr Yahoo continuous-futures drag, the −1.95%/yr short-leg drag and the `benchmark: cash` evaluation standard.

## The exact rule

- Tickers: `SPY`, `QQQ`, `IWM`, `EEM`, `TLT`, `HYG`, `GLD`, `EURUSD`, `USDJPY`, from Yahoo Finance.
- Horizon: `monthly`. The rule acts at the start of each month.
- Parameters: `lookback: 252`, `vol_window: 63`, `zero: 0`, `max_weight: 0.25`.
- Signal (`score`): `return(price(days=weekdays), lookback)`.
- Condition (`when`): `return(price(days=weekdays), lookback) > $zero`.
- Sizing: `weights: inverse_volatility`, `side: long`, `window: vol_window`, `cap: max_weight` (gross exposure at most 1; any weight trimmed by the 25% per-asset cap or negative-trend exits sits in three-month Treasury bills).
- Benchmark: `cash` (FRED three-month Treasury bill rate, `DTB3`), matching `papers/time-series-momentum`.

## The result expected, and what refutes it

Expected: verdict `paper trade` or `candidate` against `cash` (passing DSR, StepM and `trading speed` with costs well below Carver's one-third limit), full after-tax UK evaluation (`tax` pass), zero `futures roll` warnings, net Sharpe ratio above `time-series-momentum`'s +0.40 (around +0.55 to +0.70), and maximum drawdown under 25%.

Refuted if the strategy fails `trading speed` (costs over one-third of gross Sharpe), if mean excess return over `cash` after costs and UK tax is at or below zero, if DSR fails 0.95, or if its net Sharpe ratio fails to beat `time-series-momentum` (+0.40).

## The result

The test: `scripts/backtest.py time-series-momentum-long-nofut`, on Yahoo Finance daily bars across all nine instruments from 1993-02-01 to 2026-12-01 (8,793 periods, 33.8 years), rebalancing monthly. Instruments enter as their Yahoo series begin (`SPY` in 1993 through `HYG` in 2007). Idle cash earns FRED's three-month bill rate (`DTB3`), and fills pay IBKR US stock costs. The returns are before UK tax.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not paper trade.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/time-series-momentum-long-nofut.json`) has a DSR of 0.875, against 0.999 before. The failed gating checks are: deflated Sharpe ratio. The text below is from the run before the change.

**Verdict label: paper trade.** Every gating check passed. The deflated Sharpe ratio is 1.000 against the level 0.95 (over 1 local trial). StepM rejects zero alpha at a 10% family-wise error rate. Mean excess return after costs and UK tax is +0.000075 a period over `cash`.

| Metric | `time-series-momentum-long-nofut`, net | Cash (`DTB3`) | `time-series-momentum` (6-asset L/S) |
| --- | --- | --- | --- |
| Total | +300.5% | +47.1% | +291.5% |
| A year | +4.2% | +1.1% | +4.1% |
| Volatility | 7.6% | 0.1% | 11.8% |
| Sharpe ratio | +0.57 | +8.58 | +0.40 |
| Max drawdown | −15.7% | 0.0% | −26.6% |

Mean gross exposure was 67.8%, and turnover was 0.9% a rebalance. Costs summed to 35.9% of capital over 33.8 years (down from 248.7% in `time-series-momentum`) and took 19% of the gross Sharpe ratio, cleanly passing Carver's one-third limit (down from 61%). All four failures of `time-series-momentum` were fixed: zero `futures roll` warnings, `tax` passed under UK rules, `trading speed` passed, and `excess after costs and tax` passed against `cash`.

**Balanced all-9 window (2008-05-01 to 2026-12-01, 4,845 periods, 18.6 years).** Performance did not rely on early single-asset `SPY` years: over the 18.6-year balanced window when all nine instruments were live, the strategy earned +4.89%/yr net (Sharpe +0.64, excess Sharpe over bills +0.46) against +1.46%/yr for `cash`.

**The signal before costs.** Across 2,658 monthly asset-periods on the nine instruments, positive 12-month trends earned more than twice the mean monthly return with substantially lower volatility than negative trends:

| Regime | Asset-months | Mean gross (%/mo) | SD (%/mo) | t-stat | Hit rate |
| --- | --- | --- | --- | --- | --- |
| Positive 12m trend (held long) | 1,698 | +0.584% | 4.31% | +5.59 | 57.48% (t = +6.16) |
| Negative 12m trend (in bills) | 960 | +0.262% | 5.94% | +1.37 | 49.90% (t = −0.06) |

The positive mean return (+0.262%/mo) and high volatility (5.94%/mo) of negative-trend months explain directly why dropping the short leg helped: shorting those months paid negative drift, borrow fees and whipsaw volatility, whereas parking sidelined slots in Treasury bills cut maximum drawdown to −15.7%.

**The thesis held.** Every pre-test expectation passed: verdict `paper trade`, net Sharpe +0.57 (within the expected +0.55 to +0.70 range and well above `time-series-momentum`'s +0.40), maximum drawdown −15.7% (well under 25%), costs at 19% of gross Sharpe, UK tax covered, and positive excess return over bills (+3.1%/yr full sample, +3.4%/yr balanced 2008–2026).

### Rerun with the carry (#1081)

The harness now credits a held pair with its base rate less its quote rate, and a pair takes no capital. The rerun, on the same data to 2026-12-02, stays `paper trade`. The total net return is +352.9% (was +300.2% on the same data), the Sharpe ratio +0.62 (was +0.57), the maximum drawdown −15.5%, and the mean excess over `cash` +0.000081 a period (was +0.000071). No carry is known before 2013-06-04, so EURUSD earned none in 1,107 of its 2,847 held periods, and USDJPY in 1,501 of 3,758 (#1130).

## What it did without

- **Time-Series History (TSH) comparison.** Huang et al. (2020) and `papers/time-series-momentum` note that a long-only trend rule captures passive positive drift alongside trend timing. Its standalone Sharpe (+0.57, excess Sharpe +0.46 in 2008–2026) still trails passive 60/40 SPY/TLT (+0.63 excess Sharpe), though with half the maximum drawdown (−15.7% vs −31.5%).
- **Family-wide DSR.** Because `scripts/backtest.py` ran in a fresh local scratch store, DSR (1.000) counted 1 trial; deflating across the broader TSMOM family in `papers/time-series-momentum` (12+ trials) is the stricter bar.
- **FX interest carry and regulated FX venues.** Yahoo's `EURUSD=X` and `USDJPY=X` are spot rates on unregulated venues with no foreign-minus-USD carry.

## Literature issues opened

- None: Moskowitz, Ooi & Pedersen (2012), Hurst et al. (2017) and Huang et al. (2020) are all already reviewed in `docs/literature/`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +6.25% | +6.25% |
| Sharpe ratio, net | +0.515 | +0.515 |
| Maximum drawdown | -15.4% | -15.4% |
| Costs, of capital | 22.9% | 23.1% |
| Deflated Sharpe ratio | 0.454 | 0.451 |

The verdict does not change.
