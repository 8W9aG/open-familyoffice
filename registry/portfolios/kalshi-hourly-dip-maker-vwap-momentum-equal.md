# Kalshi's hourly dip maker against its volume-weighted momentum rule, with equal weights

Draw `draw-1223232924`: a revise draw for `kalshi-hourly-dip-maker-momentum-equal`, a portfolio in prediction markets that holds a monthly rule. This thesis was written before any test of the portfolio.

## What failed in the revised unit

`kalshi-hourly-dip-maker-momentum-equal` held `kalshi-quiet-dip-maker` and `kalshi-momentum`, half each. It was rejected, with a Sharpe ratio over cash of +0.15 against its better member's +0.19. The hedge worked: the two sleeves' daily excess returns had a correlation of −0.25. Its write-up found two faults, and both are in the momentum sleeve:

1. **The hedge earned about nothing.** `kalshi-momentum` earned about the bill rate, so half of the bankroll in it halved the dip sleeve's mean.
2. **The hedge was the noisier half.** Its volatility was 8.9% a year against the dip sleeve's 7.4%, and it carried 61% of the portfolio's risk. It reads a week's move from two single trades, so one small order can start a bet.

This revision makes one change. It replaces `kalshi-momentum` with `kalshi-weekly-vwap-momentum`, the next trial in the same family. That rule makes the same bet on the same markets, but it reads each week's price as a volume-weighted mean, and only when each week traded 100 contracts or more. The dip sleeve and the equal weights stay, so any change in the result comes from how the move is read.

**The new member was chosen with its result known.** `kalshi-weekly-vwap-momentum` is recorded, and rejected. Its Sharpe ratio over cash is a little above that of `kalshi-momentum`. The choice answers a fault that the revised unit's write-up named before this draw, and it does not take the family's best member: the revisions with a filter on CPI news have much higher Sharpe ratios. They trade CPI alone, so they are not the opposite bet in the dip rule's three markets. But the choice still carries hindsight, and a good result here would be weaker evidence for that reason.

## The claim

Equal shares of Kalshi's hourly quiet dip maker and its volume-weighted weekly momentum rule give a Sharpe ratio over cash above that of the better member alone.

## The mechanism

- `kalshi-quiet-dip-maker` bids for a favourite (50c to 85c) at its five-day low, from 30 to 7 days before its market closes, as a maker, with 5% of its bankroll for up to 24 hours. It gains when a sale was not on news and the price comes back.
- `kalshi-weekly-vwap-momentum` buys, as a taker with 2% of its bankroll, the side that rose 15c or more between two weeks' volume-weighted prices (to at most 85c), in a market's last 30 days. It gains when a move was on news that the market has not yet priced in full. Ottaviani and Sørensen (2015) show that a binary market underreacts to news when each trader can invest only a bounded amount.

The first rule bets that a move was one impatient order. The second bets that a move was news. When the share of moves on news changes from year to year, one sleeve's bad years are the other's good years. A move on 100 contracts or more in each week is less likely to be one order. So the new sleeve should make fewer bets on noise, which are the bets that add risk to the pair and no return. A sleeve with less risk also takes less of the portfolio's risk from the dip sleeve.

Who loses, if there is an edge: the impatient sellers who push a thin market too far (to the dip sleeve), and the traders who are slow to price in news (to the momentum sleeve).

The danger is that the volume filter also removes the hedge. The moves that the dip rule loses on may be the thin ones that the new sleeve now skips. Then the correlation goes up to 0 or above, and the change gains less than it seems to.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N reads no estimate, so there is no weight to fit.
- Bürgi, Deng and Whelan (2025), reviewed in `docs/literature/kalshi-makers-takers.md`, on makers and takers at Kalshi.
- Ottaviani and Sørensen (2015), the source of the momentum rule, as its write-up gives it (issue #1682).
- The members' own recorded runs (`backtests/<id>.json`), both rejected, from July 2021 to December 2026. The volatilities are computed from the records' daily figures:
  - `kalshi-quiet-dip-maker`: a daily Sharpe ratio over cash of 0.0093 (+0.18 a year), volatility 7.4%, mean gross exposure 2.4%.
  - `kalshi-weekly-vwap-momentum`: a daily Sharpe ratio over cash of 0.0038 (+0.07 a year), volatility about 5.2%, mean gross exposure 1.2%.

A portfolio spec has no `source` field, so there is no check after a source's date.

**The dependency graph.** The members trade Kalshi contracts (`KALSHI-FED`, `KALSHI-CPI`, `KALSHI-PAYROLLS`). These markets have no ticker report in `docs/tickers/`, and the graph tests daily series of tickers. The thesis uses no edge.

## The exact rule

- Strategies: `kalshi-quiet-dip-maker` and `kalshi-weekly-vwap-momentum`, each run alone with its own parameters through the contract replay, into its bankroll's daily returns.
- Weighting: `equal`, half of the bankroll each, with no window.
- Rebalance: at the first date of each period of the finest member horizon, hourly. The contract sleeves' returns are daily, so this is each date. Money moved between contract sleeves is cash, so it costs nothing.
- Costs: each member pays Kalshi's fee on its own fills, the maker fee for the dip sleeve and the taker fee for the momentum sleeve. Idle cash earns the three-month bill rate (`DTB3`).
- Benchmark: cash, as for every contract portfolio.

## The result expected, and what refutes it

Expected: rejected by the harness, but close to the claim. Half of each member gives about 0.8% a year over bills. With a correlation of 0 the volatility is about 4.5%, and the Sharpe ratio over cash about +0.19, against the better member's +0.18. So the claim needs a correlation at or below about 0. With the revised unit's −0.25, the Sharpe ratio would be about +0.21. The mean gross exposure should be about 1.8%, above the position check's least of 1%.

The claim is refuted if the portfolio's Sharpe ratio over cash is at or below that of its better member on the same dates. The mechanism is refuted if the two sleeves' daily excess returns have a correlation at or above 0, or if their yearly excess returns over bills have the same sign in most years. The change is refuted as a repair if the Sharpe ratio over cash is not above the revised unit's on the same dates. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0.
