# Back the outcome that a division's odds have underrated for two years, only when the bias is clear of its noise

Draw `draw-1210033932`: a revise draw for a quarterly strategy in the sports betting market. It revises `football-outcome-bias-persistence`, as a new trial in its family. This thesis was written before any test.

## In brief

- **Claim:** A division's odds follow a slow change in its outcome rates late, so an outcome underrated for two years by more than its noise is still too long.
- **Rule:** Each quarter, bet 1% on each outcome whose 730-day ratio, less 1.96 standard errors, is above the match's booksum, at the best price.
- **Result:** Sharpe +0.27 and +4.1% a year, against bills' +1.7% a year, from 2001 to 2026, with a drawdown of 35%; rejected.

## The claim

The claim of `football-outcome-bias-persistence` stays: a division's odds follow a slow change in its rates of home wins, draws and away wins late. But only a bias that is large against the noise of a two-year window is real enough to bet. So an outcome whose ratio is above the booksum by more than 1.96 standard errors still returns more than its cost in the next quarter.

## What failed in the unit that it revises

`football-outcome-bias-persistence` was rejected, with −1.02% a unit staked over 39,697 bets and a bankroll Sharpe ratio of −0.30. Its write-up found these causes:

- The ratios that it bet were 1.064 on average, and they were 1.013 after the bet. Most of the bias that it saw was luck in the window.
- It was in the market on 88% of the dates. The best price's margin, about 2.5%, was often thinner than the standard error of a two-year ratio, about 4%. "A point estimate with no allowance for its error is a weak filter."
- A date had 8.3 bets of 1% on average, so a small loss per bet ruined the bankroll.

This revision changes one thing: the filter. It bets only when the ratio's lower 95% edge is above the booksum. That addresses the first two causes directly, and the third through far fewer bets. The window, the refit, the divisions, the prices, the stake and the forecast stay the same, so the test isolates the filter.

## The mechanism

The same as the unit that it revises. A bookmaker sets a division's home advantage and draw rate from many seasons, because one season measures a rate only to within about 2.5 points. So a real change stays in the prices for some time. The losers are bookmakers that keep an old rate, and bettors who back the home team by habit.

The reason to doubt it is now stronger. The write-up of the unit that it revises found that a division's ratio in one period has a correlation of only +0.07 with its ratio in the next (+0.03 for home wins, +0.09 for away wins, over 443 periods). If the ratio has almost no persistence, a large ratio is not more persistent than a small one, and the filter only removes bets. The filter can help only if the few large ratios hold a real change that the many small ones dilute.

## The sources

The rule is this family's own, so the spec gives no `source` and no split date. The papers that led to the family are the same, and I read only their abstracts:

- Fischer, K. and Haucap, J. (2022). Home advantage in professional soccer and betting market efficiency: The role of spectator crowds. *Kyklos* 75(2), 294–316. Its review is open as #1476.
- Deutscher, C., Winkelmann, D. and Ötting, M. (2020). Bookmakers' mispricing of the disappeared home advantage in the German Bundesliga after the COVID-19 break. arXiv 2008.05417. Its review is open as #1565.

The z-score of 1.96 is the one that `football-flb-calibration-margin-free` and its revisions use for their lower edge, so it is not a new parameter to tune.

## What the dependency graph says

Nothing. No ticker report exists for `D1`, `D2`, `F2`, `I2` or `SP2` in `docs/tickers/`, and the graph reads price bars, not match tables. The thesis uses no edge.

## The exact rule

- Tickers: `D1`, `D2`, `F2`, `I2`, `SP2` (`football-data`), as in the unit that it revises.
- Price: the best pre-match odds on the home team, the draw and the away team among the individual bookmakers in football-data's files (`best_three`, as before).
- Margin removed: S is the sum of 1 / best odds over the three outcomes, and q = (1 / best odds) / S.
- Ratio: for each division and each outcome, r = (the number of times that the outcome came) / (the sum of its q), over the division's matches of the last 730 days (`window_days: 730`).
- Standard error: SE = √(Σ r·q·(1 − r·q)) / Σ q over the same matches. This treats each match's outcome as a Bernoulli trial with the probability r·q, so the count has the variance Σ r·q·(1 − r·q).
- Lower edge: L = r − 1.96 × SE (`z_score: 1.96`).
- Refit: every 90 days (`refit_days: 90`), and only with at least 500 matches with prices in the window (`min_matches: 500`).
- Bet: one unit, 1% of the bankroll (`unit_stake: 0.01`), on each outcome whose L is above the match's S, at its best price.
- Forecast for the scoring checks: r × q for each outcome, scaled to sum to 1, as before. The filter changes the bets, not the forecast.
- Benchmark: `cash` (`DTB3`).
- Family: `football-outcome-bias-persistence`.

I chose every parameter before any run, and none will be tuned.

## The result expected, and what refutes it

Expected: few bets, perhaps a few hundred, mostly on the draw, which had the largest ratios. My prior that the return per unit staked is above zero is low, because the ratios had almost no persistence.

