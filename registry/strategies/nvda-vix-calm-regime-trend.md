# NVDA calm-VIX regime trend

## In brief

- **Claim:** `NVDA` averages +0.277% per day in calm regimes and -0.028% per day in stressed regimes (`docs/tickers/NVDA.md`; Moskowitz, Ooi, and Pedersen, 2012).
- **Rule:** Monthly 200-day trend on `NVDA`, volatility-scaled to 15%, gated on FRED `VIXCLS` below 25.
- **Result:** 9.8% a year, Sharpe 0.63, max drawdown -47.4% over 1999-12-02 to 2026-12-24; candidate.

## Thesis

In `docs/tickers/NVDA.md`, Condition 4 (high volatility) shows negative mean daily returns (-0.028%) and 5.040% daily standard deviation. Adding a `VIXCLS < 25` gate to monthly volatility-managed trend tests whether stepping aside during market-wide stress improves drawdown control and Sharpe over unconditional volatility scaling.

## Rule

At each monthly rebalance, hold `NVDA` scaled to a 15% annualized volatility target (63-day window) when `VIXCLS` is below 25 and trailing 200-day return is positive. Hold three-month Treasury bills otherwise.

## Results

Over 1999-12-02 to 2026-12-24, net annual return is 9.77% at 13.70% volatility, giving a Sharpe ratio of 0.627 (Sortino 0.988) and a -47.38% maximum drawdown versus 0.744 Sharpe and -89.72% drawdown for buy-and-hold `NVDA`. Deflated Sharpe ratio is 0.999, but Romano-Wolf StepM does not reject zero alpha. FF5 plus momentum alpha is +6.68% +/- 2.41% ($R^2 = 15.9\%$, market beta 0.22). Post-2009 out-of-sample Sharpe is 0.982 versus 1.035 for buy-and-hold.

## Caveats

The `VIXCLS` gate underperforms unconditional `nvda-vol-managed-long-trend` on every metric (Sharpe 0.627 vs 0.751, max drawdown -47.38% vs -33.40%). Stepping out when volatility spikes causes the rule to miss `NVDA`'s sharp post-panic rebounds. Exposure-null testing fails (`p = 0.808`).
