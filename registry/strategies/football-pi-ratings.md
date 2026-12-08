# Back outcomes where Constantinou and Fenton pi-ratings beat pre-match odds

Draw `draw-1208044710`: an explore draw for a weekly strategy in the sports betting market. Its suggestions put first F2, D2, E3, E0 and E1 from `football-data`. This thesis was written before any test. A betting strategy is replayed match by match on match dates. The weekly horizon is the calibration clock: each division refits its ordered-logit mapping from pi-rating differences to match probabilities once every seven days, matching football's weekly round cadence.

## The claim

Dynamic pi-ratings (Constantinou and Fenton 2013) maintain separate home and away strength ratings per team and update from goal-difference prediction errors with logarithmic dampening. Mapped causally to 1X2 outcome probabilities via per-division weekly ordered logistic regression, pi-ratings produce calibrated probabilities whose large positive discrepancies against the best pre-match bookmaker odds earn a positive return per unit staked across E0, E1, E3, D2 and F2.

## The mechanism

Standard Elo ratings treat a 1-0 win identically to a 4-0 win (or scale linearly with margin) and apply one static league-wide home advantage to every club. Constantinou and Fenton (2013) argue that goal margins carry real information about underlying team strength, that extreme blowouts suffer diminishing informational returns, and that home advantage varies materially by club. Pi-ratings capture all three effects with four parameters: a logarithmic error dampening curve, separate home and away ratings per team, a primary learning rate on recent match discrepancies, and a cross-venue spillover rate linking home and away form.

When a club's true underlying goal superiority shifts faster than public perception — or when casual bettors overreact to narrow wins, draws, or reputation in lower European divisions such as E1, E3, D2 and F2 — the best price across individual bookmakers can sit above the pi-rating model's implied fair odds. Backing outcomes where the pi-rating probability exceeds the best bookmaker's implied probability by at least 5 percentage points captures that mispricing. The counterparties who lose to the rule are recreational bettors whose stakes shade individual bookmakers' lines away from underlying goal-difference strength, and slower bookmakers whose pre-closing quotes lag the sharpest consensus.

The counter-claim is strong. Earlier rating and goal models in this repository — `dixon-coles-football` and `football-elo-disagreement` — lost money and showed negative closing line value because pre-match odds already incorporate injuries, transfers, starting line-ups, managerial changes, and fixture congestion that results-only ratings cannot observe. If bookmakers' pre-closing prices already dominate goal-difference ratings, large discrepancies will select matches where the rating is stale rather than where the odds are wrong.

## The sources

- Constantinou, A. C. and Fenton, N. E. (2013), "Determining the level of ability of football teams by dynamic ratings based on the relative discrepancies in scores between adversaries", *Journal of Quantitative Analysis in Sports* 9(1), 37–50, doi:10.1515/jqas-2012-0036. Published March 2013 (`published: 2013`). Introduces the pi-rating update equations (`b = 10`, `c = 3`, `lambda = 0.035`, `gamma = 0.7`) and tests a betting strategy against published bookmaker odds over five English Premier League seasons from 2007/08 through 2011/12 (`sample_end: 2012`). No open copy of the full journal text was downloaded here; the exact update equations and default constants were verified against the paper's published specification and the CRAN `piratings` implementation (Van Cutsem), while the causal ordered-logit probability mapping and 5-percentage-point discrepancy filter follow standard 1X2 rating-to-odds practice. A literature issue will be opened for the paper.
- `football-elo-disagreement` and `dixon-coles-football`: prior results-only football rating strategies in this repository that serve as the counter-claim.
- `docs/literature/football-data.md`: documents the pre-closing odds collection timing and notes that Pinnacle (`PS`) odds became systematically out of date from 23 July 2025 onward.

## The exact rule

