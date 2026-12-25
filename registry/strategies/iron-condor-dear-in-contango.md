# Sell the S&P 500 iron condor when options are dear and the VIX curve slopes up

Draw `draw-1224193255`: a revise draw for `iron-condor-when-options-dear`, a monthly strategy in the options market. I commit this thesis before any test. It is the fourth trial of the `cboe-cndr-variance-premium` family.

## In brief

- **Claim:** Adding a VIX contango gate cuts crisis losses on the monthly variance-premium iron condor and beats bills.
- **Rule:** Each month, hold `CBOE-CNDR` when `VIXCLS` exceeds 21-day `SPY` volatility and sits below `VXVCLS`, else bills.
- **Result:** Return of +0.9% a year against bills' +1.5% from 2008 to 2026, with a drawdown of 14%; rejected.

## The claim

At the start of each month, hold `CBOE-CNDR` only when two conditions hold together. `CBOE-CNDR` holds Treasury bills, sells a one-month 20-delta put and call on the S&P 500, and buys a 5-delta put and call. First, the VIX (`VIXCLS`) is above the realised volatility of `SPY` over the last 21 trading days. Second, the VIX (`VIXCLS`) is below Cboe's three-month volatility index (`VXVCLS`). Hold three-month Treasury bills otherwise. After costs, this rule earns a higher net Sharpe ratio than `CBOE-CNDR` bought and held on the same days. It also cuts maximum drawdown and beats three-month Treasury bills.

## What failed in the parent, and what this changes

`iron-condor-when-options-dear` held `CBOE-CNDR` each month whenever `VIXCLS` exceeded `SPY`'s 21-day realised volatility. The harness rejected it (Sharpe +0.22 against +0.19 for `CBOE-CNDR`, drawdown 16.5% against 24.5%, deflated Sharpe ratio 0.750 over 3 trials). Two earlier family members failed for related reasons: `cboe-cndr-variance-premium` checked the same sign each quarter, and `iron-condor-premium-above-normal` required the gap to exceed its five-year median.

Two concrete weaknesses drove the failure of `iron-condor-when-options-dear`:

- **Backward-looking realised volatility lags sudden shocks.** At the start of a selloff, 30-day implied volatility (`VIXCLS`) jumps immediately while 21-day realised volatility still averages recent calm days. The ratio `VIXCLS / RV_21` therefore stays above one and often widens right as stress starts. The parent held the condor into major loss months including January and October 2008, May 2010, August 2011, and October 2014. The third family member (`iron-condor-premium-above-normal`) worsened this flaw by selecting only the widest post-scare gaps.
- **The filter stayed on too often.** `VIXCLS` exceeded 21-day realised volatility in 85% of months, leaving the rule close to buy-and-hold `CBOE-CNDR`.

This revision keeps the ticker (`CBOE-CNDR`), the monthly rebalance, the benchmark (`cash`), and the exact variance-premium condition of `iron-condor-when-options-dear`. It adds one parameter-free, forward-looking gate: the VIX term structure must slope up (`VIXCLS < VXVCLS`). When near-term stress strikes, 30-day implied volatility rises above 93-day implied volatility at once, without waiting 21 days for realised volatility to catch up.

## The mechanism

Index option sellers earn the variance risk premium because buyers overpay for crash protection and leverage relative to subsequent realised variance. An iron condor harvests that premium on both tails while capping monthly loss through the bought 5-delta wings.

Combining the variance-premium gate with the VIX term-structure gate separates two regimes:

- **Calm positive-premium months (`VIXCLS > RV_21` and `VIXCLS < VXVCLS`).** Near-term options price in more volatility than stocks just realised. One-month implied volatility sits below three-month implied volatility, so the market expects no immediate crisis. Who loses: hedgers and structured-product buyers who pay an insurance premium in normal markets.
- **Acute stress months (`VIXCLS >= VXVCLS`).** Investors bid up one-month protection above three-month protection because a large move is already under way. A short iron condor loses rapidly when realised moves jump beyond the 20-delta strikes. Stepping into bills during curve inversion avoids selling into active turbulence.

The case against this rule is strong:

- **Monthly sampling can miss fast inversions.** The rule checks the VIX curve only at the start of each month. A crash that starts mid-month still hits the held condor before the next rebalance.
- **Rebounds pay the richest premiums.** When the curve inverts after a sharp drop, implied volatility is high and subsequent calm months often pay the largest variance premiums. Leaving during inversion can miss those recoveries.
- **Costs and wings remain a drag.** `CBOE-CNDR` buys 5-delta wings where implied volatility skew is steepest and pays 4.9 basis points per monthly roll (about 0.6% a year). Since 2015, the unconditioned index trailed bills.
- **Shorter sample.** `VXVCLS` starts in December 2007, so this test covers 2007 to 2026. It excludes the 1993 to 2007 span where `CBOE-CNDR` earned all of its historical excess return.

## The sources

