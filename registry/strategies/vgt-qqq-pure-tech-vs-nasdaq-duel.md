## In brief

- **Claim:** Switching monthly between pure GICS Information Technology (`VGT`) and the Nasdaq-100 (`QQQ`) tests whether leadership persists between two 0.966-correlated mega-cap ETFs (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `VGT` or `QQQ` by 126-day return when its 200-day return is positive, scaled to 18% target vol; else bills.
- **Result:** Sharpe +0.48 against +0.36 for 1/N from 2000 to 2026, with a drawdown of 28% against 83%; candidate.

## Thesis

`VGT` excludes Amazon, Alphabet, and Meta under GICS sector rules, whereas `QQQ` includes them alongside non-tech Nasdaq issuers, yet their daily return correlation is 0.966 across 5,762 sessions. Monthly dual momentum measures whether the absolute trend gate and relative-strength switch beat `1/N` or suffer whipsaw across two nearly identical baskets.

## Result

From `2000-01-04` to `2026-12-24` (6,785 trading days), `vgt-qqq-pure-tech-vs-nasdaq-duel` returned +8.04%/yr at 15.87% volatility (Sharpe +0.481, max drawdown −28.31%, DSR 0.994), earning a `candidate` verdict and passing StepM. It beat `1/N` full-sample (+8.04% vs +7.85%, Sharpe +0.481 vs +0.361) and slashed drawdown by 54.6 percentage points (−28.31% vs −82.96%) by stepping into bills during the 2000–2002 Nasdaq bust (pre-2013 Sharpe +0.450 vs +0.125), but trailed `1/N` post-2013 OOS (+0.768 vs +0.974).

## Caveats

- Pre-2004 history reflects standalone `QQQ` trend filtering before `VGT` launched, which drove the StepM pass.
- Post-2013 OOS Sharpe (+0.768 vs +0.974) confirms that switching between two 0.966-correlated ETFs loses to static `1/N` outside a dot-com crash.
