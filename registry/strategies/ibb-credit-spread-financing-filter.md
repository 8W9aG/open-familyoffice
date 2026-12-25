## In brief

- **Claim:** Filtering `IBB` by US high-yield credit spreads avoids biotech multiple compression during tight external financing regimes (Lo and Thakor, 2022).
- **Rule:** Weekly, hold `IBB` at 15% target vol when its 200-day return is positive and `BAMLH0A0HYM2` sits below its 126-day mean, else bills.
- **Result:** +2.72%/yr, Sharpe −0.081, DD −18.86%, DSR 0.449 over 647 days; rejected.

## Thesis

Lo and Thakor (2022) argue that pre-revenue and growth biotech valuations rely heavily on external capital supply. Holding `IBB` only when high-yield option-adjusted spreads (`BAMLH0A0HYM2`) remain below their trailing 126-day average tests whether credit-spread gating protects against funding freezes.

## Result

From `2024-05-29` to `2026-12-24` (647 trading days), `ibb-credit-spread-financing-filter` returned +2.72%/yr at 11.14% volatility (Sharpe −0.081, Sortino −0.114, max drawdown −18.86%, DSR 0.449), receiving a `rejected` verdict. Across 13 trades (50.7% time in market), it missed most of `IBB`'s 2024–2026 recovery, trailing buy-and-hold `IBB` (+21.84%/yr, Sharpe +0.865, max drawdown −24.88%) by over 19 percentage points per year.

## Caveats

- Local store coverage for `BAMLH0A0HYM2` begins in May 2024, restricting the test window to 647 bars during a benign credit expansion and excluding the 2008 and 2022–2023 credit stress episodes.
- Weekly spread crossings caused repeated whipsaws and missed sharp V-shaped biotech rebounds.
