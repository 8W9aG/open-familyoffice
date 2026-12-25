# Weekly reversal across bond ETFs, scaled by each fund's volatility

## In brief

- **Claim:** The bond ETF that fell most last week, in units of its own volatility, recovers part of that fall the next week.
- **Rule:** Each week, hold the one of AGG, IEF, HYG and TLT with the most negative 5-day return over its 63-day volatility, and bills when all four rose.
- **Result:** Sharpe −0.12 against the four funds' +0.22 from 2002 to 2026, with a drawdown of 34% against 26%; rejected.

## The claim

Among four bond ETFs (AGG, IEF, HYG and TLT), the fund that fell most last week, measured in units of its own volatility, recovers part of that fall in the next week. So holding that fund for a week, and bills when all four rose, has a higher Sharpe ratio than the four held in equal shares.

## The mechanism

Lehmann (1990) explains weekly reversal in stocks as a price for liquidity: when many holders sell at once, the price falls below its value, and a buyer who supplies liquidity earns the rebound. Bond ETFs have a reason for such pressure. A wave of redemptions makes an authorized participant sell the fund's bonds, or makes the fund trade at a discount to its net asset value. The bonds themselves trade over the counter, and dealers absorb the flow only at a price. In March 2020 HYG and the broad bond funds traded far below their net asset values, and then recovered. Who loses: holders who must sell in a week of outflows, such as funds that meet redemptions and investors who sell after a loss.

There is a reason to expect the opposite. Treasury yields carry news about the path of policy rates, and a large weekly rise in yields often continues, as in 2013 and 2022. The time-series momentum of bonds (`docs/literature/time-series-momentum.md`) says that past returns over months predict the same sign. The report on TLT (`docs/tickers/TLT.md`, section 4) gives an autocorrelation of the daily return of −0.028 at lag 1, about two standard errors below zero, but −0.003 at lag 5. So the evidence for a weekly reversal in Treasuries is small. Costs also matter: the rule can switch fund each week.

## The sources

- **The main source:** Lehmann (1990), "Fads, Martingales, and Market Efficiency", *Quarterly Journal of Economics* 105(1), reviewed in `docs/literature/weekly-reversal-lehmann.md`. Its sample ends in December 1986, and it was published in 1990. It studies NYSE and AMEX stocks, not bonds. So all of this backtest is after the source, and the test of bonds is a transfer of the idea, not a replication.
- **The TLT report:** `docs/tickers/TLT.md`, section 4, with `data_through` 2026-12-16. I read only its autocorrelation line, which gives no rule. The rule does not come from it, so the spec does not set its `sample_end`.

## What the dependency graph says

The TLT report says that the latest build has no usable edge into TLT. The draw suggests, from the build as of 2020-01-01, an edge from `VWEHX` to `HYG` at lag 5 with a positive sign, and edges from `SPY` and `IVV` to `VWEHX` with a positive sign. Those edges say that a fall in stocks or in the mutual fund is followed by a fall in HYG, which is momentum, not reversal. So the graph, if anything, disagrees with this thesis for HYG. The rule uses no edge, and the spec names none.

## The exact rule

- **Universe:** AGG, IEF, HYG and TLT, on prices with dividends reinvested. VWEHX, the first ticker that the draw suggests, is left out: it is a mutual fund that trades once a day at its net asset value, and Vanguard limits a round trip within 30 days, so a weekly rule cannot trade it.
- **Score:** minus the fund's 5-day total return, divided by the standard deviation of its last 63 daily total returns. The scaling puts the four funds on one scale. Without it, TLT, which moves about twice as much as AGG, would be the largest loser in most weeks.
- **Gate:** a fund is held only if its 5-day return is below zero.
- **Holding:** the one fund with the highest score that passes the gate, at 100%. When all four rose, three-month Treasury bills.
- **Rebalance:** weekly, at the harness's weekly bar.
- **Parameters:** the 5 days are Lehmann's one week. The 63 days (about three months) is a common window for volatility. Both are fixed before the test and are not searched.
- **Benchmark:** the harness's default, the four funds bought and held in equal shares.

## The result expected, and what refutes it

Expected: a Sharpe ratio a little above the benchmark's before costs, with gains in the weeks after a flight from credit, such as in 2008 and March 2020. After costs, the margin is small or gone.

Refuted if the net Sharpe ratio is not above the benchmark's over the same span, or if the rule fails the deflated Sharpe ratio. With an autocorrelation of −0.003 at lag 5 in TLT, a refutation is the more likely outcome.

## The test

`uv run python scripts/backtest.py bond-etf-weekly-reversal` ran the spec once, on Yahoo's daily prices from 2002-11-05 to 2026-12-18 (6,069 periods), after costs and before UK tax, with idle cash at the three-month bill rate. It is the family's first trial. The record is `backtests/bond-etf-weekly-reversal.json`. AGG and HYG list after 2002, so the first years choose between IEF and TLT only.

## The result

**Verdict label: rejected.** The deflated Sharpe ratio is 0.28 against the level 0.95, and StepM does not reject a zero alpha.

| Metric | Strategy, net | Buy and hold of the four | 1/N |
| --- | --- | --- | --- |
| Total | +2.4% | +107.1% | |
| A year | +0.1% | +3.1% | +2.8% |
| Volatility | 10.0% | 6.9% | |
| Sharpe ratio | −0.12 | +0.22 | +0.18 |
| Max drawdown | −34.4% | −25.7% | −26.3% |

The rule was in a fund on 68% of days. Costs came to 90% of capital over the 24 years, and the harness reports that they take 86% of the Sharpe ratio before costs, over Carver's limit of a third. So the rule had a small positive edge before costs, and it was gone after them. In the days it held a fund, its return was below the benchmark's on the same days (in-market return −0.003% a day, probabilistic Sharpe ratio 0.39).

**The thesis did not hold.** The volatility-scaled loser of the week did not earn more than the four funds held together, even before the costs took most of what it earned. The largest loss, 34%, was larger than the benchmark's, because the rule puts the whole book in one fund, often TLT or HYG after a sharp fall, and some falls continued, as in 2022.

**After the source.** All 6,069 periods are after Lehmann's sample end of 1986-12-31. Over them the Sharpe ratio before tax is +0.06 against the benchmark's +0.48. So the weekly reversal in stocks did not carry over to bond ETFs in this sample.

## What the unit had to do without

- **Quoted spreads.** TLT has a quoted spread of 1 bp, and HYG has one only from 2024. AGG and IEF keep the harness's estimate from daily ranges, which is mostly the bar's volatility (#1175). So the costs are likely too high. But the rule's return before costs was small, so a lower cost would not make it beat the benchmark by a margin that the deflated Sharpe ratio accepts.
- **The fund's discount to its net asset value.** The mechanism is selling pressure that pushes a fund below its value. The rule reads only the price, so it cannot tell a fall from selling pressure from a fall that the news about rates or credit caused.
- **VWEHX.** The mutual fund is left out, because its limits on round trips forbid a weekly rule.

## Literature issues opened

None. Lehmann (1990) is reviewed in `docs/literature/weekly-reversal-lehmann.md`, and `docs/literature/time-series-momentum.md` covers the prior for momentum in bonds.
