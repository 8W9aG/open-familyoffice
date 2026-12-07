# Three football betting rules with equal weights

Draw `draw-1203024649`: a revise draw for `football-three-rules-hrp`, a weekly portfolio in the sports betting market. This thesis was written before any test.

`football-three-rules-hrp` was rejected, and its thesis did not hold. Its Sharpe ratio over cash was +0.13 a year, below its best member's +0.25. Its write-up gives two causes:

1. **HRP weighs by variance, not by edge.** Until 2019, HRP put 91% to 99% of the bankroll on `football-relegation-sensitive-games`, the sleeve with the smallest variance. That sleeve loses 6.0% per unit staked. From 2019, HRP moved most of the bankroll to `football-odds-dispersion`.
2. **Every sleeve held almost nothing.** The mean gross exposure was 0.03%, so the bill rate was almost all of the return.

This revision changes one thing: the weighting. It keeps the same three members, with their own parameters, and gives each sleeve a third of the bankroll at each rebalance. So it tests the first cause alone. It can't address the second cause. A portfolio spec can't lever a sleeve, and changing the members' stakes would revise the members, not the portfolio.

## In brief

- **Claim:** Equal weights give three football betting rules a higher Sharpe ratio over cash than hierarchical risk parity gave the same rules.
- **Rule:** Hold `football-promoted-away-start`, `football-odds-dispersion` and `football-relegation-sensitive-games` at a third of the bankroll each, with weekly rebalancing.
- **Result:** Sharpe -0.08 and +1.4% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 15%; rejected.

## The claim

With equal weights, the three football rules of `football-three-rules-hrp` give a higher Sharpe ratio over cash than the same three rules under HRP.

## The mechanism

The three sleeves' excess returns are close to uncorrelated: from −0.02 to +0.002 in the earlier run. HRP saw that, and then gave each sleeve a weight in inverse proportion to its variance. The sleeve that bets least often has the smallest variance, and that sleeve has a negative edge. So HRP's weights went against the edge. 1/N reads no variance, no correlation and no mean, so it can't make that error. Each sleeve has a third of the bankroll, so the sleeve with the edge, `football-odds-dispersion`, has a third from its first bet, and not 0% before 2019.

DeMiguel, Garlappi and Uppal (2009) find that, out of sample, 1/N usually has a higher Sharpe ratio than optimised weights, because the estimation error costs more than the optimisation gains. Here, the estimation error is large: a sleeve with four bets a season has few returns from which to estimate its variance.

Who loses: the bookmakers whose prices the rules beat, if they beat any. As before, the portfolio adds no edge. It only changes how the members' edges are spread.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: "Optimal Versus Naive Diversification: How Inefficient is the 1/N Portfolio Strategy?", *Review of Financial Studies* 22(5). The review read a 2005 draft, whose data end in November 2004, and not the published paper, whose datasets differ. So the published paper's sample end is not known here. Its tests are on stock and index portfolios, not on bets. The spec has no `source`, because a split at a date from stock data says nothing about this rule's edge.
- Kritzman, Page and Turkington (2010), reviewed in `docs/literature/fallacy-of-1-over-n.md`, argue the opposite: with long samples, optimised weights beat 1/N. This test is one case of that question.
- `football-three-rules-hrp`'s run: the members' sleeves on its calendar, from 2000-08-11 to 2026-05-24, had Sharpe ratios over cash of +0.25 (`football-odds-dispersion`), +0.01 (`football-promoted-away-start`) and −0.11 (`football-relegation-sensitive-games`).

## The exact rule

- Strategies: `football-promoted-away-start`, `football-odds-dispersion` and `football-relegation-sensitive-games`, each run with its own parameters, on its own leagues, by the betting replay. These are the same members as in `football-three-rules-hrp`.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve.
- The calendar is every date on which a member has a return. On a date when a member doesn't bet, its sleeve earns the bill rate.
- Weighting: `equal`, a third to each sleeve, with no window.
- Rebalance: at the first date of each ISO week. Between rebalances, the sleeves drift. Moving money between sleeves costs nothing, because it is cash.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash above +0.13 a year, the HRP portfolio's, and still below +0.25, the best member's. The deflated Sharpe ratio may pass the level, as HRP's did, but the position check will still fail, because the exposure stays near 0.

Refuted if the Sharpe ratio over cash is at or below +0.13 a year on the same calendar. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.

## The result

The test: `scripts/backtest_portfolios.py --betting football-three-rules-equal`, one run, through the betting-portfolio harness. It used the same football-data matches and the same calendar as `football-three-rules-hrp`: 5,107 match dates from 2000-08-11 to 2026-05-24, about 25.8 years, with 721 bets in all. Idle cash earns the three-month bill rate.

