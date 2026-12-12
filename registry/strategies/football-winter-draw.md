# Back the draw in the winter quarter

Draw `draw-1212102715`: a revise draw for a quarterly strategy in the sports betting market, on `football-winter-home`. That unit bet the home team in every match in December, January and February, and it was rejected. Its home bets lost −3.30% a unit in winter and −3.29% in the other nine months, so the month added nothing to the home price. Its write-up named the counter-claim: bad weather may cut goals more than it helps the home team, which brings more draws. This revision tests that counter-claim. It is a new trial in the family of `football-winter-home`. This thesis was written before any test. The signal is the calendar quarter, as before: the rule bets in December, January and February, and holds no bet in the other nine months. A betting strategy is replayed match by match, on match dates.

## In brief

- **Claim:** Fewer goals are scored in winter, so the draw is too long in December, January and February.
- **Rule:** Bet one unit at the best pre-match price on the draw of every match in December, January and February, in thirteen divisions.
- **Result:** Sharpe -1.02 and -58.0% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

## The claim

In winter, fewer goals are scored, so more matches end in a draw, and the bookmakers price about the same draw rate in each month. So in December, January and February the draw is too long. Back the draw in every league match played in those three months, one unit, at the best pre-match price among the individual bookmakers. On the thirteen registered divisions (E0 to E3, D1, D2, I1, I2, SP1, SP2, F2, G1 and P1), the return per unit staked is above 0.

## The mechanism

Cold, rain, wind and heavy, frozen or worn pitches make the ball slower and passes less accurate. Teams then make fewer chances, and fewer goals are scored. A match with fewer goals ends in a draw more often: with a mean of two goals a match, the chance of 0–0 or 1–1 is larger than with a mean of three. A full fixture list over Christmas and the New Year also tires the players of both teams, which can cut the pace of a match. A bookmaker's model sets each match's price from the two teams' strengths and a goal rate, fitted on whole seasons. If that goal rate is the same in each month, the price gives the draw too little in winter. The ones who lose to the rule are the bettors who back a win in winter at a price that holds the mean goal rate.

The counter-claim is strong. The month of a match is in plain view, and `football-winter-home` found that the home price holds the month, so the draw price may hold it too. The draw is also the outcome with the largest margin at most books, and every draw rule in this registry was rejected: `football-draws-other-divisions` (every draw outside D1) got a Sharpe of −1.80, `football-close-match-draws` −0.05 and `football-low-scoring-draws` −0.20. A winter draw must beat that margin.

## The sources

- No paper states this rule, and this unattended run did not search the web. The spec sets no `source`, so the whole sample is in sample.
- `football-winter-home`, whose write-up names the counter-claim, and the draw rules `football-draws-other-divisions`, `football-close-match-draws` and `football-low-scoring-draws`, in this registry.
- Angelini and De Angelis (`docs/literature/football-betting-efficiency.md`) drop the draw from their test of European football odds, because its odds showed no predictive content. That page says nothing about the months.

## What the dependency graph says

