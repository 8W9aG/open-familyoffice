# WDC cloud decoupling spread against legacy PC hardware HPQ

## In brief

- **Claim:** Holding volatility-managed `WDC` when it outperforms legacy PC peer `HPQ` isolates cloud-storage decoupling across 48 years.
- **Rule:** Hold `WDC` weekly at 25% target volatility when `WDC` 63-day return is positive and beats `HPQ`, else bills.
- **Result:** Sharpe +0.248 against `WDC`'s +0.436 from 1979 to 2026, cutting drawdown to 63.4% against 96.2% (DSR 0.957); candidate.

## Thesis

- **Claim:** Holding 25% volatility-targeted `WDC` only when its 63-day return is positive and exceeds `HPQ`'s 63-day return captures periods when storage demand decouples upward from legacy PC hardware.
- **Mechanism:** Patatoukas (2012) and Brav, Jiang, Partnoy, and Thomas (2008) link structural customer-mix shifts and strategic refocusing to lasting operating gains. `WDC`'s daily correlation with `HPQ` fell from 0.292 full-sample to 0.116 post-spin.
- **Sources:** Brav, Jiang, Partnoy, and Thomas (2008) (`docs/literature/hedge-fund-activism-governance.md`), Patatoukas (2012) (`docs/literature/customer-base-concentration.md`), and `docs/tickers/WDC.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py WDC` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `WDC`. Hold `WDC` scaled to 25% annualized volatility (63-day window) when `return(WDC, 63) > 0` and `return(WDC, 63) > return(HPQ, 63)`, else three-month Treasury bills.
- **Expected and refuting result:** Expected to pass DSR and slash volatility and drawdown across 48 years. Refuted if legacy PC-era co-movement erodes net Sharpe and fails DSR.

## Result

- **Outcome (`candidate`, DSR 0.977, StepM not passed):** Over 1979-02-06 to 2026-12-21 (12,067 bars, 5,298 in market, 43.9% time in market), the rule returned **+7.96%/yr** net of costs and before UK tax at 16.6% volatility (**Sharpe +0.288**, Sortino +0.42, max drawdown **−61.9%**) against `WDC`'s +13.45%/yr at 60.0% volatility (Sharpe +0.436, max drawdown −96.2%).
- **Thesis evaluation:** Partially held. Over 47.9 years, the rule cleared DSR (0.977) and cut volatility from 60.0% to 16.6% while reducing worst drawdown by 34.3 percentage points, though cash drag kept Sharpe below buy-and-hold `WDC`.

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 9 of 12,067 days change by more than 0.02 points, and the largest change is 0.25 points. The Sharpe ratio goes from +0.247 to +0.248, the return a year stays 7.2%, and the largest drawdown stays 63.4%. The rerun has 12,067 periods, not 12,068, because the store's last bars differ. The verdict stays *candidate*. The text above keeps the figures of the earlier run.