- **Tickers:** `E0` (English Premier League), `E1` (English Championship), `E3` (English League Two), `D2` (German 2. Bundesliga), and `F2` (French Ligue 2) from `football-data`, on pre-closing odds.
- **Pi-ratings per division:** Each division keeps its own table of home and away ratings `(R_home, R_away)` per team, initialized at `(0.0, 0.0)` when a team first appears in that division. Zero represents an average team in that division.
- **Expected goal difference and update:** Before a completed match between home team `h` and away team `a`:
  - `g_h = sign(R[h, H]) * (base^(|R[h, H]| / scale) - 1)`
  - `g_a = sign(R[a, A]) * (base^(|R[a, A]| / scale) - 1)`
  - Expected goal difference `g_hat = g_h - g_a`.
  - Observed goal difference `g = home_goals - away_goals`, absolute error `e = |g - g_hat|`, dampened error `psi = scale * log10(1 + e)`.
  - Signed home error `psi_h = +psi` if `g > g_hat`, `-psi` if `g < g_hat`, else `0.0`; away error `psi_a = -psi_h`.
  - Update after each completed match date:
    - `R[h, H] += lambda_rate * psi_h`, `R[h, A] += gamma_rate * lambda_rate * psi_h`
    - `R[a, A] += lambda_rate * psi_a`, `R[a, H] += gamma_rate * lambda_rate * psi_a`
- **Causal ordered logistic probability mapping (weekly refit):**
  - Before each completed match where both teams already have at least `min_matches: 20` prior rated matches in that division, record `(x, y)` where `x = R[h, H] - R[a, A]` and `y` is the match outcome (`0` away, `1` draw, `2` home).
  - Once a division has at least `min_fit: 300` such training observations, fit a 3-parameter proportional-odds ordered logistic regression (`alpha_1 < alpha_2`, slope `beta`) by maximum likelihood on all strictly prior training observations in that division:
    - `P(away | x) = sigmoid(alpha_1 - beta * x)`
    - `P(draw | x) = sigmoid(alpha_2 - beta * x) - sigmoid(alpha_1 - beta * x)`
    - `P(home | x) = 1 - sigmoid(alpha_2 - beta * x)`
  - Refit each division's ordered-logit parameters at most once every `refit_days: 7` calendar days.
- **Betting rule and execution:**
  - For each upcoming blind fixture in a division with a fitted model where both teams have at least `min_matches: 20` prior rated matches:
    - Compute the model's `(p_home, p_draw, p_away)` from `x = R[h, H] - R[a, A]` and emit those probabilities as the match forecast for proper scoring against closing odds.
    - Collect 3-way pre-match quotes from individual bookmakers (`B365`, `1XB`, `BS`, `BW`, `GB`, `IW`, `LB`, `PS`, `SB`, `SJ`, `SO`, `SY`, `VC`, `WH`), excluding `PS` from 2025-07-23 onward. Exclude `Avg`, `Max`, and the Betfair exchange (`BF`, `BFE`).
    - For each outcome `o` in `{H, D, A}`, take the highest eligible individual bookmaker's pre-match odds `O_max(o)` and compute the probability discrepancy `p_model(o) - 1 / O_max(o)`.
    - If the maximum discrepancy across `{H, D, A}` is at least `threshold: 0.05`, place one unit (`unit_stake: 0.01`, 1% of bankroll) on that single outcome at that bookmaker's pre-match odds.
- **Benchmark:** `cash`.
- **Parameters (all fixed pre-test):** `lambda_rate: 0.035`, `gamma_rate: 0.7`, `base: 10`, `scale: 3`, `min_matches: 20`, `min_fit: 300`, `refit_days: 7`, `threshold: 0.05`, `unit_stake: 0.01`.

## The result expected, and what refutes it

Expected: a return per unit staked above 0%, positive mean closing line value (pre-match odds moving toward pi-rating probabilities before kick-off), and a bankroll Sharpe ratio and deflated Sharpe ratio passing the harness checks, holding after the 2012 source sample end.

The claim is refuted if the return per unit staked is at or below 0%, if mean closing line value is negative, if the pi-rating probabilities lose to closing odds on log score and Brier score, or if the deflated Sharpe ratio fails the harness threshold.
