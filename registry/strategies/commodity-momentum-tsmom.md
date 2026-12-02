# Volatility-managed time-series commodity futures momentum, held a quarter

Draw `draw-1202123623`: a revise draw for a quarterly strategy in the futures market, revising `commodity-momentum-long-broad` (trial 4 in the `commodity-momentum` family). All prior family members (`commodity-momentum`, `commodity-momentum-long-broad`, and `commodity-momentum-vol-managed`) remain published unchanged. This thesis is committed before any test.

## What failed in `commodity-momentum-long-broad`

Trial 2 (`commodity-momentum-long-broad`) switched trial 1 (`commodity-momentum`, −97.0% net) to long-only multi-sector CME/CBOT/COMEX futures (`GC`, `SI`, `HG`, `ZC`, `ZW`, `ZS`, `LE`) ranked quarterly on trailing 252-day return (`top: 3`, `return(252) > 0`, 63-day inverse-volatility weights capped at 34%, benchmark `cash`). It moved net performance from −97.0% to +79.5% (+2.5% a year vs +1.9% cash), but failed `deflated Sharpe ratio` (DSR 0.290 over 3 trials), `StepM`, and `trading speed` (costs 164.8% of capital / 61% of gross Sharpe) while suffering a −76.6% max drawdown.

Crucially, the gross decomposition across both trial 2 (12-month sort) and trial 3 (`commodity-momentum-vol-managed`, 6-month risk-adjusted sort) isolated the exact root cause:

- **Cross-sectional `top: 3` tournament ranking destroyed gross return and inflated turnover.** In trial 2, the top-3 contracts underperformed unselected contracts by **−0.56%/quarter** (`t = −0.60`), leaving the gross portfolio at +7.53%/yr (Sharpe +0.42) vs **+9.87%/yr** (Sharpe +0.62) for passive 1/N across the same seven futures. In trial 3, a 6-month risk-adjusted `top: 3` sort widened that negative selection spread to **−1.31%/quarter** (`t = −1.46`). Rotating out of rank #3 into rank #4 each quarter generated substantial futures turnover for negative selection value.
- **Fast 63-day inverse-volatility weights and a 34% single-contract cap amplified drawdowns and rebalancing churn.** Holding at most three contracts at up to 34% each with fast 63-day vol weights left volatility at 17.6% and max drawdown at −76.6%. Trial 3 showed that adding a 10% portfolio volatility target cut max drawdown by 22 percentage points (−76.6% → −54.7%) and halved dollar costs (164.8% → 75.0%), even while handicapped by the 6-month `top: 3` sort.

## The claim

Replace cross-sectional `top: 3` ranking with pure **time-series momentum** across the same seven CME/CBOT/COMEX commodity futures (`GC`, `SI`, `HG`, `ZC`, `ZW`, `ZS`, `LE`) at the `quarterly` horizon, holding long **every** contract whose trailing 252-day return is strictly positive (`return(price, 252) > 0`). Weight qualifying contracts inversely by their slower 252-day volatility (`vol_window: 252`), cap each contract at `20%` (`cap: 0.20`) so bear markets with fewer than five uptrending commodities automatically park idle slots in three-month Treasury bills (`DTB3`), and scale total portfolio exposure down to a `10%` annualised volatility target (`target_volatility: 0.10`). Benchmark directly against `cash` (`DTB3`).

Removing `top: 3` eliminates cross-sectional rank-swap churn and lets the portfolio diversify across all 5–7 trending contracts during broad commodity expansions (capturing the broader +9.87%/yr gross commodity drift that `top: 3` left on the table), while the 252-day trend gate, 20% per-contract cap, slow 252-day inverse-vol weights, and 10% volatility target protect capital during multi-year commodity bear markets (2009–2019) and minimize quarterly turnover.

## The mechanism

Moskowitz, Ooi and Pedersen (2012) and Hurst, Ooi and Pedersen (2017) establish that **time-series (absolute) momentum** — going long each futures market independently based on its own trailing 12-month return — delivers stronger and more stable risk-adjusted returns in commodities than cross-sectional sorting across a small number of contracts. Because commodity supply adjustments (mine development, crop acreage, herd cycles) unfold over 12–24 months while short-term cross-sectional leadership rotates sharply between grains, metals, and livestock, a cross-sectional `top: 3` cut sells persistent moderate uptrends to chase stretched winners that mean-revert.

