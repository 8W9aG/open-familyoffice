# Four slow crypto signals in equal shares

Draw `draw-1204081709`: a revise draw for a daily portfolio in the crypto market. It revises `crypto-signal-mix`, as a new trial in the same family. This thesis was written before any test.

## The claim

Four crypto timing signals that read different information, and that change at most once a month or once a quarter, are less alike than `crypto-signal-mix`'s three. So an equal-share mix of the four earns a higher net Sharpe ratio than `crypto-signal-mix`, and a higher one than its best member.

## What failed in `crypto-signal-mix`

- **Costs.** Its turnover was 6.07% a period, and costs took 93% of the Sharpe ratio before costs. Most of that turnover came from `crypto-trend-ma`, which trades each day on a 20-day average (17% turnover a period alone). That member is now rejected, with a net Sharpe ratio below 0.
- **Like members.** The volatility fell only from 52.8% to 50.6%. Two of its three members were price trends on the same coins, so they were in and out of the market at about the same times.

## The mechanism

Each member holds BTC-USD and ETH-USD in equal shares, or three-month bills. They differ only in when they hold the coins:

- `crypto-momentum-180d` (weekly): the coin's own return over 180 days is above 0. This is the price trend, the latest revision in `bitcoin-momentum-180d`'s family.
- `crypto-m2-liquidity` (quarterly): US M2 grew over the last 12 months.
- `crypto-dollar-falling` (quarterly): the Fed's broad dollar index fell over its last 63 values.
- `crypto-vix-calm` (monthly): the VIX is below its median of the last 252 values.

Only one of the four reads the coins' prices. The other three read money supply, the dollar and equity fear, which can change before a crypto price falls or after it. So the four are out of the market at different times, and the mix's exposure moves in quarters of the book, not all at once. The slowest member acts once a quarter and the fastest once a week, so the members' own turnover is low. The cost that is left is the daily rebalance between the sleeves as the coins move.

Who loses: holders who buy and sell crypto on liquidity and risk appetite with a delay. The members' own write-ups give each signal's case.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: equal weights are hard to beat out of sample. No source tests this mix, so the portfolio has no `source`, sample end or publication date, and no "after the source" split.
- The four members' own runs and write-ups. The members were chosen with their results known: each is the candidate of its signal type with the highest net Sharpe ratio in the registry. That is selection on the same sample, so the result is in sample, and this family's trials count in the deflated Sharpe ratio.

## The exact rule

- Strategies: `crypto-momentum-180d`, `crypto-m2-liquidity`, `crypto-dollar-falling` and `crypto-vix-calm`, one from each of four families.
- Weighting: `equal`, a quarter each, rebalanced each day, with trades netted across the four before costs (`portfolios.combined`).
- Family: `crypto-signal-mix`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above `crypto-signal-mix`'s and above the best member's, a drawdown smaller than every member's, and costs that take less than half the Sharpe ratio before costs.

Refuted if the net Sharpe ratio is at or below the best member's, as the harness measures them over the same span. It is also refuted if costs still take more than half the Sharpe ratio before costs. All four members hold the same two coins, so in a long crypto bear market all four may be in at its start, and the drawdown may stay deep.
