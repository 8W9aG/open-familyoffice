# Intraday momentum in the gold ETF on days of a large move, over twenty years of hourly bars

Draw `draw-1214044728`: a revise draw for `commodity-etf-intraday-momentum-timed` (`strategies`, `commodities`, `hourly`). It adds trial 4 to `family: commodity-etf-intraday-momentum`. `commodity-etf-intraday-momentum`, `commodity-etf-intraday-momentum-timed` and `commodity-etf-intraday-momentum-rod` stay published unchanged. This thesis was written before any test.

## In brief

- **Claim:** After GLD rises more than 1% from the previous close to 14:30, it keeps rising in the last half hour.
- **Rule:** Each day, hold GLD long from 15:30 to 16:00 if its return from the previous close to 14:30 is above 1%, else bills.
- **Result:** Sharpe -2.32 and -1.5% a year, against bills' +1.8% a year, from 2004 to 2026, with a drawdown of 39%; rejected.

## What failed in the family

- **`commodity-etf-intraday-momentum-timed`** traded GLD, SLV and USO, long or short, on the return from the previous close to 10:30. It was rejected: Sharpe −6.59, costs 51.7% of capital, and a return before costs that was not positive. USO had no quoted spread, so the harness estimated a large one from the bars' ranges.
- **`commodity-etf-intraday-momentum-rod`** held GLD and SLV long when the return from the previous close to 14:30 was above zero. It was rejected: −0.3% a year against bills' +4.4%. Its decomposition found that GLD continued (+1.07 bps a day when held, +1.71 bps a day after a rise of more than 1%), but SLV reversed. SLV's commissions per share also made 77% of the costs.
- **All three trials had about 2.9 years of Yahoo hourly bars** (2024 to 2026), in one bull market for gold. So no test had the power to find an effect of 1 or 2 bps a day.

This revision makes three changes. It holds GLD only. It trades only after a large move, where the decomposition found the largest continuation. It runs on Alpha Vantage's hourly bars (`alpha-vantage-intraday`, now GLD's `hourly` source), which start with the fund in 2004. That is about 20 years in place of 2.9.

## The claim

On days when GLD has risen more than 1% from the previous close to 14:30 New York time, GLD continues to rise in the last half hour, 15:30 to 16:00. A long position in that half hour earns more than bills after costs.

## The mechanism

Gao, Han, Li and Zhou (2018) find that the first half hour predicts the last half hour in SPY and in ten other heavily traded ETFs. Their explanations are late-informed traders and the rebalancing of hedged positions near the close. After a large move, dealers who are short gamma, and leveraged funds that rebalance daily, buy in the direction of the move near the close. The effect is stronger on volatile days, by the paper's own splits. The traders who lose to it are those who must trade at the close whatever the price: the hedgers and the daily rebalancers.

## The sources

- **Main source:** Gao, Han, Li and Zhou (2018), "Market intraday momentum", reviewed in `docs/literature/market-intraday-momentum.md`. Its sample ends in 2013, and it was published in 2018. So the backtest's span after 2018 is out of the paper's sample.
- **The threshold and the choice of GLD come from this family's own trial 3** (`commodity-etf-intraday-momentum-rod`, its decomposition on 2024 to 2026). They carry hindsight on 2024 to 2026. The years 2004 to 2023 were not seen when they were chosen, so those years are the fair test of them. The write-up reports the result before and after 2024.
- Baltussen, Da, Lammers and Martens (2021), on intraday momentum in futures, is queued in #1070 and not yet reviewed. This thesis does not rest on it.

## What the dependency graph says

GLD's report (`docs/tickers/GLD.md`, section 4, data through 2026-12-10) says that the latest build has no usable edge into GLD. This thesis uses no graph edge.

## The exact rule

- **Ticker:** GLD.
- **Signal:** at the 14:30 New York decision bar, the return from the previous day's last close to the close of the 13:30 bar, which is `return(price, 5)`, as in trial 3.
- **Entry:** when that return is above 0.01 (1%), hold GLD long, at full weight, for the 15:30 to 16:00 bar.
- **Otherwise:** bills (three-month Treasury bill rate).
- **Benchmark:** cash, as in trial 3, because the rule is in the market for under 1% of hours.
- **Family:** `commodity-etf-intraday-momentum`.

## The result expected, and what refutes it

Expected: a positive mean return before costs on the days held, of more than GLD's 1 bp half spread a round trip, over 2004 to 2026 and over 2004 to 2023 alone.

