# Quadratic football favourite–longshot calibration, margin-free and pooled over twelve divisions

Draw `draw-1223045527`: a revise draw for a quarterly strategy in the sports betting market, revising `football-flb-calibration-quadratic`. I commit this thesis before any code, spec or test. It is a new trial in the same family (`family: football-flb-calibration`).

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
