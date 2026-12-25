# Contract-Level Informational Efficiency in Prediction Markets

**Citation.** Cristina Bixhili (Independent Researcher). "Contract-Level Informational Efficiency in Prediction Markets: Measurable Ex Post, Not Predictable Ex Ante." Subtitle: "Evidence from 244 Kalshi markets." Preprint, Draft v1.0, September 2026, no venue given. SSRN 7673098 ([papers.ssrn.com](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7673098)). Issue #1984 notes an SSRN posting date of 4 November 2026, two months after the September 2026 header. The data come from a frozen Kalshi API snapshot (`apex_dataset_20260917.json`, 17 September 2026 UTC). The paper promises code, data and a signed pre-registration protocol, but prints `[Zenodo DOI: to be assigned on deposit.]` with no live link. No funding or conflict statement appears.

**Status.** **Planned.** #1753 adds Brier and log-loss reporting to `open_familyoffice/betting/event_replay.py`, and #2144 adds event-clustered inference for contract strategies. This paper supplies a Kalshi Brier reference point and shows how market-level folds manufacture false signals when contracts share events. No code in the repo uses it yet.

**Read.** Read on 2026-12-07 from the 1-page PDF (`ssrn-7673098.pdf`) that the maintainer attached to #1984, because SSRN returned 403. I extracted all 33.8 KB of text with `pypdf` and read every section verbatim. That covers the abstract, sections 1 to 7, all three inline tables, the reproducibility statement and the references. The PDF contains no embedded raster images, and I did not render or inspect Figures 1 to 3. I did not run the scripts because the PDF gives no repository link. I checked the arithmetic for climatological uncertainty, Murphy decomposition, Brier skill, cost shares, Bonferroni thresholds and the closed-form surprise identity.

## Summary

**Claim.** On 244 resolved Kalshi contracts in high-emotion categories, naive contrarian and momentum rules lose money because market prices already forecast well. A composite index measures contract-level efficiency after resolution. None of 13 canonical metrics or 18 pre-registered transition tests predicts that efficiency in advance.

**Method.**

- **The data.** A frozen snapshot holds 352 resolved binary contracts from Kalshi's public API across ten high-emotion series from 2024 to 2026. The series cover Tesla deliveries, TIME Person of the Year, Heisman Trophy, Eurovision and Nobel Peace and Literature. They also cover Ballon d'Or, NYC mayor, next James Bond and next Pope. Pre-declared filters require volume of at least 30 contracts, duration of at least 7 days and at least 8 traded days. Those filters leave 244 contracts across 21 distinct events. Longer-series subsets hold 227 contracts (at least 10 days) and 213 contracts (at least 12 days). Daily candles record mean trade price, bid and ask closes, volume and open interest. Only 46.8% of daily candles contain trades, while bid and ask closes cover 100%.
- **Execution and costs.** Three scenarios run: mid-price with no cost, mid-price with taker fees and bid–ask fills with taker fees. Kalshi's taker fee `0.07·C·P·(1−P)` applies across the whole history without per-order cent rounding, with no settlement fee and no market impact.
- **Strategies.** Four rules enter once at two-thirds of each contract's trading-day series, sized by quarter-Kelly and held to resolution. Mean-reversion fades a move of at least 0.02 from the first-half average. Momentum follows a 3-day move of at least 0.01. Favorite and longshot rules bet the extreme side with win probability set equal to price. Entry checks repeat at 50% and 75% of contract life. A separate full system (`APEX ZENITH`) adds a 0.0245 volatility floor, a 0.40 to 0.60 price band, a half-Kelly manager with an 8% cap and stops.
- **Benchmarks.** Binary Brier score `(p − o)²` evaluates market prices at several points in contract life against climatology and a constant 0.5 forecast. Murphy decomposition splits Brier into reliability, resolution and uncertainty. Category comparisons use skill `1 − BS / UNC` to remove base-rate differences.
- **Ex-ante tests.** Area 1 tests 13 first-half metrics against standardized outcome surprise `|o − p| / √(p(1 − p))`. Inference uses event-clustered bootstrap (5,000 replicates), event-grouped 5-fold cross-validation and Bonferroni `α = 0.05 / 13`. Two artifact checks test apparent hits: synthetic Gaussian-converging noise markets, and subtracting the exact calibrated expectation `2√(p(1 − p))` to form excess surprise. Area 2 runs a signed pre-registration protocol (v1.0, 17 September 2026) crossing 6 first-half indicators against 3 second-half targets (18 tests, Bonferroni `α = 0.05 / 18`). Those targets are daily jumps of at least 0.15, excess surprise and log volatility escalation.
- **Ex-post index.** Equal weights average percentile ranks of three contract components: convergence skill against the frozen first price, variance-ratio resistance `1 / (1 + |VR − 1|)` and random-walk-normalized signal-to-noise (300 simulations each). Nine alternative weighting schemes test rank stability.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Mean-reversion, mid (N = 109) | win rate, mean per $1 staked, 95% CI, compounded | 17.4%, −0.382, [−0.670, −0.045], −99.7% |
| Mean-reversion, fees and spread (N = 107) | win rate, mean per $1 staked, 95% CI, compounded | 15.9%, −0.494, [−0.759, −0.176], −99.8% |
| Mean-reversion loss split (−0.494) | strategy, taker fees, spread | −0.382 (77%), −0.059, −0.054 (23% costs) |
| Momentum, mid (N = 48) | win rate, mean (median) per $1, 95% CI, compounded | 20.8%, +0.494 (−1.000), [−0.771, +3.098], −86.2% |
| Momentum, fees and spread (N = 45) | win rate, mean (median) per $1, 95% CI, compounded | 15.6%, +0.409 (−1.058), [−0.891, +3.251], −92.7% |
| Favorite / longshot (any cost) | trades executed | 0 (zero Kelly edge by construction) |
| Full APEX ZENITH system (244 markets) | trades, wins, gross return, net return | 7, 4, −2.1%, −3.4% |
| Market price, two-thirds of life (n = 244) | binary Brier, climatology (19.3% YES), Murphy skill | 0.0717, 0.1555, +0.539 |
| Market price, life-averaged and final day | binary Brier | 0.0745, 0.0348 |
| Market price, Murphy split at two-thirds | reliability, resolution, uncertainty | 0.0060, 0.0911, 0.1555 |
| Market MAE from one-third to final day | MAE at 1/3, 1/2, 2/3, final day | 0.1749, 0.1557, 0.1469, 0.0846 |
| Series at two-thirds: KXTESLA (n = 72) | binary Brier, skill vs own base rate | 0.1064, +0.57 |
| Series at two-thirds: KXHEISMAN (n = 40) | binary Brier, skill vs own base rate | 0.0212, +0.13 |
| Series at two-thirds: KXTIME (n = 38) | binary Brier, skill vs own base rate | 0.1413, +0.06 |
| Series at two-thirds: KXEUROVISION (n = 48) | binary Brier, skill vs own base rate | 0.0420, −0.05 |
| Area 1: price decisiveness on raw surprise (n = 227) | r, p, group-CV R² (real vs synthetic) | −0.201, 0.0002, +0.21 (synthetic: −0.406, +0.06) |
| Area 1: price decisiveness on excess surprise | r, p, group-CV R² | +0.04, 0.49, −0.84 |
| Area 1: entropy, market folds vs event folds | out-of-sample R² | +0.028 vs −0.034 |
| Composite index (0 to 100), four large series | Heisman, Eurovision, TIME, Tesla | 58.2, 54.7, 49.7, 48.7 |
| Composite index, 9 weighting schemes | Spearman rank correlation | ≥ 0.952 (mean 0.985) |
| Area 2: 18 pre-registered transition tests (n = 213) | passing tests, strongest r (p), T1 jump AUCs | 0 of 18, +0.368 (0.0208), 0.271 to 0.529 |
| Exploratory index structure (n = 244) | PC1 variance share, bimodality coefficient | 40.4%, 0.19 (threshold 0.555) |

