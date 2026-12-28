# VGSH versus NVDA silicon safe-harbor switch

## In brief

- **Claim:** Pairing extreme-volatility AI silicon growth (`NVDA`) with 1.39%-volatility short Treasuries (`VGSH`) tames single-stock crashes (Antonacci, 2014).
- **Rule:** Monthly dual-momentum switch between `NVDA` and `VGSH` using 126-day relative return, 200-day trend gate, and 12% target volatility.
- **Result:** 10.0% a year, Sharpe 0.74, max drawdown -25.3% over 1999-12-02 to 2026-12-24; candidate.

## Thesis

`NVDA` carries 59.43% annual volatility and an -89.72% historical drawdown, whereas `VGSH` offers 1.39% volatility and negative equity correlation (`docs/tickers/VGSH.md`). Switching monthly between the two tests whether short-term Treasuries match gold as a safe-harbor leg for high-beta growth.

## Rule

At each monthly rebalance, rank `NVDA` and `VGSH` by trailing 126-day return. Hold the stronger asset if its trailing 200-day return is positive, scaled by trailing 63-day volatility to a 12% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 1999-12-02 to 2026-12-24, net annual return is 10.05% at 11.58% volatility, producing the highest Sharpe ratio in the ten-strategy `vgsh-*` suite (0.744, Sortino 1.168) versus 0.705 for 1/N buy-and-hold and slashing maximum drawdown from -89.72% to -25.29%. Deflated Sharpe ratio is 1.000, Romano-Wolf StepM passes, FF5 plus momentum alpha is +6.82% +/- 1.98% ($R^2 = 21.3\%$, market beta 0.22), and post-2013 out-of-sample Sharpe is 1.388 versus 1.238 for 1/N.

## Caveats

Because `VGSH` launched in November 2009, the first decade relies on `NVDA` and Treasury bills only. Exposure-null testing fails (`p = 0.872`) due to `NVDA`'s extreme survivorship-driven compounding.
