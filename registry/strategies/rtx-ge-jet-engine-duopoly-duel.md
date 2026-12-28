# RTX versus GE jet-engine duopoly duel

## In brief

- **Claim:** Rotating between commercial jet-engine rivals `RTX` (Pratt & Whitney) and `GE` (GE Aerospace) captures propulsion-cycle leadership while sidestepping single-maker recalls (Menzly and Ozbas, 2010).
- **Rule:** Each month hold the stronger of `RTX` or `GE` by trailing 126-day return when its trailing 200-day return exceeds zero, scaled to a 15% annualized volatility target, holding three-month Treasury bills otherwise.
- **Result:** +8.56%/yr net, Sharpe +0.33, max drawdown -34.7% versus 1/N Sharpe +0.40 and -70.8% drawdown over 1962–2026; candidate.

## Thesis

`RTX` and `GE` form the narrowbody commercial propulsion duopoly (GTF versus LEAP) and share a 0.508 post-merger daily correlation (`docs/tickers/RTX.md`). Grounded in Menzly and Ozbas (2010) and Antonacci (2014), switching monthly between the two tests whether momentum captures engine-program winners and avoids idiosyncratic recalls like the 2023 GTF crisis.

## Result

Over 16,142 trading days (`1962-11-02` to `2026-12-24`), this was the strongest drawdown-controlled strategy in the `RTX` suite, earning `candidate` status with +8.56%/yr net, 14.32% volatility, a net Sharpe of +0.325, and a -34.70% maximum drawdown (cutting `1/N`'s -71.21% drawdown by 51%). It cleared DSR (0.995 vs. 0.95), maximum drawdown, and trading speed (12% cost drag). It trailed `1/N` on Sharpe (+0.325 vs. +0.381), posted -0.78% ± 1.50% FF5+momentum alpha ($R^2 = 27.0\%$), and failed StepM and excess-after-costs.
