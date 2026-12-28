# VGSH volatility-managed long trend

## In brief

- **Claim:** Monthly trend filtering can avoid rate-hiking drawdowns on short-term U.S. Treasuries (`VGSH`), grounded in Moreira and Muir (2017).
- **Rule:** Monthly 200-day trend on `VGSH`, volatility-scaled to 3% annualized, holding three-month Treasury bills when below trend.
- **Result:** 1.7% a year, Sharpe 0.04, max drawdown -1.1% over 2010-10-04 to 2026-12-24; rejected.

## Thesis

Buy-and-hold `VGSH` suffered a -5.87% drawdown during the 2021 to 2022 rate shock and earned a negative Sharpe ratio (-0.391) over `DTB3` from October 2010 to December 2026 (`docs/tickers/VGSH.md`). Stepping into three-month bills whenever trailing 200-day return turns negative tests whether simple trend filtering creates a positive risk-adjusted premium on 1- to 3-year Treasuries.

## Rule

At each monthly rebalance, hold `VGSH` scaled by trailing 63-day volatility to a 3% annualized target whenever trailing 200-day return is positive, and hold three-month Treasury bills otherwise.

## Results

Over 2010-10-04 to 2026-12-24, net annual return is 1.66% at 0.93% volatility, giving a Sharpe ratio of 0.044 (Sortino 0.063) and a -1.08% maximum drawdown versus 1.10% CAGR, -0.391 Sharpe, and -5.87% drawdown for buy-and-hold `VGSH`. Romano-Wolf StepM passes at 10% FWER, and FF5 plus momentum alpha is +0.19% +/- 0.21% ($R^2 = 5.5\%$). However, deflated Sharpe ratio is only 0.571 against the 0.95 gate, so the strategy is rejected.

## Caveats

The 73 bps U.S. Treasury convenience yield documented by Krishnamurthy and Vissing-Jorgensen (2012) leaves too little excess return over `DTB3` for standalone `VGSH` trend following to pass statistical significance gates.
