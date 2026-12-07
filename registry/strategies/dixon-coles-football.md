# Dixon–Coles Football (English Divisions)

## In brief

- **Claim:** A Dixon-Coles score model of English football finds bets that beat the bookmakers' pre-match odds.
- **Rule:** Bet 1% of the bankroll on any outcome whose model probability is over 1.10 times the bookmaker's implied probability.
- **Result:** Sharpe -1.63 and -60.6% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

## Hypothesis

Dixon & Coles (1997) model association football scores as a bivariate Poisson process with team attack strengths ($\alpha_i$), defence weaknesses ($\beta_j$), home advantage ($\gamma$), a low-score dependence factor $\tau(x, y; \lambda, \mu, \rho)$ for $(0, 0), (1, 0), (0, 1), (1, 1)$, and exponential time weighting $\exp(-\xi \Delta t)$ in half-weeks (`docs/literature/dixon-coles-football.md`). Pooling all four English league divisions (`E0`, `E1`, `E2`, `E3`) lets promotion and relegation calibrate cross-division strength.

**Pre-registered rule (#742):**

- Fit causally before each match date using only completed matches strictly before that date, with $\xi = 0.0065$ per half-week (Dixon & Coles eq. 4.7) and at least 60 half-weeks of history.
- Bet 1 unit (`1%` of bankroll) on any outcome (home, draw, or away) whose model probability over the bookmaker's unscaled pre-match implied probability exceeds $r = 1.10$ (`p_model * o_pre > 1.10`).
- Use pre-match odds (`pre`, never closing odds) for betting; score the model's probabilities against Shin de-margined closing odds (`scoring.py`, `odds.py`), and report closing line value (CLV, RQ6), the random-betting null, and the favourite benchmark.

**Prior:** Modern online football markets have far tighter margins and incorporate lineups, injuries, and shot-level data that a score-only model cannot see (`docs/literature/football-betting-efficiency.md`). We expect the score-only model to trail Shin de-margined closing odds on log and Brier loss and fail to clear the harness's `paper trade` bar over 25 modern seasons.

## Result

**Verdict: `rejected`** (`2000-08-12` to `2026-05-24`, 4,760 match dates across `E0`–`E3`, 23,902 pre-match bets; planted look-ahead oracle caught).

| Measure | Value | Benchmark / reference |
| --- | --- | --- |
| Strategy ROI (per unit staked) | −7.74% | Random-betting null: −6.74% (mean margin 6.10%); Favourite: −5.21% |
| Bankroll Sharpe (annualised) | −1.28 | Cash (FRED `DTB3`): +3.24 (+1.9%/yr) |
| Deflated Sharpe ratio (DSR) | 0.000 | Bar: 0.95 (StepM does not reject) |
| Log loss vs closing (n = 28,221) | 1.0406 | Shin closing odds: 1.0220 (diff +0.0187, DM z = +17.19, p < 0.001) |
| Brier loss vs closing (n = 28,221) | 0.6255 | Shin closing odds: 0.6129 (diff +0.0125, DM z = +17.49, p < 0.001) |
| Mean closing line value (CLV, n = 16,340) | −5.30% | 27.2% of bets beat the Shin closing line |

**Interpretation:** Tested causally over 26 modern seasons, the score-only Dixon–Coles model loses decisively to Shin de-margined closing odds on both proper scoring rules (Diebold–Mariano z > +17) and suffers adverse selection: betting when `p_model * o_pre > 1.10` tilts toward fixtures where bookmakers price non-score information (lineups, injuries, rotation, underlying shot quality) that past final scores miss, producing −7.74% ROI versus −6.74% for random betting and −5.21% for backing the favourite.

**2026-12-06 (#1443):** Rerun after `BbAv`/`BbMx` (2005/06–2018/19) were mapped to `Avg`/`Max`. Because this rule prefers `Avg` odds, 2005/06–2018/19 matches now bet at `Avg` (wider bookmaker margin) rather than falling back to `PS`/`B365`, giving 20,510 bets, −10.30% ROI (random-bet null −8.16%, favourite −5.95%), −8.44% mean CLV (16.2% beat closing line), and bankroll Sharpe −1.63 (−60.6%/yr, drawdown −100%). Verdict remains `rejected`.
