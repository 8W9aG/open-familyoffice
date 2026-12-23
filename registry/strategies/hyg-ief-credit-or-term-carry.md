# High yield or Treasuries, by whether credit or the curve pays more

Draw `draw-1223220119`: explore, bonds, monthly.

## In brief

- **Claim:** Holding whichever of credit and duration pays the higher carry beats holding both in equal shares.
- **Rule:** Each month, hold HYG while the Baa spread is at or above the 10-year less three-month slope, else IEF.
- **Result:** Sharpe +0.27 against buy and hold's +0.31 from 2007 to 2026, with a drawdown of 35% against 17%; rejected.

## Thesis

**Claim.** A bond investor is paid for two risks: credit, by the spread of a corporate yield over a Treasury yield, and duration, by the slope of the Treasury curve over the bill rate. Holding the fund whose risk is paid more at the start of each month earns a higher Sharpe ratio than holding both funds in equal shares. HYG (high-yield corporate bonds) is the credit fund, and IEF (7–10 year Treasuries) is the duration fund.

**Mechanism.** Carry is the return that an asset earns if prices do not change. When the credit spread is wider than the curve is steep, lenders to weak companies are scarce, and the buyer of HYG is paid to take their place. When the curve is steeper than the spread is wide, credit is dear and duration is cheap, so IEF is the better-paid risk. The losers are the holders with a fixed mandate, and the forced sellers of credit in a crisis. They pay the premium to whoever can move between the two. The main risk is that carry is wide just before losses: the rule buys credit while the spread is wide, also when it is still widening, as in the autumn of 2008.

**Sources.**

- Koijen, Moskowitz, Pedersen and Vrugt, "Carry" (`docs/literature/carry.md`, read from the NBER working paper of August 2013). Its sample ends in September 2012. It finds that carry predicts returns inside each class, credit and the slope of the Treasury curve among them. It does not choose between credit and duration, so this rule is a further claim.
- `docs/literature/expected-returns-ilmanen.md` treats the credit and term premia as separate rewards.

The backtest is split at 2012-09-30, the source's sample end.

**What was already known.** Earlier units bear on this one, and I read their results before I wrote this. `hyg-ief-relative-momentum` switches the same two funds by six-month return, and its lead came from 2007 to 2009 only. `hyg-baa-spread-value` holds HYG while the Baa spread is above its own five-year mean, and was rejected. `treasury-curve-carry` holds Treasuries while the curve slopes up, and was rejected. None compares the two premia with each other. This rule is a new idea and not a revision of any of them, so it names no family.

**The dependency graph.** No ticker report covers HYG, IEF, `BAA10Y` or `T10Y3M`. The suggested edges of the build as of 2020-01-01 (`registry/graphs/suggested-edges.json`) give three edges onto HYG, from the UK's and the euro area's three-month rates and from VWEHX, and none onto IEF. The rule uses none of them.

**Rule.** At the start of each month:

- Read FRED's `BAA10Y` (Moody's Baa corporate yield less the 10-year Treasury yield) and `T10Y3M` (the 10-year less the three-month Treasury yield), each as known then.
- Hold HYG with the full book when `BAA10Y` is at or above `T10Y3M`. Otherwise hold IEF with the full book.
- The rule has no window and no threshold to tune. The one parameter, `one: 1`, only names which fund a condition speaks of.
- The benchmark is HYG and IEF in equal shares, bought and held.

`BAA10Y` stands in for the high-yield spread, because FRED serves only about three years of the ICE high-yield spread. A Baa spread is narrower than a high-yield spread, so the rule leans towards IEF more than a comparison with the high-yield spread would.

**Expected result.** A net Sharpe ratio above the benchmark's, with few switches and so low costs. I expect no smaller largest loss, because the rule holds credit in a crisis.

**Refuted if** the net Sharpe ratio is not above the benchmark's, or the deflated Sharpe ratio fails, or the rule does not beat the benchmark after September 2012.

## Result

