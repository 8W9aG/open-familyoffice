# Quadratic football favourite–longshot calibration (English Divisions)

Draw `draw-1223020106`: a revise draw for a quarterly strategy in the sports betting market, revising `football-flb-calibration`. I commit this thesis before any code, spec or test. It is a new trial in the same family (`family: football-flb-calibration`).

## In brief

- **Claim:** A quadratic forecast-error curve on English best pre-match odds finds curved favourite–longshot mispricing that the linear baseline missed.
- **Rule:** Each quarter, fit a quadratic weighted least-squares curve on past `E0` to `E3` `Max` odds and bet 1% when the 95% lower band clears zero.
- **Result:** It placed zero bets from 2005 to 2026, earning +1.7% a year against bills' +1.7% a year with undefined Sharpe; rejected.

## What failed before

`football-flb-calibration` fitted Angelini and De Angelis's (2019) linear forecast-error curve on pooled English divisions `E0` to `E3` at best pre-match odds (`Max`). Across 21 seasons (2005 to 2026, 28,229 matches), its 95% lower confidence band never cleared zero. It placed zero bets, earned the same +1.7% a year as Treasury bills, and failed the exposure gate, StepM and proper-scoring checks.

All eleven prior trials in this family fit a linear curve in implied probability. Yet Angelini and De Angelis (2019) ran Ramsey RESET tests with squares and cubes and rejected linearity in England (`p = 0.024`). They named non-linear efficiency curves as future work (`docs/literature/football-betting-efficiency.md`). A straight line cannot bend down at both extreme longshots and heavy favourites while rising in the middle probability range.

## The claim

Replacing the linear curve with a quadratic forecast-error curve lets the causal English `Max`-odds calibration detect an interior or curved mispricing. Where the 95% lower confidence band of the quadratic curve clears zero, betting one unit earns positive return per unit staked. It also earns positive closing line value.

## The mechanism

Bookmakers widen margins on longshots against informed bettors and retail longshot demand (Shin 1991, 1993). At the same time, heavy favourites draw concentrated liquidity across online bookmakers, which can compress or reverse bias at the top of the probability range. If mispricing peaks in mid-range favourites rather than rising linearly to $p = 1$, a linear regression averages the curve flat and hides any positive pocket. A quadratic curve $\varepsilon = \beta_0 + \beta_1 p + \beta_2 p^2$ captures single-bend curvature with one extra term and no new tuning parameter.

If a positive pocket exists at `Max` pre-match odds, retail longshot bettors lose to this strategy. Slow bookmakers whose mid-range favourite quotes lag the sharp market also lose to it.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its sample ends in February 2017 (`sample_end: 2017`), and the journal published it in 2019 (`published: 2019`). Its RESET test rejected linearity in England (`p = 0.024`).
- Shin, H. S. (1991, 1993). Optimal betting odds against insider traders / Measuring the incidence of insider trading in a market for state-contingent claims. Reviewed in `docs/literature/shin-betting-odds.md`.
- `football-flb-calibration` (this registry): the linear English `Max`-odds baseline that placed zero bets.

## What the dependency graph says

The dependency graph (`registry/graphs/all.json`) contains zero edges touching `E0`, `E1`, `E2` or `E3`. The store keeps football divisions as match tables rather than daily bar series. Among the four tickers, only `docs/tickers/E3.md` exists, and its section 4 reports historical outcome counts only. This thesis therefore uses no dependency-graph edges.

## The exact rule

- Tickers: `basket: football-england` (`E0`, `E1`, `E2`, `E3` from `football-data`).
- Bookmaker: `Max` (best available pre-match decimal odds across bookmakers).
- Model: for each completed prior match with `Max` pre-match odds, form the Home and Away forecast errors $\varepsilon_{m,k} = y_{m,k} - p_{m,k}$ with $p_{m,k} = 1 / o_{m,k}$. Drop draws.
- Fit: weighted least squares of $\varepsilon_{m,k} = \beta_0 + \beta_1 p_{m,k} + \beta_2 p_{m,k}^2 + u_{m,k}$ with weights $w_{m,k} = p_{m,k}(1 - p_{m,k})$ and 3x3 match-clustered sandwich covariance.
- Schedule: causal refit every 90 calendar days (`refit_days: 90`), requiring at least 1,000 completed `Max`-odds matches (`min_matches: 1000`).
- Bet: stake one unit (`unit_stake: 0.01`, 1% of bankroll) on Home or Away at `Max` pre-match odds when $\hat{\varepsilon}(p) - 1.96 \cdot \text{SE}(\hat{\varepsilon}(p)) > 0$ (`z_score: 1.96`). Idle bankroll earns `DTB3` (`benchmark: cash`).
- Forecast: adjust Home and Away implied probabilities by $\hat{\varepsilon}(p_k)$, clip to `[1e-4, 1 - 1e-4]`, assign the remainder (clipped positive) to Draw, and renormalise to sum to 1.
- Parameters: `bookmaker: Max`, `z_score: 1.96`, `unit_stake: 0.01`, `min_matches: 1000`, `refit_days: 90`. Every parameter matches `football-flb-calibration`.

## The result expected, and what refutes it

