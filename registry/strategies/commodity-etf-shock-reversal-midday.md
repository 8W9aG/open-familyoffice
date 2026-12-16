# Commodity ETFs: fade a large move in a midday hour, with a hold that ends at the close

Draw `draw-1216065918`: a revise draw for an hourly strategy in the commodities market. It revises `commodity-etf-shock-reversal-flat-night`, so it is a new trial in that unit's family, `commodity-etf-hourly-shock-reversal`, the fourth. This thesis was written before any test.

## The claim

After an hour of the US session in which a commodity ETF moves far more than usual, the ETF gives back part of the move in the next few hours. So, for each of GLD, SLV and USO, hold the ETF against a large move in the 10:30, 11:30 or 12:30 bar, for 3 bars, so that each hold ends at the 16:00 close of the same session. This rule earns more than bills a unit of risk, after costs.

## What failed in the units that this revises

- `commodity-etf-hourly-shock-reversal` faded every large bar, and was rejected at Sharpe −1.76. Most of its shocks were the session's first bar, which holds the overnight gap, and gaps continued.
- `commodity-etf-intraday-shock-reversal` left out the first bar as a shock, and was rejected at Sharpe −0.48. Its 7-bar holds ran over the night and through the next gap.
- `commodity-etf-shock-reversal-flat-night` was flat over the night, and was rejected at Sharpe −1.20 and −3.4% a year. Its write-up names the cause: "a shock from the day before is held again from the next 10:30 close, for what is left of its 7 bars. That is what doubled the trades." The trades went from 954 to 1,974, and the costs from 82% to 120% of capital.

This revision addresses that cause. A shock counts only when its 3-bar hold fits in what is left of the session. So no hold is cut by the close, and no position opens again on the next day. Each shock pays one spread to open and one to close, and no more.

## The mechanism

A large move in one hour of trading is often a liquidity shock, not news: stop-loss orders that fire one after another, a fund that must trade at once, or a margin call. The traders who demand liquidity in that hour push the price past the level that the holders who stay think is fair. When the pressure stops, the price moves back part of the way, in the hours after it. The rule supplies liquidity in that hour and is paid for the risk. The traders who lose to it are the impatient traders who buy or sell into the shock.

A short hold that ends with the session keeps only the hours closest to the shock, where a reversal should be largest. It leaves out the gap, which carries news that has no relation to the shock.

## The sources

- Borgards, O., Czudaj, R. L. and Hoang, T. H. V. (2021). Price overreactions in the commodity futures market: An intraday analysis of the Covid-19 pandemic impact. *Resources Policy* 71, 101966. <https://doi.org/10.1016/j.resourpol.2020.101966>. It tests twenty commodity futures at frequencies from 1 minute to 1 hour, "from November 20, 2019 to June 3, 2020", and finds that large price moves are followed by moves in the other direction. Its sample end is 2020-06-03, and it was published online on 2021-01-15, as the first unit's thesis records. Its literature issue is #2061.

## What the dependency graph says

`docs/tickers/GLD.md` (data through 2026-12-10) says in section 4 that the latest build has no usable edge into `GLD`. No report exists for `SLV` or `USO`. So this thesis uses no edge from the graph.

## The exact rule

- Tickers: `GLD`, `SLV` and `USO`, with hourly bars from Alpha Vantage (`alpha-vantage-intraday`). The regular session has 7 bars on that grid, which start at 09:30, 10:30, …, 15:30 ET.
- Horizon: hourly. A rule that acts at the clock `c` reads the bars closed by `c`, fills at the close of the bar that starts at `c`, and holds to the close of the next bar (`registry/README.md`, *When a rule acts*).
- Shock: `z = return(price, 1) / volatility(price, 140)`, as in the earlier units. A shock counts only when the rule acts at a clock from 11 to before 14: `and(ge(clock, 11), lt(clock, 14))`. Then the newest bar is the 10:30, 11:30 or 12:30 bar. A down shock is `z < −2`, and an up shock is `z > 2`.
- Score: the count of down shocks in the ticker's last 3 bars less the count of up shocks.
- Hold: 3 bars. A shock in the 11:30 bar is held over the 13:30, 14:30 and 15:30 bars. A shock in the 12:30 bar is held over the 14:30 and 15:30 bars only, because of the gate below.
- Flat over the night: `when: clock(America/New_York) < 15`, as in the third unit. At the next session's first clocks, the last 3 bars hold no counted shock, so nothing opens again.
- Sizing: with `side: sign`, a ticker is held long after a down shock and short after an up shock. Equal weights among the tickers held, each capped at a third of the book (`cap: 0.3333`). The rest is in bills.
- Benchmark: `cash`, the bill rate.
- Parameters: `one: 1`, `window: 140`, `high: 2`, `low: −2`, `hold: 3`, `cap: 0.3333`, `shock_start: 11`, `shock_end: 14`, `last: 15`. The hold and the shock hours follow from the one aim, a hold that fits in the session. They were not tuned on the data.
- Family: `commodity-etf-hourly-shock-reversal`.
- Source: `Borgards, Czudaj and Hoang (2021)`, sample end 2020-06-03, published 2021-01-15.

## The result expected, and what refutes it

Expected: fewer trades than any earlier unit, and a cost a year well below the third unit's, with a positive mean return after costs in the hours that the rule holds an ETF. The earlier units' gross gain was a few basis points a held bar, near the spreads, so the likely result is a loss smaller than the second unit's −1.6% a year, not a gain.

Refuted if the mean excess return over bills after costs is at or below 0, or if the deflated Sharpe ratio, over the family's four trials, is below the harness's level. A gross return that is positive but smaller than the cost of the trades refutes the rule as a strategy, not the reversal.
