# High-yield bonds while unemployment is not rising

Draw `draw-1219045337`: explore, bonds, monthly.

## Thesis

**Claim.** A high-yield bond fund earns its credit premium while the labour market holds, and loses it when the labour market turns. So VWEHX (Vanguard High-Yield Corporate Fund), held only while the unemployment rate is not above its level of a year earlier, earns a higher Sharpe ratio than VWEHX held always, with a smaller largest loss.

**Mechanism.** Companies with a high-yield rating default more when demand falls, and the unemployment rate is the most direct monthly measure of that fall. A rise in unemployment marks a recession that has started. Defaults come after it, and spreads widen for months as holders who must keep an investment-grade book, or who meet redemptions, sell. The unemployment rate is persistent: once its three-month mean is above its value of a year ago, it usually keeps rising for many months. The losers are the holders who stay in the fund through the turn of the cycle, and the forced sellers who give the spread to the buyers that come back later. The signal is slow and public. It cannot catch a sudden shock (March 2020), and it comes back late after the trough, because unemployment lags the recovery. So it can give back part of the rebound.

**Sources.** No source tests this rule on high-yield bonds, so the gate and its windows are the unit's own. The gate (the three-month mean of UNRATE against its value twelve months earlier) is the one that `tlt-unemployment-trend` takes from the growth theme of Brooks (2017), with the opposite sign: there, rising unemployment is good for Treasuries; here, it is bad for credit. `docs/literature/expected-returns-ilmanen.md` puts credit among the premia that earn by losing in bad times, which is the risk this gate tries to step aside from. The rule does not rest on a source's sample, so it sets no `source` and no after-source split.

**The dependency graph.** No ticker report covers VWEHX or UNRATE in `docs/tickers/`. Both are members of the graph (`registry/graphs/all.json`). The edges suggested from the build as of 2020-01-01 (`registry/graphs/suggested-edges.json`) name no edge from UNRATE onto VWEHX or HYG: the monthly edges onto VWEHX come from CPIAUCSL (lag 3, sign −1), which `vwehx-cpi-easing` already uses. So the thesis uses no edge of the graph.

**Rule.** At the start of each month, hold VWEHX, with distributions reinvested, while the three-month mean of FRED's unemployment rate (UNRATE, as known then) less the same mean twelve monthly values earlier is at or below zero. Otherwise hold three-month Treasury bills. Parameters: `smooth: 3`, `year: 12`, `zero: 0`. The benchmark is VWEHX bought and held.

**Expected result.** A net Sharpe ratio above VWEHX's over the full sample, with a smaller largest loss, chiefly from stepping out in 2008. The fund should be held in about three months of four.

**Refuted if** the net Sharpe ratio is not above VWEHX's, or the largest loss is not smaller, or the deflated Sharpe ratio fails.
