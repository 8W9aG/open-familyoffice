## In brief

- **Claim:** Owning `SOXX` only when semiconductors lead `QQQ` in an uptrend avoids specialized-ETF post-hype drawdowns (Moskowitz and Grinblatt, 1999; Ben-David et al., 2023).
- **Rule:** Weekly, hold `SOXX` at 20% target vol when 126-day `SOXX` return is positive and exceeds `QQQ`; else bills.
- **Result:** +9.16%/yr, Sharpe +0.598, DD −29.60%, DSR 0.999 over 6,271 days; candidate.

## Thesis

Specialized sector ETFs attract extrapolative inflows near valuation peaks and suffer long underperformance when their industry lags broad technology. Requiring `SOXX` to beat `QQQ` over 126 trading days while maintaining positive absolute momentum restricts exposure to genuine semiconductor leadership cycles, scaled to a 20% volatility target.

## Result

From `2002-01-23` to `2026-12-23` (6,271 trading days), `soxx-qqq-relative-momentum` returned +9.16%/yr at 14.05% volatility (Sharpe +0.598, max drawdown −29.60%, DSR 0.999), earning a `candidate` verdict and passing StepM. It beat buy-and-hold `SOXX` (+13.49%/yr, Sharpe +0.526, max drawdown −69.06%) by +0.072 Sharpe while cutting maximum drawdown by 39.5 percentage points and staying invested 48.2% of days. Post-1995 out-of-sample Sharpe reached +0.731.

## Caveats

- Because `SOXX` launched in 2001 after Moskowitz and Grinblatt's 1995 sample end, the entire `SOXX` history is out of sample relative to the paper, though in-sample relative to `docs/tickers/SOXX.md` (`data_through: 2026-12-23`).
- Compounded return (+9.16%/yr) sits below buy-and-hold (+13.49%/yr) because volatility targeting caps exposure near 50–60% during high-volatility AI surges.
