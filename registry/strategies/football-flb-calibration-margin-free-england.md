# Football favourite–longshot calibration in England, with the margin removed

Draw `draw-1208200016`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-by-division`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## In brief

- **Claim:** With each match's margin removed before the fit, the favourite–longshot curve of each English division finds best prices that earn more than zero.
- **Rule:** Bet 1% on a home or away team when the 95% lower edge of its margin-free curve is above 1 / best odds.
- **Result:** Sharpe +0.26 and +3.2% a year, against bills' +1.7% a year, from 2002 to 2026, with a drawdown of 32%; rejected.

## What failed before

`football-flb-calibration-by-division` fitted one efficiency curve for each of `E0`, `E1`, `E2` and `E3`, on p = 1 / best odds. It placed no bets from 2002 to 2026. Its write-up found that before 2019 the best of a few bookmakers kept a margin of several points. The fit used every earlier match. So the curve's intercept held the average margin of all the earlier years, and a match in 2024 was judged with the margin of 2005. A thin best-price margin on the day could not bring a bet, because the rule never looked at it.

`football-flb-calibration-margin-free` corrected this defect for Italy, Spain and Greece. It removes each match's margin before the fit, and compares the curve with the match's own price at the bet. It was rejected there, but it bet 4,838 times against 730. The English divisions have not been tested with the correction. This trial takes that rule with no change, and applies it to the four English divisions.

Two things are known before this test, and they are hindsight. The by-division write-up shows each English curve on all its matches, on p: the slope is small and positive in `E0` and `E2`, and negative in `E1` and `E3`. It also shows that every band of implied probability lost money at the best price over all the years. I have not seen the margin-free curves for England.

## The claim

When each match's best-price margin is removed before the fit, the favourite–longshot curve of each English division measures the bias only. A bet that this curve says pays at the match's own best price earns more than zero per unit staked.

## The mechanism

Bookmakers set wider margins on longshots, to guard against insiders and to profit from bettors who like longshots (Shin 1991, 1993). So a favourite's margin-free probability is too low. That error is a function of the fair probability. The margin is a different thing: it depends on how many bookmakers compete for the best price, and that number grew over the files. When the margin of the day is thinner than the bias, the favourite's best price pays more than its chance of winning. The losers are bettors who back longshots, and bookmakers that keep the highest price on a favourite to win customers.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its data end in February 2017 (sample end 2017); it was published in 2019. It did not find a profitable bias in England, so it is a reason to doubt this claim.
- Shin, H. S. (1991, 1993), reviewed in `docs/literature/shin-betting-odds.md`.
- `football-flb-calibration-by-division` (this registry): the divisions. `football-flb-calibration-margin-free` (this registry): the rule.

## The exact rule

- Tickers: `E0`, `E1`, `E2`, `E3` (`football-data`).
- Price: for each match, the best pre-match odds on the home team, the draw and the away team among the individual bookmakers in football-data's files (`B365`, `1XB`, `BS`, `BW`, `GB`, `IW`, `LB`, `PS`, `SB`, `SJ`, `SO`, `SY`, `VC`, `WH`). The implied probabilities are p = 1 / best odds.
- Margin removed: the booksum S = p_home + p_draw + p_away of the three best prices. The margin-free probability of a side is q = p / S.
- Fit: for each division on its own, the weighted least-squares regression of y − q on q, with weights q(1 − q), over the home and away outcomes of every completed earlier match of that division. Draws are not in the fit. The standard errors are clustered by match.
- Refit: every 90 calendar days (`refit_days: 90`). A division bets only when its fit has at least 1,000 matches (`min_matches: 1000`).
- Bet: one unit, 1% of the bankroll, on the home or the away team at its best price, when q + α + βq − 1.96 · SE(α + βq) > p for that side (`z_score: 1.96`). Draws are not bet.
- Forecast for the scoring checks: q + α + βq for the home and the away team, the draw takes the remainder, and the three are scaled to sum to 1.
- Benchmark: `cash` (`DTB3`).
- Parameters: `min_matches: 1000`, `refit_days: 90`, `z_score: 1.96`, `unit_stake: 0.01`. All are the earlier trials'. None is tuned.

## The result expected, and what refutes it

Expected: the unit places bets, unlike the two earlier English trials. Most come after about 2012, when more bookmakers make the best-price margin thin, and most are on favourites in `E0` and `E2`. My prior that they earn more than zero is weak. England's slopes on p are smaller than Italy's and Greece's, and the same rule earned only +0.84% per unit staked there (t = +0.72). A booksum near or below 1 is often a stale quote, which this rule will bet.

Refuted if the return per unit staked is at or below zero, if the deflated Sharpe ratio is below 0.95, if StepM doesn't reject against `cash`, if the closing line value is negative, or if the return after 2017 is at or below zero. No bets, or too few to meet the 1% exposure gate, also refutes it.

## The result

The test: `scripts/backtest.py football-flb-calibration-margin-free-england --family`, on `E0`, `E1`, `E2` and `E3` (`football-data`). Its module gives the unit's id the `step` of `football_flb_calibration_margin_free`, with no change. The unit forecast 28,229 matches with closing prices, from March 2002 to May 2026. The run also refreshed the records of the family's five earlier trials, so each record counts six trials. Their verdicts didn't change.

**Verdict label: rejected.** It placed 1,438 bets, where the two earlier English trials placed none. It failed the deflated Sharpe ratio (0.176 over 6 trials), StepM, the position check (0.32% mean gross exposure, against a least of 1%), and the log and Brier scores against Shin's closing odds. It passed the closing line value, the first trial of the family with bets to do so.

| Measure | Value | `football-flb-calibration-by-division` |
| --- | --- | --- |
| Bets | 1,438 | 0 |
| Return per unit staked | +2.67% | — |
| Random bets; the favourite | −7.89%; −5.68% | the same |
| Mean closing line value | +1.49% (62.4% of 1,023 bets beat it) | — |
| Bankroll, a year | +3.2% | +1.7% |
| Bills (`DTB3`), a year | +1.7% | +1.7% |
| Bankroll Sharpe ratio | +0.26 | undefined |
| Max drawdown | −32.4% | 0.0% |
| Mean gross exposure | 0.32% | 0.00% |
| Log score | 1.0251, against closing 1.0220 (DM `z = +7.47`) | 1.0266 |
| Brier score | 0.6150, against closing 0.6129 (DM `z = +7.24`) | 0.6158 |
| Sharpe ratio to 2017 and after it | +0.45 and +0.85 (bills +2.50 and +3.84) | the same as bills |

The return per unit staked by division, from a replay of the same rule on the same matches, with the t-statistic of the mean. The replay gives the harness's 1,438 bets and +2.67%. The split is the harness's, at the end of 2017.

| Division | Bets | Odds | To 2017 | After 2017 | All |
| --- | --- | --- | --- | --- | --- |
| `E0` | 1,385 | 1.07 to 3.20 | +2.2% (t +0.96) | +5.7% (t +1.20) | +2.8% (t +1.35) |
| `E1` | 13 | 2.10 to 3.82 | +28.8% (4 bets) | −35.0% (9 bets) | −15.4% (t −0.42) |
| `E2` | 24 | 1.43 to 3.50 | +14.3% (18 bets) | +44.8% (6 bets) | +22.0% (t +0.91) |
| `E3` | 16 | 2.05 to 5.80 | +4.0% (10 bets) | −60.8% (6 bets) | −20.3% (t −0.66) |
| All | 1,438 | 1.07 to 5.80 | +2.5% (t +1.08) | +3.6% (t +0.74) | +2.7% (t +1.29) |

- **The margin was why the earlier English trial never bet.** The divisions, prices and refits are the same. With the margin removed before the fit, and the match's own price used at the bet, the rule found 1,438 bets.
- **It is a Premier League rule.** `E0` placed 96% of the bets. I expected `E2` to bet too. Its slope is as steep as `E0`'s, but it placed only 24 bets. The three lower divisions together placed 53 bets, too few to say anything.
- **The bias is in `E0` and `E2` only.** On all its matches, the margin-free slope is +0.048 in `E0` (t = +2.44), +0.061 in `E2` (t = +2.33), +0.008 in `E1` (t = +0.32) and −0.020 in `E3` (t = −0.68). These fits use all the data, so they aren't a test.
- **The return came with thin booksums.** The 526 bets with a booksum below 1 returned +6.4% (t = +1.61). The 775 bets from 1 to 1.02 returned +1.9% (t = +0.74), and the 137 bets at 1.02 or more returned −7.2% (t = −1.31). A booksum below 1 is likely a stale quote at one bookmaker. Interwetten (`IW`) alone gave the best price for 589 of the bets. I looked at these splits after the test, so they are not a rule to bet.
- **The bets stopped after 2019.** The rule placed 80 to 179 bets a year from 2008 to 2018, 66 in 2019, and 4 to 18 a year from 2020 to 2025. So the 255 bets after 2017 are mostly from 2018 and 2019, and the rule now holds almost only bills.
- **The closing line value is positive, and it agrees with stale quotes.** The bets had better prices than the closing odds by 1.49% on average. A quote that is slow to move has this property. It doesn't show that a bettor could take the price.
- **After the source.** The return per unit staked was +2.5% to 2017 and +3.6% after it. The mean excess over bills stayed positive, at +0.011% and +0.006% a period. The edge didn't reverse after the source's date, but neither part is distinct from zero.

The thesis held in part. The margin-free curve does find bets in England, and they returned more than zero and beat the closing line. But the return (t = +1.29) is not distinct from zero, and the deflated Sharpe ratio, StepM and the exposure gate each meet the thesis's refutation clause. So the claim is refuted on its own terms.

With six trials, all rejected, the family shows a small favourite–longshot bias in the Premier League as in Italy and Greece. At the best individual bookmaker's price, it is too small to separate from luck.

## What it did without

- **Executable prices.** The best of up to 14 bookmakers' quotes assumes accounts at each of them and no stake limits. Most of the return came from prices with a booksum below 1, which a bookmaker would correct or refuse. The `exchange-executable-odds` entry in `wanted` covers this.
- **The time of each quote.** The files give one pre-match price for each bookmaker, with no time. So the best price can join quotes from different hours, and the booksum can be below 1 when no bettor saw it so.

## Literature issues opened

None. The thesis cites only Angelini and De Angelis (2019) and Shin (1991, 1993), which `docs/literature/football-betting-efficiency.md` and `docs/literature/shin-betting-odds.md` already review.
