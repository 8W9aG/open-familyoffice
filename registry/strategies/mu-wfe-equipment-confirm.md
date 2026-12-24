# Micron confirmed by wafer-fab equipment trend

## In brief

- **Claim:** Holding volatility-targeted `MU` only when upstream toolmakers `LRCX` and `AMAT` trend up slashes memory drawdowns.
- **Rule:** Hold `MU` weekly at a 25% volatility target when `LRCX` and `AMAT` 63-day returns are positive, else bills.
- **Result:** Sharpe +0.38 against `MU`'s +0.45 from 1984 to 2026, with a drawdown of 48.0% against 98.2%; candidate.

## Thesis

- **Claim:** Holding volatility-targeted `MU` (25% annualized target) weekly only when both upstream wafer-fab equipment leaders (`LRCX` and `AMAT`) have positive trailing 63-day returns beats buy-and-hold `MU` on net Sharpe and cuts maximum drawdown across 1984–2026.
- **Mechanism:** `LRCX` and `AMAT` supply etch and deposition tools essential for DRAM and 3D NAND node ramps, sharing 0.76–0.81 correlation with `MU` during memory cycles. Requiring both upstream toolmakers to trend upward confirms broad fab demand while 25% volatility targeting truncates `MU`'s −98% left-tail busts.
- **Sources:** Cohen and Frazzini (2008) (`docs/literature/economic-links-predictable-returns.md`, sample end 2004, published 2008), Moreira and Muir (2017) (`docs/literature/volatility-managed-portfolios.md`), and `docs/tickers/MU.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py MU` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `MU`. When `return(series(yahoo-finance.LRCX, Close), 63) > 0` and `return(series(yahoo-finance.AMAT, Close), 63) > 0`, hold `MU` scaled to a 25% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to slash maximum drawdown from 98% and lift net Sharpe above buy-and-hold `MU`. Refuted if whipsaws and turnover drag after UK tax leave net Sharpe below `MU` or fail DSR.

## Result

- **Outcome (`candidate`, DSR 0.993):** Over 1984-09-05 to 2026-12-22 (10,657 bars, 5,476 in market), the rule returned **+9.2%/yr** net of costs and before UK tax at 18.7% volatility (**Sharpe +0.38**, Sortino +0.56, max drawdown **−48.0%**) against buy-and-hold `MU`'s +13.8%/yr at 60.9% volatility (Sharpe +0.45, max drawdown −98.2%).
- **Thesis evaluation:** Partially held. Across 42 years, the rule cleared DSR (0.993), cut realized volatility by more than two-thirds (18.7% vs. 60.9%), and cut maximum drawdown in half (−48.0% vs. −98.2%), though turnover drag kept net Sharpe, which is before UK tax, slightly below buy-and-hold.
