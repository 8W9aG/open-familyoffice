# Intraday momentum in Treasury, aggregate and high-yield bond ETFs

Draw `draw-1214025402`: explore, bonds, hourly.

## Thesis

**The claim.** In TLT, AGG and HYG, the return from the previous day's close to 10:30 New York time predicts the sign of the return over the last half-hour of the same day, 15:30 to 16:00. A rule that trades the last half-hour in the direction of the morning's move earns more than each fund bought and held, after costs.

**The mechanism.** Gao, Han, Li and Zhou (2018, `docs/literature/market-intraday-momentum.md`) give two causes. First, traders who must rebalance or hedge, such as leveraged ETFs and option dealers who are short gamma, trade late in the day in the direction of the day's move. Second, informed traders who are slow to act trade near the close, when liquidity is high. Both give the last half-hour the sign of the morning. The losers are the liquidity takers who must trade at the close whatever the price. The paper finds the effect in TLT in its Table 13. Bond funds also hold the overnight news of foreign rate markets and of the 08:30 data releases, which the first bar's signal carries. HYG's prices lag those of the stock market, which may make its signal slower to fade.

**The sources.**

- Gao, Han, Li and Zhou (2018), "Market intraday momentum", *Journal of Financial Economics*. The review gives the sample end as 2013 and the publication as 2018. The backtest splits at the publication: everything after 2018 is out of sample.
- Baltussen, Da, Lammers and Martens (2021), whose hedging-demand account `treasury-futures-intraday-momentum` tests on ZN and ZB. That unit has only Yahoo's two years of hourly bars. This unit uses Alpha Vantage's hourly bars of the ETFs, which go back to 2002 for TLT, so it has much more power.

**What the dependency graph says.** No ticker report covers TLT, AGG or HYG. The draw's suggested edges, such as SPY to VWEHX at a lag of two days and euro-area and UK interbank rates to HYG at lags of months, are daily or monthly. None of them bears on a same-day, hourly rule. So the thesis uses none of the graph's edges.

**The rule.** `commodity-etf-intraday-momentum-timed`'s rule, with its parameters unchanged, on three bond ETFs. At the 14:30 New York decision, for each of TLT, AGG and HYG, take the sign of the return from the previous day's last close to the close of the first hourly bar (10:30), four closed bars back (`first_bar: 4`, `one: 1`). Hold that position, long or short, in equal shares from 15:30 to 16:00 (`entry_start: 14.5`, `entry_end: 15`). Hold bills otherwise. The benchmark is 1/N of the three funds held long. The parameters come from the earlier units, so this test fits none.

**The result expected.** A small, positive return per trade. The rule trades about 252 half-hours a year in each fund, at a cost of 1 bp a side for TLT. The edge must be larger than about 2 bp a round trip to survive. A positive excess over the benchmark after costs and a Sharpe ratio above the benchmark's, with the effect present after 2018.

**What refutes it.** The thesis is refuted if the net Sharpe ratio is not above that of the benchmark, or if the deflated Sharpe ratio fails the harness's level, or if the edge after the publication date is at or below zero.
