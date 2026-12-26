## In brief

- **Claim:** Rotating monthly between electrification OEM `GEV` and fossil-energy major `XOM` balances energy-transition booms against carbon-risk premia (Bolton and Kacperczyk, 2023; Pástor, Stambaugh and Taylor, 2022).
- **Rule:** Monthly, hold the stronger of `GEV` or `XOM` by 126-day return when its 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** +9.21%/yr, Sharpe +0.356, DD -41.51%, DSR 0.998 over 16,142 days; candidate.

## Thesis

Bolton and Kacperczyk (2023) document higher expected returns for carbon-intensive firms, while Pástor, Stambaugh and Taylor (2022) attribute green rallies to demand shocks. Switching between `GEV` and `XOM` tests whether relative momentum adapts when markets alternate between electrification capex and hydrocarbon cash flows.

## Result

From `1962-11-02` to `2026-12-24` (16,142 trading days), `gev-xom-transition-vs-fossil-switch` returned +9.21%/yr at 15.44% volatility (Sharpe +0.356, Sortino +0.509, max drawdown −41.51%, DSR 0.998), earning a `candidate` verdict. Across 43 trades (66.4% time in market), it reduced `1/N`'s −63.59% drawdown by 22.1 percentage points while trailing `1/N` Sharpe (+0.356 vs +0.463; post-2018 OOS +0.705 vs +0.936).

## Caveats

- `GEV` enters only in 2024, so six earlier decades test `XOM` trend-following alone.
- Fails StepM and exposure null (`p = 0.804`), showing no statistically significant timing edge over passive exposure.
