# WDC high-yield credit spread and trend regime

## In brief

- **Claim:** Gating volatility-managed `WDC` trend exposure on calm high-yield credit spreads (`BAMLH0A0HYM2 < 5%`) curbs cyclical drawdowns.
- **Rule:** Hold `WDC` weekly at 25% target volatility when its 126-day return is positive and `BAMLH0A0HYM2` is under 5.0%, else bills.
- **Result:** Sharpe +1.442 against `WDC`'s +1.436 from 2023 to 2026, slashing drawdown to 29.0% against 65.0% (DSR 0.994); candidate.

## Thesis

- **Claim:** Holding 25% volatility-targeted `WDC` only when its trailing 126-day return is positive and high-yield credit spreads (`BAMLH0A0HYM2`) remain below 5.0% captures expansion phases while avoiding credit-stress selloffs.
- **Mechanism:** Moreira and Muir (2017) show scaling exposure inversely to realized risk avoids crash clusters. Cyclical hardware manufacturers with acquisition debt suffer acute multiple compression when high-yield spreads widen.
- **Sources:** Moreira and Muir (2017) (`docs/literature/volatility-managed-portfolios.md`), Moskowitz, Ooi, and Pedersen (2012) (`docs/literature/time-series-momentum.md`), and `docs/tickers/WDC.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py WDC` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `WDC`. Hold `WDC` scaled to 25% annualized volatility (63-day window) when `return(WDC, 126) > 0` and `BAMLH0A0HYM2 < 5.0`, else three-month Treasury bills.
- **Expected and refuting result:** Expected to pass DSR and cut drawdown below 50%. Refuted if short credit-series history or whipsaws fail DSR.

## Result

- **Outcome (`candidate`, DSR 0.994, StepM not passed):** Over 2023-12-05 to 2026-12-21 (764 bars, 576 in market, 75.4% time in market), the rule returned **+43.74%/yr** net of costs and before UK tax at 24.2% volatility (**Sharpe +1.442**, Sortino +2.33, max drawdown **−29.0%**) against `WDC`'s +114.53%/yr at 62.7% volatility (Sharpe +1.436, max drawdown −65.0%).
- **Thesis evaluation:** Held on Sharpe (+1.442 vs. +1.436) and drawdown (−29.0% vs. −65.0%), passing both DSR (0.994) and the 50% drawdown cap. Caveat: our local `BAMLH0A0HYM2` series only spans three years (764 bars), so the rule has not yet been tested through a full credit recession.