Pairing pure 12-month time-series trend gating with slow 252-day inverse-volatility weighting and a 10% volatility target (Barroso & Santa-Clara 2015; Harvey et al. 2018; Carver 2023) addresses both tails: each contract trades only when its own 12-month trend crosses zero, risk budgets remain balanced across low-vol (`GC`, `LE`) and high-vol (`SI`, `ZW`) commodities, and leverage contracts automatically when commodity volatility and range-estimated spreads spike.

Those who pay the premium are commercial producers hedging forward output and supply-chain consumers absorbing multi-quarter inventory imbalances across production cycles.

## The sources

- `commodity-momentum-long-broad` and `commodity-momentum-vol-managed` (this registry): trials 2 and 3 in the `commodity-momentum` family showing negative cross-sectional `top: 3` spreads (−0.56%/q at 12m, −1.31%/q at 6m), strong 1/N gross commodity drift (+9.87%/yr, Sharpe +0.62), and large drawdown/cost reductions from 10% volatility targeting.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (reviewed in `docs/literature/`).
- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing. *Journal of Portfolio Management* 44(1), 15–29 (literature issue #409).
- Miffre, J. and Rallis, G. (2007). Momentum strategies in commodity futures markets. *Journal of Banking & Finance* 31(6), 1863–1886 (literature issue #1071).
- Shen, Q., Szakmary, A. C. and Sharma, S. C. (2007). An examination of momentum strategies in commodity futures markets. *Journal of Futures Markets* 27(3), 227–256 (literature issue #1148).
- Barroso, P. and Santa-Clara, P. (2015). Momentum has its moments. *Journal of Financial Economics* 116(1), 111–120 (literature issue #1339).
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. and Van Hemert, O. (2018). The impact of volatility targeting. *Journal of Portfolio Management* (reviewed in `docs/literature/`).
- Carver, R. (2023). *Advanced Futures Trading Strategies* (reviewed in `docs/literature/`).
- All parameters (`lookback: 252`, `vol_window: 252`, `cap: 0.20`, `target_vol: 0.10`, no `top:`) follow standard literature defaults and prior family conventions fixed before testing.

## The exact rule

- Tickers: `[GC, SI, HG, ZC, ZW, ZS, LE]` (COMEX gold, silver, copper; CBOT corn, wheat, soybeans; CME live cattle), daily bars evaluated at the `quarterly` horizon.
- Family: `commodity-momentum` (trial 4 in the family, so DSR counts all 4 trials; #1217).
- Benchmark: `cash` (three-month Treasury bills, FRED `DTB3`).
- Parameters: `lookback: 252`, `vol_window: 252`, `cap: 0.20`, `target_vol: 0.10`, `zero: 0.0`.
- Signal (`score`): `return(price, 252)`.
- Condition (`when`): `return(price, 252) > 0`.
- Sizing: `weights: inverse_volatility`, `side: long`, `window: 252`, `cap: 0.20`, `target_volatility: 0.10` (no `top:` cross-sectional cut; all contracts with positive 252-day return are held, and any unallocated weight or volatility-scaled cash earns `DTB3`).

## The result expected, and what refutes it

Expected: materially lower turnover and trading costs than both trial 2 (164.8% of capital / 61% of gross Sharpe) and trial 3 (75.0% / 52%), aiming to bring costs closer to or below Carver's one-third limit; higher gross and net Sharpe ratio than trial 2 (+0.23 net) and trial 3 (+0.23 net) because removing `top: 3` removes the negative cross-sectional selection drag; positive gross spread between trending (`return(252) > 0`) and non-trending (`return(252) <= 0`) contract-quarters; max drawdown below trial 3's −54.7%; and higher DSR across all 4 family trials toward the 0.95 threshold.

Refuted if mean excess return over `cash` after costs and UK tax is at or below zero, if DSR over all 4 family trials stays below 0.95, if StepM fails to reject zero alpha, if `trading speed` still fails Carver's one-third cost limit under Yahoo's unadjusted futures rolls and range spreads, or if positive-trend (`return(252) > 0`) contract-quarters fail to outperform non-trending (`return(252) <= 0`) contract-quarters before costs.
