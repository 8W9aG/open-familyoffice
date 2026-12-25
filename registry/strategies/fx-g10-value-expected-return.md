# G10 five-year currency value, held on its expected reversion plus its carry

Draw `draw-1225164255`: a revise draw for `fx-g10-value-band` (`strategies`, `fx`, `quarterly`). It is a new trial in the family `fx-five-year-value`. This thesis is committed before any test.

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
