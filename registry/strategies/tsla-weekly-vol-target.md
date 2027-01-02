# TSLA weekly volatility target

## In brief

- **Claim:** Pure weekly 21-day inverse-volatility targeting to 15% dampens `TSLA`'s event turbulence and variance drag without requiring a directional trend filter.
- **Rule:** Each week, hold `TSLA` scaled inversely by trailing 21-day realized volatility to a 15% annualized target, parking the rest in Treasury bills.
- **Result:** Sharpe +0.81 and +15.5% a year, against buy and hold's +40.9% a year, from 2010 to 2026, with a drawdown of 27.0%; candidate.

## Details

- **Status:** prelive
- **Result:** `candidate` — net `+15.54%/yr`, Sharpe `+0.81`, max drawdown `-26.97%`, DSR `0.999`, `Mkt-RF +0.342` (`backtests/tsla-weekly-vol-target.json`).
- **Horizon:** weekly
- **Universe:** `TSLA`

## Thesis

`docs/tickers/TSLA.md` Section 8 proposes testing weekly volatility management on `TSLA` directly against buy-and-hold, grounded in Moreira and Muir (2017) and Malmendier and Tate (2009). Unlike `tsla-vol-managed-trend`, this rule uses no directional trend filter: it stays long `TSLA` every week and relies solely on 21-day inverse-volatility scaling to a 15% annualized target to dampen celebrity-event and earnings-day turbulence.

## How it trades

At each weekly rebalance, hold `TSLA` weighted inversely by its trailing 21-day realized volatility to target 15% annualized volatility, parking remaining capital in three-month Treasury bills.

## What could go wrong

- Absolute returns on `TSLA` cluster only weakly (0.130 at 1 day, 0.052 at 21 days), which can limit the gain from pure volatility scaling.
- Weekly rebalancing increases turnover relative to monthly rules.

## The result

`candidate` over 2010-08-03 to 2026-12-31 (4,129 trading days): `+15.54%/yr` net at `17.63%` annual volatility, Sharpe `+0.81`, Sortino `+1.24`, and max drawdown `-26.97%` versus `-73.63%` for `TSLA` buy-and-hold (`+40.85%/yr`, Sharpe `+0.87`). DSR passes at `0.999`, StepM does not reject zero alpha, FF5+momentum alpha is `+10.21% ± 3.95%/yr` with `Mkt-RF +0.342` (`R² 0.213`), and post-2015 OOS Sharpe is `+0.84` (beating buy-and-hold's `+0.80`). Time in market is `100.0%`, mean gross exposure is `32.5%`, and max daily correlation to prior deep-dive flagships is `0.237`.
