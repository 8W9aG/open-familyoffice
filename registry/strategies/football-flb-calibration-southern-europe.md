# Football favourite–longshot calibration in Italy, Spain and Greece

Draw `draw-1204020848`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## In brief

- **Claim:** One favourite–longshot curve per league finds prices where the best bookmaker's odds earn more than zero in Italy, Spain and Greece.
- **Rule:** Bet 1% on a home or away team when its league's causal efficiency curve has a 95% lower edge above zero.
- **Result:** Sharpe +0.38 and +2.8% a year, against bills' +1.7% a year, from 2003 to 2026, with a drawdown of 8%; rejected.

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

## The result

The test: `scripts/backtest.py football-flb-calibration-southern-europe --family`, with the `step` of `football_flb_calibration_by_division`, on `I1`, `SP1` and `G1` (`football-data`). The unit forecast 13,985 matches with closing prices, from March 2003 to May 2026. The run also refreshed the records of the family's two earlier trials, so each record counts three trials. Their verdicts didn't change.

**Verdict label: rejected.** Unlike the two English trials, this one placed bets: 730 of them, all on short-priced favourites. It failed the deflated Sharpe ratio (0.000 over 3 trials), StepM, the position check (0.23% mean gross exposure, against a least of 1%), the closing line value, and the log and Brier scores against Shin's closing odds.

| Measure | Value | Reference |
| --- | --- | --- |
| Bets | 730 | — |
| Return per unit staked | +3.36% | Random bets: −7.80%; the favourite: −2.48%; mean margin 5.09% |
| Mean closing line value | −1.06% | 41.3% of 673 bets beat the closing line |
| Bankroll, a year | +2.8% | Bills (`DTB3`): +1.7% |
| Bankroll Sharpe ratio | +0.38 | — |
| Max drawdown | −8.0% | — |
| Log score | 0.9516 | Shin closing 0.9460 (DM `z = +5.76`) |
| Brier score | 0.5645 | Shin closing 0.5610 (DM `z = +6.62`) |
| Sharpe ratio before and after 2017 | +1.15 and +0.82 | `after the source` check; bills +2.54 and +3.39 |

The return per unit staked by league, from a replay of the same rule on the same matches, with the t-statistic of the mean. The replay gives the harness's 730 bets and +3.36%.

| League | Bets | Odds | To 2017 | After 2017 | All |
| --- | --- | --- | --- | --- | --- |
| `I1` | 328 | 1.06 to 1.44 | +18.1% (20 bets) | −0.4% (t −0.12) | +0.8% (t +0.26) |
| `SP1` | 0 | — | — | — | — |
| `G1` | 402 | 1.03 to 1.62 | +5.8% (t +1.85) | +5.0% (t +1.32) | +5.5% (t +2.27) |
| All | 730 | 1.03 to 1.62 | +6.6% (t +2.28) | +1.2% (t +0.50) | +3.4% (t +1.81) |

- **Greece is the only league with a return near significance.** Its curve cleared zero from January 2010 to May 2024, and its 402 bets returned +5.5% per unit staked (t = +2.27), on both sides of the paper's sample end. This agrees with the paper, where only Greece's best-odds slope survives a Bonferroni correction. But one league of three, in the third trial of a family, at t = 2.27 is not evidence after the family's trials are counted. The deflated Sharpe ratio is 0.000.
- **Italy's curve cleared zero only from September 2014, and lost after 2017.** Its slope is the steepest of the three (on all its matches, β = +0.084, t = +4.31), but its lower edge clears zero only at odds of 1.40 or less. Its 20 bets before 2017 won; its 308 bets after 2017 returned −0.4%.
- **Spain never bet.** On all its matches its slope is not significant (t = +1.33), as the review said of the paper's best-odds slope.
- **The prices were worse than the closing prices.** The closing line value is −1.06%, and only 41.3% of bets beat the closing odds. The return per unit staked comes from favourites winning, not from beating the later price. So the market moved against these bets on average, and the gain may be luck.
- **After the source.** The return per unit staked fell from +6.6% to 2017 to +1.2% after it, and the Sharpe ratio from +1.15 to +0.82. The edge weakened after publication, as the thesis's refutation clause feared, but it stayed above zero.

The thesis didn't hold. The curve is above zero for short-priced favourites in Greece and, after 2014, in Italy, so the rule placed bets where the English trials placed none. But it held too little to meet the exposure gate, its bets lost to the closing line, and no test that counts the trials finds the return above zero.

### Each league's curve on all its matches

To see the size of the bias, I fitted each league's curve once on all its matches with prices, and on the matches before and after February 2017. This uses all the data, so it isn't a test.

| League | Matches | α (SE) | β (SE) | t of β | β before / after 2017 |
| --- | --- | --- | --- | --- | --- |
| `I1` | 9,574 | −0.0456 (0.0073) | +0.0843 (0.0196) | +4.31 | +0.084 (t +3.36) / +0.084 (t +2.70) |
| `SP1` | 9,878 | −0.0198 (0.0078) | +0.0273 (0.0205) | +1.33 | −0.004 (t −0.17) / +0.082 (t +2.46) |
| `G1` | 5,133 | −0.0376 (0.0090) | +0.0592 (0.0235) | +2.52 | +0.093 (t +2.93) / +0.018 (t +0.50) |

- The bias in Italy is stable across the paper's sample end, but its intercept of −4.6 points means only the shortest prices clear zero (p above 0.71 on all the matches).
- Greece's slope fell from +0.093 to +0.018 after 2017. The bias the paper found there has shrunk.
- Spain's slope appeared only after 2017. A causal fit on all earlier matches mixes it with the flat years before, and its lower edge never cleared zero.

With the two English trials, the family now has three trials, all rejected. The bias is real in Italy and Greece, but at the best individual bookmaker's price it is too small and too rare to earn more than bills once the trials are counted.

## What it did without

- **Executable prices.** The best of up to 14 bookmakers' quotes on a 1.05 favourite assumes accounts at each of them and no stake limits. Bookmakers limit accounts that bet their stale favourites. The `exchange-executable-odds` entry in `wanted` covers this.
- **The paper's best of 41 bookmakers.** Before 2012 the files have few bookmakers, so the best price keeps a larger margin than the paper's. The family root's `pinnacle-closing-lines-pre-2012` entry covers this.

## Literature issues opened

None. Angelini and De Angelis (2019) is reviewed in `docs/literature/football-betting-efficiency.md`, and Shin (1991, 1993) in `docs/literature/shin-betting-odds.md`.
