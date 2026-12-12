# Gold out after a shock to the 2-year yield, checked monthly

Draw `draw-1212171931` (explore, commodities, monthly). This is trial 4 in the `gold-real-yield` family.

## Thesis

**The claim.** Gold falls in the month after a sharp rise in the 2-year Treasury yield. So a rule that holds `GLD` every month, and leaves it for bills only after such a rise, beats holding `GLD`.

**The mechanism.** Gold pays no coupon, so its cost of carry is the rate that a holder gives up. The 2-year yield moves first when the market comes to expect more increases from the Fed. A sharp rise makes bills and short notes pay more, and holders who hold gold against low rates sell. A holder of gold who does not react loses to the holder who moves to bills before the price adjusts. The family's own trial, `gold-real-yield-shock-exit`, leaves gold after a shock of 0.5 point to the 10-year real yield, and was a candidate (Sharpe +0.58 against +0.49). This trial asks whether the nominal short rate, which the Fed moves directly, gives the same signal at the coarser monthly check that the draw asks for.

**The sources.**

- The main source is the `GLD` research report, `docs/tickers/GLD.md`, section 8, "Gold out after a rise in the nominal rate", with `data_through: 2026-12-10`. Its section 7 says that the quarter's news that moved gold was about US interest rates: spot gold fell to a 14-month low on 2026-11-17 "mostly because of high yields and the strong dollar". That report read the full history up to 2026-12-10, so the idea carries hindsight. The spec sets `sample_end: 2026-12-10`. The window after the source is days long, so the after-source check can say nothing yet.
- Barsky, Epstein, Lafont-Mueller and Yoo (2021), the source of the family, on the real rate as the price of gold. No page in `docs/literature/` covers it; #1066 tracks it.

**What the dependency graph says.** Section 4 of the report says that the latest build has no usable edge into `GLD`. The rule uses no graph edge.

**The exact rule.** At each monthly rebalance, hold `GLD` unless FRED's 2-year constant-maturity Treasury yield (`DGS2`) is more than 0.5 percentage point above its level 20 daily bars before; then hold bills. The 20 bars and the 0.5 point are the family's lookback and shock from `gold-real-yield-shock-exit`, not tuned here. The benchmark is `GLD` bought and held.

**The result expected.** A Sharpe ratio above `GLD`'s from 2004 to 2026, with a smaller drawdown, because the exits fall in 2022's run of rate increases, when gold went sideways.

**What refutes it.** A Sharpe ratio not above `GLD`'s over the full sample, or a Sharpe ratio below `gold-real-yield-shock-exit`'s on the same span. The monthly check might also hold too few exits to tell either way.
