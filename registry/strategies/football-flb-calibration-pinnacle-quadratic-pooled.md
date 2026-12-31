# Quadratic football favourite–longshot calibration over twelve divisions, at Pinnacle's price only

Draw `draw-1231001341`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-pinnacle-england`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## In brief

- **Claim:** One quadratic favourite–longshot curve over twelve European divisions finds strong favourites whose Pinnacle price earns more than zero.
- **Rule:** Each quarter, refit the curve on Pinnacle's margin-free prices and bet 1% on a home or away team when its 95% lower edge is above 1 / Pinnacle's odds.
- **Result:** Sharpe −0.06 and +1.6% a year, against bills' +1.8% a year, from 2012 to 2026, with a drawdown of 11%; rejected.

## What failed before

`football-flb-calibration-pinnacle-england` fitted one straight favourite–longshot curve for each English division on Pinnacle's margin-free probabilities, and bet at Pinnacle's price. It placed no bets from 2014 to 2026. Its write-up gives the cause: Pinnacle's median booksum was 1.030, and the curves were too flat to pay for that margin. The curve's centre came above 1 / Pinnacle's odds only once, by 0.12 points.

Two choices in that unit could hide a bias that is there:

- **The divisions.** Angelini and De Angelis (2019) found no profitable bias in England. The family's own English curves are flat too.
- **The straight line.** `football-flb-calibration-quadratic-pooled` fitted one quadratic curve over twelve divisions at the best price of up to 14 bookmakers. The curve bent (t = +3.85), and its edge over the margin-free probability was +3.7 points at a probability of 0.8. Pinnacle's margin at that probability is about 2.4 points (0.8 × 0.03). A straight line fitted on one division can't show such a bend.

But that pooled unit bet at the best price, and 64% of its profit came from booksums below 1, which are likely stale quotes. So the family doesn't know if the bend is in the price of a sharp bookmaker, or only in the best of many quotes. This trial tests that. It keeps Pinnacle as the only price, from the unit that it revises, and takes the pooled quadratic curve.

## The claim

One quadratic favourite–longshot curve, fitted on Pinnacle's margin-free probabilities over twelve European divisions, finds strong favourites whose Pinnacle price earns more than zero per unit staked.

## The mechanism

Bookmakers put more of their margin on longshots, to guard against bettors with inside information (Shin 1991, 1993), and casual bettors accept that for a large payout. Dividing by the booksum spreads the margin evenly, so a favourite's margin-free probability is too low, and the error grows faster than a straight line near 1. If the error is larger than Pinnacle's margin at that probability, the favourite's price pays more than its chance. The losers would be the bettors who back longshots at Pinnacle, whose losses pay for the favourites' better price.

There is a strong reason for doubt. An uneven margin needs only to make favourites lose less than longshots. For a favourite to earn money, the bookmaker must price it at a loss, and a sharp bookmaker has no reason to do that.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its sample ends in February 2017 (`sample_end: 2017`), and it was published in 2019 (`published: 2019`). It names non-linear curves as future work.
- Shin, H. S. (1991, 1993), reviewed in `docs/literature/shin-betting-odds.md`.
- football-data.co.uk's notes, reviewed in `docs/literature/football-data.md`: Pinnacle's pre-match odds are in the files from 2012/13, and they are "systematically out of date" from 23 July 2025.
- Kwak, K. (2026). [Are football betting markets efficient?](https://kvakuz.github.io/football-odds-efficiency/), published on 9 December 2026, on seasons 2012/13 to 2025/26. It is a practitioner's report, not a reviewed paper. On Pinnacle's closing odds in six leagues, it reports a calibration slope of 1.048 (95% interval 1.020 to 1.076) when the margin is removed in proportion. The slope is not distinct from 1 with Shin's method or the power method. It also reports that heavy favourites lose 1.6% per bet at Pinnacle's closing price. The first number agrees with the bias, and the second is evidence against this claim. It isn't the source of the rule.

**Hindsight.** This trial isn't blind. The family's earlier trials read the matches of these twelve divisions to May 2026, and `football-strong-favourites-other-divisions` lost to bills at Pinnacle's price. The deflated Sharpe ratio counts this unit as the family's newest trial.

## What the dependency graph says

The thesis uses no edges. The store keeps football divisions as match tables and not as daily bars, so the graph has no edge that predicts a division's results. The reports `docs/tickers/D1.md`, `docs/tickers/I1.md` and `docs/tickers/SP1.md` (data to May 2026) show favourites near or a little above their price in those three leagues. The rule takes nothing from them.

## The exact rule

- Tickers: `basket: football-divisions` (`E0`, `E1`, `E2`, `E3`, `D1`, `D2`, `I1`, `I2`, `SP1`, `SP2`, `F2`, `G1`, from `football-data`). It is the set that `football-flb-calibration-quadratic-pooled` uses, so between those two units only the price and its years differ.
- Price: Pinnacle's pre-match home, draw and away odds (`PSH`, `PSD`, `PSA`) only. A match without all three isn't in the fit, and it has no forecast and no bet.
- Margin removed: S is the sum of 1 / odds over the three outcomes, and a side's margin-free probability is q = (1 / odds) / S.
- Fit: one weighted least-squares regression of y − q on 1, q and q², with weights q(1 − q), over the home and away outcomes of every completed earlier match of all twelve divisions. Standard errors are clustered by match. Draws are not in the fit.
- Refit: every 90 calendar days (`refit_days: 90`), with at least 1,000 matches (`min_matches: 1000`).
- Bet: one unit, 1% of the bankroll (`unit_stake: 0.01`), on the home or the away team at Pinnacle's price when q + ê(q) − 1.96 · SE(ê(q)) > 1 / odds (`z_score: 1.96`). Draws are not bet. No bet on a match played on or after 23 July 2025, when Pinnacle's odds in the files become stale. A match from that day still gets a forecast.
- Forecast for the scoring checks: q + ê(q) for each team, the remainder for the draw, scaled to sum to 1.
- Benchmark: `cash` (`DTB3`).
- Every parameter is the earlier trials' value. None is tuned.

## The result expected, and what refutes it

Expected: a positive quadratic coefficient that is smaller than the best price's +0.0986, and few bets, all on favourites with a probability of about 0.75 or more. My prior is that the claim fails: the return per unit staked is near zero or below it, or the rule places almost no bets. A failure is still an answer. It would say that the pooled unit's profit came from the best price and not from the bias.

Refuted if any of these holds:

- The return per unit staked is at or below zero, or the rule places no bets.
- The deflated Sharpe ratio is below 0.95, or StepM does not reject against `cash`.
- The mean closing line value is negative.
- The mean excess return after 2017 is at or below zero.
- The bets are too few for the 1% exposure gate.

The curvature part of the claim is refuted on its own if the quadratic coefficient on the full sample is not above zero by 1.96 standard errors.

## The result

The test: `scripts/backtest.py football-flb-calibration-pinnacle-quadratic-pooled`, on the twelve divisions of `football-divisions` (`football-data`). The harness replayed 7 October 2012 to 31 May 2026, and scored 63,624 forecasts against closing prices.

**Verdict label: rejected.** It placed 314 bets, which lost 0.64% per unit staked. It failed the deflated Sharpe ratio, StepM, the excess after costs and tax, the closing line value, both scores against the closing odds, and the pool check.

| Measure | Value | `football-flb-calibration-quadratic-pooled` |
| --- | --- | --- |
| Price | Pinnacle's only, from 2012 | the best of up to 14 bookmakers, from 2000 |
| Bets; return per unit staked | 314; −0.64% | 15,809; +1.54% |
| Random bets at matched prices; the favourite | −1.05% (the rule's p = 0.45); −4.63% | −8.75%; −5.64% |
| Mean closing line value; share that beat the close | −1.03%; 29.9% | +0.42%; 53.0% |
| Bankroll, a year | +1.6% (bills +1.8%) | +9.9% (bills +1.8%) |
| Sharpe; max drawdown | −0.06; 10.7% | +0.50; 34.5% |
| Mean gross exposure | 0.1% | 2.5% |
| DSR | 0.018 over 15 trials | 0.519 over 13 trials |
| Log score against closing | 1.0139 against 1.0104 (DM `z = +9.40`) | 1.0129 against 1.0095 (DM `z = +10.51`) |
| Brier score against closing | 0.6073 against 0.6053 (DM `z = +9.62`) | 0.6068 against 0.6047 (DM `z = +10.67`) |

The two units cover different years, so the columns don't isolate the price alone.

I replayed the same rule on the same matches outside the harness. The replay gives the same 314 bets and the same −0.64%. I made the splits below after the test, so none of them is a rule to bet. The t-statistics treat bets as independent.

| Bets | Number | Return per unit staked |
| --- | --- | --- |
| All | 314 | −0.64% (t −0.27) |
| To 2017 | 296 | −1.06% (t −0.42) |
| After 2017 | 18 | +6.28% (t +0.99) |
| `SP1` | 137 | −5.17% (t −1.39) |
| `D1` | 70 | +3.24% (t +0.71) |
| `E0` | 65 | +2.31% (t +0.42) |
| `I1` | 36 | +3.56% (t +0.50) |
| `G1` and `F2` | 6 | too few to read |

- **The curve bends at Pinnacle too.** On all 62,784 matches with a result and a Pinnacle price that wasn't stale, the quadratic coefficient is +0.0901 (t = +2.59). The best price gave +0.0986. The edge over the margin-free probability is −0.7 points at a probability of 0.2, +0.4 at 0.5, +2.0 at 0.7, +3.1 at 0.8 and +4.4 at 0.9. This fit uses all the data, so it describes the sample and is not a test of the rule. So the bend isn't only an effect of stale quotes at soft bookmakers.
- **The bend only pays Pinnacle's margin back.** Pinnacle's median booksum was 1.030, so the margin on a favourite at 0.8 is about 2.4 points. The bias is near that size, and what is left is near zero. Over every side with a margin-free probability of 0.75 or more, 2,023 sides, a unit at Pinnacle's price returned +0.34% (t = +0.34). At 0.8 or more it returned −0.47% (t = −0.37). A favourite at Pinnacle is close to a fair bet, and not a profitable one.
- **The bets came from the early curves.** 143 of the 314 bets were in 2014, when the curve had less than two and a half seasons of prices. As the sample grew, the curve became flatter and the bets almost stopped: 18 after 2017. The bets were at short odds, with a median of 1.16.
- **The market moved against the bets.** Only 29.9% of them beat the closing price, and the mean closing line value was −1.03%.
- **After the source.** The mean excess over bills was −0.003% a period to 2017 and +0.001% after it. The harness's Sharpe ratio of +4.03 after 2017 is that of a bankroll that held almost only bills, whose own ratio was +4.72. With 18 bets, the check has almost nothing to judge.

**The thesis is refuted.** The part about the curve held: at a sharp bookmaker, the pooled forecast error is convex, and its coefficient is above zero by more than 1.96 standard errors. The part about profit failed on four clauses: the return per unit staked is below zero, the DSR is below 0.95 and StepM doesn't reject, the closing line value is negative, and the mean gross exposure is 0.1%, not 1%. The harness now judges this kind of rule on its number of bets and not on its exposure, so its position check passed. The clause on the return after 2017 held, but on 18 bets.

This agrees with the prior in the thesis. An uneven margin makes favourites cheaper than longshots, but Pinnacle doesn't price them at a loss. It also adds to the write-up of `football-flb-calibration-quadratic-pooled`: that unit's profit needed the best price, because the same curve at a sharp price earns about zero.

The family's fourteen earlier trials were rerun with this one. Ten records now count fifteen trials. The other four units placed no bets, so they have no deflated Sharpe ratio, and their records did not change. No verdict changed: all fourteen were already rejected.

## What it did without

- **Pinnacle's prices before 2012/13.** The files have them only from the summer of 2012, so more than half of the bets rest on curves fitted on less than two and a half seasons.
- **Pinnacle's prices from 23 July 2025.** The files call them "systematically out of date", so the rule bets nothing after that day.
- **Exchange prices.** If a favourite is about fair at Pinnacle, a slightly better price could pay. An exchange's back price, after commission, could be that price. The `exchange-executable-odds` entry in `wanted` covers this.

## Literature issues opened

- Kwak (2026), issue #5068, on how the way of removing the margin changes the calibration of Pinnacle's closing odds.

Angelini and De Angelis (2019), Shin (1991, 1993) and football-data.co.uk's notes are already reviewed in `docs/literature/`.
