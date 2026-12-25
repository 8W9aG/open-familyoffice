# High-yield bonds while unemployment is not rising

Draw `draw-1219045337`: explore, bonds, monthly.

## In brief

- **Claim:** A high-yield bond fund held only while unemployment is not rising beats the fund held always.
- **Rule:** Each month, hold VWEHX while UNRATE's three-month mean is at or below its value a year earlier, else bills.
- **Result:** Sharpe +0.21 against VWEHX's +0.33 from 1980 to 2026, with a drawdown of 20% against 31%; rejected.

## Thesis

**Claim.** A high-yield bond fund earns its credit premium while the labour market holds, and loses it when the labour market turns. So VWEHX (Vanguard High-Yield Corporate Fund), held only while the unemployment rate is not above its level of a year earlier, earns a higher Sharpe ratio than VWEHX held always, with a smaller largest loss.

**Mechanism.** Companies with a high-yield rating default more when demand falls, and the unemployment rate is the most direct monthly measure of that fall. A rise in unemployment marks a recession that has started. Defaults come after it, and spreads widen for months as holders who must keep an investment-grade book, or who meet redemptions, sell. The unemployment rate is persistent: once its three-month mean is above its value of a year ago, it usually keeps rising for many months. The losers are the holders who stay in the fund through the turn of the cycle, and the forced sellers who give the spread to the buyers that come back later. The signal is slow and public. It cannot catch a sudden shock (March 2020), and it comes back late after the trough, because unemployment lags the recovery. So it can give back part of the rebound.

**Sources.** No source tests this rule on high-yield bonds, so the gate and its windows are the unit's own. The gate (the three-month mean of UNRATE against its value twelve months earlier) is the one that `tlt-unemployment-trend` takes from the growth theme of Brooks (2017), with the opposite sign: there, rising unemployment is good for Treasuries; here, it is bad for credit. `docs/literature/expected-returns-ilmanen.md` puts credit among the premia that earn by losing in bad times, which is the risk this gate tries to step aside from. The rule does not rest on a source's sample, so it sets no `source` and no after-source split.

**The dependency graph.** No ticker report covers VWEHX or UNRATE in `docs/tickers/`. Both are members of the graph (`registry/graphs/all.json`). The edges suggested from the build as of 2020-01-01 (`registry/graphs/suggested-edges.json`) name no edge from UNRATE onto VWEHX or HYG: the monthly edges onto VWEHX come from CPIAUCSL (lag 3, sign −1), which `vwehx-cpi-easing` already uses. So the thesis uses no edge of the graph.

**Rule.** At the start of each month, hold VWEHX, with distributions reinvested, while the three-month mean of FRED's unemployment rate (UNRATE, as known then) less the same mean twelve monthly values earlier is at or below zero. Otherwise hold three-month Treasury bills. Parameters: `smooth: 3`, `year: 12`, `zero: 0`. The benchmark is VWEHX bought and held.

**Expected result.** A net Sharpe ratio above VWEHX's over the full sample, with a smaller largest loss, chiefly from stepping out in 2008. The fund should be held in about three months of four.

**Refuted if** the net Sharpe ratio is not above VWEHX's, or the largest loss is not smaller, or the deflated Sharpe ratio fails.

## Result

The harness ran the spec over 1980-02-04 to 2026-12-17 (11,814 daily bars), with the rule checked at the start of each month. The verdict is **rejected**. The thesis did not hold.

| | Strategy, net | VWEHX bought and held |
|---|---|---|
| Return a year | +5.2% | +6.3% |
| Volatility | 4.1% | 5.4% |
| Sharpe ratio | +0.21 | +0.33 |
| Largest loss | −19.7% | −31.4% |

- The largest loss was smaller, as expected. The Sharpe ratio was lower, which refutes the claim.
- The deflated Sharpe ratio is 0.927 over 1 trial, under the level of 0.95. StepM does not reject a zero alpha. The excess over the benchmark after costs and tax is negative.
- It held the fund 65% of the time, less than the three months in four expected. Its in-market return nearly matched the fund's (in-market excess −0.00015% a bar), and it sat at the 12th percentile of random timing with the same exposure (p = 0.88). So the gate chose no better months than chance.

**Why it failed.** The gate is late at both ends. Unemployment rises after spreads have widened and falls long after they have narrowed, so the bills spells covered more rebound than loss. VWEHX against bills in each spell out of the fund:

| Out of the fund from | VWEHX | Bills |
|---|---|---|
| 1980-02 | +1.1% | +22.8% |
| 1981-12 | +33.6% | +19.9% |
| 1990-05 | +43.8% | +15.6% |
| 1996-03 | −1.2% | +1.4% |
| 2001-04 | +13.0% | +4.7% |
| 2007-12 | +16.9% | +1.9% |
| 2020-06 | +9.9% | +0.2% |
| 2023-09 | +22.0% | +14.3% |

Even the 2008 spell lost to the fund: the gate stepped out in December 2007 but stayed in bills until October 2010, through the 2009 rebound. In 2020 the gate turned only in June, after the March loss and through the recovery. Only the high bill rates of 1980–81 and the short spell of 1996 paid. Other macro gates on this fund did better because they read series that lead the cycle: `vwehx-lending-standards` (bank lending standards, Sharpe +0.75 against +0.49) and `vwehx-curve-inversion-exit` (the inverted yield curve, +0.59 against +0.37) both reached paper trade. Unemployment lags the cycle, so it is the wrong clock for a high-yield fund.

## What it did without

- UNRATE is read as known then, but the unemployment rate is a coincident or lagging measure of the cycle. A forecast of growth, or of defaults, would turn earlier.

## Literature

The gate comes from the growth theme of Brooks (2017), which #1541 already plans to review. No new literature issue was opened.
