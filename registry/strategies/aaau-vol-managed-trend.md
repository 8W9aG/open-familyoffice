# AAAU volatility-managed trend

## In brief

- **Claim:** Scaling `AAAU` by realized volatility during uptrends exploits gold's asymmetric upside volatility to halve drawdowns.
- **Rule:** Monthly, hold `AAAU` when its 200-day return is positive, scaled by 63-day volatility to a 14% target, else T-bills.
- **Result:** Net +12.84%/yr, Sharpe +0.77, max drawdown -17.5%; candidate.

## Thesis

Grounded in Moskowitz, Ooi, and Pedersen (2012), Moreira and Muir (2017), Baur (2012), and [AAAU.md](../../docs/tickers/AAAU.md) (`data_through: 2026-12-29`). Gold displays moderate volatility clustering (`0.154` lag-1 and `0.184` lag-5 absolute-return autocorrelation) and spikes in volatility during parabolic rallies. Scaling exposure inversely to 63-day volatility trims risk before sharp reversals like January 2026.

## Result

Over 2019-07-02 to 2026-12-29 (1,884 bars), net return was +12.84%/yr at 12.95% volatility (Sharpe +0.768, Sortino +1.084, max drawdown -17.54%) versus +12.91%/yr at 18.40% volatility (Sharpe +0.603, max drawdown -34.73%) for `AAAU` buy-and-hold. It passed both DSR (0.982) and StepM (`candidate`), matching passive return while cutting maximum drawdown in half.
