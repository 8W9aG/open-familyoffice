# The weekly football rules that no portfolio holds, under shrunk minimum-variance weights

Draw `draw-1218064156`: an explore draw for a weekly portfolio in the sports betting market. This thesis was written before any test.

The draw suggested `football-strong-favourites-other-divisions`, `hyg-uk-rate-easing`, `platinum-cheap-against-gold-uptrend`, `polymarket-btc-monthly-calm-long-shot-fade` and `yen-stress-exit`, with `shrunk_min_variance` weighting. The weighting is the draw's own. Of the suggestions, only `football-strong-favourites-other-divisions` is in the sports betting market, so it is a member. It acts monthly, so the portfolio also needs a weekly member to be weekly. `yen-stress-exit` acts daily, so it would make the portfolio daily. The other three suggestions are in other markets.

## In brief

- **Claim:** Shrunk minimum-variance weights give the 14 football rules that no portfolio held a higher Sharpe ratio over cash than each rule alone.
- **Rule:** Hold the 13 weekly football rules in no portfolio and `football-strong-favourites-other-divisions`, with shrunk minimum-variance weights over 500 dates, rebalanced weekly.
- **Result:** Sharpe -0.66 and -0.2% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 32%; rejected.

## The members

The rule that chooses the members does not read their results: every football rule with a betting replay whose horizon is weekly and that no portfolio in `registry/portfolios/` holds, and the draw's suggested football rule. An explore draw puts the units that nothing uses first, and 13 weekly football rules are in no portfolio. They are:

- `football-clean-sheet-fade`: the opponent of the team that kept three clean sheets (P1, F2, D2, D1, SP1).
- `football-draw-fade-england`: against the draw in E0, E1 and E2.
- `football-goal-drought`: the team that has not scored in three matches (P1, F2, SP1, D1, D2).
- `football-heavy-win-fade`: the opponent of a team that won its last match heavily (E0, E2, E3, D2, F2).
- `football-last-home-match`: the home team in its last home match of the season (E2, E3, F2, I2, P1).
- `football-midweek-away-top-flights`: the away team in midweek matches in D1, I1 and SP1.
- `football-pi-ratings`: outcomes where pi-ratings beat the pre-match odds (E0, E1, E3, D2, F2).
- `football-rest-advantage`: the team with more rest, in ten divisions.
- `football-rest-match-load`: the team with the lighter match load, in the same ten divisions. It is a trial of the `football-rest-advantage` family.
- `football-reverse-fixture-revenge`: the team that lost the reverse fixture heavily (F2, D2, E0, E2, E3).
- `football-reverse-fixture-revenge-favourites`: the favourite that lost the reverse fixture heavily, on the same divisions. It is a trial of the `football-reverse-fixture-revenge` family.
- `football-team-home-advantage`: the home team whose own home advantage is large, in twelve divisions.
- `football-upset-favourite-rebound`: the favourite that lost its last match as the favourite (P1, F2, E1, D2, G1).
- `football-strong-favourites-other-divisions`: the team with a fair probability above 0.6 at Pinnacle, in twelve divisions. It acts monthly, from the draw's suggestions.

The finest horizon of the members is weekly, so the portfolio rebalances at the first match date of each ISO week. Each member's own backtest is rejected. Two pairs are trials of one family each, and they often bet on the same matches.

## The claim

With long-only minimum-variance weights on the Ledoit–Wolf shrunk covariance matrix, the 14 football rules give a portfolio whose Sharpe ratio over cash is higher than each member's sleeve alone on the same calendar.

## The mechanism

Most of these rules bet on different matches, or on different sides of the same matches, so their sleeves are close to uncorrelated. With 14 sleeves, minimum variance can spread the bankroll, and the shrinkage towards constant correlation keeps the estimate stable. If the sleeves' Sharpe ratios are about equal, the minimum-variance portfolio has a Sharpe ratio higher than each sleeve's.

Who loses: the bookmakers whose prices the rules beat, if they beat any. The portfolio adds no edge of its own.

## The sources