Expected: if English `Max` odds hold a stable quadratic mispricing, the rule places bets where the linear model placed none. It should also improve calibration slightly over the linear baseline. My prior for a profitable, significant edge is modest. `football-flb-calibration` showed post-2019 bin biases within 0.6 percentage points of zero, and an extra parameter widens the pointwise confidence band.

Refuted if the rule places zero bets or fails the 1% mean gross exposure gate. Also refuted if return per unit staked is at or below zero, or if mean closing line value is negative. Refuted if DSR falls below 0.95 across the family or StepM fails against `cash`. Also refuted if log or Brier loss trails Shin closing odds significantly, or if post-2017 excess return turns non-positive.

## The result

The test ran `scripts/backtest.py football-flb-calibration-quadratic --family` on English divisions `E0` to `E3` (`football-data`) with `bookmaker: Max`, `z_score: 1.96`, `min_matches: 1000`, and `refit_days: 90`. The warmup finished on `2005-12-28`, evaluating 28,229 matches with closing prices across 3,765 match dates to `2026-05-24`. The family rerun refreshed all twelve records. Eleven verdicts stayed `rejected`, while `football-flb-calibration-portugal` moved from `rejected` to `paper trade` as its DSR rose from 0.949 to 0.951.

**Verdict label: rejected.** The quadratic curve placed **0 bets** across all 21 seasons (`0.00%` mean gross exposure, `0.0%` time in market). It earned `+41.3%` total (`+1.7%` a year), matching three-month Treasury bills (`DTB3`) exactly with undefined Sharpe and Sortino ratios. It failed `returns vary`, `pool candidate`, `log score vs closing` (`1.0253` vs `1.0220`, diff `+0.0033`, DM `z = +7.63`, `p = 0.000`), `brier score vs closing` (`0.6152` vs `0.6129`, diff `+0.0022`, DM `z = +7.65`, `p = 0.000`), and `after the source` (`1,642` periods after `2017-12-31`, Sharpe `+3.62` vs bills' `+3.62`, mean excess `+0.000%` a period). It passed `look-ahead oracle`, `risk-free rate`, `betting margin` (`0.00%`), `betting benchmarks` (`+0.00%` vs random null `−2.72%` and favourite `−1.43%`), and `crisis windows`.

| Measure | `football-flb-calibration-quadratic` | `football-flb-calibration` (linear) | Benchmark / closing |
| --- | --- | --- | --- |
| Bets placed | 0 (over 28,229 matches) | 0 | — |
| Return per unit staked | +0.00% | +0.00% | Random null: −2.72%; Favourite: −1.43% |
| Bankroll total / a year | +41.3% (+1.7%/yr) | +41.3% (+1.7%/yr) | Cash (`DTB3`): +41.3% (+1.7%/yr) |
| Bankroll Sharpe ratio | undefined | undefined | Cash (`DTB3`): undefined excess |
| Mean gross exposure | 0.00% | 0.00% | — |
| Log score vs Shin closing | 1.0253 (DM `z = +7.63`) | 1.0253 (DM `z = +7.63`) | Shin closing (`n = 28,229`): 1.0220 |
| Brier score vs Shin closing | 0.6152 (DM `z = +7.65`) | 0.6152 (DM `z = +7.65`) | Shin closing (`n = 28,229`): 0.6129 |

A full-sample diagnostic fit on all 42,484 completed `E0` to `E3` `Max`-odds matches explains why the rule never bet. That diagnostic uses all data, so it describes the sample rather than testing a rule.

- **No significant quadratic curvature.** The quadratic fit gives $\hat{\beta}_0 = +0.0043$ (`SE 0.0088`, `t = +0.49`), $\hat{\beta}_1 = -0.0389$ (`SE 0.0421`, `t = -0.92`), and $\hat{\beta}_2 = +0.0512$ (`SE 0.0470`, `t = +1.09`). The linear fit on the same 42,484 matches gives $\hat{\alpha} = -0.0035$ (`SE 0.0049`) and $\hat{\beta} = +0.0033$ (`SE 0.0134`).
- **The 95% lower band stays negative everywhere.** Across `p` from `0.05` to `0.95`, the highest 95% lower bound is `−0.0055` (at `p = 0.30`). Even at `p = 0.95`, where the fitted curve reaches `+0.0135`, its standard error is `0.0143` (lower bound `−0.0144`).
- **Proper scores do not improve.** Adding the quadratic term leaves both log loss (`1.0253`) and Brier loss (`0.6152`) unchanged against the linear baseline.
- **After the source.** Over 1,642 periods after `2017-12-31`, the rule placed zero bets and earned `+0.000%` excess a period over bills.

The thesis is refuted on its own terms. Allowing a quadratic efficiency curve does not uncover an exploitable mispricing in English `Max` pre-match odds.

## What it did without

- **Pre-2012 Pinnacle closing lines (`pinnacle-closing-lines-pre-2012`).** Closing-line scoring covers 28,229 matches from `2012/13` onward, leaving early `BbMx` seasons without sharp closing odds.
- **Executable exchange quotes (`exchange-executable-odds`).** Testing at `Max` retail quotes assumes frictionless access to the best bookmaker price without stake limits.

## Literature issues opened

None new. Angelini and De Angelis (2019) and Shin (1991, 1993) already appear in `docs/literature/football-betting-efficiency.md` and `docs/literature/shin-betting-odds.md`.
