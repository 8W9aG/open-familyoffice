# Intraday momentum in the gold ETF on days of a large move, over twenty years of hourly bars

Draw `draw-1214044728`: a revise draw for `commodity-etf-intraday-momentum-timed` (`strategies`, `commodities`, `hourly`). It adds trial 4 to `family: commodity-etf-intraday-momentum`. `commodity-etf-intraday-momentum`, `commodity-etf-intraday-momentum-timed` and `commodity-etf-intraday-momentum-rod` stay published unchanged. This thesis was written before any test.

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
