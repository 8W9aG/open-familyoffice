# S&P 500 iron condor while the VIX is above realised volatility

## In brief

- **Claim:** Holding the copied Cboe S&P 500 Iron Condor Index (`CBOE-CNDR`) at quarterly rebalances only when the VIX exceeds 21-day realised SPY volatility beats unconditional `CBOE-CNDR`.
- **Rule:** Hold `CBOE-CNDR` when FRED `VIXCLS` exceeds annualised 21-day SPY realised volatility at quarter start, and three-month Treasury bills otherwise.
- **Result:** Sharpe +0.23 against `CBOE-CNDR`'s +0.19 from 1993 to 2026, with a 18.5% drawdown against 24.5%, failing excess return (p = 0.73) and DSR 0.229; rejected.

## Claim

Holding the copied Cboe S&P 500 Iron Condor Index (`CBOE-CNDR`) at quarterly rebalances only when implied volatility exceeds realised volatility beats holding `CBOE-CNDR` unconditionally. It should raise the Sharpe ratio, cut drawdowns in volatility spikes, and keep positive excess return after option roll costs, spreads, and taxes.

## Mechanism

`CBOE-CNDR` holds Treasury bills and sells a 20-delta S&P 500 put and call each month. It also buys a 5-delta put and call as wings. That short iron condor collects the equity index variance risk premium. Institutional hedgers buy index options above expected realised variance to insure against market jumps and crashes (Carr and Wu, 2009).

Unconditional volatility sellers bear sharp losses when realised volatility surges past implied volatility. In those episodes, realised price swings exceed what option prices compensate for, and short-gamma books lose money rapidly. Stepping into Treasury bills when `VIXCLS` is at or below SPY's trailing 21-day realised volatility avoids selling volatility into active turbulence.

Bollerslev, Tauchen and Zhou (2009) find that the variance risk premium predicts aggregate US equity returns best at a one-quarter horizon. Rebalancing once a quarter matches that horizon. It also limits entry and exit spread costs (`9.8` bps on `CBOE-CNDR`, on top of `4.9` bps a month for rolling the options).

## Sources

- **Bollerslev, Tauchen and Zhou (2009)**, "Expected Stock Returns and Variance Risk Premia", *Review of Financial Studies* 22(11), pp. 4463–4492 (`docs/literature/expected-stock-returns-variance-risk-premia.md`). Sample end: `2007-12-31` (January 1990 through December 2007, 216 months). Published: `2009` (online `2009-02-12`, issue November 2009). The paper tests S&P 500 excess returns, not iron condors. Section 4.2.2 shows that comparing volatilities (`VIX` minus realised volatility) gives almost the same quarterly fit (`t = 2.75`, adjusted R² `6.51%`) as comparing variances (`t = 2.86`, adjusted R² `6.82%`).
- **Carr and Wu (2009)**, "Variance Risk Premiums", *Review of Financial Studies* 22(3), pp. 1311–1341 (`docs/literature/variance-risk-premiums.md`). Sample end: `2003-02-28` (January 1996 through February 2003). Published: `2009` (Advance Access `2008-04-10`). Documents the negative variance risk premium on S&P 500 index options.
- **Cboe S&P 500 Iron Condor Index (`CNDR`) methodology** (`registry/datasets/cboe-indices.yaml`, `registry/tickers/CBOE-CNDR.yaml`). Cboe began live calculation of `CNDR` in 2015. Daily values from `1986-06-20` to 2015 are Cboe back-tested history.

## What the dependency graph says

