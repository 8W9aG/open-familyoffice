# Invert Prelec probability weighting on football odds, refitted quarterly

Draw `draw-1215022246`: an explore draw for a quarterly strategy in the sports betting market, using the draw's five suggested divisions (`P1`, `F2`, `D2`, `E1`, `E3`). This thesis was written and committed before any code or backtest.

## Thesis

### The claim

Fixed-odds football prices reflect bettors' nonlinear probability misperceptions—overpricing longshots and underpricing favourites—captured by Prelec's single-parameter probability-weighting function $\pi(p) = \exp(-(-\ln p)^a)$ (Snowberg and Wolfers, 2010). Fitting each division's Prelec exponent $a_d$ causally every quarter by minimizing three-way log loss over completed prior matches and backing the outcome whose Prelec-inverted probability beats the best individual bookmaker's pre-closing price returns more than the bookmaker's margin and beats cash.

### The mechanism

Snowberg and Wolfers (2010) show that the favourite–longshot bias in betting markets comes from systematic probability misperceptions rather than risk-loving utility, and model the distortion with Prelec's S-shaped weighting function $\pi(p) = \exp(-(-\ln p)^a)$. For $a < 1$, the weighting function overstates small probabilities (below $1/e \approx 0.368$) and understates larger probabilities (above $1/e$). Bookmakers facing retail bettors who overpay for longshots load more of their overround onto longshots and keep favourite prices tighter; across competing individual bookmakers, the best available pre-closing quote on a favourite can compress close to or below fair value (`docs/literature/football-betting-efficiency.md`, `docs/literature/shin-betting-odds.md`).

Inverting Prelec's weighting function on the normalized best-price probabilities $q = (q_H, q_D, q_A)$ recovers an adjusted probability forecast $\hat{p}(a_d)$ across all three match outcomes jointly without linear extrapolation or probability clipping. Requiring the best-price booksum $\beta = \sum_k 1/o^{\text{best}}_k \ge 1.0$ ensures that when $a_d = 1$ (no distortion), $\hat{p}_k(1) \cdot o^{\text{best}}_k = 1/\beta \le 1$ and the rule places no bets: it never trades pure cross-bookmaker stale-quote arbitrage or odds dispersion. A bet fires only when the causally fitted Prelec probability lift $\hat{p}_k(\hat{a}_d)/q_k$ strictly exceeds the best-price booksum $\beta$.

Those who lose to the strategy—if the distortion clears the best-price margin—are retail bettors who overpay for longshots and slower individual bookmakers whose pre-closing prices on underpriced outcomes lag sharper venues.

Three forces work against the claim:

- **The margin may exceed the bias.** Snowberg and Wolfers (2010) themselves warn that even favourites lost 5.5% in U.S. horse races once the track take was paid, and no simple rule profited. Football bookmakers' best-price overround is much smaller than a racetrack take (often 1% to 3%), which makes the test worth running, but modern online markets are also sharper.
- **Differences across divisions and time.** Angelini and De Angelis (2019) found a significant best-odds slope in Portugal (`P1`, $p = 0.014$) but weak or nonlinear curves in England, and `docs/tickers/E3.md` notes that League Two (`E3`) showed no favourite–longshot bias at Pinnacle's close (and a slightly negative linear slope). Fitting one $a_d$ per division lets each league adapt—including learning $a_d \approx 1$ (few or no bets) or $a_d > 1$ (reverse bias)—but finite-sample estimation noise in $\hat{a}_d$ can still trigger unprofitable bets when true distortion is near zero.
- **Pre-closing adverse selection.** Pre-closing odds in `football-data.co.uk` are collected on Friday or Tuesday afternoons, before final lineups and late sharp action. A price that looks high before the close can be a stale quote or a market moving against that outcome.

This is a distinct explore strategy rather than a revision of `football-flb-calibration`. That family implements Angelini and De Angelis's (2019) linear weighted least-squares forecast-error regression on Home and Away unscaled inverse `Max` odds (dropping draws); this unit tests Snowberg and Wolfers's (2010) nonlinear structural Prelec probability-weighting inversion across all three outcomes jointly, fitted by three-way proper log-loss minimization on individual bookmakers' best pre-closing prices across the draw's five suggested divisions.

### The sources

- **Main source:** Erik Snowberg and Justin Wolfers (2010), "Explaining the Favorite–Long Shot Bias: Is it Risk-Love or Misperceptions?", *Journal of Political Economy* 118(4), pp. 723–746 (`docs/literature/favourite-longshot-bias.md`). The paper's Jockey Club data cover U.S. races from 1992 to 2001 (`sample_end: 2001`), and the article was published in 2010 (`published: 2010`). It estimates Prelec's parameter $a = 0.928$, and the repo review explicitly recommends testing Prelec inversion on registered betting markets rather than only removing the margin linearly.
- **Supporting sources already in `docs/literature/`:**
  - Giovanni Angelini and Luca De Angelis (2019), "Efficiency of online football betting markets", *International Journal of Forecasting* 35(2), pp. 712–721 (`docs/literature/football-betting-efficiency.md`): rejects linear efficiency curves via RESET tests in England and Italy and finds significant best-odds favourite–longshot bias in Portugal (`P1`).
  - Erik Štrumbelj (2014), "On determining probability forecasts from betting odds", *International Journal of Forecasting* 30(4), pp. 934–943 (`docs/literature/shin-betting-odds.md`): compares margin-removal methods and shows bookmakers load more margin onto longshots in smaller leagues.
  - Conor Walsh and Alok Joshi (2024), "Machine learning for sports betting: Should model selection be based on accuracy or calibration?", *Machine Learning with Applications* 16 (`docs/literature/calibration-sports-betting.md`): motivates selecting and scoring betting models by calibration and proper scoring rules.
  - `docs/literature/football-data.md`: documents pre-closing collection times and Pinnacle's stale odds from 23 July 2025 onward.

