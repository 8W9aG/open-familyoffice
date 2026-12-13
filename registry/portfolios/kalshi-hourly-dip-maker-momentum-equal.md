# Kalshi's hourly dip maker against its weekly momentum rule, with equal weights

Draw `draw-1213214208`: a revise draw for `kalshi-hourly-two-makers-equal`, an hourly portfolio in prediction markets. This thesis was written before any test of the portfolio.

## What failed in the revised unit

`kalshi-hourly-two-makers-equal` held `kalshi-quiet-dip-maker` and `kalshi-jump-fade-maker`, half each. It was rejected, with a Sharpe ratio over cash of −0.16 against its better member's +0.18. It repaired two faults of `kalshi-hourly-three-rules-hrp`: its mean gross exposure was 1.66%, and fixed weights removed the clock. Its write-up found what was left:

1. **The two sleeves were one bet.** Both bid for a side that other traders just sold, in the same Fed, CPI and payrolls markets. Their daily correlation was only 0.29, but their yearly excess returns over bills had the same sign in five of six years. Both lost in 2022 and 2024, when the sellers were right.
2. **One member had no edge.** `kalshi-jump-fade-maker` earned −0.1% a year, below bills. Half of the bankroll in it pulled the portfolio below the better member.

This revision keeps the hourly member and replaces the other with the opposite bet:

- It keeps `kalshi-quiet-dip-maker`, the newest revision of the hourly dip family. It is the only hourly Kalshi rule whose recorded return is above bills, and the draw is hourly, so the portfolio must hold an hourly rule.
- It replaces `kalshi-jump-fade-maker` with `kalshi-momentum`, the first rule of the momentum family. That rule follows a move: after a week's move of 15c or more, it buys the side that the move favours. The fade and dip rules bet that a move reverses. So the new sleeve gains in the years when the sellers are right, which are the years in which the dip sleeve loses.
- It keeps equal weights, so no weight depends on when a sleeve last bet.

**The new member is not chosen by its result.** The momentum family's revisions with filters on CPI news had the highest Sharpe ratios in it (`kalshi-cpi-gasoline-momentum` +1.17, `kalshi-cpi-gasoline-month-momentum` +1.15). The rule here is "the family's first rule", because it is the only one that trades the same markets (Fed, CPI and payrolls, in their last 30 days) as the dip and fade rules, with no outside filter. Its recorded Sharpe ratio is +0.02, about the lowest in the family.

## The claim

Equal shares of Kalshi's hourly quiet dip maker and its weekly momentum rule give a Sharpe ratio over cash above that of the better member alone, because the two sleeves bet on opposite outcomes of the same moves.

## The mechanism

- `kalshi-quiet-dip-maker` bids for a favourite (50c to 85c) at its five-day low, from 30 to 7 days before its market closes, as a maker, with 5% of its bankroll for up to 24 hours. It gains when a sale was not on news and the price comes back.
- `kalshi-momentum` buys, as a taker with 2% of its bankroll, the side that rose 15c or more in a week (to at most 85c), in a market's last 30 days. It gains when a move was on news that the market has not yet priced in full. Ottaviani and Sørensen (2015) show that a binary market underreacts to news when each trader can invest only a bounded amount.

Each rule loses when the other's story is true for a move. If the markets mix moves on news and moves on one order, and the share of each changes from year to year, then each sleeve's losing years are the other's winning years. The portfolio adds no edge. It can gain only from that negative correlation: with two sleeves whose returns move in opposite directions, equal weights lower the risk by more than they lower the mean.

Who loses, if there is an edge: the impatient sellers who push a thin market too far (to the dip sleeve), and the traders who are slow to price in news (to the momentum sleeve). The risk is that both sleeves pay costs on the same moves and the gains cancel: the maker pays a quarter of the taker's fee, and the momentum sleeve pays the full taker fee.

The two rules do not trade the same contracts at the same time in most cases. The dip rule needs a favourite at a five-day low, and the momentum rule needs a 15c rise in a week. A market can have both only after a rise and a later fall. So the risk that one bet cancels the other inside one contract is small.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N reads no estimate, so it can't make a clock. It was published long before the Kalshi data starts in July 2021.
- Bürgi, Deng and Whelan (2025), reviewed in `docs/literature/kalshi-makers-takers.md`, on makers and takers at Kalshi.
- The members' sources, as their write-ups give them: Dujava (2026) for the dip, and Ottaviani and Sørensen (2015) for the momentum.
- The members' own recorded runs (`backtests/<id>.json`), both rejected, from July 2021 to December 2026:
  - `kalshi-quiet-dip-maker`: Sharpe ratio over cash +0.19, +4.8% a year, volatility 7.4%, mean gross exposure 2.35%.
  - `kalshi-momentum`: Sharpe ratio over cash +0.02, +3.5% a year, volatility 8.9%, mean gross exposure 1.77%.

A portfolio spec has no `source` field, so there is no check after a source's date.

**The dependency graph.** The members trade Kalshi contracts (`KALSHI-FED`, `KALSHI-CPI`, `KALSHI-PAYROLLS`). The graph tests daily series of tickers, and these markets have no ticker report in `docs/tickers/`. The thesis uses no edge.

## The exact rule

- Strategies: `kalshi-quiet-dip-maker` and `kalshi-momentum`, each run alone with its own parameters through the contract replay, into its bankroll's daily returns.
- Weighting: `equal`, half of the bankroll each, with no window.
- Rebalance: at the first date of each period of the finest member horizon, hourly. The contract sleeves' returns are daily, so this is each date. Money moved between contract sleeves is cash, so it costs nothing.
- Costs: each member pays Kalshi's fee on its own fills, the maker fee for the dip sleeve and the taker fee for the momentum sleeve. Idle cash earns the three-month bill rate (`DTB3`).
- Benchmark: cash, as for every contract portfolio.

## The result expected, and what refutes it

Expected: rejected. Half of each member gives about +4.2% a year, about 0.5% a year over bills. With a correlation of 0 the volatility is about 5.8%, and the Sharpe ratio over cash about +0.1. To be above the dip sleeve's +0.19, the two sleeves' daily excess returns need a correlation near −0.7 or lower. The mean gross exposure should be about 2%, so the position check should pass.

The claim is refuted if the portfolio's Sharpe ratio over cash is at or below that of its better member on the same dates. The mechanism is refuted if the two sleeves' daily excess returns have a correlation at or above 0, or if their yearly excess returns over bills have the same sign in most years. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0.