Refuted if the mean excess over bills after costs is at or below zero, or if the deflated Sharpe ratio over the family's 4 trials is under the harness's level. Also refuted as a signal if the mean return before costs on the held days, over 2004 to 2023, is not above zero.

## The result

The test: `scripts/backtest.py gold-etf-intraday-momentum-large-move`, on Alpha Vantage's hourly bars of GLD from 2004-11-19 to 2026-12-11 (38,819 periods), with idle cash at the three-month bill rate, UK tax, and the benchmark `cash`.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's 4 trials. StepM does not reject a zero alpha. The mean excess over bills after costs and tax is −0.000017 a period.

| Metric | Strategy, net of costs, before UK tax | Bills |
| --- | --- | --- |
| Total | −17.7% | +49.7% |
| A year | −0.9% | +1.8% |
| Volatility | 1.3% | 0.2% |
| Sharpe ratio | −1.97 | n/a |
| Max drawdown | −32.7% | 0.0% |

The rule held GLD on 823 days, 2.1% of the hours. Costs came to 71.0% of capital, and they take 130% of the Sharpe ratio before costs (the trading speed check).

**After the source.** The harness splits at the paper's sample end, 2013-12-31. Before it, the Sharpe ratio was −1.81. After it, the Sharpe ratio was +0.83, but the mean excess over bills was still −0.0000067 a period. So the rule did not beat bills after the paper's sample either.

### The signal before costs

The returns below are GLD's close-to-close returns over the 15:30 to 16:00 bar, from the same hourly bars, with no costs. They are not the harness's result. They show what the costs took.

| Span | Every day | Return above 1% (held) | Return below −1% | Return above 0 | Return at or below 0 |
| --- | --- | --- | --- | --- | --- |
| 2004 to 2013 | +0.50 bp (2,284) | +3.67 bp, t +3.05 (412) | +0.12 bp (342) | +1.14 bp (1,217) | −0.23 bp (1,067) |
| 2014 to 2023 | −0.09 bp (2,508) | +2.31 bp, t +2.49 (247) | −3.10 bp (231) | +0.62 bp (1,302) | −0.85 bp (1,206) |
| 2004 to 2023 | +0.19 bp (4,792) | +3.16 bp, t +3.82 (659) | −1.18 bp (573) | +0.87 bp (2,519) | −0.56 bp (2,273) |
| 2024 to 2026 | +0.84 bp (740) | +1.89 bp, t +1.34 (163) | −2.83 bp (119) | +1.15 bp (416) | +0.45 bp (324) |

**The signal held, but the costs took it.** On the years 2004 to 2023, which trial 3 did not see, the last half hour after a rise of more than 1% gained 3.16 bp before costs, with a t-statistic of 3.82. The sign held in each decade. After a fall of more than 1%, the last half hour fell in 2014 to 2023. So the continuation that Gao, Han, Li and Zhou (2018) found in SPY is in GLD's hourly bars too.

The harness's net return on the held bars was −2.96 bp before 2024 and +1.23 bp from 2024. So the costs were about 6.1 bp a round trip before 2024, and about 0.7 bp from 2024. The difference is the spread. GLD's quoted spread of 1 bp applies only from 2024-01-01 (`registry/tickers/GLD.yaml`). Before that, the harness estimates the spread from the bars' ranges, which overstates it for one of the most traded ETFs (`registry/README.md`, `spread`). From 2024, at the quoted spread, the held bars earned more than bills, but over 163 days only.

**The thesis did not hold as a strategy.** The mean excess over bills after costs is below zero, and the DSR is under the level. It held as a signal: the refutation on the signal, a mean before costs at or below zero on 2004 to 2023, does not apply.

### What it did without

- **A quoted spread before 2024.** A sourced quote of GLD's spread for earlier years would replace the range estimate. The edge before costs, about 3 bp, is larger than a spread of 1 or 2 bp, so such a quote could change the verdict. It needs a dated source, so this run does not guess one.
- **The closing auction.** The paper's trade exits at the close. The harness charges half the spread on the exit as well.
- **Data quality.** The harness flags 51 suspect moves in GLD's hourly bars, the first on 2004-12-08.

### Family rerun

The revision makes the family 4 trials, so `scripts/backtest.py gold-etf-intraday-momentum-large-move --family` reran the three earlier members. Their records now run on Alpha Vantage's bars from 2004, because GLD, SLV and USO now read their hourly bars from `alpha-vantage-intraday`. Each stays rejected.

### Literature issues

None opened. Gao, Han, Li and Zhou (2018) is reviewed in `docs/literature/market-intraday-momentum.md`, and Baltussen, Da, Lammers and Martens (2021) is queued in #1070.
