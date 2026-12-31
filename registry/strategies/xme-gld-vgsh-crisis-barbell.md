# XME, GLD, and VGSH crisis-barbell triad

## In brief

- **Claim:** Pairing `XME`, `GLD`, and short Treasuries (`VGSH`) under inverse-volatility trend rules targets ultra-low beta and tight drawdown control.
- **Rule:** Monthly hold tickers with positive 200-day return, weighted by inverse 63-day volatility to an 8% volatility target.
- **Result:** 2005-10-04 to 2026-12-30: +2.72%/yr, 5.86% vol, Sharpe +0.18, max drawdown -21.18%; rejected.

## Thesis

Grounded in Brennan and Schwartz (1985), Fama and French (1988), Moreira and Muir (2017), and `docs/tickers/XME.md` (`data_through: 2026-12-30`). Replacing intermediate Treasuries (`VGIT`) with short-duration Treasuries (`VGSH`) avoids 2022 duration losses while keeping equity beta near zero.

## Evidence

Over 5,343 bars (`2005-10-04` to `2026-12-30`), the strategy achieved the lowest market beta among long-only triads (`+0.066 ± 0.009`, $R^2 = 0.100$) and cut max drawdown from `-60.17%` (`1/N`) to `-21.18%`. However, inverse-volatility weighting concentrated capital heavily in low-volatility `VGSH`, depressing annualized return to `+2.72%/yr` (`5.86%` volatility, Sharpe `+0.18` vs `1/N` `+0.36`, alpha `+0.36% ± 1.21%`). Both DSR (`0.803` vs `0.95`) and StepM failed.

## Next

Keep `xme-gld-vgsh-crisis-barbell` rejected: ultra-low-volatility short Treasuries crowd out the risky sleeves under inverse-volatility weighting, leaving insufficient return over cash.
