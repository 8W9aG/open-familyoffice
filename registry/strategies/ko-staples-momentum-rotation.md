## In brief

- **Claim:** Rotating into the strongest consumer-staples leaders captures persistent brand pricing power (Moskowitz and Grinblatt, 1999; Madden, Fehle and Fournier, 2006).
- **Rule:** Monthly, hold the top 2 of `{KO, PEP, PG, CL.N, WMT, MO}` by positive 126-day return at 20% target vol; else bills.
- **Result:** +9.07%/yr, Sharpe +0.320, DD −58.4%, DSR 0.995 over 16,206 days; candidate.

## Thesis

Leadership inside mega-cap consumer staples rotates across beverage concentrates (`KO`), snacks (`PEP`), household goods (`PG`, `CL.N`), discount retail (`WMT`), and tobacco (`MO`). Selecting the top two 126-day winners each month tests whether cross-sectional momentum improves upon equal-weighted staples.

## Result

From `1962-08-02` to `2026-12-23` (16,206 trading days), `ko-staples-momentum-rotation` returned +9.07%/yr at 16.9% volatility (Sharpe +0.320, max drawdown −58.4%, DSR 0.995), earning a `candidate` verdict. Out of sample after 1995, Sharpe was +0.548. It stayed invested 92.7% of days but trailed the equal-weight `1/N` benchmark (+14.40%/yr, Sharpe +0.594, max drawdown −56.5%) and failed StepM, drawdown, and excess-return checks.

## Caveats

- The six-stock `1/N` benchmark is a 64-year survivorship-conditioned compounding basket (+14.40%/yr); concentrating into two names sacrifices diversification and dividend compounding across the other four franchises.
- Monthly turnover and 20% volatility scaling trim long-run compound growth by more than five percentage points per year relative to `1/N`.
