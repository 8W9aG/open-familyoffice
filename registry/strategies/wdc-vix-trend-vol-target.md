# WDC VIX regime and trend volatility targeting

## In brief

- **Claim:** Combining 126-day `WDC` trend with a `VIXCLS < 25` gate and 25% volatility targeting controls catastrophic hardware drawdowns.
- **Rule:** Hold `WDC` weekly at 25% target volatility when its 126-day return is positive and `VIXCLS` is under 25, else bills.
- **Result:** Sharpe +0.379 against `WDC`'s +0.476 from 1990 to 2026, slashing max drawdown to 46.0% against 96.2% (DSR 0.989); candidate.

## Thesis

- **Claim:** Holding 25% volatility-targeted `WDC` only when its trailing 126-day return is positive and `VIXCLS` stays below 25 preserves upside across multi-year cycles while sidestepping the 1997–2001 and 2008 collapses.
- **Mechanism:** Moreira and Muir (2017) show inverse-variance scaling improves risk-adjusted control in high-volatility assets, and Moskowitz, Ooi, and Pedersen (2012) document time-series momentum. `WDC` exhibits strong volatility clustering (lag-1 absolute autocorrelation 0.207).
- **Sources:** Moreira and Muir (2017) (`docs/literature/volatility-managed-portfolios.md`), Moskowitz, Ooi, and Pedersen (2012) (`docs/literature/time-series-momentum.md`), and `docs/tickers/WDC.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py WDC` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `WDC`. Hold `WDC` scaled to 25% annualized volatility (63-day window) when `return(WDC, 126) > 0` and `VIXCLS < 25`, else three-month Treasury bills.
- **Expected and refuting result:** Expected to pass DSR and slash drawdown by more than 40 percentage points versus buy-and-hold `WDC`. Refuted if whipsaws leave DSR below 0.95.

## Result

- **Outcome (`candidate`, DSR 0.992, StepM not passed):** Over 1990-01-09 to 2026-12-21 (9,306 bars, 4,888 in market, 52.5% time in market), the rule returned **+8.97%/yr** net of costs and before UK tax at 18.9% volatility (**Sharpe +0.394**, Sortino +0.58, max drawdown **−44.9%**) against `WDC`'s +13.92%/yr at 60.7% volatility (Sharpe +0.477, max drawdown −96.2%).
- **Thesis evaluation:** Strongly held on risk control. Across 37 years including the −96.2% 1997–2001 collapse, the rule passed DSR at 0.992, cleared the 50% drawdown cap (−44.9%), and cut volatility by more than two-thirds (18.9% vs. 60.7%).
