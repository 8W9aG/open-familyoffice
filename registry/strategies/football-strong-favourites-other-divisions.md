# Back strong favourites at Pinnacle's price in the divisions other than La Liga

## In brief

- **Claim:** In the twelve divisions other than La Liga, a team that Pinnacle gives over 0.6 wins more often than its price pays for.
- **Rule:** Bet 1% on a home or away team whose margin-free Pinnacle probability is above 0.6, at Pinnacle's pre-closing price, until July 2025.
- **Result:** Sharpe -0.07 and +0.2% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 49%; rejected.

## Thesis

### Claim

In the twelve registered divisions other than La Liga (SP1), a home or away team that Pinnacle's pre-closing prices give a probability over 0.6, with the margin scaled out, wins more often than that probability says. So one unit on each such team at Pinnacle's pre-closing price returns more than 0 a bet.

### Mechanism

This is the favourite–longshot bias at the sharpest bookmaker. Bettors who back longshots pay too much for them. The bookmaker spreads its margin so that the longshots carry more of it and the strong favourites carry less. When the longshot side is overbet enough, the favourite's price is longer than its true odds. The bettors who lose to this rule are those who back the longshot against a strong favourite, such as fans of the small club or bettors who want a large payout.

### Sources

- **The main source** is the first idea in SP1's research report, `docs/tickers/SP1.md`, section 8, from section 4's calibration at Pinnacle's close. In SP1, outcomes priced over 0.6 at Pinnacle's close, with the margin scaled out, won 75.1% against 72.0% priced. They returned +1.9% a bet over 1,439 bets from 18 August 2012 to 25 May 2025, with a standard error of 1.6%. The return was +1.4% from 2012/13 to 2018/19 and +2.7% from 2019/20 to July 2025. The report's `data_through` is 24 May 2026. The report says that the idea is a description of the history, not an edge, and proposes this test: the same bet in the other divisions, refuted if it returns 0 or less a unit over 2012 to July 2025.
- Angelini and De Angelis (2019), reviewed in `docs/literature/football-betting-efficiency.md`, find a favourite–longshot slope at the best odds in some of eleven European leagues, and efficient mean odds in all eleven.

The report gives a `data_through`, not a publication date, so the spec sets `sample_end: 2026-05-24` and no `published`. The other divisions were never in the report's sample. So the test is out of sample by league, not by date.

### Hindsight

Two earlier units saw parts of this test's data:

- `football-flb-calibration-portugal` bet short-priced favourites in P1, mostly Porto, Benfica, Sporting and Braga, and earned +6.45% per unit staked at the best bookmaker's price. That unit's rule and prices differ from this one's, but its result is from P1, one of the twelve divisions here. So P1 is not fully out of sample, and I report the result without P1 too.
- `football-favourites-pinnacle-value-all-divisions` and `football-favourites-beat-pinnacle-price` backed the Pinnacle favourite in twelve divisions at other bookmakers' prices, when those prices passed a check against Pinnacle's. They did not bet at Pinnacle's own price, and they had no floor on the probability.

### The dependency graph

