# Hold 62% in stocks only when a 10% fall is also below the 200-day average

Draw `draw-0101224305`: a revise draw for a daily strategy in the options market. It revises `covered-call-near-high-level-beta` (trial 4 in the `covered-call-near-high` family). I commit this thesis before any test.

## The claim

Hold the S&P 500 covered call (`CBOE-BXM`) whenever `SPY` is within 10% of its 252-day high **or** at or above its 200-day simple moving average. Step out of the call into 62% `SPY` and 38% Treasury bills only when `SPY` is both more than 10% below its 252-day high **and** below its 200-day simple moving average. Requiring trend confirmation keeps the parent's crash protection while returning to `CBOE-BXM` earlier during slow recoveries and skipping shallow pullbacks inside an uptrend, earning a higher net Sharpe ratio than both `CBOE-BXM` and `covered-call-near-high-level-beta` after costs and UK tax.

## What failed, and what this changes

`covered-call-near-high-level-beta` earned a net Sharpe ratio of `+0.45` against `+0.42` for `CBOE-BXM` and cut maximum drawdown from `40.3%` to `35.3%`, earning a `candidate` verdict on deflated Sharpe ratio (`0.981` over 3 trials). However, it failed every check on whether the switch adds value over holding `CBOE-BXM`: `excess after costs and tax` trailed the benchmark by `-0.0236` in monthly Sharpe (`p = 0.7940`), `StepM` did not reject zero alpha, and `pool candidate` failed (`null p = 0.096`).

Its write-up identifies a clear asymmetry behind that weak edge:

- **In all three major falls (2008, 2020, 2022), holding 62% `SPY` beat `CBOE-BXM` by 5 to 6 percentage points**, because a covered call's short-call delta falls toward zero in a crash and its equity beta drifts toward 1.0 (`0.86` downside beta in Israelov and Nielsen, 2015).
- **In slow recoveries (2009–2010 and 2022–2023), holding 62% `SPY` gave back those gains (`-5.1%` and `-2.6%` behind `CBOE-BXM`)**, because after a deep crash `SPY` stays more than 10% below its 252-day high for months after the downtrend has ended, forfeiting rich post-crash call premiums.
- **It switched 99 times in 25 years**, realizing capital gains tax on exits while buy-and-hold `CBOE-BXM` defers all capital gains tax. A prior revision (`covered-call-near-high-resell-at-expiry`) delayed re-entry to monthly expiries and cut switches to 43, but still waited for `SPY` to regain 90% of its 252-day high and left the after-tax gap almost unchanged (`-0.023`).

This revision keeps the parent's exact holdings (`CBOE-BXM` vs 62% `SPY` and 38% bills), 252-day high window, and 10% floor, and adds a single un-tuned condition: `SPY` must also be below its 200-day simple moving average to leave `CBOE-BXM`.

## The mechanism

- **Crash protection stays intact.** Severe drawdowns (2008, March 2020, 2022) push `SPY` both more than 10% below its 252-day high and below its 200-day average. In those regimes, the rule still moves to 62% `SPY` and avoids `CBOE-BXM`'s uncompensated upward delta drift.
- **Earlier re-entry during slow recoveries captures rich call premiums.** After a deep bear market, `SPY` typically reclaims its 200-day moving average months before it climbs back within 10% of its 52-week high. Returning to `CBOE-BXM` once the uptrend resumes collects elevated post-crisis implied volatility premiums instead of sitting uncapped through a grinding recovery.
- **Fewer exits during uptrend pullbacks cut spread and tax drag.** A 10% pullback from a rapid rally that stays above the 200-day average no longer triggers a taxable sale of `CBOE-BXM`.
- **Who is on the other side.** Investors who buy downside protection or upside convexity during post-crisis recoveries pay elevated implied volatility to covered-call sellers, while passive covered-call holders absorb full equity-beta drift during confirmed downtrends.

Against it:

- **Faster re-entry can cap a V-shaped rebound.** If `SPY` surges above its 200-day average and keeps sprinting upward (as in mid-2020), re-entering `CBOE-BXM` earlier caps the second leg of the rebound.
- **A second leg down after reclaiming the 200-day average hurts more.** In a bear-market rally that briefly crosses the 200-day average before rolling over, the rule re-enters `CBOE-BXM` right before another drop, absorbing the full downside beta drift until `SPY` breaks back below the average.
- **Realized capital gains tax may still outweigh the pre-tax edge.** Even with fewer switches, selling `CBOE-BXM` after a multi-year bull run realizes accumulated capital gains that buy-and-hold `CBOE-BXM` defers indefinitely.

