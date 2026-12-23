# Quadratic football favourite–longshot calibration, margin-free and pooled over twelve divisions

Draw `draw-1223045527`: a revise draw for a quarterly strategy in the sports betting market, revising `football-flb-calibration-quadratic`. I commit this thesis before any code, spec or test. It is a new trial in the same family (`family: football-flb-calibration`).

## In brief

- **Claim:** With the margin removed, one quadratic curve over twelve European divisions shows that strong favourites are underpriced by more than a straight line allows.
- **Rule:** Each quarter, refit the curve on all past matches and bet 1% on a home or away team when its 95% lower edge is above 1 / best odds.
- **Result:** Sharpe +0.50 and +9.9% a year, against bills' +1.8% a year, from 2000 to 2026, with a drawdown of 35%; rejected.

## What failed before

`football-flb-calibration-quadratic` fitted a quadratic forecast-error curve on `E0` to `E3` at `Max` odds. It placed zero bets. Its write-up shows two causes.

- **The margin hid the curve.** The curve was fitted on p = 1 / best odds, so its level carried the average margin of every earlier season. The highest 95% lower bound on the full sample was −0.0055. When `football-flb-calibration-margin-free-england` removed each match's margin first, the linear rule went from zero bets to 1,438 on the same divisions.
- **The curvature was not identified.** The quadratic coefficient was +0.0512 with a standard error of 0.0470 on 42,484 matches. At p = 0.95 the fitted edge was +0.0135 with a standard error of 0.0143.

This revision addresses both. It removes each match's margin before the fit. It also fits one curve on twelve divisions together, which gives the curvature term more matches.

## The claim

With the margin removed, the pooled forecast error of European football odds is a convex function of the probability. Strong favourites are underpriced by more than a straight line allows. So the 95% lower edge of a quadratic curve finds best prices on strong favourites that earn more than zero.

## The mechanism

Bookmakers shade longshots, because informed bettors win most at long prices (Shin 1991, 1993) and casual bettors like a large payout. Dividing by the booksum spreads the margin evenly, so a real bias against longshots stays in the margin-free error: negative at long prices and positive at short ones. Shin's model puts more of the margin on long prices in a way that is not linear in the probability, so the error can bend. The bias comes from how bookmakers price and not from one league, so a pooled curve can estimate it. Bettors who back longshots lose to this rule. So do bookmakers whose price on a favourite is late.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its sample ends in February 2017 (`sample_end: 2017`), and the journal published it in 2019 (`published: 2019`). Its RESET test rejects linearity in England (p = 0.024), and it names non-linear curves as future work.
- Shin, H. S. (1991, 1993). Reviewed in `docs/literature/shin-betting-odds.md`.
- The family's twelve earlier trials in this registry. Seven of the twelve divisions (`E0` to `E3`, `I1`, `SP1`, `G1`) were in those trials, so their history has been seen. `D1`, `D2`, `I2`, `SP2` and `F2` are new to the family. Other families here have bet on favourites in them, and `football-strong-favourites-other-divisions` lost to bills at Pinnacle's price.

## What the dependency graph says

The thesis uses no edges. The store keeps football divisions as match tables and not as daily bars, so the graph has no edge that predicts a division's match results.

## The exact rule

- Tickers: `basket: football-divisions` (`E0`, `E1`, `E2`, `E3`, `D1`, `D2`, `I1`, `I2`, `SP1`, `SP2`, `F2`, `G1`, from `football-data`). It is the registry's existing set, so I chose no division by its result.
- Price: the best pre-match odds on the home team, the draw and the away team among the individual bookmakers, as in `football-flb-calibration-margin-free`.
- Margin removed: S is the sum of 1 / best odds over the three outcomes, and a side's margin-free probability is q = (1 / odds) / S.
- Fit: one weighted least-squares regression of y − q on 1, q and q², with weights q(1 − q), over the home and away outcomes of every completed earlier match of all twelve divisions. Standard errors are clustered by match. Draws are not in the fit.
- Refit: every 90 calendar days (`refit_days: 90`), with at least 1,000 matches (`min_matches: 1000`).
- Bet: one unit, 1% of the bankroll (`unit_stake: 0.01`), on the home or away team at its best price when q + ê(q) − 1.96 · SE(ê(q)) > 1 / odds (`z_score: 1.96`). Idle money earns `DTB3` (`benchmark: cash`).
- Forecast for the scoring checks: q + ê(q) for each team, the remainder for the draw, scaled to sum to 1.
- Every parameter is the earlier trials' value. None is tuned.

## The result expected, and what refutes it

Expected: a positive quadratic coefficient, and bets on favourites in the years with thin best-price margins, after about 2008. I expect more bets than any earlier trial, so it may meet the 1% exposure gate. My prior that it passes every check is weak. The linear margin-free trials earned +0.84% and +2.67% per unit staked with t-statistics of 0.72 and 1.29, and much of that came from booksums below 1, which are likely stale quotes. This rule will bet those too.

Refuted if any of these holds:

- The return per unit staked is at or below zero.
- The deflated Sharpe ratio is below 0.95, or StepM does not reject against `cash`.
- The mean closing line value is negative.
- The mean excess return after 2017 is at or below zero.
- The bets are too few for the 1% exposure gate.

The curvature part of the claim is refuted on its own if the quadratic coefficient on the full sample is not above zero by 1.96 standard errors.

## The result

