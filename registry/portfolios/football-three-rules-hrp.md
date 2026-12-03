# Three football betting rules under hierarchical risk parity

Draw `draw-1203013837`: an explore draw for a weekly portfolio in the sports betting market. This thesis was written before any test.

The draw suggested `crypto-m2-liquidity-3m`, `football-promoted-away-start` and `gold-real-value-zscore`, with `hrp` weighting. This portfolio keeps the suggested football rule and the suggested weighting. It leaves out the crypto and gold rules, because the portfolio harness can't yet hold a betting strategy beside a price strategy: their returns come from two different simulators. The draw's horizon is weekly, so the portfolio holds the one football rule that acts weekly and has the bigger sample of bets of the two weekly rules that fit, `football-relegation-sensitive-games`. The portfolio harness had no path for betting strategies at all, so it is added in its own PR before the test.

## The claim

Three football rules that bet on different matches, in different leagues and at different times of the season, give a portfolio whose Sharpe ratio over cash is higher than the best of its members' alone.

## The mechanism

Bets on different matches are close to independent. A sleeve that bets on the first nine matches of a promoted team's season, a sleeve that bets on the last round, and a sleeve that bets when one bookmaker's price is far above the consensus seldom bet on the same day. So their bankroll returns are close to uncorrelated, and a mix of them has less variance than each one has. HRP gives each sleeve a weight in inverse proportion to its variance, inside the clusters of its correlation tree. That puts more of the bankroll on the steadier sleeves.

Who loses: the bookmakers whose prices the rules beat, if they beat any. Each member's edge, if it has one, comes from its own source. This portfolio adds no edge. It can only spread the risk of the edges that its members have.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: "Building Diversified Portfolios that Outperform Out-of-Sample", *The Journal of Portfolio Management* 42(4). Its tests are on simulated returns, so it states no sample end. It was published in 2016. With no sample end stated, none is given here, and the spec has no `source`.
- Hubáček, Šourek and Železný (2019), reviewed in `docs/literature/decorrelated-sports-betting.md`: a bettor profits where its forecast differs from the bookmaker's and is right, and they size each round of bets as a portfolio.
- The three members' own runs, all rejected alone:
  - `football-promoted-away-start`: +0.35% per unit staked, bankroll Sharpe ratio +0.17, deflated Sharpe ratio 0.82.
  - `football-odds-dispersion`: +32.2% per unit staked on 35 bets, bankroll Sharpe ratio +1.31, rejected on position.
  - `football-relegation-sensitive-games`: −6.0% per unit staked, bankroll Sharpe ratio +0.73, below cash.

The first two are the only football rules in the registry whose return per unit staked is above 0. The third is chosen for the draw's weekly horizon. Choosing members by their own results is a selection, and the deflated Sharpe ratio here counts only this one trial.

## The exact rule

- Strategies: `football-promoted-away-start`, `football-odds-dispersion` and `football-relegation-sensitive-games`, each run with its own parameters, on its own leagues, by the betting replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve.
- The calendar is every date on which a member has a return. On a date when a member doesn't bet, its sleeve earns the bill rate: before its first date and after its last, as cash, and between its dates, in its next return.
- Weighting: `hrp`, with `window: 500`, on each sleeve's last 500 returns less the bill rate, from dates before the rebalance only. 500 dates are about two seasons, so the window holds at least one last round of a season. Until 500 dates have passed, or while no sleeve has a bet in the window, the weights are equal. A sleeve with no bet in the window has weight 0, so when only one sleeve has bets in the window, it holds the whole bankroll.
- Rebalance: at the first date of each ISO week, the finest horizon of the three members. Between rebalances, the sleeves drift. Moving money between sleeves costs nothing, because it is cash.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash above the best member's, and a deflated Sharpe ratio still below the level, because the members' edges are small or rest on few bets.

Refuted if the portfolio's Sharpe ratio over cash is at or below its best member's Sharpe ratio over cash on the same dates. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0.
