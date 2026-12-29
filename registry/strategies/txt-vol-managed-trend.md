# TXT volatility-managed long-term trend

## In brief

- **Claim:** Exiting `TXT` during 200-day downtrends and scaling exposure to 20% volatility tames its 94.72% crisis drawdown and raises risk-adjusted return.
- **Rule:** Monthly, hold `TXT` when its trailing 200-day return is positive, scaled to 20% annualized volatility over 63 days, else three-month Treasury bills.
- **Result:** Net +5.07%/yr, Sharpe +0.12, max drawdown -53.7%; rejected.

## Thesis

Grounded in Moskowitz, Ooi, and Pedersen (2012), Moreira and Muir (2017), Gomes, Kogan, and Yogo (2009), and [TXT.md](../../docs/tickers/TXT.md) (`data_through: 2026-12-28`). `TXT` suffered a 94.72% peak-to-trough loss in 2007–2009 with 35.19% historical volatility and strong lag-1 absolute-return autocorrelation (0.265).

## Result

Over 1974-01-03 to 2026-12-28 (13,358 bars), net return was +5.07%/yr at 17.08% volatility (Sharpe +0.116, Sortino +0.166, max drawdown -53.70%) versus +8.06%/yr (Sharpe +0.271, max drawdown -94.74%) for `TXT` buy-and-hold. It failed both the deflated Sharpe ratio and StepM checks (FF5+Mom alpha -3.82% ± 2.21%/yr, $R^2$ 15.6%). Although post-2015 out-of-sample Sharpe beat buy-and-hold (0.440 vs. 0.364), missing violent post-recession recoveries cost 3.0 percentage points per year over 53 years.
