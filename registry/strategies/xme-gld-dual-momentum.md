# XME and GLD dual-momentum rotation

## In brief

- **Claim:** Monthly dual-momentum switching between `XME` and `GLD` rotates into leveraged miners during booms and gold or bills in busts.
- **Rule:** Monthly hold the 126-day leader between `XME` and `GLD` if its 200-day return is positive, targeting 15% vol.
- **Result:** 2005-10-04 to 2026-12-30: +4.61%/yr, 13.88% vol, Sharpe +0.27, max drawdown -43.13%; rejected.

## Thesis

Grounded in Cuddington and Jerrett (2008), Antonacci (2014), and `docs/tickers/XME.md` (`data_through: 2026-12-30`). Winner-take-all dual momentum aims to ride `XME` during industrial super-cycle upswings and shelter in `GLD` or three-month Treasury bills during downturns.

## Evidence

Over 5,343 bars (`2005-10-04` to `2026-12-30`), the strategy returned `+4.61%/yr` with `13.88%` volatility, Sharpe `+0.27`, and max drawdown `-43.13%`, trailing both `1/N` (`+8.21%/yr`, Sharpe `+0.38`, max drawdown `-65.32%`) and the continuous inverse-volatility barbell on the exact same two tickers (`xme-gld-convexity-barbell`, Sharpe `+0.38`, max drawdown `-36.87%`). Market beta was `+0.191 ± 0.021` ($R^2 = 0.133$) with alpha `+1.74% ± 2.81%`. Both DSR (`0.890` vs `0.95`) and StepM failed.

## Next

Keep `xme-gld-dual-momentum` rejected: binary switching amplifies whipsaws between volatile miners and bullion compared with continuous inverse-volatility risk budgeting.
