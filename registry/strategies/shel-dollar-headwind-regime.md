## In brief

- **Claim:** Owning `SHEL` only when the trade-weighted US dollar falls avoids currency headwinds on dollar-priced energy (Driesprong, Jacobsen, and Maat, 2008).
- **Rule:** Weekly, hold `SHEL` at 20% target vol when 63-day `DTWEXBGS` return is negative and 126-day `SHEL` return is positive; else bills.
- **Result:** +1.68%/yr, Sharpe +0.049, DD −40.19%, DSR 0.588 over 5,209 days; rejected.

## Thesis

Crude oil, LNG cargoes, and `SHEL`'s NYSE ADR all price in US dollars, giving `SHEL` a −0.292 daily correlation with `DTWEXBGS` over 2006–2026. Restricting exposure to weakening-dollar uptrends tests whether currency tailwinds improve net risk-adjusted returns.

## Result

From `2006-04-11` to `2026-12-23` (5,209 trading days), `shel-dollar-headwind-regime` returned +1.68%/yr at 11.14% volatility (Sharpe +0.049, max drawdown −40.19%, DSR 0.588), earning a `rejected` verdict. It cut maximum drawdown by 27.6 percentage points versus buy-and-hold `SHEL` (+6.35%/yr, Sharpe +0.306, max drawdown −67.76%), but staying invested only 34.8% of days forfeited too much dividend compounding.

## Caveats

- During the 2022–2023 energy surge, `SHEL` rallied sharply alongside a strengthening US dollar, causing the dollar filter to miss major gains.
- Exposure-null testing (`p = 0.802`) shows no timing skill beyond random exposure.