Refuted if the return per unit staked is at or below zero, if the deflated Sharpe ratio over the family's two trials is below 0.95, if StepM doesn't reject against `cash`, or if the mean closing line value is negative. The mechanism is refuted if the ratio of the bet outcomes, measured on the bets themselves, is below their mean booksum.

## The result

The test: `scripts/backtest.py football-outcome-bias-lower-edge`, on `D1`, `D2`, `F2`, `I2` and `SP2`, from October 2001 to May 2026. It is the family's second trial, and no parameter was changed after it. The family rerun (`--family`) left `football-outcome-bias-persistence` rejected, with the same numbers, now over 2 trials.

**Verdict label: rejected.** It failed the deflated Sharpe ratio (0.627 over 2 trials), StepM, the position check (a mean gross exposure of 0.23%), the closing line value, and the log and Brier scores against the closing odds. It passed the excess over bills and the random-bet benchmark.

| Measure | This unit | The unit that it revises |
| --- | --- | --- |
| Bets | 1,101 | 39,697 |
| Return per unit staked | +6.27% (t = +1.29) | −1.02% (t = −1.35) |
| Random bets; the favourite | −8.73%; −6.47% | −8.80%; −6.47% |
| Mean closing line value | −1.07% (39.4% of 999 bets beat it) | −1.59% |
| Bankroll, a year | +4.1% | −25.8% |
| Bills (`DTB3`), a year | +1.7% | +1.7% |
| Bankroll Sharpe ratio | +0.27 | −0.30 |
| Max drawdown | −35.0% | −99.9% |
| Time in the market | 10% of the dates | 88% |

The log and Brier scores (1.0338 and 0.6217) are the same as before, because the forecast did not change.

The splits below are from a replay of the same rule on the same matches, which gives the harness's 1,101 bets and +6.27%. "Ratio before" is the mean ratio that the rule bet on, "ratio after" is the same ratio measured on the bets, and "booksum" is the mean booksum of the bets. The t-statistics treat the bets as independent. I looked at these splits after the test, so none is a rule to bet.

| Split | Bets | Return per unit staked | Ratio before | Ratio after | Booksum |
| --- | --- | --- | --- | --- | --- |
| Home wins | 111 | +11.5% (t +0.72) | 1.055 | 0.998 | 0.938 |
| Draws | 879 | +5.9% (t +1.12) | 1.145 | 1.073 | 1.013 |
| Away wins | 111 | +4.4% (t +0.23) | 1.107 | 0.915 | 0.965 |
| `I2` draws | 751 | +7.2% (t +1.28) | 1.150 | 1.088 | 1.017 |
| `I2` draws in 2018 and 2019 | 590 | +6.7% (t +1.04) | 1.154 | 1.088 | 1.024 |
| All but the `I2` draws | 350 | +4.2% (t +0.45) | 1.095 | 0.971 | 0.966 |
| Booksum below 1 | 226 | +20.8% (t +1.65) | 1.071 | 1.071 | 0.919 |
| Booksum 1 or more | 875 | +2.5% (t +0.49) | 1.148 | 1.040 | 1.022 |
| All | 1,101 | +6.3% (t +1.29) | 1.132 | 1.047 | 1.001 |

- **The filter did what it was for.** The rule bet on 10% of the dates in place of 88%, and on 1,101 outcomes in place of 39,697. The drawdown fell from 99.9% to 35%, and the return per unit staked changed sign.
- **But one cell holds most of the bets.** 751 of the 1,101 are draws in Serie B (`I2`), and 590 of those are in 2018 and 2019. The draw ratio of Serie B was high for long enough to clear its noise, and it stayed high after the bet (1.088). This is one bias in one division, not a pattern across divisions. In `F2`, the 111 bets lost 22% a unit staked, with a ratio after the bet of 0.773.
- **The rest of the return comes from stale best prices.** On the 226 bets where the best prices summed below 1, the return was +20.8%. A booksum below 1 means that one bookmaker's price was out of line, and the filter then lets a ratio near 1 through. On the 875 bets with a booksum of 1 or more, the return was +2.5% (t +0.49). The mean closing line value is negative, so the prices moved against the bets on average.
- **The mechanism is not refuted on its own test, but it is not shown.** The ratio of the bet outcomes after the bet (1.047) is above their mean booksum (1.001). For home and away wins, it fell back to 0.998 and 0.915, as in the unit that it revises. Only the draws kept a ratio above the booksum, and most of them are in one division in two seasons.

The thesis did not hold. The deflated Sharpe ratio is below 0.95, StepM does not reject, and the mean closing line value is negative. The return per unit staked is above zero, but its t-statistic is 1.29, and one division's draws and the stale prices give most of it.

## What it did without

- **Executable prices.** The best of up to 14 bookmakers' quotes assumes an account at each one and no stake limits. A fifth of the bets, and most of their return, had a booksum below 1, which a real account rarely fills at size.
- **More divisions.** One division's draws hold two thirds of the bets. More second divisions would show whether a draw bias that clears its noise comes often enough to bet.
- **A cause for a change.** As before, the rule sees a change only in the results. The spec's `wanted` keeps the attendance data.

## Literature issues opened

None. The thesis cites no new source: Fischer and Haucap (2022) has #1476, and Deutscher, Winkelmann and Ötting (2020) has #1565.
