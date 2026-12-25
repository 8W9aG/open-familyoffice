# WDC relative strength against memory peer MU

## In brief

- **Claim:** Holding volatility-managed `WDC` when it outperforms memory peer `MU` captures pure-play HDD focus cycles while avoiding memory busts.
- **Rule:** Hold `WDC` weekly at 25% target volatility when `WDC` 63-day return is positive and beats `MU`, else bills.
- **Result:** Sharpe +0.289 against `WDC`'s +0.432 from 1984 to 2026, cutting drawdown to 64.8% against 96.2% (DSR 0.970); candidate.

## Thesis

- **Claim:** Conditioning 25% volatility-targeted `WDC` exposure on positive 63-day return exceeding memory benchmark `MU` isolates phases where HDD pricing power outperforms capital-intensive memory fabs.
- **Mechanism:** Berger and Ofek (1995) and Daley, Mehrotra, and Sivakumar (1997) show corporate focus unlocks value when businesses with distinct capital cycles separate. `MU` provides a 42-year memory proxy (`0.737` post-spin correlation with `WDC`).
- **Sources:** Berger and Ofek (1995) (`docs/literature/diversification-discount-firm-value.md`), Daley, Mehrotra, and Sivakumar (1997) (`docs/literature/corporate-focus-spinoffs.md`), and `docs/tickers/WDC.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py WDC` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `WDC`. Hold `WDC` scaled to 25% annualized volatility (63-day window) when `return(WDC, 63) > 0` and `return(WDC, 63) > return(MU, 63)`, else three-month Treasury bills.
- **Expected and refuting result:** Expected to pass DSR and reduce volatility and drawdown below buy-and-hold `WDC`. Refuted if whipsaws leave DSR below 0.95.

## Result

- **Outcome (`candidate`, DSR 0.981, StepM not passed):** Over 1984-09-05 to 2026-12-21 (10,656 bars, 3,632 in market, 34.1% time in market), the rule returned **+7.34%/yr** net of costs and before UK tax at 14.9% volatility (**Sharpe +0.319**, Sortino +0.47, max drawdown **−63.5%**) against `WDC`'s +11.84%/yr at 59.7% volatility (Sharpe +0.432, max drawdown −96.2%).
- **Thesis evaluation:** Partially held. Across 42.3 years, the spread passed DSR (0.981), quartered annualized volatility (14.9% vs. 59.7%), and trimmed 32.7 percentage points off `WDC`'s worst drawdown, though it remained above the 50% drawdown cap.
