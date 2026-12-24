## In brief

- **Claim:** Requiring bellwether `NVDA` to confirm `SOXX`'s 63-day uptrend improves semiconductor timing via intra-industry diffusion (Huang, O'Hara and Zhong, 2021).
- **Rule:** Weekly, hold `SOXX` at 20% target vol when both `SOXX` and `NVDA` have positive 63-day returns; else bills.
- **Result:** +4.42%/yr, Sharpe +0.258, DD −30.72%, DSR 0.902 over 6,333 days; rejected.

## Thesis

Intra-industry information diffusion and institutional industry-ETF hedging link bellwether stocks to sector ETFs. Requiring `NVDA` to confirm `SOXX`'s 63-day uptrend tests whether the modern AI leader serves as a reliable sector-wide gate across 25 years.

## Result

From `2001-10-23` to `2026-12-23` (6,333 trading days), `soxx-nvda-breadth-confirmation` returned +4.42%/yr at 14.80% volatility (Sharpe +0.258, max drawdown −30.72%, DSR 0.902), failing the DSR >= 0.95 gate and earning a `rejected` verdict. It was the only rejected strategy in the ten-strategy `SOXX` sweep, trailing buy-and-hold `SOXX` (+13.71%/yr, Sharpe +0.529, max drawdown −69.06%) by 0.271 Sharpe while staying invested 56.0% of days. Post-2016 out-of-sample Sharpe was +0.554.

## Caveats

- Before 2016 `NVDA` was a volatile graphics-chip vendor rather than the sector's dominant bellwether; its idiosyncratic drawdowns whipsawed `SOXX` and caused hindsight bias if judged only on the AI era.
- Broad upstream equipment confirmation (`soxx-wfe-equipment-lead`, Sharpe +0.458, DSR 0.989) outperformed single-leader `NVDA` confirmation by +0.200 Sharpe over the exact same 6,333 days.
