# Commodity ETFs: fade a large move in an hour of trading, flat over the night

Draw `draw-1213031033`: a revise draw for an hourly strategy in the commodities market. It revises `commodity-etf-hourly-shock-reversal`, so it is a new trial in that unit's family, the third. This thesis was written before any test.

## The claim

After an hour within the US session in which a commodity ETF moves far more than usual, the ETF gives back part of the move in the hours of trading that follow. So, for each of GLD, SLV and USO, hold the ETF against a large move in an hour of trading, as `commodity-etf-intraday-shock-reversal` does, but hold nothing from the session's last half-hour to the close of the next session's first bar. This rule earns more than bills a unit of risk, after costs.

## What failed in the units that this revises

- `commodity-etf-hourly-shock-reversal` faded every large bar, and was rejected at Sharpe −1.75. Most of its shocks were the session's first bar, which holds the overnight gap, and gaps continued.
- `commodity-etf-intraday-shock-reversal` left out the first bar as a shock, and was rejected at Sharpe −0.48, −1.6% a year against bills' +1.8%. Its write-up names what it still lacked: "a 7-bar hold that starts late in the day runs over the night and through the next open's gap, the move that this revision meant to leave out." So its trades still carried the gaps that the family found to continue, against the side of the trade.

This revision makes one change to the second unit: it holds no position over the close. The rule that acts on the 15:30 bar fills at 16:00 and would hold over the night to the close of the next 09:30 bar. This rule is flat at that decision. So the book never holds the overnight gap. A shock from the day before can still be held from the next session's 10:30 bar, for what is left of its 7 bars.

The second unit's write-up also reported that its shocks reversed for GLD's rises and USO's falls, and continued for SLV. This revision was chosen after that was known, and it does not use that split: it fades both sides of all three ETFs, as before. It counts as the third trial in the family, and the deflated Sharpe ratio counts all three.

## The mechanism

A large move in one hour of trading is often a liquidity shock, not news: stop-loss orders that fire one after another, a fund that must trade at once, or a margin call. The traders who demand liquidity in that hour push the price past the level that the holders who stay think is fair. When the pressure stops, the price moves back part of the way, in the hours after it. The rule supplies liquidity in that hour and is paid for the risk. The traders who lose to it are the impatient traders who buy or sell into the shock.

The overnight gap is a different move. It is the price's move to news that came while the US market was shut, and the futures traded through that news. A position that holds over the night carries that news, which has no relation to the shock that the rule fades. So the gap adds risk and no expected return to the trade, and the earlier units found that gaps continue. Leaving it out should take away noise and part of the loss.

## The sources

- Borgards, O., Czudaj, R. L. and Hoang, T. H. V. (2021). Price overreactions in the commodity futures market: An intraday analysis of the Covid-19 pandemic impact. *Resources Policy* 71, 101966. <https://doi.org/10.1016/j.resourpol.2020.101966>. It tests twenty commodity futures at frequencies from 1 minute to 1 hour, "from November 20, 2019 to June 3, 2020", and finds that large price moves are followed by moves in the other direction. Its sample end is 2020-06-03, and it was published online on 2021-01-15, as the first unit's thesis records. Its literature issue is #2061.

## What the dependency graph says

`docs/tickers/GLD.md` (data through 2026-12-10) says in section 4 that the latest build has no usable edge into `GLD`. No report exists for `SLV` or `USO`. So this thesis uses no edge from the graph.

## The exact rule

- Tickers: `GLD`, `SLV` and `USO`, with hourly bars from Alpha Vantage (`alpha-vantage-intraday`). The regular session has 7 bars on that grid, which start at 09:30, 10:30, …, 15:30 ET.
- Horizon: hourly. The rule acts on each bar.
- Score: the second unit's score, unchanged. `z = return(price, 1) / volatility(price, 140)`. A bar of trading is a bar that is not the session's first: `or(lt(clock, 10), ge(clock, 11))`. The score is the count of down shocks (`z < −2`) among bars of trading in the ticker's last 7 bars less the count of up shocks (`z > 2`).
- Flat over the night: `when: clock(America/New_York) < 15`. The rule acts on the 14:30 bar, fills at 15:30 and holds to 16:00. At the 15:30 bar it holds nothing, so it is flat from 16:00 to the close of the next 09:30 bar. The bound of 15 only picks out the 15:30 bar.
- Sizing: with `side: sign`, a ticker is held long after a down shock and short after an up shock. Equal weights among the tickers held, each capped at a third of the book (`cap: 0.3333`). The rest is in bills.
- Benchmark: `cash`, the bill rate.
- Parameters: `one: 1`, `window: 140`, `high: 2`, `low: −2`, `hold: 7`, `cap: 0.3333`, `first_start: 10`, `first_end: 11`, `last: 15`. None were tuned.
- Family: `commodity-etf-hourly-shock-reversal`.
- Source: `Borgards, Czudaj and Hoang (2021)`, sample end 2020-06-03, published 2021-01-15.

## The result expected, and what refutes it

Expected: a positive mean return after costs in the hours that the rule holds an ETF, and a Sharpe ratio after costs above bills, both before and after 2020-06-03. The second unit's gross gain was a few basis points a held bar, less than the spreads, so the likely result is a smaller loss than its −1.6% a year, not a gain.

Refuted if the mean excess return over bills after costs is at or below 0, or if the deflated Sharpe ratio, over the family's three trials, is below the harness's level. A gross return that is positive but smaller than the cost of the trades refutes the rule as a strategy, not the reversal.

The rule also trades more often than the second unit: it closes every held ETF at 16:00 and opens it again at the next 10:30 close when the shock is still in its 7 bars. Each of those pays a spread twice, so the cost can grow even as the risk falls.
