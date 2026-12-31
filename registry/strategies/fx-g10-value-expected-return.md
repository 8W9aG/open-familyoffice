# G10 five-year currency value, held on its expected reversion plus its carry

Draw `draw-1225164255`: a revise draw for `fx-g10-value-band` (`strategies`, `fx`, `quarterly`). It is a new trial in the family `fx-five-year-value`. This thesis is committed before any test.

## In brief

- **Claim:** A G10 dollar pair pays more than bills when its five-year reversion and its carry together promise more than 1.5% a year.
- **Rule:** Each quarter, hold each of seven pairs on the side of its carry plus 15% of its reversed five-year change, if above 1.5% a year, else bills.
- **Result:** Sharpe +0.13 and +2.2% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 18%; rejected.

## The claim

A G10 dollar pair pays more than bills when the return expected from it is large. That expected return has two parts: the yearly reversion of its five-year spot change, and its carry. So score each pair on the sum of the two, not on value alone. Hold it only when the sum is more than 1.5% a year, on the side of the sum.

## What failed in `fx-g10-value-band`

`fx-g10-value-band` holds a pair against its five-year spot change when that change is more than 10%. It is rejected, with +1.6% a year against bills' +1.8%. Its write-up gives the cause:

- **Carry took the spot edge.** Outside the band, spot earned +0.19% a quarter and carry cost 0.16% a quarter (`t = −6.08`).
- **The rule can't see that cost.** It opens the same position whether the pair earns 3% a year in carry or pays 3%.

`fx-g10-value-carry-agree` then held a pair only where the signs of value and carry agreed. It earned +2.0% a year, just above bills. But a sign filter reads no sizes. It drops a pair that is 40% cheap because its carry is −0.1% a year. It keeps a pair that is 11% cheap with almost no carry.

This revision puts both parts in one unit, percent a year, and adds them. When carry is zero, the rule is exactly `fx-g10-value-band`: a 10% change times 15% a year is 1.5% a year. A small adverse carry no longer closes a large value position. A large adverse carry closes it, or turns it round. A large carry alone can also open a position, which no earlier member did.

## The mechanism

A holder of a currency earns its spot change plus its carry. Real exchange rates revert slowly to purchasing power parity. The usual estimate of the half-life is three to five years, near 15% of the gap each year (Rogoff 1996). So a 10% gap is worth only 1.5% a year, and a rate gap of 2% a year can cancel it. Value without carry is therefore a bad measure of what the position pays.

Koijen, Moskowitz, Pedersen and Vrugt (2018) find that carry predicts returns in currencies, and that spot does not move to cancel it. Asness, Moskowitz and Pedersen (2013) find that the five-year change predicts them too.

Those who lose are hedgers who must hold a currency whatever it pays, and investors who follow a long trend past fair value. Part of the return can also be pay for risk: high-rate currencies fall together in a crisis.

**The reason for doubt.** The carry sort `g10-fx-carry` is rejected, and so is every member of this family. Adding two weak signals may give a third weak one. The rule can also hold a carry trade into a crash, as in 2008.

## The sources

- `fx-g10-value-band` and `fx-g10-value-carry-agree` in this registry. Their results to December 2026 gave the reason for this revision. So the backtest is not out of sample, and it counts as one more trial.
- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985 (`docs/literature/value-momentum-everywhere.md`).
- Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. and Vrugt, E. B. (2018). Carry. *Journal of Financial Economics* 127(2), 197–225 (`docs/literature/carry.md`).
- Rogoff, K. (1996). The purchasing power parity puzzle. *Journal of Economic Literature* 34(2), 647–668. It is cited from memory for the speed of reversion: this unattended run read no web page.

The rule is this registry's own revision, not a rule from one source. So the spec has no `source` and no split date.

**The dependency graph.** The thesis uses no edge. The reports on `EURUSD`, `USDCAD` and `USDCHF` (section 4 of each) say that the latest build has no usable edge into those pairs. The other four pairs have no report.

## The exact rule

- **Tickers:** `EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`.
- **Horizon:** `quarterly`. **Benchmark:** `cash`. **Family:** `fx-five-year-value`.
- **Expected return `e`:** `carry / 100 − 0.15 × return(price, 1260)`. Carry is the base currency's three-month rate less the quote currency's, in percent a year, as known at the bar.
- **Condition:** `e > 0.015` or `e < −0.015`.
- **Sizing:** inverse volatility over 252 bars, `side: sign` on `e`, and at most 25% in each pair. The rest earns bills. A held pair earns or pays its carry.

The speed of 0.15 is the one new parameter. It comes from the half-life above, and it is not tuned. The threshold is the parent's 10% band times that speed. All the other values are the parent's.

## The result expected, and what refutes it

Expected: a positive carry on the held pairs, more time in the market than `fx-g10-value-carry-agree`, and a Sharpe ratio above the +0.09 of that unit.

The thesis is refuted if one of these is true:

- The mean excess over bills after costs is zero or below.
- The Sharpe ratio is not above +0.09, so sizes add nothing to signs.
- The held pairs' spot return is below zero, so the unit earns only carry and not value.
- The deflated Sharpe ratio is below 0.95 over the family, or StepM does not reject zero alpha.

## The result