The test: `scripts/backtest.py football-flb-calibration-quadratic-pooled`, on the twelve divisions of `football-divisions` (`football-data`). The harness replayed 18 October 2000 to 31 May 2026, and scored 68,028 forecasts against closing prices.

**Verdict label: rejected.** It failed the deflated Sharpe ratio (0.519 over 13 trials, against a level of 0.95) and the log and Brier scores against Shin's closing odds. It passed StepM, the excess after costs, the drawdown cap, the closing line value and the betting benchmarks. It also passed the pool-candidate check.

| Measure | `football-flb-calibration-quadratic-pooled` | `football-flb-calibration-quadratic` |
| --- | --- | --- |
| Bets | 15,809 | 0 |
| Return per unit staked | +1.54% | — |
| Random bets at matched prices; the favourite | −8.75%; −5.64% | −2.72%; −1.43% |
| Mean closing line value | +0.42% (53.0% of 13,017 bets beat it) | — |
| Bankroll, a year | +9.9% | +1.7% |
| Bills (`DTB3`), a year | +1.8% | +1.7% |
| Bankroll Sharpe ratio | +0.50 | undefined |
| Max drawdown | −34.5% | 0.0% |
| Mean gross exposure | 2.5% | 0.00% |
| Log score | 1.0129, against closing 1.0095 (DM `z = +10.51`) | 1.0253, against closing 1.0220 |
| Brier score | 0.6068, against closing 0.6047 (DM `z = +10.67`) | 0.6152, against closing 0.6129 |

The two units cover different divisions, prices and years, so the columns don't isolate one change.

I replayed the same rule on the same matches to split its bets. The replay gives the harness's 15,809 bets and +1.54%. I made these splits after the test, so none of them is a rule to bet. The t-statistics treat bets as independent.

| Bets | Number | Return per unit staked | Mean closing line value |
| --- | --- | --- | --- |
| All | 15,809 | +1.54% (t +2.37) | +0.42% |
| To 2017 | 10,800 | +1.89% (t +2.33) | +0.80% |
| After 2017 | 5,009 | +0.80% (t +0.74) | −0.19% |
| The seven divisions that the family tested before | 11,597 | +1.99% (t +2.74) | +0.21% |
| The five new divisions | 4,212 | +0.33% (t +0.23) | +0.99% |
| Booksum below 1 | 3,598 | +4.32% (t +2.49) | +3.06% |
| Booksum from 1 to 1.02 | 9,808 | +0.92% (t +1.18) | −0.33% |
| Booksum of 1.02 or more | 2,403 | −0.05% (t −0.04) | −1.31% |
| Best price at Interwetten (`IW`) | 4,548 | +4.37% (t +3.58) | +2.06% |
| Best price at Pinnacle (`PS`) | 2,658 | −3.03% (t −1.94) | −1.60% |

- **The revision fixed both causes of the earlier zero.** With the margin removed and twelve divisions in one fit, the rule placed more bets than any earlier trial of the family.
- **The pooled curve does bend.** On all 125,679 matches, the quadratic coefficient is +0.0986 (t = +3.85). The curve's edge over the margin-free probability is −0.7 percentage points at q = 0.2, +0.6 at 0.5 and +3.7 at 0.8. This fit uses all the data, so it describes the sample and is not a test of the rule.
- **The bend is not in every division.** Fitted alone, only `I2`, `F2` and `G1` have a quadratic coefficient above zero by more than 1.96 standard errors, and `SP2` is at that line. No English division does, so the paper's RESET result for England doesn't show here.
- **The profit came with thin booksums.** The bets with a booksum below 1 are 23% of the bets and earned 64% of the profit in units. Such a booksum is likely a stale quote at one bookmaker. The other 77% of the bets returned about +0.7% per unit staked, and lost to the closing line.
- **The new divisions did not confirm it.** The five divisions new to the family returned +0.33% (t = +0.23). `D1` and `D2` lost money.
- **After the source.** The mean excess over bills fell from +0.049% a period to 2017 to +0.019% after it, and the Sharpe ratio fell from +0.69 to +0.40. The excess stayed positive, but the return per unit staked after 2017 is not distinct from zero, and the closing line value turned negative.

The part of the thesis about the curve held: the pooled forecast error is convex, and strong favourites are underpriced against the margin-free probability. The part about profit is refuted on its own terms, because the deflated Sharpe ratio is below 0.95. The bias is real in this sample, but at prices that a bettor could probably take, it pays little more than the margin.

The run also refreshed the records of the family's twelve earlier trials, so each now counts thirteen trials. One verdict changed: `football-flb-calibration-portugal` moved from "paper trade" to "rejected", as its deflated Sharpe ratio fell from 0.951 to 0.940. It has moved across the level three times as trials were added, so that verdict rests on a thin margin.

## What it did without

- **Executable prices.** The best of up to 14 bookmakers' quotes assumes an account at each and no stake limits. The files give no time for each quote, so the best price can join quotes from different hours. The `exchange-executable-odds` entry in `wanted` covers this.
- **A curve for each division.** One curve can't follow the differences between divisions. `E1`, `E3` and `D1` show almost no bias, but the rule bets them on the pooled curve.

## Literature issues opened

None. The thesis cites only Angelini and De Angelis (2019) and Shin (1991, 1993), which `docs/literature/football-betting-efficiency.md` and `docs/literature/shin-betting-odds.md` already review.