`CBOE-CNDR` does not appear in `registry/graphs/all.json` or `registry/graphs/suggested-edges.json`, and has no ticker report in `docs/tickers/` yet, because `cboe-indices` entered the registry on 2026-12-24 (#3925). This thesis uses no dependency-graph edge.

## Rule

At the start of each quarter, hold `CBOE-CNDR` (100% long) when FRED `VIXCLS` (as known then) exceeds SPY's annualised 21-day close-to-close realised volatility (`volatility(ticker(SPY), 21) * 1587.45`, where `1587.45 = 100 * sqrt(252)`). Hold three-month Treasury bills otherwise.

- **Universe:** `CBOE-CNDR`. The rule reads `SPY` for realised volatility and never holds it.
- **Benchmark:** `CBOE-CNDR` bought and held.
- **Parameters:** `window: 21`, `annual: 1587.45` (zero-crossing threshold, no fitted cutoff).
- **Costs:** Cboe monthly roll cost (`4.9` bps a third Friday while held), entry and exit spread (`9.8` bps), and default stock venue fees.

## Expected result and what refutes it

The strategy should earn positive mean excess return over `CBOE-CNDR` buy-and-hold and over Treasury bills. It should also achieve a higher Sharpe ratio and smaller maximum drawdown than `CBOE-CNDR`, and pass the exposure-null and deflated Sharpe ratio checks.

The thesis fails if any of these happen:

- Mean excess return over `CBOE-CNDR` or over Treasury bills is zero or negative after costs and tax.
- The Sharpe ratio does not beat `CBOE-CNDR`, or the strategy fails the exposure-null or multiple-testing checks.
- Any edge disappears after Bollerslev, Tauchen and Zhou's `2007-12-31` sample end, or after Cboe began live `CNDR` calculation in 2015.

## Test and result

The harness backtested `cboe-cndr-variance-premium` from `1993-04-02` to `2026-12-23` (`8,486` trading days, `405` months) after Cboe monthly roll costs (`4.9` bps), entry and exit spreads (`9.8` bps), and UK tax (`backtests/cboe-cndr-variance-premium.json`). The verdict is **rejected**.

| Measure (net of costs and tax) | Strategy | `CBOE-CNDR` buy-and-hold |
| --- | --- | --- |
| Annualised return | +3.8% | +3.6% |
| Total return | +255.1% | +230.3% |
| Annualised volatility | 6.8% | 7.5% |
| Sharpe ratio | +0.23 | +0.19 |
| Sortino ratio | +0.30 | +0.24 |
| Maximum drawdown | -18.5% | -24.5% |
| Time in market | 85.2% | 100.0% |

The thesis failed on three gating checks.

- **Excess after costs and tax (failed):** The strategy's monthly Sharpe ratio over bills lagged `CBOE-CNDR` by `-0.0174` (one-sided `p = 0.7321` over `405` months). Its daily mean excess return over `CBOE-CNDR` was `-0.0018%`. Lower volatility reduced variance drag enough to edge out buy-and-hold in compounded return (`+3.8%` against `+3.6%` a year) and cut maximum drawdown from `24.5%` to `18.5%`. Still, the filter added no statistically reliable excess return.
- **Deflated Sharpe ratio and StepM (failed):** The deflated Sharpe ratio was `0.907` over `1` trial against the `0.95` threshold. StepM did not reject zero alpha at `10%` family-wise error.
- **Exposure-null check (failed):** Over `7,231` in-market days, the strategy landed at the `84.4`th percentile of random matched-exposure portfolios (`p = 0.157` against `0.05`). Its in-market probabilistic Sharpe ratio was `0.907` against `0.95`.

**After the source (`2007-12-31`).** The `after the source` check passed. After Bollerslev, Tauchen and Zhou's `2007-12-31` sample end (`4,772` trading days), the strategy earned a Sharpe ratio of `+0.09` against `CBOE-CNDR`'s `+0.05` (mean excess `+0.001%` a day). Before `2007-12-31` (`3,714` days), the strategy earned `+1.36` against `+1.25`. The dominant feature of the data is the collapse of `CBOE-CNDR` itself after 2007.

**Pre-2015 backtest against live `CNDR`.** Cboe began live calculation of `CNDR` in 2015. From `1993` through `2014` (`5,477` days of Cboe back-tested history), the strategy compounded at `+4.81%` a year against `+5.15%` for `CBOE-CNDR` (raw annualised Sharpe `+0.70` for both). From `2015` through `2026` (`3,009` live days), the strategy compounded at `+2.09%` a year against `+0.87%` for `CBOE-CNDR` (raw annualised Sharpe `+0.36` against `+0.15`). Stepping into Treasury bills helped during the weak live decade, but the underlying iron condor premium was too small to produce a viable strategy.

**Costs and tail risk.** Trading and roll costs totaled `48.1%` of starting capital over `33.7` years, taking `12%` of gross Sharpe ratio (within Carver's one-third limit). The return distribution shows heavy left-tail risk: lower tail exponent `1.70 ± 0.08` (far below `4`) and downside market beta `0.18` against upside beta `0.05`.

## What the strategy did without

- **Daily close-to-close realised volatility:** Bollerslev, Tauchen and Zhou (2009) used five-minute S&P 500 returns to compute realised variance. Daily SPY closes lose roughly half the quarterly predictive power in their Section 4.2.1.
- **Constant option roll costs:** `CBOE-CNDR` applies a fixed `4.9` bps monthly roll cost and `9.8` bps entry and exit spread measured from 2008 to 2026 SPY chains. Actual option spreads widen sharply in crises and were wider before 2008.
- **Back-tested index history before 2015:** Daily `CNDR` values from `1993` to `2015` come from Cboe's historical backtest rather than live index publication.

## Wanted datasets

Recorded in `registry/strategies/cboe-cndr-variance-premium.yaml`:

- `cboe-spx-intraday-5m` (Cboe DataShop, paid, medium impact): five-minute S&P 500 returns back to 1990 for the paper's intraday realised variance measure.
- `cboe-spx-option-chains-1990` (OptionMetrics / Cboe DataShop, paid, high impact): daily S&P 500 option bid and ask quotes back to 1996 for time-varying roll and crisis spreads.

## Literature issues

None opened. Existing pages cover both cited papers: `docs/literature/expected-stock-returns-variance-risk-premia.md` (Bollerslev, Tauchen and Zhou, 2009) and `docs/literature/variance-risk-premiums.md` (Carr and Wu, 2009).

**Note, 2026-12-24 (`draw-1224075501`): the family now has two trials.** `iron-condor-when-options-dear` reads the same signal each month in place of each quarter, and names this unit's family. The rerun gives this unit a deflated Sharpe ratio of 0.903 over 2 trials, against 0.907 over 1 trial above. Its returns and its verdict, rejected, did not change.

**Note, 2026-12-24 (`draw-1224103425`): the family now has three trials.** `iron-condor-premium-above-normal` holds the condor only while the premium is above its five-year median, and names this family. It did worse, and was rejected. The rerun gives this unit a deflated Sharpe ratio of 0.772 over 3 trials, against 0.903 over 2 trials. Its returns and its verdict, rejected, did not change.

**Note, 2026-12-24 (`draw-1224193255`): the family now has four trials.** `iron-condor-dear-in-contango` adds a VIX term-structure contango gate (`VIXCLS < VXVCLS`) to the monthly variance-premium rule, and names this family. It beat the parent over 2008 to 2026 but trailed bills, and was rejected. The rerun gives this unit a deflated Sharpe ratio of 0.678 over 4 trials, against 0.772 over 3 trials. Its returns and its verdict, rejected, did not change.

**Note, 2026-12-25 (`draw-1225053916`): the family now has five trials.** `option-side-variance-premium` holds a covered call while options are dear and a protective put while they are cheap, in place of the condor and bills, and names this family. It was rejected. The rerun gives this unit a deflated Sharpe ratio of 0.424 over 5 trials, against 0.678 over 4 trials. Its verdict, rejected, did not change.

**Note, 2026-12-28 (`draw-1228061617`): the family now has eight trials.** `covered-call-premium-over-variance` holds a covered call at the premium over realised variance, in place of the condor at any positive premium, and names this family. It was rejected. The rerun gives this unit a deflated Sharpe ratio of 0.229 over 8 trials, against 0.254 over 7 trials. Its verdict, rejected, did not change.