The test: `scripts/backtest.py fx-g10-value-expected-return`, on Yahoo Finance daily closes of the seven pairs, from 2002-07-02 to 2026-12-24 (6,378 periods). Idle cash earns the three-month bill rate. Each held pair earns or pays its OECD three-month rate gap (#1081). Returns, Sharpe ratios and drawdowns are net of costs and before UK tax.

**Verdict label: rejected.** Three deciding checks failed:

- **Deflated Sharpe ratio:** 0.336 against the level 0.95, over the family's 11 trials.
- **StepM:** it does not reject zero alpha at a family-wise error of 10%.
- **Excess after costs and tax:** the monthly Sharpe ratio over bills does not beat the benchmark's (gap −0.012, one-sided p = 0.54). The mean excess over bills is positive, at 0.0026% a period.

The look-ahead oracle, maximum drawdown and position checks passed. Costs took 2% of the Sharpe ratio. The unit is short of some pairs, which the UK tax rules here don't cover.

| Metric, net | This unit | `fx-g10-value-band` (parent) | `fx-g10-value-carry-agree` |
| --- | --- | --- | --- |
| Start | 2002-07 | 2001-10 | 2002-07 |
| A year | +2.4% | +1.6% | +2.0% |
| Sharpe ratio | +0.16 | −0.02 | +0.09 |
| Max drawdown | −17.4% | −15.3% | −12.3% |
| Mean gross exposure | 65% | 59% | 29% |
| Time in market | 98% | 75% | 63% |
| Deflated Sharpe ratio | 0.336 | 0.099 | 0.226 |

Bills earned 1.8% a year over each span.

### Spot against carry

The record keeps only the book's return. So a scratch script read the weights that the harness held on each day, and split each pair's return into spot and carry. The figures are sums over all days, in percent of capital, before trading costs and borrow fees.

| Part | This unit | Parent | `fx-g10-value-carry-agree` |
| --- | --- | --- | --- |
| Spot | +5.9% | +7.4% | +1.8% |
| Carry | +12.0% | −7.9% | +6.0% |
| Both | +17.9% | −0.5% | +7.8% |
| Net of all costs, over bills | +16.8% | −2.1% | +6.8% |

- **The revision fixed what failed.** Carry moved by about 20 points of capital, from a cost to a gain. Spot fell by only 1.5 points.
- **Two thirds of the return is carry.** Spot earned 5.9% in 24.5 years, or 0.24% a year, at a volatility of 4.4%. That can't be told from zero.
- **The franc and the yen pay the carry.** `USDCHF` earned +7.1% in carry and lost 3.9% in spot. `USDJPY` earned +2.4% in carry and lost 3.3% in spot. In both, the dollar's spot fall took much of the carry or more than all of it.

### By period

| Span | This unit, a year | Bills, a year | Sharpe ratio | Spot | Carry |
| --- | --- | --- | --- | --- | --- |
| 2002-07 to 2007 | +3.5% | +2.9% | +0.30 | −0.1% | +3.8% |
| 2008 to 2016 | −0.6% | +0.3% | −0.12 | −8.6% | +3.4% |
| 2017 to 2026 | +4.5% | +2.6% | +0.47 | +14.6% | +4.9% |

Carry was positive in all three spans. Spot was not. The whole drawdown of 17% came in 2008 to 2016, when the parent and `fx-g10-value-carry-agree` lost too. So the reversion part has worked in one span of three. Before 2008, few pairs had five years of prices, so that span rests on few positions.

### Whether the thesis held

**The thesis is refuted**, by one of its four conditions:

- The mean excess over bills is above zero: not refuted here.
- The Sharpe ratio of +0.16 is above +0.09: not refuted here. The gap is small, and no test was made of it.
- The held pairs' spot return is above zero: not refuted here, but it is too small to be evidence of value.
- The deflated Sharpe ratio is below 0.95, and StepM does not reject zero alpha: **refuted**.

Carry in the score is a better rule than a band on value alone. But it makes the unit mostly a carry trade, and `g10-fx-carry` is already rejected. The best of the family is still the dollar-neutral sort `fx-g10-value-sort`.

The family was run again, so each record counts 11 trials. No earlier member's verdict changed.

## What it did without

- **The real exchange rate.** The speed of 15% a year is an estimate for real rates, and the rule applies it to nominal changes. `oecd-g10-cpi` is under `wanted`.
- **The spread of the speed.** Only 0.15 was tested. Another speed would be another trial.
- **An out-of-sample span.** The family's results to December 2026 suggested the revision.
- **The years before 2002.** The rule needs the yen's rate, which is not known before then.
- **An FX borrow fee.** Shorts pay the default 0.20% a year (#554), on top of the carry.

## Literature issues opened

- #4305: Rogoff (1996), the purchasing power parity puzzle. The other sources are reviewed in `docs/literature/`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.39% | +2.38% |
| Sharpe ratio, net | +0.158 | +0.157 |
| Maximum drawdown | -17.4% | -17.5% |
| Costs, of capital | 1.4% | 1.6% |
| Deflated Sharpe ratio | 0.336 | 0.334 |

The verdict does not change.

## Rerun with no hole in the interbank rates (2027-01-01, #2764)

ALFRED kept no vintage of the OECD's interbank rates for months at a time. The store now dates each value in such a hole by the series' usual lag, which is an estimate. The old run read a stale rate where ALFRED kept no vintage: until 2018 for the euro, for months in 2013 and 2014 for the other currencies, and in 2022 and 2023 for the franc. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.38% | +2.25% |
| Sharpe ratio, net | +0.157 | +0.126 |
| Maximum drawdown | −17.5% | −18.0% |
| Deflated Sharpe ratio | 0.334 | 0.289 |

The verdict does not change.