## The sources

- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6), pp. 44–57. Reviewed in `docs/literature/covered-calls-uncovered.md`. Sample ends 31 December 2014 (`sample_end: 2014-12-31`), published November/December 2015 (`published: 2015`). Supplies the covered call's `0.62` equity beta and documents its `0.86` downside beta from unhedged delta drift.
- **Faber, M. T. (2007).** A Quantitative Approach to Tactical Asset Allocation. *Journal of Wealth Management* 9(4), pp. 69–79 (tracked in literature issue `#1185`; U.S. equity sample 1901–2005). Supplies the standard 200-trading-day (10-month) simple moving average as a trend filter without parameter tuning.

**Hindsight.** This is the fourth trial in the `covered-call-near-high` family on the same `2002–2026` sample. The idea responds directly to the parent write-up's post-test table showing that 62% `SPY` beat `CBOE-BXM` in the 2008, 2020, and 2022 declines but trailed in the 2009–2010 and 2022–2023 recoveries. That is hindsight on the same sample, not independent evidence. I have computed no return or risk of this rule before running the harness.

## What the dependency graph says

Neither `CBOE-BXM` nor `SPY` has a ticker report in `docs/tickers/`, and `registry/graphs/all.json` records zero incoming or outgoing edges for both tickers. This thesis uses no dependency-graph edge.

## The exact rule

- **Tickers:** `CBOE-BXM` and `SPY`. **Benchmark:** `CBOE-BXM` bought and held.
- **Family:** `covered-call-near-high` (trial 4).
- **Rebalance:** daily, on daily bars.
- **Signals:**
  - Drawdown ratio: `SPY` close divided by its maximum close over the last `252` trading days (`year: 252`, `floor: 0.9`).
  - Trend filter: `SPY` close compared with its simple moving average over the last `200` trading days (`trend: 200`).
- **Allocation:**
  - Hold `62%` in `SPY` (`beta: 0.62`) and `38%` in three-month Treasury bills when `SPY / max(SPY, 252) < 0.90` **and** `SPY < mean(SPY, 200)`.
  - Hold `100%` in `CBOE-BXM` otherwise (when `SPY / max(SPY, 252) >= 0.90` **or** `SPY >= mean(SPY, 200)`).
- **Parameters:** `year: 252`, `floor: 0.9`, `beta: 0.62`, `trend: 200`, `one: 1`. None is tuned; this draw tests this single parameter set.
- **Timing and costs:** acts on day `d` using closes up to `d - 1`, fills at the close of `d`, with registry spreads (`4.4` bps for `CBOE-BXM`, `1.0` bp for `SPY`), `CBOE-BXM`'s monthly roll cost (`1.7` bps), and UK tax.
- **Sample:** common history of `CBOE-BXM` and `SPY` (from March 2002 to the latest bar).

## The result expected, and what refutes it

**Expected:** fewer switches than the parent's 99, more days spent in `CBOE-BXM` than the parent's 80% (roughly 83% to 90%), a similar maximum drawdown (~35% vs `CBOE-BXM`'s 40%), and a net Sharpe ratio above both `CBOE-BXM` and `covered-call-near-high-level-beta`, with a smaller or positive after-tax monthly Sharpe gap over `CBOE-BXM`. Because the rule holds equity exposure most of the time, the harness verdict may still be `candidate` on DSR even if the thesis is refuted.

**Refuted if any of these holds:**

- The net Sharpe ratio is at or below `CBOE-BXM`'s buy-and-hold Sharpe ratio.
- The net Sharpe ratio is at or below `covered-call-near-high-level-beta`'s Sharpe ratio on the same sample.
- The monthly Sharpe ratio after costs and UK tax does not beat `CBOE-BXM` (`excess after costs and tax` fails).
- On the days where this rule returns to `CBOE-BXM` while the parent stays in 62% `SPY` (still >10% below the 252-day high, but at or above the 200-day average), `CBOE-BXM` returns no more on average than 62% `SPY`, each over bills.
