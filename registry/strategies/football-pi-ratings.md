# Back outcomes where Constantinou and Fenton pi-ratings beat pre-match odds

Draw `draw-1208044710`: an explore draw for a weekly strategy in the sports betting market. Its suggestions put first F2, D2, E3, E0 and E1 from `football-data`. This thesis was written before any test. A betting strategy is replayed match by match on match dates. The weekly horizon is the calibration clock: each division refits its ordered-logit mapping from pi-rating differences to match probabilities once every seven days, matching football's weekly round cadence.

## In brief

- **Claim:** Constantinou and Fenton pi-ratings, mapped weekly to 1X2 probabilities, beat the best pre-match bookmaker odds when their probability exceeds the implied price by 0.05.
- **Rule:** Bet one unit at the best eligible bookmaker price on that outcome across E0, E1, E3, D2 and F2 once warmed up.
- **Result:** Sharpe -0.45 and -21.5% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 99.8%; rejected.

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

## The result

Rejected. Run via `scripts/backtest.py football-pi-ratings` on `E0`, `E1`, `E3`, `D2` and `F2` (`football-data`), with `open_familyoffice/strategies/football/pricing/football_pi_ratings.py`, from `2000-08-11` to `2026-05-24` (5,421 match dates, 52,898 forecasts, 17,347 bets across 70,330 loaded matches).

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked (ROI) | -2.68% | Random-bet null: -8.16% (mean margin 7.36%); favourite: -6.01% |
| Mean closing line value (CLV) | -2.36% | 36.5% of 11,533 bets beat the closing line |
| Log score vs closing odds | 1.0486 | Closing: 1.0272 (+0.0214 worse; DM z = +17.62, p = 0.000, n = 28,890) |
| Brier score vs closing odds | 0.6313 | Closing: 0.6166 (+0.0147 worse; DM z = +17.56, p = 0.000, n = 28,890) |
| Bankroll return | -21.5% a year | Treasury bills: +1.9% a year |
| Bankroll Sharpe ratio | -0.45 | Excess Sharpe -0.031 per match date; mean excess -0.086% per date |
| Max drawdown | -99.8% | — |
| Deflated Sharpe ratio (DSR) | 0.012 | Level 0.95 over 1 trial; StepM does not reject |
| Mean gross exposure | 3.20% | Time in market: 77.6%; Shin margin paid: 247.01% of capital |
| Lower tail exponent | 2.74 ± 0.17 | Warning: more than 2 SE below 4 |

The claim is refuted on every criterion. Pi-rating probabilities lose decisively to closing odds on both log score and Brier score (`DM z > +17.5`, `p = 0.000` across 28,890 matches), bets suffer `-2.36%` mean closing line value (only 36.5% beat the close), and the strategy loses `-2.68%` per unit staked (`-21.5%` a year on the bankroll, `-99.8%` max drawdown). As with `football-elo-disagreement` and `dixon-coles-football`, when a results-only rating model disagrees with pre-match bookmaker odds by at least 5 percentage points, the odds are far more often right than the rating.

**By division and outcome.** Every division and every outcome lost money and had negative closing line value:

| Slice | Bets | ROI | Mean CLV |
| --- | ---: | ---: | ---: |
| `E0` (English Premier League) | 3,290 | -0.36% | -2.17% (n = 1,993) |
| `E1` (English Championship) | 4,357 | -3.61% | -2.75% (n = 2,889) |
| `E3` (English League Two) | 4,545 | -2.69% | -1.83% (n = 3,121) |
| `D2` (German 2. Bundesliga) | 2,452 | -0.48% | -2.15% (n = 1,609) |
| `F2` (French Ligue 2) | 2,703 | -5.96% | -3.00% (n = 1,921) |
| Home bets | 13,137 | -1.71% | -2.26% (n = 8,429) |
| Away bets | 3,764 | -4.07% | -2.11% (n = 2,694) |
| Draw bets | 446 | -19.30% | -6.09% (n = 410) |

Even on the paper's own five-season English Premier League window (`E0`, 2007/08 through 2011/12), this causal ordered-logit implementation placed 675 bets for `-4.91%` ROI. Draws suffered the steepest miscalibration (`-19.30%` ROI, `-6.09%` CLV), because a single scalar rating difference cannot distinguish low-scoring even matches from high-scoring even matches.

**After the source.** The spec sets `sample_end: 2012` for Constantinou and Fenton (2013), so the harness splits at `2012-12-31`. Over the 2,770 match dates after 2012, the strategy failed with a Sharpe ratio of `-0.37` against Treasury bills' `+3.63` (mean excess `-0.091%` a period), `-2.25%` ROI across 11,166 bets, and `-2.39%` mean CLV (versus `-3.44%` ROI and `-1.42%` CLV through 2012).

**What the unit did without.**

- **Team news and squad turnover.** Pi-ratings see only past league scores. They cannot observe injuries, suspensions, transfers, managerial changes, or rotation for cup competitions, all of which pre-closing bookmaker odds already reflect.
- **Expected goals (xG).** Goal difference is noisy over short runs; match-level expected goals could lower rating variance, though odds already incorporate underlying shot quality.
- **Exact paper probability mapping.** Because the journal version of Constantinou and Fenton (2013) is paywalled, this test paired their exact pi-rating equations and constants (`lambda = 0.035`, `gamma = 0.7`, `b = 10`, `c = 3`) with a standard causal ordered logistic regression rather than any bespoke mapping inside the paywalled text.
- **Cross-division promotion links.** Each division was rated independently from `0.0` (matching the single-league pi-rating definition), with a 20-match per-team warmup before betting, rather than linking adjacent tiers (`E0`–`E1`).

**Wanted datasets** (recorded in `registry/strategies/football-pi-ratings.yaml`):

- `football-team-news-injuries` (Opta / StatsPerform, paid, high impact): point-in-time starting line-ups, injuries, suspensions and transfers.
- `football-expected-goals` (Understat / StatsBomb / Opta, paid, medium impact): match-level expected goals across English, German and French divisions.

**Literature issues opened.**

- #2202: Constantinou and Fenton (2013), "Determining the level of ability of football teams by dynamic ratings based on the relative discrepancies in scores between adversaries", *Journal of Quantitative Analysis in Sports* 9(1), 37–50 (prioritised `medium`).
