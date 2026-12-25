# Football favourite–longshot calibration, one curve per division

Draw `draw-1203065804`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## In brief

- **Claim:** One favourite–longshot curve per English division finds odds where the best bookmaker's price earns more than zero.
- **Rule:** Bet 1% on a home or away team when its division's causal efficiency curve has a 95% lower edge above zero.
- **Result:** It placed no bets from 2002 to 2026, so it earned +1.7% a year, the same as bills; rejected.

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

## The result

The test: `scripts/backtest.py football-flb-calibration-by-division`, with `open_familyoffice/strategies/football/calibration/football_flb_calibration_by_division.py`, on `E0` to `E3` (`football-data`). The best individual bookmaker's price exists for 52,662 of the 66,908 matches, so each division's fit reaches 1,000 matches in its first seasons, and the unit forecast 28,229 matches with closing prices from 2002 to May 2026. The old unit forecast 12,952.

**Verdict label: rejected.** The unit placed **0 bets**, as the old unit did. In no division, at no quarterly refit from 2002 to 2026, did the 95% lower edge of the efficiency curve rise above zero. Its bankroll is the bill rate: +51.2% in total, +1.7% a year, the same as `cash`. The position check (0.00% mean gross exposure) and StepM failed. The log score (1.0266 against 1.0220 for Shin's closing odds, DM `z = +9.07`) and the Brier score (0.6158 against 0.6129, `z = +8.76`) also failed. Over these years the random-bet null lost 6.35% per unit staked and the favourite lost 4.87%, at a mean margin of 5.72%.

The thesis didn't hold. The longer sample and one curve per division didn't find a bias large enough to bet. With `source` set, the `after the source` check has no edge to compare: the unit held only bills before and after 2017.

### Each division's curve on all its matches

To see how far the curves were from a bet, I fitted each division's curve once on all its matches with prices. This uses all the data, so it isn't a test. It only shows the size of the bias.

| Division | Matches | α (SE) | β (SE) | t of β | Highest 95% lower edge |
| --- | --- | --- | --- | --- | --- |
| `E0` | 9,880 | −0.0178 (0.0075) | +0.0209 (0.0195) | +1.07 | −0.0139 at p = 0.44 |
| `E1` | 14,349 | +0.0001 (0.0092) | −0.0317 (0.0248) | −1.28 | −0.0142 at p = 0.30 |
| `E2` | 14,198 | −0.0162 (0.0093) | +0.0135 (0.0250) | +0.54 | −0.0148 at p = 0.39 |
| `E3` | 14,235 | +0.0112 (0.0103) | −0.0661 (0.0276) | −2.40 | −0.0096 at p = 0.05 |

- The positive slope that `E2` showed at `Max` odds from 2019 (`t = +2.64`) doesn't appear over all its seasons at the best individual price (`t = +0.54`). It was a short-sample result.
- Only `E3` has a significant slope, and it is negative: longshots there win a little more often than their price says. But the curve's highest point, +0.0079 at p = 0.05, is smaller than its error, and its lower edge stays below zero.
- Before 2019 the best of a few bookmakers kept a margin of several points. At the best individual price, each band of implied probability lost money over all four divisions: −6.6% per unit staked below p = 0.20 (`t = −2.69`), −3.1% from 0.20 to 0.35, −3.9% from 0.35 to 0.50, −2.3% from 0.50 to 0.65, and −0.9% at 0.65 and above (`t = −0.91`). The favourite–longshot bias is in the losses, which grow as p falls, but no band earns money.

With `football-flb-calibration`, the family now has two trials, both rejected with no bets. In England, neither the pooled curve at `Max` odds nor one curve per division at the best individual price finds a profitable bias.

## What it did without

- **Sharper prices before 2019.** Before 2019/20, the files have only a few individual bookmakers, and their best price keeps a larger margin than the best of 41 that the paper used. A record of the best price across many bookmakers before 2019 could narrow the margin, as the paper's sample did. The old unit's `wanted` entries cover this.
- **Executable prices.** A bet at the best quote of many bookmakers assumes accounts at all of them with no limits. The old unit's `exchange-executable-odds` entry covers this.

## Literature issues opened

None. Angelini and De Angelis (2019) is reviewed in `docs/literature/football-betting-efficiency.md`, and Shin (1991, 1993) in `docs/literature/shin-betting-odds.md`.
