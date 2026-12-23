# The quarterly football rules that no portfolio holds, under inverse-volatility weights

Draw `draw-1223011256`: an explore draw for a quarterly portfolio in the sports betting market. This thesis was written before any test.

The draw suggested `crypto-momentum-180d-correction-capped-vol-target`, `crypto-real-yield-shock`, `crypto-vol-managed-variance`, `football-big-club-favourites` and `football-relegation-sensitive-games-second-divisions`, with `inverse_volatility` weighting. The weighting is the draw's own. The three crypto rules are in another market. `football-relegation-sensitive-games-second-divisions` acts weekly, so it would make the portfolio weekly. `football-big-club-favourites` acts quarterly in the draw's market, so it is a member.

## In brief

- **Claim:** Inverse-volatility weights give the five quarterly football rules a higher Sharpe ratio over cash than each rule alone.
- **Rule:** Hold the four quarterly football rules in no portfolio and `football-big-club-favourites`, weighted in inverse proportion to their volatility over 500 dates, rebalanced quarterly.
- **Result:** Sharpe -0.15 and +0.3% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 47%; rejected.

## The members

The rule that chooses the members does not read their results: every quarterly football betting rule that no portfolio in `registry/portfolios/` held on 2026-12-23, and the draw's one quarterly football suggestion. They are:

- `football-big-club-favourites`: last season's top three clubs when Pinnacle makes them strong favourites, in eleven divisions. It is the draw's suggestion.
- `football-flb-calibration-pinnacle-second-best`: a favourite–longshot curve fitted at Pinnacle and bet at the second-best price, E0 to E3.
- `football-flb-calibration-second-best-southern-europe`: the same rule on I1, SP1 and G1. The two are trials of one family, but they have no division in common.
- `football-high-away-share-england`: every away team of a season that follows two seasons with a high away share, E0 to E3.
- `football-relegation-zone-home-run-in`: the home team in the relegation places in the run-in, in P1, I1, F2, SP2 and I2.

Every member acts quarterly, so the portfolio rebalances once each quarter. Each member's own backtest is rejected, and its result was known when this thesis was written.

## The claim

With weights in inverse proportion to each sleeve's volatility, the five quarterly football rules give a portfolio whose Sharpe ratio over cash is higher than each member's sleeve alone on the same calendar.

## The mechanism

The five rules bet on different matches, or on different sides of a match, so their sleeves should be close to uncorrelated. Inverse volatility then gives each sleeve about the same risk. For uncorrelated sleeves with equal risk, the portfolio's Sharpe ratio is the sum of the members' Sharpe ratios over the square root of their number. So the mix beats every member only when the members' Sharpe ratios are above 0 and close to each other.

Who loses: the bookmakers whose prices the rules beat, if they beat any. The portfolio adds no edge of its own. It can only spread the risk of its members' edges.

## The sources

- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`: inverse volatility is the equal-risk-contribution portfolio when the correlations are equal.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: estimated weights often do no better than equal ones out of sample, so a rule that estimates only volatilities is the cautious choice.
- The members' sources, as each member's spec gives them.

The weighting's sources test no football data, so they have no sample end here. The spec has no `source`, and there is no `after the source` split.

## What the dependency graph says

Nothing. The members bet on football divisions, which have match rows and no daily bars. The graph reads daily series, so it has no edge into or out of a division (`docs/tickers/SP1.md` and `docs/tickers/E3.md`, section 4). The thesis uses no edge.

## The exact rule

- Strategies: the five members above, each run with its own parameters on its own divisions by the betting replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve.
- The calendar is every date on which a member has a return. On other dates a sleeve earns the bill rate, as the betting-portfolio harness does.
- Weighting: `inverse_volatility`, with `window: 500`, on each sleeve's last 500 returns less the bill rate, from dates before the rebalance only. It is the window of two earlier football portfolios, `football-slow-rules-invvol` and `football-quarterly-rules-hrp`. No other window is run. Until 500 dates have passed, the weights are equal. A sleeve with no bet in the window has weight 0.
- Rebalance: at the first date of each quarter. Between rebalances, the sleeves drift.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: the claim does not hold. Every member's Sharpe ratio over its benchmark is below 0 in its own record, so equal risk on them has a Sharpe ratio below 0 too. I expect these four things:

1. The portfolio's Sharpe ratio over cash is below 0, and below the best member's.
2. `football-flb-calibration-second-best-southern-europe` has the largest mean weight in the years when it bets, because it bets least and so has the least volatility.
3. `football-high-away-share-england`, which lost its whole bankroll alone, has the smallest mean weight of the sleeves, and the portfolio's drawdown is under half of that sleeve's.
4. The correlations of the sleeves' excess returns are between −0.1 and 0.1.

The claim is refuted if the portfolio's Sharpe ratio over cash is at or below the best member's sleeve Sharpe ratio over cash on the same calendar. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.

## The result

The test: `scripts/backtest_portfolios.py --betting football-quarterly-unheld-rules-invvol`, one run, through the betting-portfolio harness, on a store with the football-data match files and FRED's bill rate. Each member was replayed alone on its own divisions' matches, with idle cash at the three-month bill rate. The calendar is 6,338 match dates from 2000-08-11 to 2026-05-31, about 25.8 years. The sleeves placed 30,763 bets, and each sleeve's count is the same as in its own record.

**Verdict label: rejected.** The look-ahead oracle was caught. The deflated Sharpe ratio is 0.227 against the level 0.95, over 1 trial. The mean excess over cash is −0.000049 a period, and StepM doesn't reject a zero alpha. The maximum drawdown, 47.2%, is just under the cap of 50%. The position check passed, because a betting run is judged on its bets (#3123).

| Sleeve | Return in all | Volatility, a year | Max drawdown | Sharpe over cash, a year | Mean weight | Share of the variance | Bets |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Portfolio | +8.3% | 8.2% | −47.2% | −0.15 | | | 30,763 |
| `football-relegation-zone-home-run-in` | +25.0% | 10.6% | −37.1% | −0.04 | 39.5% | 38.1% | 1,373 |
| `football-flb-calibration-second-best-southern-europe` | +58.0% | 1.4% | −3.4% | −0.05 | 21.5% | 0.7% | 60 |
| `football-flb-calibration-pinnacle-second-best` | +37.8% | 2.8% | −15.1% | −0.21 | 18.3% | 1.9% | 99 |
| `football-big-club-favourites` | −1.3% | 7.2% | −42.8% | −0.23 | 10.8% | 4.9% | 3,470 |
| `football-high-away-share-england` | −100.0% | 55.7% | −100.0% | −0.47 | 9.9% | 54.4% | 25,761 |
| Cash | +61.2% | 0.4% | | | | | |

Each sleeve's row is on the portfolio's calendar, from the record's `members` and `bills` series. The annual figures use the calendar's 246 match dates a year.

**The thesis did not hold, as the thesis expected.** It named a Sharpe ratio over cash at or below the best member's as a refutation. The portfolio's is −0.15 a year. The best member's sleeve is `football-relegation-zone-home-run-in`'s, at −0.04. No sleeve is above 0.

The other three expectations held, one of them narrowly:

- **The sleeve that bets least got the most weight while it bet.** `football-flb-calibration-second-best-southern-europe` had a mean weight of 51% from 2016 to 2019 and 44% from 2020 to 2025. It placed 60 bets in all.
- **The sleeve that lost everything got the least weight.** `football-high-away-share-england` had a mean weight of 9.9%. The portfolio's drawdown, 47.2%, is under half of that sleeve's 100.0%, but only just.
- **The sleeves were uncorrelated.** The correlations of their excess returns are from −0.04 to +0.03.

**Five members were not five sleeves for most of the test.** The three rules that read Pinnacle's prices placed their first bets in August 2012, August 2014 and May 2016. Until then a sleeve that doesn't bet has weight 0, so only two sleeves held the bankroll from the second half of 2002 to 2012. Those two, `football-high-away-share-england` and `football-relegation-zone-home-run-in`, gave 92.5% of the portfolio's variance over the whole test. So the diversification that the mechanism named was mostly between two sleeves, not five.

**The whole drawdown came before the Pinnacle rules started.** The bankroll fell 47.2% from 2000-08-28 to 2006-05-27. Part of the fall was in the warm-up: until 2002-05-19 the weights were equal, and the portfolio lost 18.8% while `football-high-away-share-england` had a fifth of the bankroll. After the warm-up, the portfolio returned +33.4%, or +1.2% a year, with a Sharpe ratio over cash of −0.02. That split is a description made after the test, not a trial.

**When all five could bet, the portfolio was nearly cash.** From 2016 to 2019 its volatility was 3.5% a year, and from 2020 to 2025 it was 1.8%. Its Sharpe ratio over cash was −0.20 and −0.60 in those spans. Inverse volatility put 75% and 84% of the bankroll on the two calibration rules, which together placed 159 bets. It lowered the risk, but it can't make an edge that no member has.

The spec has no `source`, so there is no `after the source` check.

## What it did without

- **A member with an edge.** All five members are rejected alone, and each has a Sharpe ratio over cash below 0.
- **Pinnacle's prices before July 2012.** Three of the five rules can't bet without them, so the five sleeves run together only from 2016. A portfolio of rules that share a start date would test the diversification over its whole span.
- **A warm-up without bets.** The weights are equal until 500 dates have passed, so the most volatile sleeve has its largest weight at the start. `football-weekly-unheld-rules-minvar` found the same fault.
- **A volatility that reads the number of bets.** A sleeve with a few bets in 500 dates has a low volatility because it is idle, not because its bets are safe.
- **Its family's trials.** A portfolio spec has no `family` field, so the deflated Sharpe ratio counts 1 trial (#1554).

No dataset is recorded under `wanted`. The members name the data that would help them in their own specs, and the portfolio's failure is that its members have no edge.

## Literature issues opened

None. Maillard, Roncalli and Teïletche (2010) is reviewed in `docs/literature/equal-risk-contribution.md`, and DeMiguel, Garlappi and Uppal (2009) in `docs/literature/optimal-versus-naive-diversification.md`. The members' sources are each member's own.