`registry/graphs/all.json` has no edge into or out of any of the thirteen divisions. The graph reads daily series, and a match table is not one (D1's report, section 4). So this thesis uses no edge, and it agrees or disagrees with none.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2, G1 and P1 from football-data.co.uk, on pre-closing odds.
- Signal: the month of the match date is one of the `span: 3` months from `first_month: 12`, that is, December, January or February.
- Bet: one unit on the draw of each match that the signal allows. Home and away wins are never bet, and matches in the other months are not bet.
- Price: the best draw price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Family: `football-winter-home`. This is its second trial.

## The result expected, and what refutes it

Expected: draws in December, January and February return above 0 a unit at the best price, over 2000 to 2026, with a Sharpe above that of cash.

Refuted: if the winter draw bets return 0 or less a unit. The thesis is also refuted if winter draws do not return more a unit than draws in the other nine months, at the same prices: then the month adds nothing that the price misses, even if the draw is long in every month. It is also refuted if the return is above 0 in only one or two of the thirteen divisions.

## The test

`uv run python scripts/backtest.py football-winter-draw --family`, run with the parameters above, on the same match files as `football-winter-home`. The records are `backtests/football-winter-draw.json` and, with two trials in the family now, `backtests/football-winter-home.json`, whose verdict stays rejected.

- **Verdict:** rejected. From August 2000 to May 2026 (6,353 match dates), the bankroll returned −58.0% a year with a Sharpe of −1.02, and it lost all of it (drawdown 100%). Bills returned +1.9% a year. The deflated Sharpe ratio is 0.000 over the family's 2 trials.
- **Bets:** 41,243 draw bets, on 31% of the match dates: the same matches that `football-winter-home` bet.
- **Return per unit staked:** −4.15%. A price-matched random bet returned −9.87% (p = 0.001), and a bet on the favourite −5.56%. The mean margin paid was 7.52%. The draw lost less than a random bet at the same prices, but it lost much more than 0.
- **Closing line value:** −1.94%, and 33.3% of bets beat the close. The draw price lengthened before kick-off more often than it shortened, so the market did not move toward the rule's view.
- **Scores:** the mean-odds forecast's log score (1.0084) and Brier score (0.6037) are worse than the close's (1.0042 and 0.6011). The forecast is the market's, not the rule's, so this only says the pre-closing odds are less accurate than the closing odds.
- **After the source:** the spec has no `source`, so there is no such check, and the whole sample is in sample.

A check outside the harness, with the module's own prices on the same matches from August 2000, puts the winter months next to the other nine. It is a description, not a second rule, and it is not in the ledger:

| Months | Draw bets | Draws | Goals a match | Return a unit |
| --- | ---: | ---: | ---: | ---: |
| December, January and February | 41,243 | 27.4% | 2.53 | −4.15% |
| The other nine months | 91,853 | 27.4% | 2.59 | −4.52% |

Winter matches had slightly fewer goals, 2.53 a match against 2.59, but no more draws: 27.4% in each. Winter draws lost 0.37 points a unit less than draws in the other months. A draw bet at a mean price near 3.5 has a standard deviation near 1.6 units, so that gap is about 0.4 of its standard error, which is noise. Each winter month lost from −3.4% (December) to −5.4% (February), inside the range of the other months, from −2.3% (August) to −9.6% (May). By division, winter draws returned above 0 in only one of the thirteen: I2 (+0.6% over 3,324 bets). G1 lost most, −9.5%.

The thesis did not hold. Its first and third refutation tests failed: the winter draw bets returned less than 0 a unit, and only one division returned above 0. Its second test, that winter draws must return more than draws in the other months, passed only by a gap that is noise. The mechanism failed at its first step: winter cuts the goals a match by about 0.06, too little to bring more draws. With `football-winter-home`, the family has now bet both the home team and the draw in the same winter matches, and each lost about what it loses in the rest of the year. The month of a match is in plain view, and the 1X2 price holds it.

## What the unit had to do without

- **The weather.** The rule uses the month as a proxy for cold, rain and heavy pitches, as `football-winter-home` did. A mild December and a frozen one are bet the same. Football-data's files hold no weather. The `match-weather` dataset that `football-winter-home` wants would serve this unit too.
- **A goals market.** The claim is about goals, and a bet on under 2.5 goals tests it more directly than the draw. The registered files keep only the 1X2 odds (`football.py`), not the over/under odds that football-data publishes from about 2017.
- **Pinnacle's close for all years.** The best individual price pays a margin of about 7.5% a bet here. A smaller edge at a sharper book cannot be seen.

## Datasets that would make it better

Recorded under `wanted` in the YAML:

- `football-data-totals`: football-data's over/under 2.5 goals odds, which its files already hold, so a rule can bet fewer goals in winter directly.
- `match-weather`: the temperature, rain and snow at each ground on each match day, so the rule bets the draw only in bad weather.

## Literature

The thesis cites only units in this registry and Angelini and De Angelis (2019), which `docs/literature/football-betting-efficiency.md` covers. This unattended run did not search the web, so it found no new source, and no literature issue was opened.
