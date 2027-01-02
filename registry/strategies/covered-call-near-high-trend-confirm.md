# Hold 62% in stocks only when a 10% fall is also below the 200-day average

Draw `draw-0101224305`: a revise draw for a daily strategy in the options market. It revises `covered-call-near-high-level-beta` (trial 4 in the `covered-call-near-high` family). I commit this thesis before any test.

## In brief

- **Claim:** Requiring `SPY` to also be below its 200-day average before leaving `CBOE-BXM` beats both `CBOE-BXM` and `covered-call-near-high-level-beta` after tax.
- **Rule:** Hold `CBOE-BXM` unless `SPY` is both more than 10% below its 252-day high and below its 200-day average; otherwise hold 62% `SPY` and bills.
- **Result:** Sharpe +0.45 against `CBOE-BXM`'s +0.42 from 2002 to 2026, with a drawdown of 35% against 40%; candidate.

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

## The test

`uv run python scripts/backtest.py covered-call-near-high-trend-confirm --family`, on 2027-01-01 UTC. It ran once on `6,233` daily bars from `2002-03-26` to `2026-12-31`, with each ticker's spread, `CBOE-BXM`'s monthly roll cost, and UK tax. The deflated Sharpe ratio counts four trials: this rule and the three earlier members of `family: covered-call-near-high`. Rerun of all three earlier members updated their records to `2026-12-31` (`6,233` periods) and 4 trials; no sibling verdict changed (all four remain `candidate`, with DSRs `0.962`, `0.981`, `0.983`, and `0.980`). Nothing in the rule changed after the thesis.

## The result

**Verdict: `candidate`, and the thesis is refuted.** Three of the four pre-committed refutation conditions came true. The `candidate` verdict rests only on the deflated Sharpe ratio (`0.980` against `0.95` over 4 trials), which tests whether the rule beats Treasury bills, not whether the switch improves on `CBOE-BXM`. Every check on value added over `CBOE-BXM` failed:

- **Excess after costs and tax:** monthly Sharpe ratio over bills trails `CBOE-BXM` by `-0.0250` (one-sided `p = 0.8082` over `298` months; mean excess `-0.000054` a period), slightly worse than the parent's `-0.0238` (`p = 0.7953`).
- **StepM:** does not reject zero alpha at a 10% family-wise error rate.
- **Shared pool (`pool candidate`):** does not qualify (`null p = 0.106` against `0.05`; in-market PSR `0.987`).

Returns net of costs and before UK tax (`2002-03-26` to `2026-12-31`, `6,233` periods):

| Metric | This rule | Parent (`level-beta`) | `CBOE-BXM` |
| --- | --- | --- | --- |
| Total return | +338.1% | +341.9% | +311.6% |
| Return a year | +6.1% | +6.2% | +5.9% |
| Volatility | 12.2% | 12.2% | 13.7% |
| Sharpe ratio | +0.45 (+0.4496) | +0.45 (+0.4516) | +0.42 (+0.4171) |
| Sortino ratio | +0.62 | +0.63 | +0.56 |
| Max drawdown | −35.3% | −35.3% | −40.3% |
| Days in `CBOE-BXM` | 5,151 (82.6%) | 4,986 (80.0%) | 6,233 (100%) |
| Switches | 112 | 99 | 0 |
| Total costs | 15.4% | 14.9% | — |

The rule's Fama–French five-factor plus momentum alpha is `-1.19%` a year (standard error `0.74%`), virtually identical to the parent's `-1.17%` (SE `0.72%`).

| Refutation test fixed in the thesis | Result |
| --- | --- |
| Net Sharpe ratio above `CBOE-BXM` | Yes (`+0.4496` vs `+0.4171`) |
| Net Sharpe ratio above parent (`level-beta`) | **No** (`+0.4496` vs `+0.4516`) |
| Monthly Sharpe after costs and tax beats `CBOE-BXM` | **No** (`-0.0250`, `p = 0.8082`) |
| `CBOE-BXM` beats 62% `SPY` on differing days | **No** (`-1.46%`/yr, SE `7.55%`/yr) |

**Why the trend filter missed.** This rule and `covered-call-near-high-level-beta` differed on `165` trading days (days when `SPY` was more than 10% below its 252-day high yet at or above its 200-day average). On those 165 days, holding `CBOE-BXM` earned `+8.92%`/yr over bills (cumulative `+5.84%`) versus `+10.38%`/yr (cumulative `+6.80%`) for the parent's 62% `SPY` and 38% bills, a gap of `-1.46%`/yr (cumulative `-0.96%`). Returning earlier to `CBOE-BXM` helped in `2023` (`45` days, `+1.27` pts), `2022` (`3` days, `+0.88` pts), and `2018` (`1` day, `+0.52` pts), but gave back more in `2020` (`6` days, `-1.92` pts — capping the sharp recovery right after `SPY` crossed its 200-day average), `2003` (`31` days, `-1.24` pts), `2002` (`2` days, `-0.26` pts), and `2009` (`77` days, `-0.20` pts).

**More switches, not fewer.** Contrary to expectation, adding the 200-day average raised switches from `99` to `112` because `SPY` whipsawed across its 200-day average during deep drawdowns, lifting total costs from `14.9%` to `15.4%` and leaving the after-tax drag slightly worse.

**After the source (`Israelov and Nielsen, 2015`, `sample_end: 2014-12-31`).** The `after the source` check passes: across `3,017` periods after `2014-12-31`, Sharpe is `+0.85` against `CBOE-BXM`'s `+0.75` (mean excess `+0.004%` a period), whereas before `2014-12-31` (`3,216` periods) it trailed at `+0.42` against `+0.44` (mean excess `-0.004%` a period). As with the parent, 2020 drives the post-2014 lead.

## What it did without

- **Actual option chains and daily deltas.** `CBOE-BXM` is a copied index rule, and `62%` is Israelov and Nielsen's full-sample average beta rather than a daily Black–Scholes or smile-adjusted hedge.
- **Tax-deferred switching.** Under UK capital gains tax, selling `CBOE-BXM` after multi-year advances realizes accumulated gains that buy-and-hold `CBOE-BXM` defers indefinitely.
- **Many independent bear-market recoveries.** Only `165` days in 25 years fell in the recovery window where the two rules differed, concentrated in 2003, 2009, and 2023.

No new dataset is added under `wanted`: the bottleneck is the small number of bear-market recoveries and realized tax on switches, not missing data.

## Literature issues opened

None. Israelov and Nielsen (2015) is reviewed in `docs/literature/covered-calls-uncovered.md`, and Faber (2007) is already tracked in literature issue `#1185`.
