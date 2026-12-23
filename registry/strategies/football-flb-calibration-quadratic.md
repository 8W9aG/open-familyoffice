# Quadratic football favourite–longshot calibration (English Divisions)

Draw `draw-1223020106`: a revise draw for a quarterly strategy in the sports betting market, revising `football-flb-calibration`. I commit this thesis before any code, spec or test. It is a new trial in the same family (`family: football-flb-calibration`).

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
