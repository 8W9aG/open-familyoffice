## In brief

- **Claim:** Monthly momentum rotation across six U.S. energy leaders captures shifting leadership across integrated, shale, and services stocks (Moskowitz and Grinblatt, 1999).
- **Rule:** Monthly, hold top 2 of `XOM`, `CVX`, `COP`, `OXY`, `SLB`, and `DVN` with positive 126-day return at 20% target vol; else bills.
- **Result:** +6.63%/yr, Sharpe +0.191, DD −50.4%, DSR 0.937 over 16,206 days; rejected.

## Thesis

Moskowitz and Grinblatt (1999) document industry momentum, and Kilian and Park (2009) show that different oil shocks reward different segments of the energy complex. Rotating monthly into the top two positive-momentum names among integrated majors (`XOM`, `CVX`), upstream producers (`COP`, `OXY`, `DVN`), and oilfield services (`SLB`) tests whether active energy rotation beats passive `1/N`.

## Result

From `1962-08-02` to `2026-12-23` (16,206 trading days), `xom-integrated-energy-rotation` returned +6.56%/yr at 17.3% volatility (Sharpe +0.187, max drawdown −50.4%, DSR 0.933), missing the 0.950 DSR gate and trailing passive `1/N` (+10.02%/yr, Sharpe +0.326, max drawdown −77.1%). Out of sample after 1995, Sharpe was +0.309 versus +0.480 for `1/N`. It held positions 80.2% of days across 46 trades and failed DSR, StepM, excess-return, and drawdown checks.

## Caveats

- Although this rotation achieved the highest DSR (0.933) among all ten `XOM` tests and trimmed max drawdown by 26.7 percentage points against `1/N`, it still surrendered 3.46%/yr in compound return.
- The six-stock universe carries survivorship bias because all six companies survived to 2026.