**Verdict label: rejected.** The look-ahead oracle was caught. The deflated Sharpe ratio is 0.998 against the level 0.95, over 1 trial, and the mean excess over cash is +0.000004 a period. StepM doesn't reject a zero alpha. The position check failed: the mean gross exposure is 0.05%, under the least of 1%, so the returns are mostly the bill rate.

| Metric | Equal weights | HRP (`football-three-rules-hrp`) | Cash |
| --- | --- | --- | --- |
| Return in all | +61.2% | +73.1% | +60.8% |
| A year | +1.87% | +2.15% | +1.86% |
| Volatility | 3.90% | 2.38% | |
| Max drawdown | −7.9% | −4.8% | |
| Sharpe ratio over cash, a year | +0.02 | +0.13 | |
| Sharpe ratio over cash, to 2016 / after 2016 | +0.16 / −0.23 | +0.06 / +0.26 | |

The members' sleeves are the same as in the HRP run, because each member is replayed alone. Their Sharpe ratios over cash are +0.25 (`football-odds-dispersion`), +0.01 (`football-promoted-away-start`) and −0.11 (`football-relegation-sensitive-games`). Their excess returns are still close to uncorrelated, with correlations from −0.02 to +0.002.

**The thesis did not hold.** It named a Sharpe ratio over cash at or below +0.13 a year as a refutation. With equal weights, the Sharpe ratio over cash is +0.02.

The cause is the sleeves' volatilities, which the thesis did not compare. `football-promoted-away-start`'s sleeve has a volatility of 11.4% a year. The other two sleeves have 1.7% and 2.2%. So, with a third of the bankroll on each sleeve, `football-promoted-away-start` gives 94.5% of the portfolio's variance, and the portfolio is close to that one sleeve. That sleeve has a Sharpe ratio over cash of +0.01: +0.18 to 2016 and −0.33 after it. The split of the portfolio's Sharpe ratio, +0.16 to 2016 and −0.23 after it, follows that sleeve.

So the earlier write-up's first cause was only half right. HRP did put most of the bankroll on the losing sleeve with the smallest variance. But HRP also kept the bankroll away from the sleeve with the largest variance, which has no edge. Equal capital weights are not equal risk weights. With sleeves whose volatilities differ by a factor of about six, 1/N gives almost all the risk to one sleeve. The weighting did not cause the failure. No member has an edge that a weighting can find, except `football-odds-dispersion`, and that sleeve bets only from 2019, 35 times.

There was no `source` with a sample end, so there is no `after the source` check. DeMiguel, Garlappi and Uppal (2009) compare 1/N with optimised weights over assets of similar volatility. Here the sleeves' volatilities differ greatly, and 1/N lost to HRP, as Kritzman, Page and Turkington (2010) would expect.

## What it did without

- **Its family's trials.** A portfolio spec has no `family` field, so the deflated Sharpe ratio counts 1 trial, and not the HRP trial of the same three members. #1554 asks for portfolio families.
- **Levered sleeves.** The second cause of the HRP failure stays: each sleeve stakes about 1% a bet, so the mean exposure is 0.05%. A portfolio spec can't lever a sleeve. #1535 asks to judge low-exposure units against the same time in the market.
- **Earlier best prices.** `football-odds-dispersion` reads the `Avg` and `Max` columns only from 2019/20, so that sleeve was cash for 19 of the 26 years. #1443 asks to read `BbAv` and `BbMx`.
- **The weights in the record.** The betting-portfolio record has no mean weights or contributions yet (#1546), so the variance shares above come from the members' sleeves in the record, with equal weights.

## Literature issues opened

None. DeMiguel, Garlappi and Uppal (2009) are reviewed in `docs/literature/optimal-versus-naive-diversification.md`, and Kritzman, Page and Turkington (2010) in `docs/literature/fallacy-of-1-over-n.md`. #1554, not literature: let a portfolio revision name its family.

**2026-12-06 (#1443):** Rerun after `BbAv`/`BbMx` (2005/06–2018/19) gave `football-odds-dispersion` 598 bets from 2005 onward. Across 5,322 match dates (`2000-08-11` to `2026-05-24`) and 1,312 bets in all, return falls to +42.3% (+1.38%/yr vs cash +60.8% / +1.86%/yr), volatility 4.47%, max drawdown −15.3%, Sharpe −0.08, DSR 0.337, mean excess −0.000018/period, mean exposure 0.08%. Verdict remains `rejected`.
