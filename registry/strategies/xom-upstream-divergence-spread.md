## In brief

- **Claim:** Integrated `XOM` outperforming pure-play upstream producer `OXY` signals downstream margin support and defensive quality (Misund, 2016).
- **Rule:** Weekly, hold `XOM` at 20% target vol when 63-day `XOM` return beats `OXY` and 126-day `XOM` return is positive; else bills.
- **Result:** +2.96%/yr, Sharpe −0.003, DD −33.8%, DSR 0.491 over 11,270 days; rejected.

## Thesis

Misund (2016) shows that vertically integrated majors experience lower earnings volatility than pure-play exploration and production companies. Comparing `XOM` against upstream-heavy Occidental Petroleum (`OXY`) tests whether holding `XOM` during periods of integrated relative strength captures defensive compounding while avoiding upstream busts.

## Result

From `1982-04-06` to `2026-12-23` (11,270 trading days), `xom-upstream-divergence-spread` returned +2.96%/yr at 11.7% volatility (Sharpe −0.003, max drawdown −33.8%, DSR 0.491), trailing buy-and-hold `XOM` (+12.57%/yr, Sharpe +0.487, max drawdown −63.6%). Out of sample after 2013, Sharpe was +0.279 versus +0.399 for buy-and-hold. It stayed invested 36.0% of days across 162 trades and failed DSR, StepM, and excess-return checks.

## Caveats

- The rule cut maximum drawdown nearly in half (−33.8% vs −63.6%), confirming that integrated relative strength avoids the worst upstream crashes, but earned zero excess return over Treasury bills.
- During strong crude bull markets, higher-beta upstream stocks like `OXY` lead `XOM`, forcing this filter into cash precisely when `XOM` also rallies.
