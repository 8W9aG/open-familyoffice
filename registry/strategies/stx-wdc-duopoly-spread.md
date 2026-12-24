# STX HDD duopoly relative strength against WDC

## In brief

- **Claim:** Holding volatility-managed `STX` only when it leads duopoly rival `WDC` improves risk-adjusted control over buy-and-hold `STX`.
- **Rule:** Hold `STX` weekly at a 25% volatility target when its 63-day return is positive and exceeds `WDC`'s 63-day return, else bills.
- **Result:** Sharpe +0.395 against `STX`'s +0.622 from 2003 to 2026, slashing max drawdown to 31.4% against 88.9% (DSR 0.973); candidate.

## Thesis

- **Claim:** Conditioning 25% volatility-targeted `STX` exposure on positive 63-day return and relative strength over HDD duopoly peer `WDC` captures multi-quarter areal-density leadership cycles while stepping into Treasury bills during industry downturns and rival-led phases.
- **Mechanism:** Hou and Robinson (2006) show that concentrated industries exhibit distinct risk and pricing-power dynamics. Because `STX` and `WDC` share 0.700 full-sample daily correlation (0.896 in 2025–2026), relative outperformance over 63 days signals product-cycle leadership (such as HAMR Mozaic execution) without betting on broad market beta.
- **Sources:** Hou and Robinson (2006), *Industry Concentration and Average Stock Returns* (`docs/literature/industry-concentration-returns.md`, sample end 2001, published 2006), Moreira and Muir (2017), and `docs/tickers/STX.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py STX` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `STX`. When `return(STX, 63) > 0` and `return(STX, 63) > return(WDC, 63)`, hold `STX` scaled to a 25% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to pass DSR and slash drawdown well below buy-and-hold `STX`. Refuted if whipsaws inside the tight `STX`/`WDC` pair leave net Sharpe negative or fail DSR.

## Result

- **Outcome (`candidate`, DSR 0.973, StepM not passed):** Over 2003-03-18 to 2026-12-21 (5,980 bars, 2,057 in market, 34.4% time in market), the rule returned **+6.60%/yr** net of costs and before UK tax at 14.2% volatility (**Sharpe +0.395**, Sortino +0.56, max drawdown **−31.4%**) against buy-and-hold `STX`'s +22.56%/yr at 47.1% volatility (Sharpe +0.622, max drawdown −88.9%).
- **Thesis evaluation:** Partially held. Relative-strength selection inside the HDD duopoly passed DSR (0.973) and delivered the tightest drawdown (−31.4%) and lowest volatility (14.2%) of all ten tested `STX` strategies, cleanly beating short-term duopoly mean reversion (`stx-wdc-cointegration-reversion`). However, sitting in bills 65.6% of the time sacrificed too much upside to beat buy-and-hold `STX`'s Sharpe (+0.622).
