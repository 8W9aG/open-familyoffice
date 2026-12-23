# High yield or Treasuries, by whether credit or the curve pays more

Draw `draw-1223220119`: explore, bonds, monthly.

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
