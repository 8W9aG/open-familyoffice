# Lay the home longshot by backing the draw and the away team

Draw: `draw-1216035157` (explore, sports betting, quarterly).

## In brief

- **Claim:** Home teams that Pinnacle prices under 0.2 win less often than their price says, as in Serie A, so a lay of them pays in other divisions.
- **Rule:** When Pinnacle's fair home probability is below 0.2, bet 1% split between the draw and the away team at Pinnacle's price, in twelve divisions other than Serie A.
- **Result:** Sharpe -1.01 and -2.8% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 65.3%; rejected.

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

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 6,301 match dates. Pinnacle's prices start in August 2012, so the bets run from 2012/13 to July 2025. The harness counts each leg as a bet: 6,098 bets on 3,049 matches.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -3.8% | Random bets at the same prices: -9.0% (p = 0.007); the favourite: -5.8% |
| Mean closing line value | -3.6% | 30.4% of the bets beat the closing line |
| Bankroll Sharpe ratio | -1.01 | -2.8% a year, against bills' +1.9% a year |
| Max drawdown | -65.3% | — |
| Deflated Sharpe ratio | 0.000 | Level 0.95 |
| Bets' prices | 1.08 to 13.64 | — |

The claim is refuted by its own test: the return per unit staked is -3.8%, below 0, and the verdict is `rejected`. The bets lost less than random bets at the same prices, and the price-matched null rejects chance (p = 0.007). That is because the bets are mostly on the away favourite, which loses least of the three outcomes, not because the home longshot was overpriced.

A count of the same matches by division, with Pinnacle's prices from the local store, shows why. Over the twelve divisions, the home longshots at the pre-closing price won 14.7% of the time against a fair 14.1%. A flat bet on them returned +1.0% a bet. So the home longshots in these divisions weren't too short. They won a little more than their price said. Their return was below 0 in E0, E2, E3, G1 and P1, and above 0 in E1, D1, D2, I2, SP1, SP2 and F2. Each division has 40 to 630 matches, so no one division's figure is clear of the noise. The dutch on the draw and the away team returned between -16.4% (I2) and +1.2% (E2) by division at the pre-closing price.

The same count on Serie A gives the report's figures: 584 home longshots at the close, which returned -30.2% a bet. But even there, the dutch at the close returned only +1.2%. A home longshot's flat loss is large because its price is long. The same shortfall in points of probability is a small gain on a lay, which pays at short odds. So the idea needed a shortfall in other divisions near that of Serie A, and they show none.

The closing line moved against the bets: their mean closing line value is -3.6%, and fewer than a third beat the close. From the pre-closing price to the close, the home longshot shortened and the draw and the away team lengthened. At the close, the dutch returned -4.1% over the twelve divisions, about the same as at the pre-closing price. So a later bet doesn't help.

The "after the source" check has no window. Pinnacle's prices are out of date from 23 July 2025, before the report's sample end of 24 May 2026. The out-of-league test is the test here, and it fails. Pinnacle's forecast scores worse than the closing odds on log score and Brier score, as every pre-closing forecast does. The rule bets in about 23% of match dates (mean gross exposure 0.48%).

The result agrees with `football-strong-favourites-other-divisions` (rejected), which backed the away favourite alone in most of these matches. The home longshot's shortfall in Serie A is a feature of one league, and possibly of its last six seasons (-44.5% from 2019/20 against -15.6% before).

## What the unit had to do without

- No lay in the harness. The dutch at Pinnacle pays the margin on two outcomes, about 2 to 3 points at these prices, where a lay on the exchange pays a commission on the net win only.
- Pinnacle's pre-closing price, not the close that the report measured. The close is the better price on the home team, but it can't be bet before it is known. The count above shows that the close doesn't change the result.
- No bets after 23 July 2025, when football-data's Pinnacle prices became out of date, so no window after the source.
- One parameter, the report's bucket edge of 0.2, set before the test. No other value was run.

## Datasets that would help

Recorded under `wanted` in the spec: Betfair exchange prices with lay prices and the commission, to lay the home team at one price.

## Literature

The thesis cites the I1 research report, `docs/literature/football-betting-efficiency.md` and `docs/literature/favourite-longshot-bias.md`, all already in the repo. It cites no new source, so no new literature issue is opened.
