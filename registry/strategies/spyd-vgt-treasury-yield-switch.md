## In brief

- **Claim:** Switching between `VGT` and `SPYD` on the 10-year Treasury yield (`DGS10`) matches long-duration tech to falling rates and high-dividend value to rising rates (Dechow, Sloan, and Soliman, 2004).
- **Rule:** Weekly, hold `VGT` when the 21-day mean of `fred.DGS10` is at or below its 252-day median, and hold `SPYD` otherwise.
- **Result:** +16.38%/yr, Sharpe +0.815, DD −31.90%, DSR 0.997 over 2,807 days; candidate.

## Thesis

Long-duration technology equities (`VGT`) outperform when discount rates fall, whereas short-duration high-dividend value (`SPYD`) resists rising-rate compressions such as 2022. Staying 100% invested and switching weekly on `fred.DGS10` versus its 252-day median avoids the cash drag of bill-gated momentum rules.

## Result

From `2015-10-27` to `2026-12-24` (2,807 trading days), `spyd-vgt-treasury-yield-switch` returned +16.38%/yr at 20.78% volatility (Sharpe +0.815, Sortino +1.178, max drawdown −31.90%, DSR 0.997), earning a `candidate` verdict. It beat 1/N `{SPYD, VGT}` on annual return (+16.38% vs. +14.72%/yr), Sharpe (+0.815 vs. +0.774), and max drawdown (−31.90% vs. −39.22%), though the monthly Sharpe gap did not pass StepM or excess-after-costs-and-tax significance.

## Caveats

- Outperformance concentrates in the 2022–2023 inflation and rate-hiking cycle when `SPYD` held flat while `VGT` sold off; in a low-volatility falling-rate decade, static `VGT` dominates.
- `SPYD` is not a UK HMRC reporting fund, whereas `VGT` has reporting status since 2010, creating asymmetric UK tax drag on switches.