- Carr, P. and Wu, L. (2009). Variance Risk Premiums. *Review of Financial Studies* 22(3). Reviewed in `docs/literature/variance-risk-premiums.md`. This is the main source, inherited from `iron-condor-when-options-dear`. Its S&P 500 sample ends on 2003-02-28, and the paper published online on 2008-04-10. It documents the 30-day variance risk premium and does not test an iron condor or a VIX term-structure filter.
- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11). Reviewed in `docs/literature/expected-stock-returns-variance-risk-premia.md`. Its sample ends on 2007-12-31, and it published in 2009. It measures the premium from VIX and recent realised variance to forecast stock returns rather than option-selling returns.
- Simon, D. and Campasano, J. (2014). The VIX Futures Basis: Evidence and Trading Strategies. *Journal of Derivatives* 21(3). Tracked in literature issue `#4095`. It studies VIX term-structure slope for VIX futures rather than S&P 500 iron condors.

**Hindsight.** I read the write-ups of `iron-condor-when-options-dear`, `cboe-cndr-variance-premium`, `iron-condor-premium-above-normal`, and `put-write-vix-curve` before writing this thesis. From those write-ups, I know that `CBOE-CNDR` earned its historical excess return before 2008 and trailed bills after 2015. I also know that filtering `CBOE-PUT` by `VIXCLS < VXVCLS` daily reduced drawdown and improved Sharpe ratio. I computed no return of `CBOE-CNDR` conditioned on `VIXCLS < VXVCLS`. Cboe introduced `CNDR` in 2015, so values before 2015 are Cboe's back-test.

## What the dependency graph says

`CBOE-CNDR` and `SPY` have no ticker research report in `docs/tickers/`. Neither the current dependency graph (`registry/graphs/all.json`) nor the 2020-01-01 suggested edges (`registry/graphs/suggested-edges.json`) contains any edge onto `CBOE-CNDR`. This thesis therefore uses no graph edge, and the spec sets no `edges`.

## The exact rule

- Ticker: `CBOE-CNDR`. Benchmark: three-month Treasury bills (`cash`), matching `iron-condor-when-options-dear` because Treasury bills are the condor's collateral.
- Read without trading: `SPY` closes from Yahoo Finance, FRED `VIXCLS`, and FRED `VXVCLS`. The harness reads both FRED volatility indices with their late-post schedule so both values come from the same trading day as known then.
- Rebalance: monthly, on daily bars.
- Condition: `ratio(series(fred.VIXCLS), volatility(series(yahoo-finance.SPY, Close), window)) > $annual and series(fred.VIXCLS) < series(fred.VXVCLS)`. When true, hold 100% in `CBOE-CNDR`. When false, hold 100% in three-month Treasury bills.
- Parameters: `window: 21` trading days and `annual: 1587.45` (`100 * sqrt(252)`), identical to `iron-condor-when-options-dear`. The term-structure gate (`VIXCLS < VXVCLS`) adds no tuned threshold. This draw will test no other parameter values.
- Family: `cboe-cndr-variance-premium`.

## The result expected, and what refutes it

Expected: the rule holds `CBOE-CNDR` in roughly 65% to 80% of months, cutting exposure relative to the parent's 85%. Its volatility stays under 7% a year. Its maximum drawdown stays smaller than both `CBOE-CNDR` bought and held and `iron-condor-when-options-dear` over the same 2007 to 2026 span. Because `CBOE-CNDR` was weak after 2008, the rule may still fail the full candidate checks over bills.

Refuted if any of these is true over the matched 2007 to 2026 sample:

- The net mean return over bills after costs is at or below zero.
- The net Sharpe ratio is at or below that of `CBOE-CNDR` bought and held on the same days.
- The maximum drawdown is not smaller than that of `CBOE-CNDR` bought and held on the same days.
- On the days the rule holds bills, `CBOE-CNDR` earns a higher mean excess return over bills than on the days the rule holds `CBOE-CNDR`.

## The test

I ran `uv run python scripts/backtest.py iron-condor-dear-in-contango --family` on 2026-12-24. The backtest ran on daily bars from 2008-01-03 to 2026-12-23 (4,771 periods, 228 months) with trading costs, the monthly roll cost, and UK tax. `VXVCLS` starts in December 2007, so the test excludes 1993 to 2007. No rule or parameter changed after the thesis. Because this unit is the fourth trial of `cboe-cndr-variance-premium`, the command reran all three earlier family members so every record counts 4 trials.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.320 over 4 trials, below the 0.95 threshold. Three other decision checks fail:

- StepM does not reject zero alpha at a 10% family-wise error rate.
- Excess return over bills after costs and tax fails. The monthly Sharpe ratio over bills trails the benchmark by 0.0850 (one-sided p = 0.7405 over 228 months, mean daily excess −0.001%).
- The unit does not qualify for the shared pool (3,673 in-market periods, exposure-null p = 0.310, 69.1st percentile, in-market return −0.002%, in-market PSR 0.410).

