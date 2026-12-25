## In brief

- **Claim:** Medium-horizon outperformance of `XOM` over supermajor peer `CVX` signals persistent capital-allocation leadership (Misund, 2016).
- **Rule:** Weekly, hold `XOM` at 20% target vol when 126-day `XOM` return is positive and beats `CVX`; else bills.
- **Result:** +3.31%/yr, Sharpe −0.056, DD −43.0%, DSR 0.327 over 16,223 days; rejected.

## Thesis

`XOM` and `CVX` are the two U.S. integrated oil supermajors, with a 0.704 daily return correlation since 1962. If project execution, refining scale, and capital discipline create persistent relative momentum, holding `XOM` when it leads `CVX` over 126 days should outperform buy-and-hold.

## Result

From `1962-07-10` to `2026-12-23` (16,223 trading days), `xom-cvx-supermajor-momentum` earned +3.31%/yr at 11.1% volatility (Sharpe −0.056, max drawdown −43.0%, DSR 0.327), trailing buy-and-hold `XOM` (+11.58%/yr, Sharpe +0.409, max drawdown −63.6%). Out of sample after 2013, Sharpe was +0.271 versus +0.399 for buy-and-hold. It held `XOM` 33.9% of days across 198 trades and failed DSR, StepM, excess-return, and trading-speed checks.

## Caveats

- Over 65 years, `XOM` versus `CVX` relative momentum produced a negative Sharpe ratio and trailed its direct mean-reversion counterpart (`xom-cvx-pairs-reversion`, Sharpe +0.093) by 0.149 Sharpe.
- Switching into bills two-thirds of the time forfeited decades of steady dividend compounding across both supermajors.
