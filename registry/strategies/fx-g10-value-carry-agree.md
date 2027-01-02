# G10 five-year currency value, held only when carry agrees

Draw `draw-1203100431`: a revise draw for a quarterly strategy in the FX market, revising `fx-g10-value-band` (trial 4 in the `fx-five-year-value` family). This unit is trial 5 in the family. All earlier members (`fx-five-year-value`, `eurusd-real-value`, `eurusd-real-value-band` and `fx-g10-value-band`) stay published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** Five-year currency value beats bills across seven G10 dollar pairs when a pair is held only where its carry agrees.
- **Rule:** Each quarter, hold a pair long if its base currency fell more than 10% over five years and has the higher rate, short if it rose more than 10% and has the lower rate, else bills.
- **Result:** Sharpe +0.11 and +2.1% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 11%; rejected.

## What failed in `fx-g10-value-band`

`fx-g10-value-band` held each of seven G10 dollar pairs when its five-year spot change was outside ±10%. It had the family's best net Sharpe ratio (+0.44) and DSR (0.944 over 4 trials). But it was `rejected`: its excess over `cash` after costs was below zero (+1.8% a year against bills' +2.3%), the DSR was below 0.95, and StepM did not reject zero alpha.

Its write-up found the cause. In the outer band, spot reversion earned +0.19% a quarter, but carry cost −0.16% a quarter (`t = −6.08`). So carry took 84% of the spot edge. Six of the seven pairs paid carry on their value trades. A currency that fell more than 10% over five years usually has the lower short rate. The write-up said that a later FX value test must condition on carry.

## The claim

Five-year currency value earns more than bills when a pair is held only where its value signal and its carry agree. That is, hold the base currency long when it fell more than 10% over five years and its short rate is above the quote currency's. Hold it short when it rose more than 10% over five years and its short rate is below the quote currency's. Do not hold a pair whose value signal and carry disagree.

## The mechanism

Value bets on the slow return of real exchange rates toward purchasing power parity (Asness, Moskowitz and Pedersen 2013), and the return is faster for large misalignments (Taylor, Peel and Sarno 2001). Carry is the interest that a held pair earns or pays each day (Lustig, Roussanov and Verdelhan 2011; Koijen, Moskowitz, Pedersen and Vrugt 2018). The two factors are negatively correlated in currencies, so a pure value book pays carry most of the time. A pair where both agree earns the spot reversion and also earns carry while it waits. So the filter removes the trades whose carry cost took the edge.

Who loses: holders of high-rate currencies that are already expensive, who pay for their carry with a later fall in the exchange rate, and investors who extrapolate long currency trends.

The filter also removes most of the nominal `USDJPY` shorts. These shorts lost the most in `fx-g10-value-band` (−0.35% a quarter): the yen has the lower rate, so a short `USDJPY` trade pays carry and the filter skips it.

## The sources

