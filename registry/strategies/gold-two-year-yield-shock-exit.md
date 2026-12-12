# Gold out after a shock to the 2-year yield, checked monthly

Draw `draw-1212171931` (explore, commodities, monthly). This is trial 4 in the `gold-real-yield` family.

## In brief

- **Claim:** Gold falls in the month after a sharp rise in the 2-year Treasury yield, so leaving gold only then beats holding it.
- **Rule:** Each month, hold GLD unless the 2-year yield rose over 0.5 point in 20 days, else bills.
- **Result:** Sharpe +0.52 against GLD's +0.50 from 2004 to 2026, with a drawdown of 46% against 46%; candidate.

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

## Result

**The test.** `uv run python scripts/backtest.py gold-two-year-yield-shock-exit`, from 2004-12-02 to 2026-12-11, 5,542 daily periods, with monthly rebalances. Then `--family` reran the four members of `gold-real-yield`. No earlier member's verdict or Sharpe ratio changed: `gold-real-yield` is rejected (+0.47), `gold-real-yield-12m` is rejected (+0.24), and `gold-real-yield-shock-exit` is a candidate (+0.59).

**The verdict: candidate.** It returned 9.8% a year with a Sharpe ratio of +0.52, against 9.6% and +0.50 for `GLD` bought and held. The largest drawdown is 45.6% for both, because no exit fell in gold's fall from 2011 to 2015. The deflated Sharpe ratio is 0.95. Costs were 7.4% in total. The rule was in the market 97% of the time.

**The exits.** The rule left gold seven times, each for one month:

| Out of gold | `GLD` in that month |
| --- | --- |
| 2008-05 | +3.4% |
| 2022-04 | −3.0% |
| 2022-07 | −2.5% |
| 2022-10 | −3.8% |
| 2023-03 | +10.1% |
| 2024-11 | −3.4% |
| 2026-10 | −6.1% |

Gold fell in five of the seven months. But the 2026-10 exit is in the report's own quarter, the quarter whose news gave the idea. Over the whole sample, the rule ends with 5.2% more wealth than `GLD` (7.90 against 7.51 times its start). Bills in place of a 6.1% fall in that one month give about 6.5%. So without the 2026-10 exit, the rule would trail `GLD`.

**Did the thesis hold? No, though the verdict is candidate.**

- Its Sharpe ratio is above `GLD`'s, but only by 0.02. The mean excess over `GLD` after costs and tax is −0.009% a period, so the "excess after costs and tax" check fails. StepM does not reject a zero alpha. The exposure null puts it at the 55th percentile (p = 0.45): random exits of the same length do as well.
- Its Sharpe ratio is below `gold-real-yield-shock-exit`'s (+0.59), and its drawdown is larger (46% against 38%). The second refutation in the thesis holds. The 2-year yield checked monthly is a weaker exit signal than the 10-year real yield checked weekly.
- The drawdown is not smaller, against the expected result.

**After the source.** The split is at 2026-12-10, the report's `data_through`. Only one period comes after it, so the check is too short to say anything.

## What it did without

- **Seven exits.** A monthly check and a 0.5-point shock leave very few events. The family's lookback and shock were kept, not tuned, so no other levels were tried here.
- **Spot gold before 2004.** `GLD` starts in November 2004. The rate shocks of 1979 to 1981 and 1994 are not in the sample. The family's `wanted` entry for the LBMA gold price covers this.

## Literature

The thesis cites the `GLD` report, which is in the repo, and Barsky, Epstein, Lafont-Mueller and Yoo (2021), which #1066 covers. No new literature issue was opened.
