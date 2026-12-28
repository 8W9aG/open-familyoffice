# GRID calm-VIX regime trend

## In brief

- **Claim:** Gating `GRID` trend exposure to calm volatility regimes (`VIXCLS < 25`) avoids its `-1.118%/d` stressed-market losses (Moskowitz, Ooi, and Pedersen, 2012).
- **Rule:** Each month hold `GRID` at 15% target volatility when FRED `VIXCLS` is below 25 and 200-day return exceeds zero, else T-bills.
- **Result:** +4.50%/yr net, Sharpe +0.29, max drawdown -27.6% versus buy-and-hold Sharpe +0.55 over 2010–2026; rejected.

## Thesis

`GRID`'s daily returns drop from `+0.088%/d` in calm `VIXCLS` regimes to `-1.118%/d` in stressed regimes (`docs/tickers/GRID.md`). Adding a monthly `VIXCLS < 25` gate to 200-day trend tests whether skipping high-VIX months improves net Sharpe.

## Result

Over `4,082` trading days (`2010-10-04` to `2026-12-24`), the rule was `rejected` with `+4.50%/yr` net, `12.37%` volatility, a `+0.292` net Sharpe ratio (versus `+0.551` buy-and-hold), and a `-27.57%` drawdown (tightest of the four single-ticker rules). It failed DSR (`0.881` against `0.95`) and StepM, with `-0.60% ± 2.61%` FF5+Mom alpha (`24.9%` $R^2$). The VIX gate exited late into shocks and missed high-volatility rebound months after the 2011, 2018, and 2020 troughs.