- `fx-g10-value-band` (this registry), trial 4 in family `fx-five-year-value`: its carry decomposition gives the reason for this revision.
- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985 (`docs/literature/value-momentum-everywhere.md`).
- Taylor, M. P., Peel, D. A. and Sarno, L. (2001). Nonlinear mean-reversion in real exchange rates. *International Economic Review* 42(4), 1015–1042 (#1241).
- `fx-majors-tsmom-carry-agree` (this registry) uses the same carry-agreement filter on currency trend.

The rule is this registry's own revision, not a rule from one source, so the spec has no `source` and no out-of-sample split date.

## The exact rule

- Tickers: `EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`.
- Horizon: `quarterly`. Family: `fx-five-year-value`. Benchmark: `cash` (`DTB3`).
- Parameters: `window: 1260`, `vol_window: 252`, `zero: 0`, `upper_band: 0.10`, `lower_band: -0.10`, `cap: 0.25`. All are the values of `fx-g10-value-band`. No parameter is new.
- Score: `0 − return(price, 1260)`, the negative five-year spot return.
- Condition: (`score > 0.10` and `carry > 0`) or (`score < −0.10` and `carry < 0`). `carry` is the base currency's three-month rate less the quote currency's, as known at the bar (#1415).
- Sizing: `inverse_volatility` over 252 bars, `side: sign`, with a 25% cap per pair. The rest earns `DTB3`. Each held pair earns or pays its carry (#1081).

## The result expected, and what refutes it

Expected: fewer held pair-quarters than `fx-g10-value-band`, and positive carry on the held pairs in total. Net return a year above bills, and a net Sharpe ratio above +0.44.

Refuted if the net excess over `cash` after costs is zero or below, if the DSR over the 5 family trials stays below 0.95, or if StepM does not reject zero alpha. Also refuted if the held pairs' spot return is below zero, so that the unit earns only carry and not value.

## The result

The test: `scripts/backtest.py fx-g10-value-carry-agree`, on Yahoo Finance daily closes of the seven pairs, at the `quarterly` horizon from 2002-07-02 to 2026-12-02 (6,355 daily periods, 24.4 years). The start is later than `fx-g10-value-band`'s (2001-10-02) because the rule needs each pair's carry, and the yen rate is not known before 2002. Idle cash earns `DTB3`, which is also the `cash` benchmark. Held pairs earn or pay their carry (#1081). Fills pay the quoted spreads and `ibkr-fx` commissions (#1189), and shorts pay the default 0.20% a year borrow fee (#554). The family is `fx-five-year-value`, so the DSR counts 5 trials. The four earlier members were run again with `--family`, so each record counts 5 trials. No earlier verdict changed: all five are `rejected`.

**Verdict label: rejected.** These checks passed: the look-ahead oracle, **excess after costs and tax** (+0.000005 a period over `cash`), **position** (29.3% mean gross exposure, 62% of the time in the market) and **trading speed** (costs took 10% of the Sharpe ratio before costs). These checks failed: the **deflated Sharpe ratio** (DSR 0.394 against 0.95, over 5 trials) and **StepM** (it does not reject zero alpha at a 10% family-wise error). The warnings are the usual ones for this family: short positions outside the UK tax rules, unregulated FX venues, Yahoo survivorship, the default borrow fee, bad ticks, and no `USDJPY` carry in 51 of its held periods. The crisis windows cover 2008 and 2020, but not LTCM and Russia.

| Metric (net) | `fx-g10-value-carry-agree` (trial 5) | `fx-g10-value-band` (trial 4) | `eurusd-real-value-band` (trial 3) | `eurusd-real-value` (trial 2) | `fx-five-year-value` (trial 1) |
| --- | --- | --- | --- | --- | --- |
| Start | 2002-07 | 2001-10 | 2009-01 | 2009-01 | 2001-10 |
| A year | +1.9% | +1.2% | +1.2% | +0.5% | +0.0% |
| Benchmark, a year, same span | +1.8% (`cash`) | +1.8% (`cash`) | +1.5% (`cash`) | −0.8% (`EURUSD` held) | +4.7% (the pairs held) |
| Volatility | 3.2% | 4.8% | 6.1% | 8.7% | 10.0% |
| Sharpe ratio (over bills) | +0.04 | −0.09 | −0.01 | −0.07 | −0.13 |
| Max drawdown | −12.8% | −21.8% | −18.8% | −31.2% | −37.6% |
| Mean gross exposure | 29.3% | 59.0% | 44.7% | 99.7% | 99.8% |
| Costs, a share of capital | 5.2% | 9.1% | 3.4% | 2.8% | 6.1% |
| DSR (over 5 trials) | 0.394 | 0.185 | 0.249 | 0.179 | 0.145 |

`eurusd-real-value` and `fx-five-year-value` have no `cash` benchmark, so their benchmark is the pairs held. Each Sharpe ratio is the record's own, over the bill rate.

**The thesis held in part, and it was refuted.** The carry filter did what the write-up of `fx-g10-value-band` asked: the unit is the first in the family to earn more than bills after costs, with the family's best Sharpe ratio, DSR and drawdown, at half the exposure and costs of its parent. But the excess is very small (+0.1% a year), and the DSR and StepM fail by a wide margin. So the refutation conditions on DSR and StepM are met.

Net subperiods, against bills over the same days:

| Span | The unit, a year | Bills, a year | Sharpe ratio over bills | Max drawdown |
| --- | --- | --- | --- | --- |
| 2002–2007 | +2.6% | +2.9% | −0.21 | −2.2% |
| 2008–2016 | −0.5% | +0.3% | −0.14 | −12.8% |
| 2017–2026 | +3.6% | +2.6% | +0.47 | −4.1% |

- **All of the edge comes from 2017 to 2026.** From 2008 to 2016 the unit lost money when bills earned almost nothing. Its whole drawdown is in that span. A filter that works in one of three spans is weak evidence.
- **The filter cut the trades in half.** Mean gross exposure fell from 59% to 29%. The skipped trades were those where value and carry disagreed, which the parent's write-up showed paid −0.16% a quarter in carry.
- **The test does not separate spot from carry for the held pairs.** The harness record keeps only the book's return, so this write-up cannot say if the held pairs earned spot reversion or only carry. The last refutation condition (spot return below zero) is not tested. A per-pair decomposition needs the positions, which the record does not keep.

## What it did without

- **CPI deflation.** The score uses nominal five-year spot changes, not real exchange rates. `oecd-g10-cpi` stays under `wanted`.
- **A spot and carry split of the held pairs.** The record has no positions, so the result above is for the book only.
- **The yen's carry before 2002.** The rule cannot read carry before the yen rate is known, so the test starts in 2002-07.
- **An FX-native borrow fee.** FX shorts pay the default 0.20% a year (#554).

## Literature issues opened

- #1643: Lustig, Roussanov and Verdelhan (2011), common risk factors in currency markets. Koijen, Moskowitz, Pedersen and Vrugt (2018) is reviewed in `docs/literature/carry.md`. Asness, Moskowitz and Pedersen (2013) is reviewed in `docs/literature/value-momentum-everywhere.md`, and Taylor, Peel and Sarno (2001) is tracked in #1241.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.02% | +2.01% |
| Sharpe ratio, net | +0.089 | +0.087 |
| Maximum drawdown | -12.3% | -12.3% |
| Costs, of capital | 1.1% | 1.3% |
| Deflated Sharpe ratio | 0.226 | 0.223 |

The verdict does not change.
