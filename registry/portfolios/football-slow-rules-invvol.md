# The slow football betting rules under inverse-volatility weights

Draw `draw-1203053205`: an explore draw for a quarterly portfolio in the sports betting market. This thesis was written before any test.

The draw suggested `bitcoin-attention`, `football-favourites-southern-europe`, `futures-risk-parity-unlevered`, `g10-fx-carry`, `gold-vix-safe-haven` and `yen-stress-exit`, with `hrp` weighting. The betting-portfolio harness can't hold a betting strategy beside a price strategy (#1529), so only football rules can be members. `football-favourites-southern-europe` acts daily, so it is left out for the draw's quarterly horizon. HRP is left out because `football-three-rules-hrp` already tested it on football sleeves.

## In brief

- **Claim:** Inverse-volatility weights give the slow football betting rules a higher Sharpe ratio over cash than each rule alone.
- **Rule:** Hold `football-promoted-away-start`, `football-flb-calibration` and `football-cod-overreaction`, weighted in inverse proportion to their volatility over 500 dates, with monthly rebalancing.
- **Result:** Sharpe -0.15 and -0.6% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 39%; rejected.

## The members

The rule that chooses the members does not read their results: every football rule with a betting replay whose horizon is quarterly or monthly. These are the slow rules. They are:

- `football-promoted-away-start` (quarterly): promoted teams away in their first nine matches, D1 and I1.
- `football-flb-calibration` (quarterly): favourite–longshot calibration on E0 to E3, refitted each 90 days.
- `football-cod-overreaction` (monthly): teams whose last five matches ran below their odds, E0 to E3.

The portfolio harness rebalances at the finest horizon of the members, so this portfolio rebalances monthly. A portfolio spec has no horizon of its own.

## The claim

With weights in inverse proportion to each sleeve's volatility, the slow football rules give a portfolio whose Sharpe ratio over cash is higher than each member's sleeve alone on the same calendar.

## The mechanism

`football-three-rules-equal` found that equal capital weights are not equal risk weights. One sleeve had about six times the volatility of the others, so it gave 94.5% of the portfolio's variance. Inverse volatility gives each sleeve about the same risk, if the sleeves are close to uncorrelated. Bets on different matches, in different leagues (D1 and I1 against E0 to E3) and at different times of the season, are close to uncorrelated. For uncorrelated sleeves with equal risk, the portfolio's Sharpe ratio is the sum of the members' Sharpe ratios over the square root of their number. So the mix beats each member only if no member's Sharpe ratio is far above the others'.

Who loses: the bookmakers whose prices the rules beat, if they beat any. The portfolio adds no edge of its own. It can only spread the risk of its members' edges.

## The sources

- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`: inverse volatility is the equal-risk-contribution portfolio when the correlations are equal, and it needs only each sleeve's own volatility.
- The members' sources: Deutscher, Frick and Ötting (2018), Angelini and De Angelis (2019) and Wheatcroft (2020), as each member's spec gives them.
- `football-three-rules-equal` and `football-three-rules-hrp`, for the volatility gap between football sleeves.

The weighting's source tests no football data, so it has no sample end here. The spec has no `source`, and there is no `after the source` split.

## The exact rule

- Strategies: `football-promoted-away-start`, `football-flb-calibration` and `football-cod-overreaction`, each run with its own parameters on its own leagues by the betting replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve.
- The calendar is every date on which a member has a return. On other dates a sleeve earns the bill rate, as the betting-portfolio harness does.
- Weighting: `inverse_volatility`, with `window: 500`, on each sleeve's last 500 returns less the bill rate, from dates before the rebalance only. 500 dates are about two seasons, so each window holds the start of a season. Until 500 dates have passed, the weights are equal. A sleeve with no bet in the window has weight 0.
- Rebalance: at the first date of each month, the finest horizon of the members. Between rebalances, the sleeves drift.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: the claim does not hold. `football-flb-calibration` placed no bet in its own run, so its sleeve is cash and gets weight 0. `football-cod-overreaction` lost 1.4% per unit staked, and `football-promoted-away-start` won 0.35%. With equal risk on one sleeve near 0 and one below 0, the portfolio's Sharpe ratio over cash will be between theirs, so below the best member's. I expect the portfolio to have a smaller drawdown than either active sleeve.

Refuted if the portfolio's Sharpe ratio over cash is at or below the best member's sleeve Sharpe ratio over cash on the same calendar. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.

## The result

The test: `scripts/backtest_portfolios.py --betting football-slow-rules-invvol`, one run, through the betting-portfolio harness. Each member was replayed alone on its own leagues' matches from football-data, with idle cash at the three-month bill rate. The calendar is 5,285 match dates from 2000-08-11 to 2026-05-24, about 25.8 years, with 12,023 bets in all.

**Verdict label: rejected.** The look-ahead oracle was caught. The deflated Sharpe ratio is 0.511 against the level 0.95, over 1 trial. The mean excess over cash is −0.000087 a period, and StepM doesn't reject a zero alpha. The position check failed: the mean gross exposure is 0.65%, under the least of 1%.

| Metric | Portfolio | `football-cod-overreaction` | `football-flb-calibration` | `football-promoted-away-start` | Cash |
| --- | --- | --- | --- | --- | --- |
| Return in all | −15.3% | −92.3% | +61.0% | +20.0% | +60.9% |
| Volatility, a year | 12.0% | 33.1% | 0.5% | 11.4% | |
| Max drawdown | −39.2% | −94.3% | 0.0% | −31.5% | |
| Sharpe ratio over cash, a year | −0.15 | −0.19 | +0.02 | −0.04 | |
| Sharpe ratio over cash, to 2018 / after 2018 | −0.18 / −0.06 | −0.33 / +0.09 | — / +0.04 | +0.04 / −0.30 | |
| Mean weight | | 26.3% | 3.2% | 70.5% | |
| Share of the portfolio's variance | | 54.1% | 0.0% | 45.9% | |

Each member's column is its sleeve on the portfolio's calendar. The excess returns of the three sleeves are close to uncorrelated, with correlations from −0.016 to −0.004.

**The thesis did not hold, as the thesis expected.** It named a Sharpe ratio over cash at or below the best member's as a refutation. The portfolio's is −0.15 a year. The best member's sleeve is `football-flb-calibration`'s, at +0.02, and that sleeve is almost all cash.

The mechanism worked as it said. Inverse volatility gave `football-promoted-away-start` about 2.7 times the weight of `football-cod-overreaction`, whose sleeve has 2.9 times the volatility. The two active sleeves then gave 46% and 54% of the variance, close to equal risk. The sleeves were uncorrelated. With equal risk on two uncorrelated sleeves, the portfolio's Sharpe ratio is close to (−0.19 − 0.04) / √2 = −0.16, and the run gave −0.15. A weighting can spread the members' risk, but it can't make an edge that no member has. Here the two active members have Sharpe ratios over cash below 0, so the mix has one below 0 too.

The portfolio did have a smaller drawdown than either active sleeve, as expected: −39.2%, against −94.3% and −31.5%. Its drawdown is larger than `football-promoted-away-start`'s alone, because `football-cod-overreaction` holds more than half the risk.

The spec has no `source`, so there is no `after the source` check. The split at 2018, the sample end of the latest member source (Wheatcroft, 2020), is in the table. After 2018, `football-cod-overreaction`'s sleeve turned slightly positive and `football-promoted-away-start`'s turned negative, so the portfolio stayed below 0.

## What it did without

- **A quarterly rebalance.** A portfolio spec has no horizon of its own, so the harness rebalances at the finest horizon of the members, monthly here. Moving money between betting sleeves costs nothing, so the rebalance frequency changes little.
- **Price strategies.** The draw's suggestions were mostly price strategies. The harness can't yet hold a betting strategy beside a price strategy (#1529).
- **Levered sleeves.** Each rule stakes about 1% of its sleeve a bet, so the mean exposure is 0.65% and the position check fails. #1535 asks to judge low-exposure units against the same time in the market.
- **Its family's trials.** A portfolio spec has no `family` field, so the deflated Sharpe ratio counts 1 trial (#1554).

## Literature issues opened

None. Maillard, Roncalli and Teïletche (2010) is reviewed in `docs/literature/equal-risk-contribution.md`. Angelini and De Angelis (2019) is covered in `docs/literature/football-betting-efficiency.md`. Deutscher, Frick and Ötting (2018) is #1515, and Wheatcroft (2020) is #1467.
