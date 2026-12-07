# Three football betting rules under hierarchical risk parity

Draw `draw-1203013837`: an explore draw for a weekly portfolio in the sports betting market. This thesis was written before any test.

The draw suggested `crypto-m2-liquidity-3m`, `football-promoted-away-start` and `gold-real-value-zscore`, with `hrp` weighting. This portfolio keeps the suggested football rule and the suggested weighting. It leaves out the crypto and gold rules, because the portfolio harness can't yet hold a betting strategy beside a price strategy: their returns come from two different simulators. The draw's horizon is weekly, so the portfolio holds the one football rule that acts weekly and has the bigger sample of bets of the two weekly rules that fit, `football-relegation-sensitive-games`. The portfolio harness had no path for betting strategies at all, so it is added in its own PR before the test.

## In brief

- **Claim:** Three football betting rules that bet on different matches give a higher Sharpe ratio over cash than the best member alone.
- **Rule:** Hold `football-promoted-away-start`, `football-odds-dispersion` and `football-relegation-sensitive-games`, weighted by hierarchical risk parity over 500 dates, with weekly rebalancing.
- **Result:** Sharpe -0.08 and +1.6% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 6%; rejected.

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

## The result

The test: `scripts/backtest_portfolios.py --betting football-three-rules-hrp`, one run, through the betting-portfolio harness of #1533. Each member was replayed alone on its own leagues' matches from football-data, with idle cash at the three-month bill rate. The calendar is 5,107 match dates from 2000-08-11 to 2026-05-24, about 25.8 years. Each sleeve's run is the same as its own recorded backtest: +39.8% in all for `football-promoted-away-start`, +50.0% for `football-relegation-sensitive-games` and +34.6% for `football-odds-dispersion`.

**Verdict label: rejected.** The look-ahead oracle was caught. The deflated Sharpe ratio is 1.000 against the level 0.95, over 1 trial, and the mean excess over cash is +0.000016 a period. StepM doesn't reject a zero alpha. The position check failed: the mean gross exposure is 0.03%, under the least of 1%, so the returns are mostly the bill rate.

| Metric | Portfolio | `football-odds-dispersion` | `football-promoted-away-start` | `football-relegation-sensitive-games` | Cash |
| --- | --- | --- | --- | --- | --- |
| Return in all | +73.1% | +78.6% | +39.8% | +50.0% | +60.8% |
| A year | +2.15% | | | | +1.86% |
| Volatility | 2.38% | | | | |
| Max drawdown | −4.8% | | | | |
| Sharpe ratio over cash, a year | +0.13 (SE 0.20) | +0.25 (SE 0.20) | +0.01 (SE 0.20) | −0.11 (SE 0.20) | |
| Sharpe ratio over cash, to 2016 / after 2016 | +0.06 / +0.26 | 0.00 / +0.39 | +0.18 / −0.33 | −0.13 / −0.09 | |

Each member's column is its sleeve on the portfolio's calendar: cash before its first date and after its last. The three held 721 bets in all. The excess returns of the three sleeves are close to uncorrelated, with correlations from −0.02 to +0.002.

**The thesis did not hold.** It named a Sharpe ratio over cash at or below the best member's as a refutation. The portfolio's is +0.13 a year, and `football-odds-dispersion`'s is +0.25. The sleeves were uncorrelated, as the mechanism said, but that did not lift the portfolio over its best member, for two reasons:

- **HRP weighs by variance, not by edge.** Until 2019, `football-odds-dispersion` had no bets, so it had weight 0. HRP then put 91% to 99% of the bankroll on `football-relegation-sensitive-games` each year, because it bets about four times a season and so has the smallest variance. That sleeve loses 6.0% per unit staked. From 2019, HRP moved most of the bankroll to `football-odds-dispersion`, which bet 35 times in seven seasons. So the portfolio was most of the time one sleeve, and seldom the one with the edge.
- **Every sleeve held almost nothing.** With bets of 1% of a sleeve, a mean exposure of 0.03% makes the bill rate almost all of the return. Diversification shrinks the betting risk, but there was little betting risk to shrink.

There was no `source` with a sample end, so there is no `after the source` check. The split at 2016, López de Prado's publication year, shows the portfolio's excess Sharpe ratio rose after it. All of that rise comes from `football-odds-dispersion`'s 35 bets from 2019 on. Its own write-up says that 14 of them fell in nine days of April 2026 and look like one bookmaker's stale or boosted price.

## What it did without

- **Price strategies.** The draw suggested `crypto-m2-liquidity-3m` and `gold-real-value-zscore`. The harness can't yet hold a betting strategy beside a price strategy, because their returns come from two simulators on two calendars. A sleeve of bets that holds almost nothing would add little to them, as this run shows.
- **Its family's trials.** Portfolios aren't in #1217's families, so the deflated Sharpe ratio counts 1 trial. The choice of members after their own results is a selection that it doesn't count.
- **Earlier best prices.** `football-odds-dispersion` reads the `Avg` and `Max` columns only from 2019/20. Before that, the files call them `BbAv` and `BbMx`, which the parser doesn't read, so that sleeve was cash for 19 of the 26 years.
- **A rule that weighs by edge.** HRP reads only variance and correlation. Each member's mean is too uncertain to read from a few hundred bets.

## Literature issues opened

None. López de Prado (2016) is reviewed in `docs/literature/hierarchical-risk-parity.md`, and Hubáček, Šourek and Železný (2019) in `docs/literature/decorrelated-sports-betting.md`. PR #1533, not literature: the harness for a portfolio of betting strategies.

**2026-12-06 (#1443):** Rerun after `BbAv`/`BbMx` (2005/06–2018/19) gave `football-odds-dispersion` 598 bets from 2005 onward. Across 5,322 match dates (`2000-08-11` to `2026-05-24`) and 1,312 bets in all, return falls to +52.2% (+1.64%/yr vs cash +60.8% / +1.86%/yr), volatility 2.39%, max drawdown −6.1%, Sharpe −0.08, DSR 0.344, mean excess −0.000009/period, mean exposure 0.03%. Verdict remains `rejected`.