The closed-form surprise identity is exact: when `P(o = 1 | p) = p`, `E[|o − p| / √(p(1 − p))] = 2√(p(1 − p))`. That expectation falls toward zero as `p` nears 0 or 1, so any price-extremity metric correlates negatively with standardized surprise by arithmetic alone. The climatological uncertainty matches `47 / 244 = 19.26%`, which gives `0.1555`, and `1 − 0.0717 / 0.1555 = 0.5389`.

## Where the claims go beyond the evidence

**Twenty-one events cap every conclusion.** The 244 contracts belong to only 21 independent events, and all 40 Heisman contracts come from one race. That leaves low power for both the category comparisons and the 18 pre-registered null tests. The author states this explicitly and frames the null as "not detectable at this sample size".

**Domain selection and resolved-only survivorship narrow the sample.** The snapshot includes only markets resolved by 17 September 2026. It omits open long-dated contracts in multi-year series such as next James Bond or next Pope. The author also excluded Federal Reserve rate markets early on as information-driven. That creates a selection circularity that the paper discloses as a scope limit.

**The favorite–longshot rule never traded.** Because the specification sets estimated win probability equal to market price, Kelly sizing forces zero trades. Section 2 claims "no exploitable margin net of costs" on longshot overpricing, but Section 5.1 never runs a favorite or longshot strategy.

**Thin daily candles hide intraday dynamics and signed flow.** Only 46.8% of daily candles have trades, and the dataset holds no trade-level taker direction or order-book depth. The paper tests neither intraday jump fades nor order-flow rules, and it notes that machine-learning predictors lie outside its scope.

**Code, data and the pre-registration protocol are not yet posted.** The paper relies on its frozen snapshot and pre-registered protocol, but the Zenodo DOI is still a placeholder in Draft v1.0. No independent reader can yet inspect the scripts, the 13 metric definitions or the exact signed protocol.

**Minor inconsistencies in the manuscript.**