Three warnings also fire: trading speed, tail exponent (lower tail 1.77 ± 0.11), and after the source. Costs take 35% of gross Sharpe ratio, above Carver's 33% cap. All 4,771 periods fall after Carr and Wu's (2009) sample end of 2003-02-28. Over that span, raw Sharpe is +0.18 against bills' +5.64 with mean excess −0.001% a period, so the edge did not hold after the source.

The table compares net performance over the matched 2008-01-03 to 2026-12-23 span. The first and last columns come from this unit's record. The middle two columns come from the committed daily series of `iron-condor-when-options-dear` and `cboe-cndr-variance-premium` (whose benchmark is `CBOE-CNDR` bought and held) over the exact same dates.

| 2008 to 2026 | This rule, net | Parent (`iron-condor-when-options-dear`) | `CBOE-CNDR` held | Bills |
| --- | --- | --- | --- | --- |
| Total | +19.3% | +6.8% | +1.8% | +32.1% |
| Return a year | +0.9% | +0.4% | +0.1% | +1.5% |
| Volatility | 6.5% | 7.1% | 7.6% | 0.1% |
| Sharpe ratio | −0.05 | −0.12 | −0.14 | |
| Max drawdown | −13.7% | −15.9% | −24.5% | 0.0% |

- **Exposure and costs:** The rule held `CBOE-CNDR` on 77.0% of days (3,673 of 4,771 days across 33 spells), inside the expected 65% to 80% range. Daily turnover averaged 1.38%, and cumulative costs reached 12.7% of initial capital.
- **Factors:** Market beta is 0.09 (0.12 on down days, 0.05 on up days). Alpha against the Fama–French five factors plus momentum is −1.2% a year (standard error 1.4%, `R² = 0.086`).

**Did the thesis hold?** No. The first refutation condition came true because the rule trailed bills by 0.5 percentage points a year. The other three refutations did not occur, and the contango gate improved every relative metric over both the parent and buy-and-hold `CBOE-CNDR`.

| Test fixed in the thesis (2008 to 2026) | Result |
| --- | --- |
| Net mean return over bills above zero | No: +0.9% a year against +1.5% for bills (refuted) |
| Net Sharpe ratio above `CBOE-CNDR` held | Yes: −0.05 against −0.14 |
| Maximum drawdown smaller than `CBOE-CNDR` held | Yes: 13.7% against 24.5% (and 15.9% for the parent) |
| `CBOE-CNDR` excess over bills higher on days held than on days out | Yes: −0.2% a year (SE 2.0%) on days held against −4.1% a year (SE 3.9%) on days out |

**Sub-period breakdown.** The contango gate beat `iron-condor-when-options-dear` in every sub-period, yet `CBOE-CNDR` itself offered no positive net premium over bills after 2009.

| Span | This rule Sharpe | Parent Sharpe | `CBOE-CNDR` held Sharpe | Time in market |
| --- | --- | --- | --- | --- |
| 2008 to 2009 | +0.25 | +0.14 | +0.31 | 66% |
| 2010 to 2015 | +0.05 | −0.08 | −0.12 | 80% |
| 2016 to 2026 | −0.18 | −0.22 | −0.27 | 77% |

**Why it still failed.** Even after dodging −4.1% a year of excess losses on inverted-curve days, `CBOE-CNDR` lost 0.2% a year to bills on the remaining 77% of days. Four trials in `cboe-cndr-variance-premium` now show the same pattern. Timing filters cut drawdown, but the 5-delta wing cost and 4.9 basis points monthly roll leave no net edge over bills after 2007.

## What it had to do without

- **Pre-2007 VIX term structure.** FRED `VXVCLS` starts in December 2007, so this test cannot evaluate the 1993 to 2007 period where `CBOE-CNDR` earned its historical excess return.
- **Time-varying crisis option spreads.** The registry applies the 2008 to 2026 mean roll cost (4.9 basis points) on every roll rather than wider crisis bid-ask spreads.
- **Intraday or daily rebalancing.** Monthly rebalancing leaves the held condor exposed to mid-month selloffs before the next check.

The spec records `cboe-vxv-pre-2007` and `spx-option-quotes-before-2008` under `wanted`.

## Literature

No new literature issue opens here. Existing pages cover Carr and Wu (2009) (`docs/literature/variance-risk-premiums.md`) and Bollerslev, Tauchen and Zhou (2009) (`docs/literature/expected-stock-returns-variance-risk-premia.md`), and open issue `#4095` already tracks Simon and Campasano (2014).

**Note, 2026-12-25 (`draw-1225053916`): the family now has five trials.** `option-side-variance-premium` holds a covered call while options are dear and a protective put while they are cheap, in place of the condor and bills, and names this family. It was rejected. The rerun gives this unit a deflated Sharpe ratio of 0.055 over 5 trials, against 0.320 over 4 trials. Its verdict, rejected, did not change.
