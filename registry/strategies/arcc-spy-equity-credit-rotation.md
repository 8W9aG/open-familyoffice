# ARCC, SPY, and TLT equity-credit-duration rotation

## In brief

- **Claim:** Rotating across `ARCC`, `SPY`, and `TLT` captures equity, private-credit, and duration regimes while cutting max drawdown in half.
- **Rule:** Monthly, hold the top two of `ARCC`, `SPY`, and `TLT` by 126-day return when 200-day return is positive, scaled to 15% volatility, else T-bills.
- **Result:** Net +6.61%/yr, Sharpe +0.40, max drawdown -20.2%; candidate.

## Thesis

Grounded in Antonacci (2014), Erel, Flanagan, and Weisbach (2024), and [ARCC.md](../../docs/tickers/ARCC.md) (`data_through: 2026-12-28`). Because `ARCC` carries a `1.06` equity beta alongside floating-rate credit carry, rotating across `ARCC`, `SPY`, and `TLT` tests whether cross-asset momentum tames equity-credit tail risk.

## Result

Over 1993-12-02 to 2026-12-28 (8,323 bars), net return was +6.61%/yr at 12.17% volatility (Sharpe +0.400, Sortino +0.551, max drawdown -20.15%) versus +9.13%/yr (Sharpe +0.495, max drawdown -46.73%) for 1/N buy-and-hold. It passed the deflated Sharpe ratio gate (`candidate`) and cut max drawdown by more than half versus 1/N, though it trailed 1/N on Sharpe and did not pass StepM.
