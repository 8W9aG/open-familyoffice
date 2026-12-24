# Football favourite–longshot calibration (English Divisions)

Draw `draw-1202144651`: an explore draw for a quarterly strategy in the sports betting market. This thesis is committed before any code or test.

## In brief

- **Claim:** The favourite-longshot bias in the best odds of English football shows in the past forecast errors, so a bet on the biased odds returns more than its cost.
- **Rule:** Each quarter, fit the forecast error on past matches, and bet on Home or Away when the lower edge of the 95% efficiency band is above zero; else hold bills.
- **Result:** Sharpe is undefined from 2005 to 2026, as the rule placed no bet; rejected.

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
- Horizon: `quarterly` (`refit_days: 90` calendar days between causal WLS refits; evaluated match-by-match on blind pre-match fixtures in `open_familyoffice/betting/betting.py`).
- Benchmark: `cash` (`DTB3`), plus proper scoring against Shin de-margined closing odds, CLV, random-betting null, and favourite benchmark.
- Parameters: `bookmaker: Max`, `z_score: 1.96`, `unit_stake: 0.01`, `min_matches: 1000`, `refit_days: 90`.
- Probability forecast: on every upcoming match with `Max` pre-match odds, adjust Home and Away implied probabilities by $\hat{\alpha} + \hat{\beta} p_k$ (clipped into $(0, 1)$), set Draw probability to the remainder (clipped positive), and renormalize to sum to 1.0 for proper scoring against Shin closing odds.
- Betting rule: bet 1 unit (`1%` of bankroll) on Home ($k = 0$) or Away ($k = 2$) at `Max` pre-match odds whenever $\hat{\alpha} + \hat{\beta} p_k - 1.96 \cdot \text{SE}(\hat{\alpha} + \hat{\beta} p_k) > 0$.

## The result expected, and what refutes it