### What the dependency graph says

Nothing. `docs/tickers/E3.md` (section 4) confirms that `registry/graphs/all.json` and `registry/graphs/suggested-edges.json` have no edges into or out of `E3`, because the dependency graph reads daily price series and football match tables are not daily series. `P1`, `F2`, `D2`, and `E1` have no ticker reports yet and no nodes in the graph. This thesis uses no graph edges.

### The exact rule

- **Tickers:** `P1` (Portuguese Primeira Liga), `F2` (French Ligue 2), `D2` (German 2. Bundesliga), `E1` (English Championship), and `E3` (English League Two) from `football-data`, on pre-closing odds.
- **Eligible bookmakers:** the fourteen individual bookmakers in `football-data.co.uk` (`B365`, `1XB`, `BS`, `BW`, `GB`, `IW`, `LB`, `PS`, `SB`, `SJ`, `SO`, `SY`, `VC`, `WH`), excluding the `Avg` and `Max` summaries and the Betfair exchange (`BF`, `BFE`). Pinnacle (`PS`) is excluded on matches played on or after `2025-07-23`, when `football-data.co.uk` reports its odds became systematically out of date.
- **Best-price probabilities:** for each fixture where at least one eligible bookmaker quotes finite three-way pre-closing odds all strictly greater than 1.0, take for each outcome $k \in \{H, D, A\}$ the highest pre-closing price $o^{\text{best}}_k$ and its offering bookmaker across those eligible bookmakers. Compute the best-price booksum $\beta = \sum_{k=0}^{2} 1/o^{\text{best}}_k$ and normalized best-price probabilities $q_k = (1/o^{\text{best}}_k) / \beta$. Matches with $\beta < 1.0$ are excluded from both fitting and betting (they still receive the unweighted probability forecast $q$ for proper scoring).
- **Prelec inversion:** for a division's Prelec exponent $a_d \in [0.5, 1.5]$, compute
  $$\tilde{p}_k(a_d) = \exp\bigl(-(-\ln q_k)^{1/a_d}\bigr), \qquad \hat{p}_k(a_d) = \frac{\tilde{p}_k(a_d)}{\sum_{j=0}^{2} \tilde{p}_j(a_d)}.$$
- **Quarterly causal refitting (`horizon: quarterly`):** for each division independently, maintain all completed prior matches (strictly before the match date) with valid quotes and $\beta \ge 1.0$. Before a division reaches `min_matches: 500` such matches, set $\hat{a}_d = 1.0$ and place no bets. Once a division has at least `min_matches: 500` completed prior matches, fit
  $$\hat{a}_d = \arg\min_{a \in [0.5, 1.5]} \frac{1}{N_d} \sum_{i=1}^{N_d} \bigl(-\ln \hat{p}_{i, y_i}(a)\bigr)$$
  by golden-section search, and refit whenever at least `refit_days: 90` calendar days have elapsed since that division's previous fit.
- **Betting rule:** on each upcoming fixture with $\beta \ge 1.0$ and a fitted $\hat{a}_d$, compute expected value $\text{EV}_k = \hat{p}_k(\hat{a}_d) \cdot o^{\text{best}}_k - 1$ for $k \in \{H, D, A\}$. If $\max_k \text{EV}_k > 0$, bet 1 unit (`unit_stake: 0.01`, 1% of bankroll) on the single outcome with the largest $\text{EV}_k$ at that outcome's best eligible individual bookmaker's pre-closing price. Otherwise place no bet.
- **Benchmark:** `cash` (three-month Treasury bills, `DTB3`).
- **Parameters (fixed before testing):** `min_matches: 500`, `refit_days: 90`, `min_a: 0.5`, `max_a: 1.5`, `unit_stake: 0.01`.

### The result expected, and what would refute it

- **Expected:** Prelec inversion improves three-way calibration modestly over unweighted normalized pre-closing prices (closer to Shin de-margined closing odds on log loss and Brier score), and produces a positive return per unit staked and positive closing line value in divisions with persistent favourite–longshot bias (notably `P1`), yielding a positive net return above cash after 2010 (the paper's publication year). Given Snowberg and Wolfers's own warning that the bias did not clear the racetrack take and the historical efficiency of English divisions (`E1`, `E3`), the honest prior is cautious: any positive ROI is likely small and concentrated in subsets of divisions, and may fail to clear the bookmaker margin and statistical hurdles out of sample.
- **Refuted:** if return per unit staked is at or below zero, if mean closing line value against Shin de-margined closing odds is negative, if the bankroll fails to beat `cash` (`DTB3`) or fails DSR / StepM, if the post-2010 (after publication) excess return is at or below zero, or if the rule places too few bets to reach meaningful exposure.