- Ledoit and Wolf (2004), "Honey, I shrunk the sample covariance matrix", reviewed in `docs/literature/honey-shrunk-covariance.md`: the constant-correlation shrinkage target.
- Jagannathan and Ma (2003), reviewed in `docs/literature/jagannathan-ma-constraints.md`: the long-only constraint acts as a shrinkage of the covariance matrix.
- The members' sources, as each member's spec gives them.

The weighting's sources test no football data, so they have no sample end here. The spec has no `source`, and there is no `after the source` split.

## What the dependency graph says

Nothing. The members bet on football divisions, which have match rows and no daily bars. The graph reads daily bars, so it has no edge into any division (`docs/tickers/SP1.md` and `docs/tickers/D1.md`, section 4). The thesis uses no edge.

## The exact rule

- Strategies: the 14 members above, each run with its own parameters on its own divisions by the betting replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve.
- The calendar is every date on which a member has a return. On other dates a sleeve earns the bill rate, as the betting-portfolio harness does.
- Weighting: `shrunk_min_variance`, with `window: 500`, on each sleeve's last 500 returns less the bill rate, from dates before the rebalance only. 500 dates are about two seasons. Until 500 dates have passed, the weights are equal. A sleeve with no bet in the window has weight 0.
- Rebalance: at the first date of each ISO week. Between rebalances, the sleeves drift.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: the claim does not hold. Every member is rejected alone, and most have a Sharpe ratio over cash below 0, so a mix of them has no edge to keep. A weighting can only choose among losers. Minimum variance reads variance, not how often a sleeve bets. `football-last-home-match` bets about once a season for each team, and `football-strong-favourites-other-divisions` stops in July 2025, so sparse sleeves look like cash and get most of the weight. I expect the portfolio's Sharpe ratio over cash below 0, more than half of the mean weight on the two sleeves with the least variance, and a mean gross exposure under 1%, so the position check fails. The pairs of one family bet on the same matches, so their excess returns will have a correlation above 0.3.

The claim is refuted if the portfolio's Sharpe ratio over cash is at or below the best member's sleeve Sharpe ratio over cash on the same calendar. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.

## The result

The test: `scripts/backtest_portfolios.py --betting football-weekly-unheld-rules-minvar`, one run, through the betting-portfolio harness, on a store with the football-data match files and FRED's bill rate. Each member was replayed alone on its own divisions' matches, with idle cash at the three-month bill rate. The calendar is 6,353 match dates from 2000-08-11 to 2026-05-31, about 25.8 years, with 148,294 bets in all.

**Verdict label: rejected.** The look-ahead oracle was caught. The deflated Sharpe ratio is 0.000 against the level 0.95, over 1 trial. The mean excess over cash is −0.000083 a period, and StepM doesn't reject a zero alpha. The maximum drawdown, 32.2%, is under the cap of 50%. The position check passed: a betting run is judged on its bets, not on its gross exposure (#3123). No member beat the closing line: each has a mean closing line value below 0.

| Sleeve | Return in all | Volatility, a year | Max drawdown | Sharpe over cash, a year | Mean weight |
| --- | --- | --- | --- | --- | --- |
| Portfolio | −5.9% | 3.1% | −32.2% | −0.66 | |
| `football-upset-favourite-rebound` | +73.9% | 3.2% | −8.8% | +0.11 | 52.4% |
| `football-reverse-fixture-revenge-favourites` | +21.2% | 6.2% | −24.5% | −0.15 | 15.1% |
| `football-rest-match-load` | +32.9% | 7.1% | −20.8% | −0.07 | 13.6% |
| `football-last-home-match` | +8.1% | 13.5% | −64.1% | −0.05 | 4.0% |
| `football-goal-drought` | −61.7% | 14.8% | −69.2% | −0.30 | 2.8% |
| `football-clean-sheet-fade` | −86.9% | 15.6% | −89.6% | −0.55 | 2.5% |
| `football-strong-favourites-other-divisions` | +6.6% | 12.1% | −49.0% | −0.07 | 2.2% |
| `football-midweek-away-top-flights` | −62.4% | 20.6% | −76.0% | −0.18 | 2.0% |
| `football-rest-advantage` | −86.6% | 22.7% | −95.6% | −0.31 | 1.1% |
| `football-team-home-advantage` | −99.6% | 27.6% | −99.7% | −0.71 | 1.1% |
| `football-draw-fade-england` | −100.0% | 23.1% | −100.0% | −1.78 | 1.0% |
| `football-heavy-win-fade` | −97.8% | 25.6% | −98.4% | −0.52 | 1.0% |
| `football-pi-ratings` | −99.8% | 40.1% | −99.8% | −0.45 | 0.7% |
| `football-reverse-fixture-revenge` | −98.7% | 30.3% | −98.9% | −0.46 | 0.7% |
| Cash | +61.2% | 0.4% | | | |

