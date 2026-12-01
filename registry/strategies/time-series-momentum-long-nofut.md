# Long-only time-series momentum without continuous futures

Draw `draw-1201233229`: a revise draw for `time-series-momentum` (monthly strategy including FX). This revision keeps `time-series-momentum` published unchanged and addresses the four documented failures in its backtest and in `papers/time-series-momentum/README.md`. This thesis is committed before any test.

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
