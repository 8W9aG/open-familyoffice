# Back last season's top three clubs when they are strong favourites, outside Spain

Draw `draw-1211094043`: an explore draw for a quarterly strategy in the sports betting market. Its suggestions put first the divisions P1, F2, D2, D1 and SP2, the dataset football-data, and five ideas from the D1 and SP1 research reports. The D1 ideas on the ghost-game home share and on draws are built in `football-low-home-share-away` and `football-draws-other-divisions`. This unit builds the third idea of SP1's report, "Big clubs or all favourites". This thesis was written before any test. A betting strategy is replayed match by match, on match dates; its horizon label is quarterly.

## The claim

In SP1's research report, outcomes priced over 0.6 at Pinnacle's close, with the margin scaled out, returned +1.9% a bet from August 2012 to May 2025. Of those 1,439 bets, the 941 on Barcelona, Real Madrid and Atlético Madrid returned +2.4% a bet, and the other 498 returned +1.0%. If the bias follows the big clubs and not the price, then a strong favourite that was one of its division's three best clubs last season is priced too long in every league. One unit on such a team at Pinnacle's pre-match price, in the eleven registered divisions other than SP1, returns more than 0 a unit staked.

## The mechanism

Forrest and Simmons (2008) argue that Spanish bookmakers set better odds on the clubs with the most supporters, because those supporters bet on their own club whatever the price, and a bookmaker that competes for their money shades the price in their favour. The big clubs of a league have the most supporters, and last season's top three is a public, causal proxy for them. The bettors who lose to the rule are the ones on the other side of those prices: the bookmaker's margin on the big club is smaller, and the bettors who back the opponent or the draw pay for it.

The counter-claim is strong. The SP1 figures are inside two standard errors (+1.9% with a standard error of 1.6%), the big-club split was found after the fact in one league, and Pinnacle is a sharp bookmaker that takes large bets, so a sentiment shade there would be small. The registry has many favourite rules, and none has beaten its price by much: `football-favourites-best-price`, `football-favourites-pinnacle-value-all-divisions` and `football-favourites-southern-europe` are among them. `football-relegated-clubs`, which backed relegated clubs on the same Forrest and Simmons argument, also lost.

## The sources

- SP1's research report, `docs/tickers/SP1.md`, section 4 ("Calibration at Pinnacle's close") and section 8, the third idea ("Big clubs or all favourites"), with `data_through: 2026-05-24`. The report read the full history up to that day, so the idea carries hindsight: it is counted as a trial, and the spec's `source` sets `sample_end: 2026-05-24`. This unit removes SP1 from the test, so the eleven divisions are out of sample for the idea over all their years. The span after the source date is the few match dates to the data's end.
- Forrest and Simmons (2008), sentiment in the betting market on Spanish football. Its review is open as issue #1691; this run did not read it, as an unattended run reads no outside page. The report states no sample end for it, so the thesis gives none.
- Angelini and De Angelis (2019), `docs/literature/football-betting-efficiency.md`, on which leagues' favourites are priced too long.

## What the dependency graph says

SP1's report, section 4: `registry/graphs/all.json` has no edge into or out of SP1. The graph reads daily series, and a match table is not one. The same holds for the other eleven divisions. So this thesis uses no edge, and it agrees or disagrees with none.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds. SP1 is left out, because the idea was found in it.
- Big clubs: at each match date, from the played matches before it, the table of each division's previous season (3 points a win, 1 a draw). Of the clubs that play in the division this season and also played in it last season, the three with the most points last season are its big clubs. Ties on points go by goal difference, then goals scored. A division with no previous season in the data has no big clubs, so its first season is not bet.
- Fair probabilities: Pinnacle's pre-match home, draw and away odds, as probabilities scaled to sum to 1.
- Bet: one unit on the home or the away team when that team is a big club and its fair probability is above 0.6. A match between two big clubs can have at most one such team, as two fair probabilities above 0.6 can't sum to 1 or less. The draw is never bet.
- Price: Pinnacle's own pre-match price on the team. Stake 1% of the bankroll a unit.
- No bet without all three of Pinnacle's prices, or from 23 July 2025, when football-data says Pinnacle's odds became out of date.
- Forecast for the scoring checks: Pinnacle's fair probabilities when it has prices, else the mean-odds probabilities of `football-favourites-best-price`.
- Benchmark: cash.
- Parameters: `min_prob: 0.6`, `top: 3`, `unit_stake: 0.01`. They are the report's, and the rule is run once.

## The result expected, and what refutes it

Expected: a return per unit staked from −2% to +2%. Pinnacle's pre-match margin on a strong favourite is near 1% to 2%, and the SP1 bias at the close was +2.4% a bet for the big clubs, inside two standard errors.

Refuted if the return per unit staked over all bets is not above 0. Also refuted if the closing line value is not above 0: a price that is too long should shorten before kick-off. The report's own test, that the big clubs' strong favourites do better than the others' by one standard error, is reported after the test as a description from the same matches, not as a second trial.
