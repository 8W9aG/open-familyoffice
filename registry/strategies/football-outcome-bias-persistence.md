# Back the outcome that a division's odds have underrated for two years

Draw `draw-1208204847`: an explore draw for a quarterly strategy in the sports betting market. This thesis was written before any test.

## In brief

- **Claim:** A division's odds follow a slow change in its rates of home wins, draws and away wins late, so an outcome underrated for two years is still too long.
- **Rule:** Each quarter, find the outcomes that beat their margin-free odds over 730 days, and bet 1% on each whose ratio is above the match's booksum, at the best price.
- **Result:** Sharpe -0.30 and -25.8% a year, against bills' +1.7% a year, from 2001 to 2026, with a drawdown of 99.9%; rejected.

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

## The result

The test: `scripts/backtest.py football-outcome-bias-persistence`, on `D1`, `D2`, `F2`, `I2` and `SP2`, from October 2001 to May 2026. It is the only trial, and no parameter was changed after it.

**Verdict label: rejected.** It failed the deflated Sharpe ratio (0.067 over 1 trial), StepM, the excess over bills, the closing line value, and the log and Brier scores against the closing odds. It passed the position check.

| Measure | Value |
| --- | --- |
| Bets | 39,697 |
| Return per unit staked | −1.02% (t = −1.35) |
| Random bets; the favourite | −8.80%; −6.47% |
| Mean closing line value | −1.59% (37.6% of 28,928 bets beat it) |
| Bankroll, a year | −25.8% |
| Bills (`DTB3`), a year | +1.7% |
| Bankroll Sharpe ratio | −0.30 |
| Max drawdown | −99.9% |
| Mean gross exposure | 8.31% |
| Log score | 1.0338, against closing 1.0302 (DM `z = +6.08`) |
| Brier score | 0.6217, against closing 0.6193 (DM `z = +6.20`) |

The splits below are from a replay of the same rule on the same matches, which gives the harness's 39,697 bets and −1.02%. "Ratio before" is the mean ratio that the rule bet on. "Ratio after" is the same ratio measured on the bets themselves. The t-statistics treat the bets as independent, and I looked at these splits after the test, so none is a rule to bet.

| Split | Bets | Return per unit staked | Ratio before | Ratio after |
| --- | --- | --- | --- | --- |
| Home wins | 13,424 | −2.5% (t −2.44) | 1.049 | 0.998 |
| Draws | 18,955 | +0.8% (t +0.65) | 1.074 | 1.036 |
| Away wins | 7,318 | −2.9% (t −1.37) | 1.063 | 0.994 |
| `D1` | 8,320 | −1.1% (t −0.61) | 1.059 | 1.011 |
| `D2` | 6,182 | −2.4% (t −1.25) | 1.064 | 0.999 |
| `F2` | 7,021 | −0.6% (t −0.36) | 1.067 | 1.018 |
| `I2` | 7,890 | +1.1% (t +0.66) | 1.071 | 1.033 |
| `SP2` | 10,284 | −2.1% (t −1.50) | 1.059 | 1.006 |
| All | 39,697 | −1.0% (t −1.35) | 1.064 | 1.013 |

- **Most of the bias that the rule saw was luck in the window.** The bet outcomes had come 6.4% more often than their odds said. After the bet, they came 1.3% more often. The mean booksum of the bets was 1.025, so 1.3% did not pay the margin.
- **For home and away wins, nothing stayed.** Their ratios after the bet are 0.998 and 0.994. So the odds did not follow a slow change in home advantage late, or not by enough for this rule to see.
- **About half of the draw's ratio stayed, at 1.036.** But this is not evidence that a change persists. From one fit to the next, the correlation of a division's draw ratio with the ratio of the next period is only +0.07 over 443 periods (+0.03 for home wins, +0.09 for away wins). A draw that is always a little underrated once the margin is removed in proportion gives the same numbers. That is a fixed bias of the draw's price, or of the method that removes the margin.
- **It bet far more often than I expected.** I expected some quarters with bets and then none. It was in the market on 88% of the dates, because the best price's margin was often thinner than the noise in a two-year ratio. A point estimate with no allowance for its error is a weak filter.
- **The stakes made a small loss per bet a ruin.** The return per unit staked was −1.0%, but a date had 8.3 bets on average, each of 1% of the bankroll, and their variance also costs compound growth. So the bankroll lost 25.8% a year.
- **It beat random bets, by 7.8 points.** Those are at average odds with a margin of 7.9%, and this rule takes the best price with a margin of about 2.5%. So most of that gap is the price, not the choice of the outcome.

The thesis did not hold. The return per unit staked and the closing line value are negative, the deflated Sharpe ratio is below 0.95, and StepM does not reject. The test of the mechanism agrees: the ratios of the home and away wins fell back to 1.

## What it did without

- **Executable prices.** The best of up to 14 bookmakers' quotes assumes an account at each one and no stake limits. Even so, the rule lost.
- **The top divisions of France, and a longer record of closing odds.** `F1` isn't registered. The closing line value covers 28,928 of the 39,697 bets.
- **A cause for a change.** The rule sees a change in home advantage only in the results. Data on its causes, such as attendance, could show it sooner. The spec's `wanted` has this.

## Literature issues opened

None. Fischer and Haucap (2022) has #1476, and Deutscher, Winkelmann and Ötting (2020) has #1565.
