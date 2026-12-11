# Back strong favourites at Pinnacle's price in the divisions other than La Liga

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