`uv run python scripts/backtest.py hyg-ief-credit-or-term-carry` ran the spec once, over 2007-05-02 to 2026-12-22 (4,943 daily bars). The record is `backtests/hyg-ief-credit-or-term-carry.json`. The verdict is **rejected**, and the thesis did not hold.

| | Strategy, net | HYG and IEF in equal shares |
| --- | ---: | ---: |
| Return a year | +3.9% | +3.3% |
| Volatility | 10.6% | 6.1% |
| Sharpe ratio | +0.27 | +0.31 |
| Largest loss | −35.2% (2007-09 to 2008-11) | −17.3% |

- The Sharpe ratio is below the benchmark's, which refutes the claim.
- The deflated Sharpe ratio is 0.880 over 1 trial, under the level of 0.95, which refutes it again. StepM does not reject a zero alpha.
- Costs were small, as expected: 2% of the Sharpe ratio before costs.

**After the source.** Split at the source's sample end, 2012-09-30:

| | To September 2012 | After it |
| --- | ---: | ---: |
| Sharpe ratio, net | +0.40 | +0.46 |
| The benchmark's Sharpe ratio | +0.89 | +0.40 |

The third test passed: after the source's date the rule is a little ahead of the benchmark. The next section shows that this lead is not evidence of timing.

**Why it failed.** The rule was almost always long credit. It held HYG in 206 of the 236 months, and it has not switched since November 2014. The table gives each spell. The two funds' totals are before costs and tax.

| Held | From | To | Strategy, net | HYG | IEF |
| --- | --- | --- | ---: | ---: | ---: |
| HYG | 2007-05 | 2009-07 | −5.3% | −2.5% | +19.9% |
| IEF | 2009-08 | 2010-06 | +9.0% | +9.5% | +8.7% |
| HYG | 2010-07 | 2010-12 | +10.0% | +11.5% | −0.2% |
| IEF | 2011-01 | 2011-07 | +6.6% | +4.7% | +6.7% |
| HYG | 2011-08 | 2013-08 | +12.5% | +14.9% | +5.9% |
| IEF | 2013-09 | 2013-09 | +1.6% | +0.8% | +1.8% |
| HYG | 2013-10 | 2013-11 | +2.0% | +3.0% | −0.1% |
| IEF | 2013-12 | 2014-10 | +5.3% | +4.3% | +5.3% |
| HYG | 2014-11 | 2026-12 | +42.4% | +57.7% | +14.4% |

- **The first spell cost the most.** The curve was close to flat for most of 2007 (its slope averaged 0.15 points), so the rule went into the financial crisis in HYG. The spread then widened, and that kept it there. The thesis named this risk.
- **The switches that it made were mostly right.** From August 2009 to October 2014 the held fund beat the other in six of seven spells, two of them a month or two long. Seven spells in five years are too few to tell skill from chance.
- **The lead after 2012 is mostly one position.** The last spell covers 12 of the 14 years after the split. HYG beat IEF over it, and the rule made no choice in that time.

The rule compares two levels that differ on average. The Baa spread is usually wider than the curve is steep, so the comparison mostly says "hold credit", and it says so most firmly in a crisis.

**A check on the data.** The saved FRED vintages of `BAA10Y` start in January 2014. For earlier months the harness uses an estimated release time. The fund held in each of the 236 months is the one that the two series give when read one, two or three days before the month's first bar. So the choice does not depend on the exact delay.

## What it did without

- **The high-yield spread itself.** `BAA10Y` measures credit of a better grade than HYG holds. The high-yield spread is wider, so with it this rule would hold HYG even more often. The full history is under `wanted`, and it would help a rule that compares each premium with its own past more than it would help this one.
- **More than one long cycle.** HYG lists in 2007, so the test sees few switches.

**What a revision could try,** as a new trial in this family: compare each premium with its own trailing mean, or divide each by its fund's volatility, as carry strategies often scale risk. Either would remove the constant lean to credit. But this unit's failure in 2008 came from a wide spread that kept widening, and neither change addresses that alone.

## Literature

Both sources already have pages in `docs/literature/`. This unattended run read no outside source, and no literature issue was opened.
