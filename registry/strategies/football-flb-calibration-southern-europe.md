# Football favourite–longshot calibration in Italy, Spain and Greece

Draw `draw-1204020848`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## What failed before

The family has two trials. Both placed no bets and were rejected.

- `football-flb-calibration` fitted one curve for the four English divisions together, at football-data's `Max` odds from 2019/20.
- `football-flb-calibration-by-division` fitted one curve for each English division, at the best individual bookmaker's price from the first seasons in the files. In no division, at no refit from 2002 to 2026, did the 95% lower edge of the curve rise above zero.

Both trials tested England only. Angelini and De Angelis (2019) did not find a profitable bias in England. They found it in Italy, Greece and Spain (`docs/literature/football-betting-efficiency.md`). So the family has not yet tested the rule where its source says the bias is. This trial keeps the by-division rule and changes only the leagues: Serie A (`I1`), La Liga (`SP1`) and the Greek Super League (`G1`). The three leagues are the paper's, not a choice from this repo's data.

`football-favourites-southern-europe` (family `football-favourites-best-price`) already bet favourites in these three leagues, with fixed odds ranges that the paper chose in its own sample. It lost 1.2% per unit staked. This trial is different. It bets only when the league's own causal curve, fitted on earlier matches only, says that a price has an edge. With no edge, it holds bills.

## The claim

In Italy, Spain and Greece, a causal Angelini–De Angelis efficiency curve for each league, fitted on every earlier match at the best individual bookmaker's price, has a 95% lower edge above zero at some prices. Bets at those prices earn more than zero per unit staked.

## The mechanism

Bookmakers set wider margins on longshots, to guard against insiders and to profit from bettors who like longshots (Shin 1991, 1993). The best price across bookmakers removes much of the margin on favourites. Where the remaining bias is larger than the remaining margin, the efficiency curve α + βp is above zero, and a bet at that price earns α + βp per unit of probability. The paper found significant best-odds slopes in Italy (p = 0.017) and Greece (p = 0.003), and a pointwise band above zero in Spain. Smaller and less liquid markets, such as Greece, have fewer sharp bettors to remove the bias. The losers are bettors who back longshots in these leagues.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its data end in February 2017 (sample end 2017); it was published in 2019.
- Shin, H. S. (1991, 1993), reviewed in `docs/literature/shin-betting-odds.md`.
- `football-flb-calibration-by-division` (this registry): the rule, unchanged.
- `football-favourites-southern-europe` (this registry): the same leagues with the paper's fixed odds ranges, rejected.

## The exact rule

- Tickers: `I1`, `SP1`, `G1` (`football-data`).
- Price: for each match, the best pre-match odds on the home team and on the away team among the individual bookmakers in football-data's files (`B365`, `1XB`, `BS`, `BW`, `GB`, `IW`, `LB`, `PS`, `SB`, `SJ`, `SO`, `SY`, `VC`, `WH`). Not the `Avg` or `Max` summaries, and not the Betfair exchange. The implied probability is p = 1 / best odds.
- Fit: for each league on its own, the weighted least-squares regression of y − p on p, with weights p(1 − p), over the home and away outcomes of every completed earlier match of that league. Draws are left out. The standard errors are clustered by match.
- Refit: every 90 calendar days (`refit_days: 90`). A league bets only when its fit has at least 1,000 matches (`min_matches: 1000`).
- Bet: one unit, 1% of the bankroll, on the home or the away team at its best price, when α + βp − 1.96 · SE(α + βp) > 0 for its p (`z_score: 1.96`).
- Forecast for the scoring checks: the fitted error is added to the home and the away probabilities, the draw takes the remainder, and the three are scaled to sum to 1.
- Benchmark: `cash` (`DTB3`).
- Parameters: `min_matches: 1000`, `refit_days: 90`, `z_score: 1.96`, `unit_stake: 0.01`. All are the earlier trials'. None is tuned.
- Code: the module `football_flb_calibration_southern_europe` only gives this id the `step` of `football_flb_calibration_by_division`.

## The result expected, and what refutes it

Expected: the unit places some bets, most of them in Greece, where the paper's slope is strongest. My prior is weak. The paper's mean returns were not significant (t from 0.23 to 1.39), and `football-favourites-southern-europe` found Italy and Greece near zero and Spain negative at these prices. Before about 2012 the files have few bookmakers, so the best price keeps a larger margin than the paper's best of 41. The likely result is few or no bets.

Refuted if the return per unit staked is at or below zero, if the deflated Sharpe ratio is below 0.95, if StepM doesn't reject against `cash`, if the closing line value is negative, or if the return after 2017 is at or below zero. Too few bets to meet the 1% exposure gate also refutes it.
