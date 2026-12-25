# PBR governance re-rating spread over XOM and CVX

## In brief

- **Claim:** Relative strength of `PBR` over private supermajors `XOM` and `CVX` identifies commercial-governance regimes while avoiding state-interference drawdowns (Shleifer and Vishny, 1994).
- **Rule:** Each week hold `PBR` scaled to a 25% volatility target whenever `PBR`'s trailing 63-day return is positive and exceeds both `XOM` and `CVX`; otherwise hold three-month Treasury bills.
- **Result:** Across 2000-11-14 to 2026-12-21 (6,564 days), the rule compounded at +4.87%/yr (Sharpe +0.252, DSR 0.901, max drawdown -45.7%) versus +9.55%/yr (Sharpe +0.393, max drawdown -95.4%) for buy-and-hold `PBR`; rejected.

## Thesis

Petrobras trades at a structural valuation discount to private supermajors `XOM` and `CVX` because the Brazilian state controls voting shares and can impose non-commercial objectives (`docs/literature/politicians-and-firms.md`). Multi-year reform periods narrow that discount, whereas corruption scandals and fuel-subsidy disputes widen it.

## Test

Each week the rule checks whether `PBR`'s trailing 63-day return is positive and beats both `XOM` and `CVX`. When true, it holds `PBR` scaled to a 25% annualized volatility target over a 63-day window; otherwise it holds three-month Treasury bills.

## Findings

This was the strongest of the ten `PBR` strategies tested and came closest to the 0.95 DSR bar (DSR 0.908). It cut `PBR`'s -95.4% peak-to-trough collapse in half (-45.6% max drawdown) at 17.06% annualized volatility and 43.5% time in market. However, stepping into cash more than half the time forfeited `PBR`'s dividend-heavy total return, leaving net Sharpe (+0.260) below buy-and-hold (+0.392) and failing the exposure-null test (`p = 0.623`).
