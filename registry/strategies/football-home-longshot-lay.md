# Lay the home longshot by backing the draw and the away team

Draw: `draw-1216035157` (explore, sports betting, quarterly).

## The claim

A home team that Pinnacle prices as a longshot, under 0.2 with the margin scaled out, wins less often than its price says, by more than the margin. So a bet against it pays. The harness can't lay an outcome. But one unit split between the draw and the away team, in proportion to their implied probabilities, pays the same amount whether the draw or the away team wins. That is a lay of the home team at Pinnacle's price. In the twelve registered divisions other than Serie A, this synthetic lay returns more than 0 a unit staked.

## The mechanism

A home longshot is a weak team at home to a strong one. Bettors who back it buy a long price on hope, on loyalty to the home club, or on the home advantage that they remember from history. Home advantage has fallen since the 2000s, and fell further in the ghost games and after (the I1 report, section 4). A price that keeps more home advantage than the pitch now gives is too short on the weak home team. The bettors who lose to the rule are those who back the home underdog. The draw and the away team each carry part of Pinnacle's margin. So the dutch pays the margin on two outcomes, about two-thirds of the book's margin at these prices. It earns only if the home team's shortfall is more than that.

The unit isn't the same as `football-strong-favourites-other-divisions` (rejected), which backed the away team alone when its fair probability was above 0.6. Most of these matches overlap. But that unit bet on the away win only, so it didn't gain when the home team's shortfall went to the draw. This unit backs both outcomes that the home longshot's shortfall must go to.

## The sources

- The I1 research report, `docs/tickers/I1.md`, section 4 and its idea "Home underdogs, out of league" (`data_through: 2026-05-24`). At Pinnacle's close in Serie A from 2012/13 to July 2025, home teams priced under 0.2 returned −30.2% a bet over 584 bets, with a standard error of 8.3%, in both halves. Away teams under 0.2 returned −9.8% and draws under 0.2 −12.2%. The report says that the bet on a lay is the test, and that the harness needs a lay. The report's sample end is 24 May 2026. It gives no publication date apart from that. This unit takes Serie A out, so its test is out of league. The spec sets `source` with `sample_end: 2026-05-24`. Pinnacle's prices in football-data are out of date from 23 July 2025, so the rule makes no bet after that date, and the "after the source" check has no window. The out-of-league test is the out-of-sample test here.
- Angelini and De Angelis, `docs/literature/football-betting-efficiency.md`: the efficiency of European football betting markets differs by league, and some leagues have a bias that a bettor can use.
- `docs/literature/favourite-longshot-bias.md`: longshots return less than favourites a unit staked.

This run is unattended and uses no web search. It reads only the registry and `docs/literature/`.

## What the dependency graph says

The I1 report says that `registry/graphs/all.json` has no edge into or out of a football division: the graph reads daily series, and a match table isn't one. The other divisions have no edge either. The thesis uses no edge.

## The exact rule

- Tickers: the twelve registered divisions other than I1: E0, E1, E2, E3, D1, D2, I2, SP1, SP2, F2, G1 and P1, from football-data.co.uk.
- Fair probabilities: Pinnacle's pre-closing home, draw and away odds, as inverse odds scaled to sum to 1.
- Trigger: the home team's fair probability is below `max_home: 0.2`, the report's bucket.
- Bet: one unit, split between the draw and the away team. The stake on each is its inverse odds divided by the sum of the two inverse odds. So the bet returns `1 / (1/draw + 1/away)` for each unit if the home team doesn't win, and nothing if it does. Both at Pinnacle's pre-closing price. The home team is never bet.
- No bet without Pinnacle's three prices, or on or after 23 July 2025, when football-data says Pinnacle's odds became out of date.
- Stake: 1% of the bankroll a unit (`unit_stake: 0.01`).
- Forecast for the scoring checks: Pinnacle's fair probabilities, or the mean-odds forecast when Pinnacle has no prices.
- Benchmark: cash.
- Parameters: `max_home: 0.2` is the report's bucket edge, set before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 at Pinnacle's pre-closing price, and a verdict of at least `candidate`. Pinnacle's margin is about 2.5 to 3%, so the dutch costs about 2% at these prices. The home longshots must win at least about 2 points less often than their fair price, against about 4 points in Serie A, for the rule to earn.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. That would say that the Serie A home longshots' shortfall doesn't carry to the other divisions, or that it is smaller there than the margin on the draw and the away team.
