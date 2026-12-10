# Back the outcome that a division's odds have underrated for two years, only when the bias is clear of its noise

Draw `draw-1210033932`: a revise draw for a quarterly strategy in the sports betting market. It revises `football-outcome-bias-persistence`, as a new trial in its family. This thesis was written before any test.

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
