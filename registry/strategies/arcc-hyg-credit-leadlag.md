# ARCC high-yield credit lead-lag gate

## In brief

- **Claim:** Liquid high-yield bond trends (`HYG`) warn of corporate credit stress before quarterly-marked BDC loan books reprice.
- **Rule:** Weekly, hold `ARCC` when `HYG` trailing 63-day return is positive, scaled to 15% volatility, else T-bills.
- **Result:** Net +1.39%/yr, Sharpe +0.03, max drawdown -30.1%; rejected.

## Thesis

Grounded in Chernenko, Erel, and Prilmeier (2022), Gadgil (2024), and [ARCC.md](../../docs/tickers/ARCC.md) (`data_through: 2026-12-28`). Because public high-yield ETFs trade continuously while BDC loan portfolios revalue quarterly, gating `ARCC` on `HYG` momentum tests whether public credit provides a tradable early-exit signal.

## Result

Over 2007-07-17 to 2026-12-28 (4,894 bars), net return was +1.39%/yr at 9.52% volatility (Sharpe +0.034, Sortino +0.046, max drawdown -30.14%) versus +9.89%/yr (Sharpe +0.422, max drawdown -78.16%) for `ARCC` buy-and-hold. Weekly whipsaws and missed credit rebounds erased most of the return, failing both DSR and StepM (`rejected`).