`registry/graphs/all.json` has no edge into or out of any football division (SP1's report, section 4, and no P1 edge). So the thesis uses no edge from the graph.

### Rule

- **Divisions:** E0, E1, E2, E3, D1, D2, I1, I2, SP2, F2, G1 and P1.
- **Fair probability:** Pinnacle's pre-closing home, draw and away odds, as implied probabilities scaled to sum to 1.
- **Bet:** when the home or the away team's fair probability is above `min_prob` = 0.6, back that team with one unit, 1% of the bankroll, at Pinnacle's pre-closing price. Draws aren't bet.
- **No bet** without Pinnacle's three pre-closing prices, or from 23 July 2025, when football-data says that Pinnacle's odds became out of date.
- The harness bets only on pre-match prices, so Pinnacle's pre-closing price stands in for its close.
- The benchmark is cash.

### Result expected, and what refutes it

I expect a small positive return a bet, about +1% to +2%, which is the size that SP1 showed. A return per unit staked of 0 or less over the whole span refutes the claim. So does a positive return that does not hold without P1, or that does not hold from 2012/13, the span that the source tested. A positive return that the harness's deflated Sharpe ratio and StepM do not pass is too small to tell from noise.

## Result

### The test

`scripts/backtest.py football-strong-favourites-other-divisions` replayed the rule on the twelve divisions' match tables, with one trial. Pinnacle's pre-closing prices start in 2012/13, so the bets span 3 August 2012 to 1 June 2025: the same span as the source's test in SP1. The record (`backtests/football-strong-favourites-other-divisions.json`) runs from 2000 because the bankroll earns the bill rate before the first bet.

| Measure | Value |
| --- | --- |
| Bets | 9,126 |
| Return per unit staked | -0.24% |
| A year | +0.2%, against bills' +1.9% |
| Sharpe | -0.07 |
| Maximum drawdown | 49% |
| Deflated Sharpe ratio | 0.356, against the level 0.95 |
| Closing line value | -2.10%, with 32.1% of bets above the close |
| Mean gross exposure | 1.45% |

The verdict is **rejected**. The deflated Sharpe ratio, StepM and the excess over cash all failed. The bets beat the price-matched random bets (-2.79%) and the favourite of each match (-5.75%), but they did not beat 0.

### The splits

I made these splits from a replay of the same rule on the same matches; it gives the harness's 9,126 bets and -0.24%. The thesis named the first three before the test. "Won" is the share of bets that won. "Priced" is the mean fair probability of the bets, with Pinnacle's margin scaled out.

| Bets | Count | Return per unit staked | Standard error | Won | Priced |
| --- | --- | --- | --- | --- | --- |
| All | 9,126 | -0.24% | 0.67% | 71.5% | 69.3% |
| Without P1 | 7,900 | -0.75% | 0.73% | 70.5% | 68.7% |
| 2012/13 to 2018/19 | 4,748 | +0.29% | 0.94% | 71.5% | 69.3% |
| 2019/20 to July 2025 | 4,378 | -0.82% | 0.96% | 71.5% | 69.3% |
| P1 | 1,226 | +3.04% | 1.61% | 77.8% | 72.9% |
| G1 | 902 | +2.10% | 1.95% | 76.2% | 71.1% |
| E0 | 1,572 | +0.19% | 1.56% | 73.1% | 71.2% |
| I1 | 1,458 | +0.30% | 1.67% | 71.9% | 69.8% |
| D1 | 1,118 | -3.52% | 1.89% | 70.8% | 71.4% |

The other seven divisions had 278 to 664 bets each, with standard errors of 2.7% to 4.3%. Their returns ran from -4.50% (SP2) to +1.96% (F2).

### Did the thesis hold?

No. The thesis named three refutations, and all three occurred:

- The return per unit staked over the whole span was -0.24%, which is 0 or less.
- Without P1 it was -0.75%.
- The source's span is 2012/13 to July 2025, and that is the whole test here. The second half, 2019/20 to July 2025, lost 0.82% a bet, where SP1 had its best half (+2.7%).

The favourites did win more often than the margin-free price said: 71.5% against 69.3%. That is the same direction as SP1's 75.1% against 72.0%, but smaller. The bet pays Pinnacle's price with its margin in it, and the margin took the 2.2 points and more. So a part of the bias is in the data, but it is smaller than the cost of the bet.

The best division was P1 (+3.04%, t about 1.9), and P1 is the division that the hindsight note warned of. `football-flb-calibration-portugal` found its large clubs' short prices before this test. So the P1 result is not new evidence. It agrees with that unit, and it does not make a rule.

The `after the source` check had 2 periods after the report's `data_through` of 24 May 2026, too few to judge. The test is out of sample by league, not by date: no division here was in SP1's report.

### A related unit

`football-big-club-favourites` landed on main while this unit was in test. It comes from another draw and the same section of SP1's report. It bets the same favourites at the same price, but only clubs in their division's top three of the last season, in eleven divisions without P1. It was also rejected, with a Sharpe of -0.23. The two units are separate trials of one idea. Neither the big clubs nor all strong favourites beat Pinnacle's price outside Spain.

## What the unit had to do without

- **Pinnacle's close.** The source's calibration is at Pinnacle's close. The harness bets only on pre-match prices, so the rule bets at Pinnacle's pre-closing price. The closing line value of -2.10% says that the pre-closing price of these favourites was usually shorter than the close. So the close might have returned more, but no bettor can take the close before it is known.
- **Pinnacle after July 2025.** football-data says that Pinnacle's odds are out of date from 23 July 2025, so the rule has no bets in 2025/26.
- **Exchange prices.** A price with no bookmaker's margin, less a commission, could keep more of the 2.2 points that the favourites won above their price.

## Datasets that would help

The spec lists one under `wanted`: Betfair Exchange prices for the twelve divisions.

## Literature issues

None. The thesis rests on SP1's research report and on Angelini and De Angelis (2019), which `docs/literature/football-betting-efficiency.md` reviews.
