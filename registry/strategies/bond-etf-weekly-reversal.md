# Weekly reversal across bond ETFs, scaled by each fund's volatility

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
