# Sell the S&P 500 iron condor when options are dear and the VIX curve slopes up

Draw `draw-1224193255`: a revise draw for `iron-condor-when-options-dear`, a monthly strategy in the options market. I commit this thesis before any test. It is the fourth trial of the `cboe-cndr-variance-premium` family.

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
