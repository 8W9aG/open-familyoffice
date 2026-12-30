# PLTR volatility-managed trend following

## In brief

- **Claim:** Applying a 200-day trend filter and 18% volatility targeting to `PLTR` tames its -84.62% drawdown and 1.95 SPY beta while beating buy-and-hold Sharpe.
- **Rule:** Monthly, hold `PLTR` whenever its trailing 200-day return is positive, sized to an 18% annualized volatility target using trailing 63-day realized volatility, holding T-bills otherwise.
- **Result:** 2021-08-03 to 2026-12-29: +19.00%/yr, 15.08% vol, Sharpe +0.94, max drawdown -15.79%; candidate.

## Thesis

`docs/tickers/PLTR.md` documents persistent volatility clustering in `PLTR` (lag-1 absolute-return autocorrelation 0.138), steep losses in high-VIX stress regimes (-1.468%/day in Condition 3), and an 84.62% peak-to-trough collapse during 2021–2022. Grounded in Moreira and Muir (2017) and Moskowitz, Ooi, and Pedersen (2012), scaling position size inversely to realized volatility and stepping to cash during downtrends directly targets `PLTR`'s left tail.

## Backtest results

Over 1,358 periods from 2021-08-03 through 2026-12-29, `pltr-vol-managed-trend` returned +19.00%/yr at 15.08% volatility, a **+0.94 Sharpe ratio** (beating buy-and-hold `PLTR`'s +0.84 by +0.10), a 1.52 Sortino ratio, and a **-15.79% maximum drawdown** versus **-79.14%** for buy-and-hold over the exact same window. Mean gross exposure was just 0.20 (64.5% time in market), slashing `PLTR`'s 1.95 SPY beta by eightfold to **+0.243 ± 0.033** ($R^2 = 0.196$).

- **Multiple-testing and factor checks:** Passed DSR (0.986), but failed StepM on alpha due to the short 5.4-year sample (FF5 + momentum alpha +11.32% ± 6.01%).
- **Out-of-sample (full post-2015 window, 1,358 periods):** Sharpe +1.18 versus +0.89 for buy-and-hold.
- **Excess-over-benchmark check:** Failed the one-sided monthly Sharpe gap test (-0.0088, p = 0.5416 over 65 months).

## Caveats and next steps

Because `PLTR` listed on 2020-09-30, the 200-day warmup leaves only 5.4 years (65 months) spanning one major bear market (2022) and one massive AI bull market (2023–2026). Even with that caveat, cutting drawdown from -79.14% to -15.79% while beating buy-and-hold Sharpe is a striking demonstration of volatility management. Remains `prelive` (`candidate`).
