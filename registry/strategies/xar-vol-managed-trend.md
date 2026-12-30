# XAR volatility-managed time-series trend

## In brief

- **Claim:** Combining a 200-day trend filter with 16% inverse-volatility scaling on `XAR` exploits volatility clustering to trim defense drawdowns.
- **Rule:** Monthly, hold `XAR` scaled to 16% annualized volatility (63-day window) only when trailing 200-day return exceeds zero; hold bills otherwise.
- **Result:** Net +9.79%/yr, Sharpe +0.58, max drawdown -40.54%, DSR 0.986, StepM fail; candidate.

## Thesis

`docs/tickers/XAR.md` (`data_through: 2026-12-29`) records strong absolute-return autocorrelation (0.264 at lag 1, 0.242 at lag 5). Grounded in Moskowitz, Ooi, and Pedersen (2012) and Moreira and Muir (2017), trend filtering with volatility targeting should reduce deep aviation drawdowns while preserving long-run defense compounding.

## Result

Net annual return reached +9.79% at 15.16% volatility (+0.579 Sharpe vs +0.705 buy-and-hold), trimming max drawdown modestly from -46.42% to -40.54% at +0.555 market beta (`FF5 + momentum` alpha +1.15% ± 3.12%). DSR passes (0.986), while StepM fails because the 28-day COVID aviation crash hit faster than a monthly 200-day filter could exit.
