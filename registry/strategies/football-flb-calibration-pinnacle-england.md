# Football favourite–longshot calibration in England, at Pinnacle's price only

Draw `draw-1210205010`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-margin-free-england`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## What failed before

`football-flb-calibration-margin-free-england` removed each match's margin before it fitted the favourite–longshot curve of each English division. It placed 1,438 bets and returned +2.67% per unit staked (t = +1.29), and it was rejected. Its write-up found three defects:

- **Stale quotes.** The bet took the best price among up to 14 bookmakers. The 526 bets with a booksum below 1 returned +6.4%, and the bets at a booksum of 1.02 or more lost 7.2%. A booksum below 1 is likely a stale quote at one bookmaker, and Interwetten alone gave the best price for 589 bets. A bookmaker would correct or refuse such a price.
- **The bets stopped.** The rule placed 80 to 179 bets a year to 2018, and 4 to 18 a year from 2020. The files list fewer bookmakers after 2019, so the best price is worse and the curve finds less.
- **The exposure gate.** The mean gross exposure was 0.32%, against a least of 1%.

So the earlier result can't tell a bias in the price from the stale quotes of one bookmaker. This trial removes the stale quotes. It fits the curve and bets at one bookmaker's price only: Pinnacle's (`PS`). Pinnacle is the sharp bookmaker that this registry already uses as the fair price (`football-favourites-pinnacle-value`). Its quotes move with the market, and a bettor can take them at a larger stake than a soft bookmaker allows. So a bias found in Pinnacle's own prices could be traded. A bias found only in the best price could not.

The split by booksum is hindsight from the earlier trial. It is the reason for this trial, but this trial doesn't use the booksum as a rule.

## The claim

The favourite–longshot curve of each English division, fitted on Pinnacle's margin-free probabilities, finds Pinnacle prices that earn more than zero per unit staked.

## The mechanism

Bookmakers set wider margins on longshots, to guard against bettors with inside information (Shin 1991, 1993). When the margin is removed in proportion, as here, a favourite's probability stays too low and a longshot's too high. A sharp bookmaker sets a thin margin, but it can still spread that margin unevenly. If it does, a favourite at Pinnacle's price pays more than its chance of winning only when the bias is larger than Pinnacle's margin. The losers would be the bettors who back longshots at Pinnacle.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its data end in February 2017 (sample end 2017); it was published in 2019. It did not find a profitable bias in England, so it is a reason to doubt this claim.
- Shin, H. S. (1991, 1993), reviewed in `docs/literature/shin-betting-odds.md`.
- football-data.co.uk's notes, reviewed in `docs/literature/football-data.md`: Pinnacle's pre-match odds are in the files from 2012/13, and they are "systematically out of date" from 23 July 2025.
- `football-flb-calibration-margin-free-england` (this registry): the rule and the divisions.

## The dependency graph

There is no ticker report for `E0`, `E1`, `E2` or `E3` in `docs/tickers/`, and the rule uses no edge of the graph.

## The exact rule

- Tickers: `E0`, `E1`, `E2`, `E3` (`football-data`).
- Price: Pinnacle's pre-match home, draw and away odds (`PSH`, `PSD`, `PSA`) only. A match without all three has no forecast and no bet. The implied probabilities are p = 1 / Pinnacle's odds.
- Margin removed: the booksum S = p_home + p_draw + p_away of Pinnacle's three prices. The margin-free probability of a side is q = p / S.
- Fit: for each division on its own, the weighted least-squares regression of y − q on q, with weights q(1 − q), over the home and away outcomes of every completed earlier match of that division with Pinnacle's prices. Draws are not in the fit. The standard errors are clustered by match.
- Refit: every 90 calendar days (`refit_days: 90`). A division bets only when its fit has at least 1,000 matches (`min_matches: 1000`). So the first bets come in about 2014.
- Bet: one unit, 1% of the bankroll, on the home or the away team at Pinnacle's price, when q + α + βq − 1.96 · SE(α + βq) > p for that side (`z_score: 1.96`). Draws are not bet. No bet on a match played on or after 23 July 2025, when Pinnacle's odds in the files become stale. A match from that day still gets a forecast.
- Forecast for the scoring checks: q + α + βq for the home and the away team, the draw takes the remainder, and the three are scaled to sum to 1.
- Benchmark: `cash` (`DTB3`).
- Parameters: `min_matches: 1000`, `refit_days: 90`, `z_score: 1.96`, `unit_stake: 0.01`. All are the earlier trials'. None is tuned.

## The result expected, and what refutes it

Expected: few bets, mostly on favourites in `E0`. Pinnacle's margin is about 2 to 3 points, larger than the bias that the earlier trial found on all its matches (slopes of +0.05 to +0.06 in `E0` and `E2`). And Angelini and De Angelis (2019) found no profitable bias in England. So my prior is that the rule places few bets, and that they don't earn more than zero. The trial is worth running because a no is also an answer: it would say that the earlier trial's return came from the stale best prices.

Refuted if the return per unit staked is at or below zero, if the deflated Sharpe ratio is below 0.95, if StepM doesn't reject against `cash`, if the closing line value is negative, or if the return after 2017 is at or below zero. No bets, or too few to meet the 1% exposure gate, also refutes it.
