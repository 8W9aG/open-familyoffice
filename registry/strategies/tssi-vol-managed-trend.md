# TSSI volatility-managed trend

## In brief

- **Claim:** Volatility-managing `TSSI` above its 200-day trend cures the variance drag that crushes its arithmetic drift into +0.41%/yr CAGR.
- **Rule:** Monthly, hold `TSSI` when its 200-day return is positive, scaled to 20% annualized volatility via 63-day realized vol, else T-bills.
- **Result:** Net +3.09%/yr, Sharpe +0.18, max drawdown -44.1%; rejected.

## Thesis

Grounded in Moskowitz, Ooi, and Pedersen (2012), Moreira and Muir (2017), and [TSSI.md](../../docs/tickers/TSSI.md) (`data_through: 2026-12-28`). Cutting `TSSI`'s 201.69% full-sample volatility to 20% should remove compounding decay and avoid multi-year collapses.

## Result

Over 2006-08-02 to 2026-12-28 (5,129 bars), net return was +3.09%/yr at 15.12% volatility (Sharpe +0.184, Sortino +0.285, max drawdown -44.08%) versus +0.07%/yr (173.38% vol, Sharpe +0.646, max drawdown -99.39%) for buy-and-hold. Volatility scaling lifted geometric return by 302 bps/yr and cut drawdown by 55.3 percentage points, yet absolute risk-adjusted return remained too weak to pass DSR or StepM (`rejected`).
