# Football favourite–longshot calibration in Italy, Spain and Greece, margin-free on a rolling window

Draw `draw-1223003631`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-rolling`. I wrote this thesis before any test. It is the eleventh trial in that unit's family (`family: football-flb-calibration`).

## In brief

- **Claim:** A margin-free favourite–longshot curve on each league's last 2,000 matches tracks moving bias in Italy, Spain and Greece and earns above zero.
- **Rule:** Bet 1% on a home or away team when its league's rolling margin-free curve puts the 95% lower edge above `1 / best odds`.
- **Result:** Sharpe +0.27 and +4.0% a year, against bills' +1.7% a year, from 2003 to 2026, with a drawdown of 27%; rejected.

## What failed before

The family contains ten trials, all rejected. Two of them test separate fixes to `football-flb-calibration-southern-europe` on Serie A (`I1`), La Liga (`SP1`) and the Greek Super League (`G1`). Neither fixes both flaws at once.

- `football-flb-calibration-rolling` fitted each league's Angelini–De Angelis curve on its last 2,000 matches, using raw implied probabilities `p = 1 / best odds`. The rolling window tracked the moving bias: Greece stopped betting after 2017 and Spain started in November 2024. Yet raw `p` kept each match's bookmaker margin inside the intercept. As the files added bookmakers and margins shrank, the intercept mixed margin changes with the bias. Italy lost 5.6% over 145 bets, post-2017 bets returned −0.0%, and the unit placed only 325 bets.
- `football-flb-calibration-margin-free` removed each match's best-price margin before the fit (`q = p / S`), so the curve measured the bias alone. It placed 4,838 bets and met the 1% exposure gate. Yet it fitted on every earlier match back to 2003. That all-history fit kept betting on Greece's pre-2017 bias and Spain's flat pre-2017 history, leaving a +0.84% return per unit staked and a −34.5% drawdown.

This trial combines both ideas with no new parameters. It removes each match's best-price margin before the fit, and it fits each league's curve on its last 2,000 matches.

## The claim

In Italy, Spain and Greece, a margin-free Angelini–De Angelis curve on each league's last 2,000 matches tracks moving bias without absorbing margin shifts. Home and away bets at the best individual bookmaker's price where the 95% lower edge exceeds `1 / best odds` earn above zero per unit staked. They also beat `football-flb-calibration-rolling`'s −0.0% after 2017.

## The mechanism

Bookmakers set wider margins on longshots to guard against insiders and to profit from longshot bettors (Shin 1991, 1993). Removing each match's overround proportionally (`q = p / S`) leaves the favourite–longshot distortion in `y − q` while stripping out changes in bookmaker count and average margin.

The strength of that distortion still shifts over time as league competitiveness and bettor mixes change. A 2,000-match rolling window drops stale regimes from five to seven seasons earlier. A league then stops betting when its bias flattens and starts when a bias appears. A bet pays when the recent bias exceeds the match's own best-price margin. The losers are bettors who back longshots in these leagues.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. `docs/literature/football-betting-efficiency.md` reviews it. Its data end in February 2017 (sample end 2017), and the journal published it in 2019.
- Shin, H. S. (1991, 1993). `docs/literature/shin-betting-odds.md` reviews both papers.
- `football-flb-calibration-rolling` and `football-flb-calibration-margin-free` (this registry): the rolling window, the margin-free transformation, and the diagnostics of their failures.

**Hindsight.** This trial is not blind. Earlier family trials read the same matches in `I1`, `SP1` and `G1` through May 2026. I also read section 4 of `docs/tickers/I1.md` and `docs/tickers/SP1.md` (`data_through: 2026-05-24`), which report flat-bet calibration buckets at Pinnacle's close. The rule and every parameter come from the two earlier family trials, not from those reports. The deflated Sharpe ratio counts this as the family's eleventh trial.

## What the dependency graph says

Nothing. `registry/graphs/all.json` has no edge into or out of `I1`, `SP1` or `G1` (`docs/tickers/I1.md` and `docs/tickers/SP1.md`, section 4). The graph reads daily bar series, and football match tables are not daily bars. The rule uses no graph edge, so the graph neither agrees nor disagrees with this thesis.

## The exact rule

- Tickers: `I1`, `SP1`, `G1` (`football-data`).
- Price: for each match, the best pre-match odds on the home team, the draw and the away team among the 14 individual bookmakers in `football-data` (`B365`, `1XB`, `BS`, `BW`, `GB`, `IW`, `LB`, `PS`, `SB`, `SJ`, `SO`, `SY`, `VC`, `WH`). Implied probabilities are `p = 1 / best odds`.
- Margin removal: `S = p_home + p_draw + p_away` across the three best prices, and `q = p / S` for the home and away sides.
- Fit: for each league separately, weighted least squares of `y − q` on `q` with weights `q(1 − q)` and match-clustered standard errors. The fit uses home and away outcomes from the league's last 2,000 completed matches with prices (`window_matches: 2000`), and omits draws.
- Refit: every 90 calendar days (`refit_days: 90`). A league bets only once it has at least 1,000 matches (`min_matches: 1000`). Between 1,000 and 2,000 matches, the window holds all available matches of that league.
- Bet: one unit, 1% of the bankroll, on the home or away team at its best price when `q + α + βq − 1.96 · SE(α + βq) > p` (`z_score: 1.96`). The rule omits draws.
- Forecast for the scoring checks: `q + α + βq` for home and away, the remainder for the draw, floored at `1e-4` and scaled to sum to 1.
- Benchmark: `cash` (`DTB3`).
- Parameters: `min_matches: 1000`, `refit_days: 90`, `z_score: 1.96`, `unit_stake: 0.01`, `window_matches: 2000`. Every parameter matches `football-flb-calibration-rolling` unchanged.

## The result expected, and what refutes it

Expected: removing the margin raises bet count well above `football-flb-calibration-rolling`'s 325, while the 2,000-match window trims `football-flb-calibration-margin-free`'s 4,838 bets and reduces drawdown. Greece should bet less after 2017 as its slope flattens, and Spain should shift bets to after 2020. My prior that the net edge clears all gates is weak. Earlier margin-free trials still took stale best-price quotes (booksum below 1) and lost to or tied the closing line. A 2,000-match window also widens standard errors relative to an all-history fit.

Refuted if the return per unit staked is at or below zero, or if the deflated Sharpe ratio over 11 trials is below 0.95. Also refuted if StepM fails to reject against `cash`, or if the mean closing line value is negative. A post-2017 return per unit staked at or below `football-flb-calibration-rolling`'s −0.0% also refutes it.

## The result

The test: `scripts/backtest.py football-flb-calibration-rolling-margin-free --family`, on `I1`, `SP1` and `G1` (`football-data`), using `football_flb_calibration_rolling_margin_free`. The module reuses `State` and `forecast` from `football_flb_calibration_margin_free` and `refit` from `football_flb_calibration_rolling`. The unit forecast 13,985 matches with closing prices, from March 2003 to May 2026. The run refreshed all ten earlier family records to count 11 trials, and none changed verdict.

**Verdict label: rejected.** The unit placed 2,641 bets, earning +2.34% per unit staked and beating the price-matched random-bet null (−6.32%, p = 0.001). It passed the closing line value check (+0.58%, 55.1% beat close), excess after costs and tax (monthly Sharpe gap +0.0871, p = 0.0816), and `after the source`. It failed the deflated Sharpe ratio (0.207 over 11 trials against 0.95), StepM, and pool candidate (in-market PSR 0.911 against 0.95). Both log and Brier scores also trailed Shin's closing odds.

| Measure | Value | `rolling` (raw `p`) | `margin-free` (all matches) |
| --- | --- | --- | --- |
| Bets | 2,641 | 325 | 4,838 |
| Return per unit staked | +2.34% | +3.21% | +0.84% |
| Random null, favourite | −6.32%, −3.30% | −0.77%, −3.30% | −7.80%, −2.48% |
| Mean closing line value | +0.58% (55.1% of 2,036) | −0.88% (41.8%) | −0.05% (49.8%) |
| Bankroll, a year | +4.0% | +2.2% | +2.8% |
| Bills (`DTB3`), a year | +1.7% | +1.7% | +1.7% |
| Bankroll Sharpe ratio | +0.27 | +0.23 | +0.15 |
| Max drawdown | −27.0% | −9.8% | −34.5% |
| Mean gross exposure | 0.83% | 0.10% | 1.52% |
| Deflated Sharpe ratio (11 trials) | 0.207 | 0.136 | 0.073 |
| Log score (closing 0.9460) | 0.9510 (DM `z = +5.17`) | 0.9512 | 0.9508 |
| Brier score (closing 0.5610) | 0.5640 (DM `z = +6.00`) | 0.5642 | 0.5641 |
| Sharpe before and after 2017 | +0.31 and +1.41 | +1.39 and +0.86 | +0.23 and +0.43 |

A replay outside the harness matched all 2,641 bets and the +2.34% return (SE 1.66%, t = +1.41). These post-test splits describe the bets and do not define new rules.

| Split | Bets | To 2017 | After 2017 | All |
| --- | --- | --- | --- | --- |
| `I1` | 928 | +2.23% (780, t +0.72) | +4.11% (148, t +0.68) | +2.53% (t +0.91) |
| `SP1` | 916 | +0.64% (827, t +0.19) | +7.08% (89, t +0.98) | +1.27% (t +0.41) |
| `G1` | 797 | +1.46% (755, t +0.53) | +37.33% (42, t +4.56) | +3.35% (t +1.26) |
| All | 2,641 | +1.43% (2,362, t +0.80) | +10.06% (279, t +2.40) | +2.34% (t +1.41) |

- **Combining both fixes improved on each parent trial.** Bet volume landed between `rolling` (325) and `margin-free` (4,838), and drawdown fell from −34.5% to −27.0%. Bankroll return rose to +4.0% a year, and closing line value turned positive (+0.58%).
- **Post-2017 performance beat `rolling`, but on a small sample.** After 2017, the 279 bets returned +10.06% per unit staked (t = +2.40), beating `rolling`'s −0.0%. Greece dropped from 755 bets before 2017 to 42 after, and all three leagues earned above zero. Yet 89% of all bets still fell before 2018.
- **Stale best-price quotes still drive much of the return.** Among the 2,641 bets, 643 had a best-price booksum below 1.00 and returned +5.98% (t = +1.57). The 1,619 bets with booksum between 1.00 and 1.02 returned +0.63% (t = +0.29), while 379 bets at 1.02 or more returned +3.49% (t = +1.08).
- **The thesis failed its own statistical gates.** The full-sample ROI t-statistic is +1.41, and neither DSR (0.207 over 11 trials) nor StepM passed. Forecast log and Brier scores still trailed Shin's closing probabilities by 0.0050 and 0.0031.

The thesis held directionally against both parent trials, yet failed its formal refutation clauses. Across eleven trials, favourite–longshot calibration in `I1`, `SP1` and `G1` still lacks the statistical strength to clear multiple-testing gates.

## What it did without

- **Executable exchange prices.** Taking the best quote across 14 bookmakers assumes accounts at every bookmaker and no stake limits. Nearly a quarter of bets (643 of 2,641) had a booksum below 1.00, which likely reflects stale quotes. The `exchange-executable-odds` entry in `wanted` addresses this gap.
- **Alternative window lengths.** I kept `window_matches: 2000` unchanged from `football-flb-calibration-rolling` to avoid tuning a new parameter.

## Literature issues opened

None. The thesis cites Angelini and De Angelis (2019) and Shin (1991, 1993), which `docs/literature/football-betting-efficiency.md` and `docs/literature/shin-betting-odds.md` already review.