Each sleeve's row is on the portfolio's calendar, from the record's `members` and `bills` series. The portfolio's Sharpe ratio is the record's. The sleeves' Sharpe ratios are annualised with the calendar's 247 match dates a year.

**The thesis did not hold, as the thesis expected.** It named a Sharpe ratio over cash at or below the best member's as a refutation. The portfolio's is −0.66 a year. The best member's sleeve is `football-upset-favourite-rebound`'s, at +0.11, and it is the only one above 0.

**The weights went to the sleeves with the least variance, as expected, but not for the reason expected.** The two sleeves with the least variance, `football-upset-favourite-rebound` and `football-reverse-fixture-revenge-favourites`, had a mean weight of 67.5% together, above the half that the thesis expected. The thesis named `football-last-home-match` as a sparse sleeve that would look like cash. It got only 4.0%, because it bets on many matches on the last days of each season, so its variance is high. The two sleeves that got the weight bet on favourites only, at odds of about 2 or less, and rarely: 467 and 1,238 bets in 26 seasons. Short odds and few bets give a low variance.

**Two other expectations were wrong.** The position check passed, because a betting run is now judged on its bets (#3123), not on the mean gross exposure. And the two pairs of one family were less correlated than expected: the excess returns of `football-rest-advantage` and `football-rest-match-load` have a correlation of 0.19, and the two reverse-fixture rules 0.22, both below the 0.3 that the thesis expected. All the correlations of the sleeves' excess returns are from −0.11 to 0.22.

**The equal-weight warm-up gave all of the drawdown.** Until 500 dates had passed, on 2002-05-12, the weights were equal, so each sleeve had a fourteenth of the bankroll. The portfolio's whole max drawdown, −32.2%, fell from 2000-08-11 to 2002-04-27, in the warm-up. After the warm-up, the portfolio returned +37.5%, or +1.3% a year, with a volatility of 2.7% a year and a Sharpe ratio over cash of −0.14. So it stayed below cash, whose return was about +1.9% a year.

A weighting can't make an edge that no member has. Minimum variance moved the bankroll away from the sleeves that lost most. But it moved it to sleeves that bet rarely, at short odds, and only one of them earns more than cash.

The spec has no `source`, so there is no `after the source` check.

## What it did without

- **A member with an edge.** All 14 members are rejected alone, and 13 of them have a Sharpe ratio over cash below 0. The draw's price and contract suggestions are in other markets, and `yen-stress-exit` acts daily, so they are not members.
- **A rule for low-variance sleeves.** The minimum-variance rule reads variance, not how much a sleeve stakes or how often it bets. A sleeve that bets rarely at short odds looks safe. A weighting on the volatility per bet would not mistake it for a safe asset.
- **A warm-up without bets.** The weights are equal until the window fills, so the first two seasons hold a fourteenth of the bankroll in each sleeve, and the losing sleeves gave the whole drawdown. A warm-up in cash would remove that loss, but it would change the harness for every portfolio.
- **Its family's trials.** A portfolio spec has no `family` field, so the deflated Sharpe ratio counts 1 trial (#1554). This is the second weekly football portfolio under `shrunk_min_variance`, after `football-weekly-rules-minvar`.

## Literature issues opened

None. Ledoit and Wolf (2004) is reviewed in `docs/literature/honey-shrunk-covariance.md`, and Jagannathan and Ma (2003) in `docs/literature/jagannathan-ma-constraints.md`. The members' sources are each member's own.
