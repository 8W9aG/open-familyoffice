## In brief

- **Claim:** Positive WTI crude oil momentum leads `XOM` equity returns with a tradable lag (Driesprong, Jacobsen, and Maat, 2008).
- **Rule:** Weekly, hold `XOM` at 20% target vol when trailing 21-day and 63-day `DCOILWTICO` returns are both positive; else bills.
- **Result:** +2.93%/yr, Sharpe +0.038, DD −38.2%, DSR 0.596 over 10,253 days; rejected.

## Thesis

Driesprong, Jacobsen, and Maat (2008) document delayed equity-market reactions to oil price changes, whereas Jones and Kaul (1996) find that U.S. stock prices rationally absorb oil cash-flow shocks. Holding `XOM` only when WTI crude oil (`DCOILWTICO`) exhibits aligned 21-day and 63-day upward momentum directly tests which hypothesis governs an integrated oil supermajor.

## Result

From `1986-04-15` to `2026-12-23` (10,253 trading days), `xom-oil-equity-lead-lag` returned +2.93%/yr at 11.7% volatility (Sharpe +0.038, max drawdown −38.2%, DSR 0.596), trailing buy-and-hold `XOM` (+11.25%/yr, Sharpe +0.457, max drawdown −63.6%). Out of sample after 2003, Sharpe was +0.186 versus +0.497 for buy-and-hold. It held `XOM` 39.3% of days across 177 trades and failed DSR, StepM, and excess-return checks.

## Caveats

- The near-zero Sharpe (+0.038 over 40 years) strongly supports Jones and Kaul (1996): `XOM` prices crude oil news contemporaneously rather than with a multi-week lag.
- Exiting whenever crude oil pulls back over 21 days misses `XOM`'s dividend yield and downstream refining resilience.
