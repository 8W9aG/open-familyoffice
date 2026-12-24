## In brief

- **Claim:** High-yield credit spread widening flags refinancing stress for heavily levered LNG infrastructure (Esty, 2004).
- **Rule:** Weekly, hold `LNG` at 25% target vol when 126-day `LNG` return is positive and `BAMLH0A0HYM2 < 5.0%`; else bills.
- **Result:** +9.91%/yr, Sharpe +0.329, DD −22.2%, DSR 0.717 over 765 days; rejected.

## Thesis

Esty (2004) shows that project-financed energy infrastructure carries high leverage supported by long-term contracts. Because Cheniere carries over \$22B in long-term debt, high-yield credit spread widening (`BAMLH0A0HYM2` above 5.0%) should warn of funding stress and equity drawdowns.

## Result

From `2023-12-05` to `2026-12-22` (765 trading days), `lng-credit-spread-regime` earned +9.91%/yr at 21.1% volatility (Sharpe +0.329, max drawdown −22.2%, DSR 0.717). Buy-and-hold `LNG` earned +21.88%/yr at 27.9% volatility (Sharpe +0.666, max drawdown −25.0%). The rule failed DSR (0.717 vs. 0.950) and StepM.

## Caveats

- Our local `BAMLH0A0HYM2` series starts in late 2023, giving only 765 trading days during which high-yield spreads stayed benign and never triggered a sustained credit-crisis exit.
- A longer historical OAS window covering 2008, 2015, and 2020 would test the credit-stress mechanism directly.