Expected: dramatically better probability calibration (log loss and Brier loss far closer to Shin closing odds than `dixon-coles-football`'s DM `z = +17.19`), far better ROI and CLV than `dixon-coles-football` (−7.74% ROI, −5.30% CLV) and the random-betting null, and a clean causal test of whether English `Max`-odds favourite–longshot bias generates positive net returns — especially during the 9-season out-of-sample period after Angelini and De Angelis's 2017 sample end. Given the literature review's caution that England's linear slope was weaker than Italy/Greece and that modern markets tighten over time, our honest prior is modest: either near-zero/small positive ROI on favourites at `Max` odds (potentially fragile to real-world stake limits) or zero/negative ROI once sharp closing lines tighten post-2017.

Refuted if the strategy fails DSR (0.95) or StepM against `cash`, if net bankroll return trails `DTB3` cash, if per-unit ROI is at or below zero, if mean CLV against Shin closing odds is negative, if calibrated probabilities lose significantly to Shin closing odds on log or Brier loss, or if post-2017 out-of-sample ROI turns negative (showing any `Max`-odds bias vanished after publication).

## The result

The test: `scripts/backtest.py football-flb-calibration`, running `open_familyoffice/strategies/football/calibration/football_flb_calibration.py` causally across English divisions `E0`–`E3` (`football-data`) with `bookmaker: Max`, `z_score: 1.96`, `min_matches: 1000`, and `refit_days: 90`. Because `football-data.co.uk` introduced the `MaxH`/`MaxD`/`MaxA` columns in the 2019/20 season (2019-08-02), the 1,000-match warmup completed on `2019-12-30`, evaluating **12,952 pure out-of-sample matches** across 1,280 match dates from `2019-12-30` to `2026-05-24` (100% after Angelini and De Angelis's 2017 sample end). Idle bankroll earned FRED `DTB3` (`cash` benchmark).

**Verdict label: rejected.** Look-ahead oracle, DSR (1.000 on cash returns), risk-free rate, crisis windows (covers 2020 Covid), betting margin (0.00% across 0 bets), and betting benchmarks (+0.00% vs random-betting null −2.68% and favourite −0.62%) passed, while **position** (**0.00%** mean gross exposure across **0 bets**, failing the 1% minimum exposure gate, #861), **StepM** (does not reject zero alpha), **excess after costs and tax** (**0.000000** a period over `cash`), **log score vs closing** (1.0221 vs Shin closing 1.0183, diff `+0.0038`, DM `z = +5.40`, `p < 0.001`), and **Brier score vs closing** (0.6130 vs 0.6104, diff `+0.0026`, DM `z = +5.50`, `p < 0.001`) all failed.

| Measure | `football-flb-calibration` (2019–2026, `Max`) | `dixon-coles-football` (2000–2026, `Avg`) | Benchmark / reference |
| --- | --- | --- | --- |
| Bets placed | 0 (over 12,952 matches) | 23,902 | — |
| Strategy ROI (per unit staked) | +0.00% | −7.74% | Random null (`Max`): −2.68% (margin 2.04%); Favourite (`Max`): −0.62% |
| Bankroll total / annualised | +19.9% (+2.9%/yr) | — | Cash (`DTB3`): +19.9% (+2.9%/yr) |
| Bankroll Sharpe (annualised) | +3.98 | −1.28 | Cash (`DTB3`): +3.98 |
| Log loss vs Shin closing | 1.0221 (diff +0.0038, DM `z = +5.40`) | 1.0406 (diff +0.0187, DM `z = +17.19`) | Shin closing (`n = 12,952`): 1.0183 |
| Brier loss vs Shin closing | 0.6130 (diff +0.0026, DM `z = +5.50`) | 0.6255 (diff +0.0125, DM `z = +17.49`) | Shin closing (`n = 12,952`): 0.6104 |

**The thesis was cleanly refuted as a profitable betting strategy, while validating Angelini and De Angelis's calibration test as a market-efficiency gate:**

- **Not once across seven modern seasons (`2019-12-30` to `2026-05-24`, 12,952 matches) did the 95% lower edge of the English `Max`-odds efficiency curve clear zero.** Rather than forcing negative-EV bets, the causal WLS rule sat in `DTB3` bills and refused every fixture.
- **Pre-match `Max` odds cut the proper-scoring gap to Shin closing odds by 80% relative to score-only Dixon–Coles** (+0.0038 vs +0.0187 log loss, DM `z = +5.40` vs `+17.19`), yet still trailed closing odds significantly because Friday/Tuesday pre-match quotes miss late lineup, injury, and sharp-money information priced in before kickoff.

## Full-sample WLS calibration across bookmakers, divisions, and odds bins

Fitting the exact Angelini and De Angelis (2019) match-clustered WLS regression across all 66,908 completed `E0`–`E3` matches confirms that modern English football markets exhibit **no exploitable linear favourite–longshot bias** on any bookmaker series:

| Bookmaker series | Matches (`E0`–`E3`) | Span | $\hat{\alpha}$ (SE) | $\hat{\beta}$ (SE, `t`-stat) | Max fitted curve | Max 95% lower bound |
| --- | --- | --- | --- | --- | --- | --- |
| `Max` (best pre-match) | 13,982 | 2019-08 to 2026-05 | −0.0018 (0.0084) | +0.0006 (0.0227, `t = +0.03`) | −0.0013 | −0.0052 |
| `Avg` (mean pre-match) | 13,982 | 2019-08 to 2026-05 | −0.0167 (0.0087) | −0.0030 (0.0226, `t = −0.13`) | −0.0169 | −0.0215 |
| `PS` (Pinnacle pre-match) | 26,955 | 2012-08 to 2026-01 | −0.0072 (0.0062) | −0.0045 (0.0165, `t = −0.28`) | −0.0074 | −0.0115 |
| `B365` (Bet365 pre-match) | 48,567 | 2002-08 to 2026-05 | −0.0099 (0.0047) | −0.0310 (0.0123, `t = −2.53`) | −0.0115 | −0.0196 |
| `WH` (William Hill pre-match) | 49,558 | 2000-08 to 2025-03 | −0.0225 (0.0048) | −0.0160 (0.0122, `t = −1.30`) | −0.0233 | −0.0301 |

Checking the five implied-probability bins across all 27,964 Home and Away `Max`-odds observations (2019–2026) confirms razor-sharp calibration from longshots to heavy favourites:

| `Max` implied probability bin | Observations | Mean implied `p` | Realized win rate | Calibration bias | Mean ROI (SE, `t`-stat) |
| --- | --- | --- | --- | --- | --- |
| `< 0.20` (longshots, odds > 5.0) | 3,011 | 14.57% | 14.35% | −0.22 pp | −2.50% (4.66%, `t = −0.54`) |
| `0.20–0.35` (underdogs) | 10,064 | 28.01% | 27.72% | −0.29 pp | −1.14% (1.62%, `t = −0.70`) |
| `0.35–0.50` (mid-range) | 9,422 | 41.71% | 41.64% | −0.07 pp | −0.15% (1.23%, `t = −0.12`) |
| `0.50–0.65` (favourites) | 4,291 | 55.93% | 55.95% | +0.02 pp | +0.02% (1.36%, `t = +0.02`) |
| `>= 0.65` (heavy favourites, odds ≤ 1.54) | 1,176 | 72.63% | 72.02% | −0.60 pp | −0.81% (1.83%, `t = −0.44`) |

- **Per-division `Max`-odds slopes (2019–2026):** `E0` (`n = 2,660`, $\hat{\beta} = -0.0282$, `t = -0.75`), `E1` (`n = 3,864`, $\hat{\beta} = -0.0619$, `t = -1.31`), and `E3` (`n = 3,747`, $\hat{\beta} = -0.0305$, `t = -0.56`) all show negative slopes and negative 95% lower bounds. Only `E2` (`n = 3,711`, $\hat{\beta} = +0.1215$, `t = +2.64`, `max_95_lower = +0.0152`) turned positive in-sample — a single-division fluctuation that cancels completely in the pooled English sample (`t = +0.03`).
- **Implication for sports betting research:** Modern English football fixed-odds markets (`E0`–`E3`) are calibrated within ~0.3 pp even at best-across-bookmakers `Max` quotes. Neither score-only models (`dixon-coles-football`) nor odds-level favourite–longshot calibration (`football-flb-calibration`) clear the market; any future English football strategy requires genuine non-price pre-closing information (such as lineups, injuries, or expected-goals shot data).

## What it did without

- **Pre-2019 best-odds history (`pinnacle-closing-lines-pre-2012`).** `football-data.co.uk` switched from `BbMx*` to `Max*` in 2019/20, so the `Max` evaluation covered 2019–2026 only (100% out-of-sample after Angelini & De Angelis's 2017 sample end), though Pinnacle (`PS`, 2012–2026) and Bet365 (`B365`, 2002–2026) confirm the same absence of exploitable positive FLB across 20+ seasons.
- **Executable exchange quotes (`wanted: exchange-executable-odds`).** Even had a narrow `Max`-odds edge appeared, real deployment requires executable Betfair Exchange liquidity and commission-adjusted fill prices rather than the single highest retail quote across 41 bookmakers.

## Literature issues opened

None new. Angelini & De Angelis (2019) is reviewed in `docs/literature/football-betting-efficiency.md`, and Shin (1991, 1993) is reviewed in `docs/literature/shin-betting-odds.md`.

**2026-12-03:** `football-flb-calibration-by-division` is a second trial in this family. It fits one curve for each division at the best individual bookmaker's price from 2002, and it also placed no bets. With two trials counted, this unit's verdict doesn't change.

**2026-12-06 (#1443):** Rerun after `BbAv`/`BbMx` (2005/06–2018/19) were mapped to `Avg`/`Max`. The evaluation span widened from `2019-12-30` to `2005-12-28..2026-05-24` (3,765 match dates). The rule still placed **0 bets** across all 21 seasons (bankroll +41.3% / +1.7%/yr matching `DTB3` cash, random-bet null −2.72%, favourite −1.43%, log loss 1.0253 vs Shin closing 1.0220 across 28,229 matches). Verdict remains `rejected`.
