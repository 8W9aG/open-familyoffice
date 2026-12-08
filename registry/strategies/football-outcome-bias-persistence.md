# Back the outcome that a division's odds have underrated for two years

Draw `draw-1208204847`: an explore draw for a quarterly strategy in the sports betting market. This thesis was written before any test.

## The claim

The share of home wins, draws and away wins in a division drifts over the years, and the odds follow it late. So an outcome that came more often than its odds said over the last two years, by more than the margin of today's best prices, still returns more than its cost in the next quarter.

## The mechanism

A bookmaker sets a match's price from the strength of the two teams and from the division's usual home advantage and draw rate. The teams' strength has fresh evidence each week. The division's rates don't: one season of 306 to 462 matches measures a rate of 45% to within about 2.5 points. So a careful bookmaker changes them slowly, and a real change stays in the prices for some time. The losers are bookmakers that keep an old rate, and bettors who back the home team by habit.

There is a strong reason to doubt it. The same noise that slows the bookmaker also fills this rule's own estimate. With about 700 matches in two years, the ratio for the home team has a standard error of about 4%, and the best price's margin is of the same size. So some of the bets will come from luck in the window.

## The sources

The rule is this unit's own, so the spec gives no `source` and no split date. Two papers led to it. I read only their abstracts:

- Fischer, K. and Haucap, J. (2022). Home advantage in professional soccer and betting market efficiency: The role of spectator crowds. *Kyklos* 75(2), 294–316. On 6,120 German matches from 2011/12 to 2020/21: "In the short-run, betting odds do not properly reflect the effect of ghost games regarding changes in the home advantage but they suitably account for it in the long-run." It also says that "league heterogeneity is efficiently captured in the odds", which is evidence against this claim. Its review is open as #1476.
- Deutscher, C., Winkelmann, D. and Ötting, M. (2020). Bookmakers' mispricing of the disappeared home advantage in the German Bundesliga after the COVID-19 break. arXiv 2008.05417. It says that bookmakers "had problems to adjust the betting odds". Its review is open as #1565.

Both study one sudden change. This unit asks if the same delay holds for slow changes, in any direction and for the draw too.

How it differs from the units here: `football-ghost-games-away` bets one outcome in one known period. The `football-flb-calibration` family fits the error against the price, and reads home and away teams together. This rule fits the error against the outcome (home, draw or away), and reads no price band.

## The exact rule

- Tickers: `D1`, `D2`, `F2`, `I2`, `SP2` (`football-data`). They are the five tickers that the draw suggested.
- Price: the best pre-match odds on the home team, the draw and the away team among the individual bookmakers in football-data's files (`B365`, `1XB`, `BS`, `BW`, `GB`, `IW`, `LB`, `PS`, `SB`, `SJ`, `SO`, `SY`, `VC`, `WH`).
- Margin removed: S is the sum of 1 / best odds over the three outcomes, and q = (1 / best odds) / S.
- Ratio: for each division and each outcome, the number of times that the outcome came, divided by the sum of its q, over the division's matches of the last 730 days (`window_days: 730`). A ratio above 1 says that the odds underrated the outcome.
- Refit: each division's three ratios are measured again every 90 days (`refit_days: 90`) and held between. A division bets only when its window has at least 500 matches with prices (`min_matches: 500`).
- Bet: one unit, 1% of the bankroll (`unit_stake: 0.01`), on each outcome whose ratio is above the match's S, at its best price. This is the same as ratio × q × odds > 1, so the expected return at the ratio is above zero.
- Forecast for the scoring checks: ratio × q for each outcome, scaled to sum to 1.
- Benchmark: `cash` (`DTB3`).

I chose the parameters before any run. Two years is the shortest window that holds 500 matches of an 18-team division, and 90 days is the draw's horizon. None will be tuned.

## The result expected, and what refutes it

Expected: bets on one outcome of one division for some quarters, then none. The return per unit staked should beat random bets. My prior that it is above zero is weak, because every football unit before this one was rejected.

Refuted if the return per unit staked is at or below zero, if the deflated Sharpe ratio is below 0.95, if StepM doesn't reject against `cash`, or if the mean closing line value is negative. The mechanism itself is refuted if the ratio of the outcomes that it bets falls back to 1 in the next quarter.
