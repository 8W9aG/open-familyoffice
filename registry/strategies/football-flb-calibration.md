# Football favourite–longshot calibration (English Divisions)

Draw `draw-1202144651`: an explore draw for a quarterly strategy in the sports betting market. This thesis is committed before any code or test.

## The claim

Implement Angelini and De Angelis's (2019) causal forecast-error calibration test and efficiency-curve betting rule (`docs/literature/football-betting-efficiency.md`) across all four English football divisions (`E0`, `E1`, `E2`, `E3`) using best available pre-match decimal odds (`bookmaker: Max`), refitted once a quarter (`refit_days: 90` calendar days) strictly on completed prior matches.

For each completed prior match with `Max` pre-match odds, compute the forecast error $\varepsilon_{m,k} = y_{m,k} - p_{m,k}$ on Home ($k = H$) and Away ($k = A$) outcomes (dropping draws, which showed no predictive calibration bias in the paper), where $p_{m,k} = 1 / o_{m,k}$ is the unscaled implied probability. Fit the weighted least-squares regression $\varepsilon = \alpha + \beta p + u$ with Bernoulli variance weights $w = p(1 - p)$ and match-clustered standard errors. On every upcoming match with `Max` pre-match odds, bet 1 unit (`1%` of bankroll) on Home or Away whenever the lower edge of the 95% pointwise efficiency band clears zero ($\hat{\alpha} + \hat{\beta} p - 1.96 \cdot \text{SE}(\hat{\alpha} + \hat{\beta} p) > 0$). Idle bankroll earns three-month Treasury bills (`DTB3`), which is the `cash` benchmark.

Unlike `dixon-coles-football` (`rejected`, −7.74% ROI, CLV −5.30%, DM `z = +17.19` worse than Shin closing odds because a score-only model suffers severe adverse selection against bookmakers who observe lineups and injuries), a market-calibration strategy uses the market's own pre-match odds directly and tests strictly whether best-bookmaker favourite–longshot bias across four English divisions generates positive ROI and positive closing line value (CLV) out of sample.

## The mechanism

Shin (1991, 1993) and Angelini and De Angelis (2019) explain favourite–longshot bias in fixed-odds betting through two mechanisms: bookmakers widen margins disproportionately on longshots to protect against insider betting and skewed retail preferences, while competing across dozens of online bookmakers compresses the best available (`Max`) overround on heavy favourites close to or below zero. Regressing $y - p$ on $p$ with weights $p(1 - p)$ directly estimates the linear bias curve $\hat{\alpha} + \hat{\beta} p$; expected profit per unit staked at decimal odds $o = 1/p$ is $(\alpha + \beta p)/p$, which is positive whenever the efficiency curve lies above zero.

Quarterly causal refitting (`refit_days: 90`, requiring at least 1,000 completed `Max`-odds matches before placing any bet) adapts slowly as online bookmaker efficiency tightens across the 2005–2026 sample while avoiding look-ahead bias. Because `Max` aggregates the single highest pre-match quote across dozens of retail and sharp bookmakers, any positive gross ROI must still be checked carefully against Shin de-margined closing odds (CLV) and execution reality (bookmaker stake limits and stale quotes).

Those who lose to a favourite–longshot calibration strategy (when it works) are retail longshot bettors who overpay on underdogs and slow retail bookmakers whose pre-match favourite quotes lag sharp consensus.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721 (reviewed in `docs/literature/football-betting-efficiency.md`, whose sample ends February 2017).
- Shin, H. S. (1991, 1993). Optimal betting odds against insider traders / Measuring the incidence of insider trading in a market for state-contingent claims (reviewed in `docs/literature/shin-betting-odds.md`).
- `dixon-coles-football` (this registry): prior `E0`–`E3` score-only benchmark (`rejected`, −7.74% ROI, log loss 1.0406 vs Shin closing 1.0220, CLV −5.30%).
- All parameters (`bookmaker: Max`, `z_score: 1.96`, `unit_stake: 0.01`, `min_matches: 1000`, `refit_days: 90`) follow Angelini and De Angelis (2019) and quarterly refit conventions fixed before testing.

## The exact rule

- Tickers: `[E0, E1, E2, E3]` (English Premier League, Championship, League One, League Two via `football-data`).
- Horizon: `quarterly` (`refit_days: 90` calendar days between causal WLS refits; evaluated match-by-match on blind pre-match fixtures in `open_familyoffice/betting.py`).
- Benchmark: `cash` (`DTB3`), plus proper scoring against Shin de-margined closing odds, CLV, random-betting null, and favourite benchmark.
- Parameters: `bookmaker: Max`, `z_score: 1.96`, `unit_stake: 0.01`, `min_matches: 1000`, `refit_days: 90`.
- Probability forecast: on every upcoming match with `Max` pre-match odds, adjust Home and Away implied probabilities by $\hat{\alpha} + \hat{\beta} p_k$ (clipped into $(0, 1)$), set Draw probability to the remainder (clipped positive), and renormalize to sum to 1.0 for proper scoring against Shin closing odds.
- Betting rule: bet 1 unit (`1%` of bankroll) on Home ($k = 0$) or Away ($k = 2$) at `Max` pre-match odds whenever $\hat{\alpha} + \hat{\beta} p_k - 1.96 \cdot \text{SE}(\hat{\alpha} + \hat{\beta} p_k) > 0$.

## The result expected, and what refutes it

Expected: dramatically better probability calibration (log loss and Brier loss far closer to Shin closing odds than `dixon-coles-football`'s DM `z = +17.19`), far better ROI and CLV than `dixon-coles-football` (−7.74% ROI, −5.30% CLV) and the random-betting null, and a clean causal test of whether English `Max`-odds favourite–longshot bias generates positive net returns — especially during the 9-season out-of-sample period after Angelini and De Angelis's 2017 sample end. Given the literature review's caution that England's linear slope was weaker than Italy/Greece and that modern markets tighten over time, our honest prior is modest: either near-zero/small positive ROI on favourites at `Max` odds (potentially fragile to real-world stake limits) or zero/negative ROI once sharp closing lines tighten post-2017.

Refuted if the strategy fails DSR (0.95) or StepM against `cash`, if net bankroll return trails `DTB3` cash, if per-unit ROI is at or below zero, if mean CLV against Shin closing odds is negative, if calibrated probabilities lose significantly to Shin closing odds on log or Brier loss, or if post-2017 out-of-sample ROI turns negative (showing any `Max`-odds bias vanished after publication).
