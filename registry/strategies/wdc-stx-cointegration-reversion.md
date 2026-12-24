# WDC short-term duopoly reversion against STX

## In brief

- **Claim:** Buying `WDC` when it lags duopoly peer `STX` over 21 days during a `QQQ` uptrend captures pairs mean reversion.
- **Rule:** Hold `WDC` weekly at 25% target volatility when `QQQ` 126-day return is positive and `WDC` 21-day return trails `STX`, else bills.
- **Result:** Sharpe +0.269 against `WDC`'s +0.588 from 2003 to 2026, with DSR 0.906 and a 54.0% drawdown; rejected.

## Thesis

- **Claim:** Because `WDC` and `STX` share nearline HDD demand and co-move tightly (0.699 full-sample daily correlation, 0.900 post-spin), short-horizon underperformance by `WDC` relative to `STX` during a `QQQ` uptrend should mean-revert.
- **Mechanism:** Gatev, Goetzmann, and Rouwenhorst (2006) document profitable pairs-trading reversion among closely linked stocks. Conditioning on `QQQ > 0` avoids buying during broad market crashes.
- **Sources:** Gatev, Goetzmann, and Rouwenhorst (2006) (`docs/literature/pairs-trading.md`), Hou and Robinson (2006) (`docs/literature/industry-concentration-returns.md`), and `docs/tickers/WDC.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py WDC` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `WDC`. Hold `WDC` scaled to 25% annualized volatility (63-day window) when `return(QQQ, 126) > 0` and `return(WDC, 21) < return(STX, 21)`, else three-month Treasury bills.
- **Expected and refuting result:** Expected to harvest short-horizon pairs reversion between `WDC` and `STX`. Refuted if fundamental divergence causes laggard-buying to trail momentum and fail DSR.

## Result

- **Outcome (`rejected`, DSR 0.906, StepM not passed):** Over 2003-01-22 to 2026-12-21 (6,018 bars, 2,363 in market, 39.3% time in market), the rule returned **+5.09%/yr** net of costs and before UK tax at 17.1% volatility (**Sharpe +0.269**, Sortino +0.40, max drawdown **−54.0%**) against `WDC`'s +20.18%/yr at 48.6% volatility (Sharpe +0.588, max drawdown −75.2%).
- **Thesis evaluation:** Refuted. Just like `stx-wdc-cointegration-reversion` (+0.108 Sharpe, DSR 0.700), buying the 21-day duopoly laggard trailed relative-strength momentum (`wdc-stx-duopoly-spread`, +0.315 Sharpe, −45.6% DD) and breached the 50% drawdown cap.
