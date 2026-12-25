## In brief

- **Claim:** Monthly momentum switching between `IBB` and `TLT` exploits their negative daily correlation (−0.181) across rate cycles (Lo and Thakor, 2022).
- **Rule:** Monthly, hold the stronger of `IBB` or `TLT` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +2.87%/yr, Sharpe +0.150, DD −35.71%, DSR 0.773 over 6,285 days; rejected.

## Thesis

Long-duration biotechnology cash flows and long-duration Treasuries share rate sensitivity while reacting oppositely to growth shocks. Switching monthly between `IBB` and `TLT` under a 200-day trend gate tests whether bond momentum cushions biotech drawdowns.

## Result

From `2002-01-03` to `2026-12-24` (6,285 trading days), `ibb-tlt-duration-rate-rotation` returned +2.87%/yr at 14.09% volatility (Sharpe +0.150, Sortino +0.208, max drawdown −35.71%, DSR 0.773), receiving a `rejected` verdict. Across 24 trades (81.4% time in market), it cut maximum drawdown versus equal-weight `{IBB, TLT}` (−35.71% vs. −54.63%) but gave up over two percentage points of annual return (+2.87% vs. +5.01%) and lagged on Sharpe (+0.150 vs. +0.285). Post-2021 out-of-sample Sharpe was +0.302 vs. +0.343.

## Caveats

- Both `IBB` and `TLT` suffered simultaneous rate-hike drawdowns in 2022–2023, breaking the negative correlation hedge when it was needed most.
- Neither fund carries UK HMRC reporting-fund status, compounding tax drag on switches.
