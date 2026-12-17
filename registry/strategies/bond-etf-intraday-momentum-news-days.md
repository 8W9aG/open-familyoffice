# Intraday momentum in bond ETFs on CPI and payroll days

## Thesis

**The claim.** In TLT, AGG and HYG, the morning move carries on into the last half-hour more strongly on the days of the CPI and the Employment Situation releases than on other days. A rule that trades the last half-hour in the direction of the morning's move, only on those days, earns more than the three funds bought and held, after costs.

**The mechanism.** Gao, Han, Li and Zhou (2018, `docs/literature/market-intraday-momentum.md`) find that intraday momentum is stronger on days of major macroeconomic news. The CPI and the payroll report come out at 08:30 New York time, before the funds open. So the first bar, from the previous close to 10:30, holds the news. Dealers and funds that hedge rate risk, and slow investors who act near the close, then trade late in the day in the direction of that news. They lose to whoever supplies liquidity at the close. A large morning move also makes the last half-hour's move large, so the edge for each trade can be larger than a round trip's cost.

**Why a revision.** `bond-etf-intraday-momentum` traded every day and was rejected. Its edge before costs was under 1 bp a trade (TLT +0.84 bp, t 4.31), and a round trip costs about 2 bp. This revision changes one thing: it trades only on release days. It trades about 24 days a year in place of 252, so each trade must earn more, not the year in total. It is a new trial in the family `bond-etf-intraday-momentum`.

**The sources.** Gao, Han, Li and Zhou (2018), "Market intraday momentum", *Journal of Financial Economics*. The review gives the sample end as 2013 and the publication as 2018. The backtest splits at the sample end, so everything after 2013 is out of sample. The review read Section 5, on news days, only in outline, so it does not record which four releases the paper uses or the size of the effect on them. The choice of the CPI and the payroll report here is this unit's own, not the paper's.

**What the dependency graph says.** No ticker report covers TLT, AGG or HYG. The draw's suggested edges, such as SPY to VWEHX at a lag of two days and euro-area and UK interbank rates to HYG at lags of months, are daily or monthly. None bears on a same-day, hourly rule. So the thesis uses none of the graph's edges.

**The rule.** The rule of `bond-etf-intraday-momentum` with its parameters unchanged, plus one gate. At the 14:30 New York decision, for each of TLT, AGG and HYG, take the sign of the return from the previous day's last close to the close of the first hourly bar (10:30), four closed bars back (`first_bar: 4`, `one: 1`). Hold that position, long or short, in equal shares from 15:30 to 16:00 (`entry_start: 14.5`, `entry_end: 15`). The new gate: hold only when a CPI release (`macro-calendar` `release.10`) or an Employment Situation release (`release.50`) came out in the 7 hours before the decision (`news_hours: 7`), that is, at 08:30 the same day. Hold bills otherwise. The benchmark is 1/N of the three funds held long. The window of 7 hours is set by the clock: it takes in 08:30 and not the day before. No parameter is fitted.

**The result expected.** On release days, an edge before costs of a few basis points a trade in TLT, above the 2 bp of a round trip. A positive excess over the benchmark after costs, and a Sharpe ratio above the benchmark's, with the effect present after 2013.

**What refutes it.** The thesis is refuted if the net Sharpe ratio is not above that of the benchmark, if the deflated Sharpe ratio fails the harness's level, or if the edge after the source's sample end is at or below zero.
