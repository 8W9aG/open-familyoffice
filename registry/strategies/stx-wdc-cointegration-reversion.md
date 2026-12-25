# STX short-term duopoly reversion against WDC

## In brief

- **Claim:** Buying `STX` when it lags highly correlated duopoly peer `WDC` over 21 days during a `QQQ` uptrend captures pairs mean reversion.
- **Rule:** Hold `STX` weekly at a 25% volatility target when `QQQ` 126-day return is positive and `STX` 21-day return trails `WDC`, else bills.
- **Result:** Sharpe +0.108 against `STX`'s +0.622 from 2003 to 2026, with DSR 0.700 and a 49.6% drawdown; rejected.

## Thesis

- **Claim:** Because `STX` and `WDC` share nearline HDD demand and co-move tightly (0.700 full-sample daily correlation, 0.896 in 2025–2026), short-horizon underperformance by `STX` relative to `WDC` during a broad technology uptrend (`QQQ` 126-day return > 0) should mean-revert.
- **Mechanism:** Gatev, Goetzmann, and Rouwenhorst (2006) document profitable pairs-trading reversion among closely linked stocks. Conditioning on `QQQ > 0` avoids catching falling knives during systemic market crashes while buying temporary `STX`/`WDC` divergences.
- **Sources:** Gatev, Goetzmann, and Rouwenhorst (2006), *Pairs Trading: Performance of a Relative-Value Arbitrage Rule* (`docs/literature/pairs-trading.md`, sample end 2002, published 2006), Hou and Robinson (2006) (`docs/literature/industry-concentration-returns.md`), and `docs/tickers/STX.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py STX` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `STX`. When `return(QQQ, 126) > 0` and `return(STX, 21) < return(WDC, 21)`, hold `STX` scaled to a 25% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to harvest short-horizon pairs reversion between `STX` and `WDC`. Refuted if fundamental divergence (areal-density or balance-sheet leads) causes laggard-buying to underperform and fail DSR.

## Result

- **Outcome (`rejected`, DSR 0.700, StepM not passed):** Over 2003-03-18 to 2026-12-21 (5,980 bars, 2,314 in market, 38.7% time in market), the rule returned **+2.26%/yr** net of costs and before UK tax at 16.4% volatility (**Sharpe +0.108**, Sortino +0.16, max drawdown **−49.6%**) against buy-and-hold `STX`'s +22.56%/yr at 47.1% volatility (Sharpe +0.622, max drawdown −88.9%).
- **Thesis evaluation:** Refuted. Buying `STX` when it lagged `WDC` over 21 days systematically stepped into relative weakness during `WDC`-led cycles and stepped out during `STX`-led surges. Contrasted directly against `stx-wdc-duopoly-spread` (+0.395 Sharpe, −31.4% DD), duopoly relative performance behaves as momentum rather than 21-day mean reversion.
