# Four monthly Kalshi rules under hierarchical risk parity

Draw `draw-1203153853`: an explore draw for a monthly portfolio in the prediction markets market, with `hrp` weighting and `kalshi-momentum` among the suggested strategies. This thesis is committed before any test.

## The claim

A portfolio of the four monthly Kalshi strategies in the registry, weighted by hierarchical risk parity, has a higher Sharpe ratio over cash than each of the four alone on the same days:

- `kalshi-momentum`: after a week's move of 15c or more in a Fed, CPI or payrolls market that closes within 30 days, it buys the side that rose.
- `kalshi-taker-flow-fade`: after a week in which 85% or more of the takers' contracts bought one side of such a market, it buys the other side.
- `kalshi-macro-favourites`: in a CPI or payrolls market that closes within 7 days, it buys the side priced from 85c to 97c.
- `kalshi-strike-ladder-arbitrage`: when a higher "above" strike of one event trades 5c or more dearer than a lower one, it buys yes on the lower strike and no on the higher one.

Each strategy stakes 2% of its sleeve on each order, as a taker who pays Kalshi's fee, and holds each contract to its payout. Its idle cash earns the bill rate.

## The mechanism

- **Four different mispricings.** The rules rest on four different errors: underreaction to news (Ottaviani and Sørensen 2015), a premium that takers pay (Bürgi, Deng and Whelan 2025), the favourite–longshot bias (the same paper), and broken no-arbitrage bounds across strikes (Saguillo et al. 2025). Each error comes from a different group of traders, so the sleeves' excess returns should have low correlations.
- **Two rules take opposite sides of one move.** After a one-sided week, the momentum rule often buys the side that the takers bought, and the fade rule buys the other side. Where the move was news, momentum wins and the fade loses; where it was a crowd that paid too much, the fade wins. So these two sleeves should have a negative correlation, and a mix of them should lose less in each kind of week than one of them alone.
- **The sleeves are mostly cash.** Each order stakes 2%, and most days have no order. So most of each sleeve's spread comes from a few settled positions. Hierarchical risk parity (López de Prado 2016) puts the two sleeves with a negative correlation into different clusters, and gives each cluster capital in inverse proportion to its variance, without the inverse of a covariance matrix that four sparse series estimate badly.

Who loses: the traders whose errors each rule takes: those who bet against news, takers who crowd one side, longshot buyers, and those who price one strike of a ladder without the others.

## The sources

- López de Prado, M. (2016). Building diversified portfolios that outperform out of sample. *Journal of Portfolio Management* 42(4), 59–69 (`docs/literature/hierarchical-risk-parity.md`). The weighting.
- Bürgi, C., Deng, W. and Whelan, K. (2025). Makers and Takers: The Economics of the Kalshi Prediction Market. UCD WP25/19 (`docs/literature/kalshi-makers-takers.md`). The fade and the favourites sleeves.
- Ottaviani, M. and Sørensen, P. N. (2015). Price reaction to information with heterogeneous beliefs and wealth effects. *American Economic Review* 105(1), 1–34. The momentum sleeve.
- Saguillo, O., Ghafouri, V., Kiffer, L. and Suarez-Tangil, G. (2025). Unravelling the probabilistic forest: arbitrage in prediction markets. arXiv:2508.03474 (`docs/literature/prediction-market-arbitrage.md`). The ladder sleeve.

None of these sources gives a rule for this mix of four rules, so the spec has no `source`, and the backtest has no split at a source's date.

**A selection to declare.** The registry has eight Kalshi strategies. Four are monthly, and I take all four, so the choice of members does not depend on their results. I know each member's result alone, from its write-up: all four are `rejected`, with Sharpe ratios of +0.07 (momentum), +0.40 (fade), −0.63 (favourites) and +0.00 (ladder), from 2021 to 2026. I did not compute their correlations before this thesis. This test is not out of sample.

## The exact rule

- Holdings: `kalshi-momentum`, `kalshi-taker-flow-fade`, `kalshi-macro-favourites` and `kalshi-strike-ladder-arbitrage`, each with the parameters of its registered spec. Each runs alone through the contract replay, into its sleeve's daily returns.
- Weighting: `hrp`, over each sleeve's last 250 daily returns less the bill rate (`window: 250`, about one year). A sleeve with no spread in the window gets weight 0; with no spread anywhere, the weights are equal.
- Horizon: `monthly`, the horizon of the four holdings, so the weights are set at the first day of each month and drift between.
- Benchmark: cash (`DTB3`), and each sleeve alone on the portfolio's calendar.

## The result expected, and what refutes it

Expected: a correlation of the momentum and fade sleeves' daily excess returns below 0; correlations of the other pairs between −0.2 and +0.2; a Sharpe ratio over cash for the portfolio between +0.2 and +0.5, above that of each sleeve alone on the same days; and a maximum drawdown smaller than that of `kalshi-momentum` alone (20.5%). Because the members are rejected alone, I expect the portfolio's verdict to be `rejected` too.

Refuted if the portfolio's Sharpe ratio over cash is not higher than that of the best sleeve alone on the same days. The mechanism is also refuted if the momentum and fade sleeves' excess returns have a correlation of 0 or more.
