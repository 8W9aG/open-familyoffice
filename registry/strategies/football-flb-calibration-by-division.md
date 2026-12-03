# Football favourite–longshot calibration, one curve per division

Draw `draw-1203065804`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## What failed in `football-flb-calibration`

`football-flb-calibration` placed 0 bets in 12,952 matches and was rejected. Two parts of its design caused this, apart from the market:

- **It priced at football-data's `Max` summary, which starts in 2019/20.** So its fit saw only 2019 to 2026, and its 1,000-match warm-up ate the first half season. Angelini and De Angelis (2019) fit on 2006 to 2016.
- **It pooled the four English divisions into one curve.** The paper fits one curve for each league. In the old unit's own full-sample check, the pooled slope was flat (`t = +0.03`), but `E2` alone had a positive slope (`t = +2.64`) and a 95% lower edge above zero. Pooling cancels a bias that lives in one division.

## The claim

When each English division gets its own causal Angelini–De Angelis efficiency curve, fitted on every earlier season of that division at the best individual bookmaker's price, the curve's 95% lower edge clears zero for some odds in some divisions. Bets at those odds earn more than zero per unit staked.

## The mechanism

The mechanism is the old unit's. Bookmakers set wider margins on longshots, to guard against insiders and to profit from bettors who like longshots (Shin 1991, 1993). The best price across bookmakers removes much of the margin on favourites. Where the remaining bias is larger than the remaining margin, the efficiency curve α + βp is above zero, and a bet at that price earns α + βp per unit of probability. Lower divisions have less betting volume, fewer sharp bettors and staler prices, so a bias there can last longer than in the Premier League. The losers are bettors who back longshots in the lower divisions.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its data end in February 2017 (sample end 2017); it was published in 2019.
- Shin, H. S. (1991, 1993), reviewed in `docs/literature/shin-betting-odds.md`.
- `football-flb-calibration` (this registry): the rejected first trial, with the pooled `Max` curve.
- `football-favourites-best-price` (this registry): the best individual bookmaker's price, which this unit uses.

## The exact rule

- Tickers: `E0`, `E1`, `E2`, `E3` (`football-data`).
- Price: for each match, the best pre-match odds on the home team and on the away team among the individual bookmakers in football-data's files (`B365`, `1XB`, `BS`, `BW`, `GB`, `IW`, `LB`, `PS`, `SB`, `SJ`, `SO`, `SY`, `VC`, `WH`). Not the `Avg` or `Max` summaries, and not the Betfair exchange. The implied probability is p = 1 / best odds.
- Fit: for each division on its own, the weighted least-squares regression of y − p on p, with weights p(1 − p), over the home and away outcomes of every completed earlier match of that division. Draws are left out. The standard errors are clustered by match. This is the old unit's `fit_curve`.
- Refit: every 90 calendar days (`refit_days: 90`). A division bets only when its fit has at least 1,000 matches (`min_matches: 1000`).
- Bet: one unit, 1% of the bankroll, on the home or the away team at its best price, when α + βp − 1.96 · SE(α + βp) > 0 for its p (`z_score: 1.96`).
- Forecast for the scoring checks: the old unit's. The fitted error is added to the home and the away probabilities, the draw takes the remainder, and the three are scaled to sum to 1.
- Benchmark: `cash` (`DTB3`).
- Parameters: `min_matches: 1000`, `refit_days: 90`, `z_score: 1.96`, `unit_stake: 0.01`. All are the old unit's. None is tuned.

## The result expected, and what refutes it

Expected: the unit places some bets, mostly in the lower divisions (`E2`, `E3`). Each bet is on the side of the bias that the division's curve shows. My prior is weak. The old unit's check found every English bookmaker series calibrated within about 0.3 percentage points, and the best of a few bookmakers before 2019 has a larger margin than the best of 41.

Refuted if the return per unit staked is at or below zero, if the deflated Sharpe ratio is below 0.95, if StepM doesn't reject against `cash`, if the closing line value is negative, or if the return after 2017 is at or below zero. Too few bets to meet the 1% exposure gate also refutes it.
