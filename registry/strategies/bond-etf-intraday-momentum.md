# Intraday momentum in Treasury, aggregate and high-yield bond ETFs

Draw `draw-1214025402`: explore, bonds, hourly.

## In brief

- **Claim:** In TLT, AGG and HYG, the move from the previous close to 10:30 carries on into the last half-hour of the day.
- **Rule:** Hold each fund long or short, by the sign of that move, from 15:30 to 16:00 New York time, and bills otherwise.
- **Result:** Sharpe −7.19 against the three funds' +0.23 from 2002 to 2026, with a drawdown of 100% against 28%; rejected.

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

## The test

`scripts/backtest.py bond-etf-intraday-momentum`, on Alpha Vantage's hourly bars of the regular session from 2002-07-31 to 2026-12-11 (42,831 periods, 6,573 of them in the market), with idle cash at the three-month bill rate. Tax isn't applied, because the tax rules here don't cover shorts.

| | Strategy, net | The three funds held long |
|---|---|---|
| Return a year | −11.7% | +3.3% |
| Sharpe ratio | −8.17 | +0.24 |
| Largest loss | −95.2% | −28.1% |

The verdict is **rejected**. The DSR is 0.000 against the level of 0.95. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs is −0.009% a period. Costs total 127% of the starting capital, and the harness's trading-speed check finds that they take 485% of the Sharpe ratio before costs.

**The after-the-source check.** The harness splits at the paper's sample end, 2013-12-31. The net Sharpe ratio is −4.97 before it and −10.13 after it, against the benchmark's +0.68 and +0.29. The mean excess is negative in both spans.

**The edge before costs.** The harness doesn't report a gross return, so a short script read the same bars. It took the sign of each day's return from the previous close to 10:30, and the return from 15:30 to 16:00 in that direction, for each fund:

| Fund | Days | Mean before costs | t | Before 2018 | From 2018 |
|---|---|---|---|---|---|
| TLT | 6,005 | +0.84 bp | 4.31 | +1.04 bp (t 4.77) | +0.50 bp (t 1.34) |
| AGG | 5,694 | +0.24 bp | 2.29 | +0.28 bp (t 1.83) | +0.17 bp (t 1.49) |
| HYG | 4,786 | +0.73 bp | 2.85 | +1.11 bp (t 2.56) | +0.28 bp (t 1.24) |

## Did the thesis hold?

**No.** All three refutations apply: the net Sharpe ratio is far below the benchmark's, the DSR fails, and the edge after the publication is negative after costs.

The pattern itself is there. Before costs, the last half-hour follows the morning in all three funds. The effect is strongest in TLT, at t 4.3 over 24 years, which agrees with the paper's Table 13. But it is less than one basis point a trade. A round trip at TLT's quoted spread of 1 bp costs at least that much before the broker's fee, so even TLT loses after costs. After 2018 the edge is about half of what it was, and no fund's t is above 1.5. This is close to the fall of about 58% that `post-publication-decay.md` predicts. HYG's edge fell the most, so the thesis's idea that HYG's lag behind stocks would slow the fade did not hold.

## What it had to do without

- **The paper's signal and window.** Alpha Vantage's bars are joined on an hourly grid whose first bar closes at 10:30, not the paper's 10:00. The last bar is the half-hour to 16:00, which is the paper's window. The closing price is the last trade of the bar, not the closing auction.
- **AGG's spread.** The registry has no quoted spread for AGG, and HYG's starts in 2024. Before that, the harness estimates their spreads from the bars' ranges, which overstates a small spread (`spreads.py`, #1175). AGG's edge before costs is only +0.24 bp, so a quoted spread of 1 bp would not change the verdict.
- **Volume in the early years.** AGG and HYG traded thinly in their first years, so their early half-hour closes can be stale.

## Data that would help

- Minute bars with the closing auction's price (`wanted`). They would let the rule read the paper's 10:00 signal and trade at the official close, and they would give each fund's own spread in place of the range estimate. They would not make a sub-basis-point edge pay for a spread of one basis point.

## Literature

Gao, Han, Li and Zhou (2018) has its review in `docs/literature/market-intraday-momentum.md`. Baltussen, Da, Lammers and Martens (2021) has its open review issue, #1070. No new issue was needed.