- Section 2 and Section 4 specify quarter-Kelly sizing with an 8% cap. Section 5.1 instead describes the full system as using a half-Kelly risk manager with an 8% cap.
- At two-thirds of contract life, the Murphy components yield `0.0060 − 0.0911 + 0.1555 = 0.0704`. That differs by 0.0013 from the unbinned Brier score of 0.0717, likely from binning, though the text omits the bin count.
- Section 5.4 calls 11 of 13 metrics "null outright". It then notes that 3 of those 11 show cluster-significant correlations with negative out-of-sample R².
- Section 5.3 reports directional accuracy on `n = 199` contracts (83 conditioned) without explaining why 45 of the 244 contracts drop out.

**Credit.** The paper is unusually candid. It discloses an earlier small-sample +414% backtest that vanished and admits the Federal Reserve exclusion circularity. It also reconstructs a lost concordance script openly, uses event-clustered inference throughout and pre-registers Area 2. Finally, it debunks its own Area 1 false positive with both synthetic controls and closed-form math.

## Use in this repo

**Independent support for the repo's rejected Kalshi and Polymarket price rules.** The harness rejected all seven Kalshi macro contrarian and momentum strategies in `registry/strategies/` over 2021 to 2026. The four fade and reversal units are `kalshi-daily-reversal` (Sharpe 0.30, DSR 0.702), `kalshi-daily-vwap-reversal` (Sharpe 0.53, DSR 0.866), `kalshi-hourly-jump-fade` (Sharpe 0.02, DSR 0.519) and `kalshi-taker-flow-fade` (Sharpe 0.40, DSR 0.838). The three Kalshi momentum units are `kalshi-momentum` (Sharpe 0.07, DSR 0.151), `kalshi-far-momentum` (Sharpe 0.51, DSR 0.489) and `kalshi-weekly-vwap-momentum` (Sharpe 0.04, DSR 0.128). The harness also rejected `polymarket-btc-weekly-momentum` (Sharpe 0.01, DSR 0.509). Those Kalshi rules trade macro series (`KALSHI-FED`, `KALSHI-CPI`, `KALSHI-PAYROLLS`, `KALSHI-GDP`) with 0.10 to 0.15 move thresholds, 2% fixed stakes and Kalshi's rounded taker fee (`open_familyoffice/costs/costs.py`, `up_to(0.07 * C * P * (1 - P), 0.01)`). Bixhili tests the opposite slice of Kalshi: ten high-emotion series, smaller thresholds (0.01 to 0.02) and quarter-Kelly sizing. She still finds heavy losses gross and net of fees. That strengthens our rejection of price-based contrarian and momentum rules on Kalshi, and counters the three-contract result in `polymarket-mean-reversion.md`.

**Implications for `polymarket-btc-monthly-taker-flow-fade` (paper trade, 28 positions).** None of Bixhili's 13 canonical metrics or 6 transition indicators separates inefficient contracts out-of-sample. Adding a price, volatility or entropy filter from this paper to gate fades therefore has no empirical support. Her daily candles hold no signed taker-flow imbalance, so her null does not directly test `papers/polymarket-btc-monthly-taker-flow-fade/README.md` (Sharpe 1.24, DSR 0.975, 19 wins in 28 settled positions). Her event-clustering result still sharpens that paper's own independence caveat. Its 28 settled positions sit across only 16 monthly Bitcoin events, and without its four best positions the return per dollar falls to −3.7%.

**Brier reference point and scale check for #1753.** Bixhili's market-price Brier of 0.0717 at two-thirds of contract life (0.0745 life-averaged, 0.0348 final day) uses the binary formula `(p − o)²`. In `open_familyoffice/evaluation/stats/scoring.py`, `brier((1 - p, p), outcome)` sums over both outcomes and runs from 0 to 2. On the repo's scale, 0.0717 equals **0.1434** and climatology 0.1555 equals 0.3110. Her cross-category table also shows that raw Brier confounds base rates: Eurovision's 0.0420 has negative Murphy skill (−0.05), while Tesla's 0.1064 has skill +0.57. In `open_familyoffice/evaluation/stats/scoring.py`, `compare` avoids that confound by testing paired score differences on the same filled events, and avoids skill scores because they are generally improper. Reporting the market's baseline Brier beside the paired difference in #1753 provides a grounded reference (recorded on #1753). Together with `prediction-market-calibration.md` and `crowd-wisdom-calibration.md`, Bixhili's monotonic MAE drop (0.1749 to 0.0846) also shows that Brier reports must note how far from resolution each entry occurred.

**Event-clustered inference for contract strategies (#2144).** Bixhili shows that pooling contracts within the same event under market-level folds turns an out-of-sample R² of −0.034 into a spurious +0.028. That echoes `crowd-wisdom-calibration.md` (event-clustered standard errors about 50 times naive trade errors) and `prediction-market-calibration.md` (competition-clustered bootstraps). Currently `open_familyoffice/betting/event_replay.py` and `open_familyoffice/evaluation/stats/scoring.py` do not group filled contracts by parent event. Follow-up issue #2144 tracks reporting distinct event counts and event-clustered errors for contract strategies.

**Reusable artifact check for future prediction-market studies.** Future repo studies that regress standardized surprise `|o − p| / √(p(1 − p))` on price-correlated features should subtract `2√(p(1 − p))` first. Testing against synthetic calibrated paths gives a second safeguard, so price extremity cannot masquerade as predictability.
