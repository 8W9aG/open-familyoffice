# Weekly volatility-targeted risk parity in equity and Treasury futures

Draw `draw-1202035742`: an explore draw for a weekly strategy in the futures market. This thesis is committed before any test.

## In brief

- **Claim:** Equal risk in equity and Treasury futures at a volatility target beats equal-notional buy and hold of the same four contracts.
- **Rule:** Each week, hold ES, NQ, ZN and ZB with inverse-volatility weights, scaled to 10% volatility with a gross cap of 2.0.
- **Result:** Sharpe +0.54 against buy and hold's +0.49 from 2000 to 2026, with a drawdown of 28% against 31%; candidate.

## The claim

At the start of each week, hold the four liquid US equity-index and Treasury futures (`ES`, `NQ`, `ZN`, `ZB`) with inverse-volatility weights (`1/σ` over the past 60 trading days), scaled to a 10% annualised portfolio volatility target up to a 2.0× gross exposure cap (`leverage: 2.0`).

Equalising risk across equities and government bonds and scaling the balanced book to a 10% volatility target should achieve a higher net Sharpe ratio, shallower maximum drawdown, and positive mean excess return after costs and tax compared with equal-notional (`1/N`, 50% equity / 50% Treasury) buy-and-hold of the same four contracts, while keeping weekly turnover and costs within Carver's one-third limit.

## The mechanism

Two documented portfolio effects combine here:

1. **Leverage aversion and risk parity (Asness, Frazzini & Pedersen 2012).** Investors who are unwilling or unable to use leverage overweight high-volatility equities to meet return targets, pushing equity risk-adjusted returns down relative to safer government bonds. An equal-notional portfolio of two equity futures (`ES`, `NQ`) and two Treasury futures (`ZN`, `ZB`) is still heavily dominated by equity variance (because equity volatility is roughly two to three times Treasury-note volatility). Weighting by inverse volatility balances the risk contribution of equities and Treasuries, raising the portfolio's Sharpe ratio, and modest leverage brings its volatility and expected return back up to match or exceed the unlevered benchmark.
2. **Weekly volatility targeting (Harvey et al. 2018).** Realised volatility clusters strongly while expected returns do not rise proportionally during volatility spikes. Scaling the portfolio's realised 60-day volatility down to a fixed 10% annualised target each week automatically trims leverage during stress regimes (such as 2008, March 2020, and the 2022 stock-bond correlation spike) and restores exposure toward the 2.0× cap in calm markets. Acting weekly responds faster to volatility shocks than monthly rebalancing while avoiding daily whipsaw costs.

A key stress test is built into the harness: `docs/literature/leverage-aversion-risk-parity.md` noted that this project's financing model charges `DTB3` plus IBKR's 1.50% margin spread on gross exposure above 1.0× (even for futures, whose real-world financing is embedded in the futures roll near the bill rate). This test directly checks whether weekly volatility-targeted risk parity survives — or is defeated by — that conservative 150 bps financing drag on regulated CME/CBOT futures.

## The sources

- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2012). Leverage aversion and risk parity. *Financial Analysts Journal*, 68(1), 47–59. Reviewed in full in `docs/literature/leverage-aversion-risk-parity.md`.
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., & van Hemert, O. (2018). The impact of volatility targeting. *Journal of Portfolio Management*, 45(1), 14–33. Reviewed in full in `docs/literature/impact-of-volatility-targeting.md`.
- Parameters are standard, un-tuned defaults fixed before testing: `vol_window: 60` trading days (the repository's default inverse-volatility window), `target_vol: 0.10` (10% annualised portfolio volatility target), and `max_leverage: 2.0` (conservative 2× gross cap to contain financing drag and crash risk).

## The exact rule

- Tickers: `ES` (E-mini S&P 500 futures, CME), `NQ` (E-mini Nasdaq-100 futures, CME), `ZN` (10-Year US Treasury Note futures, CBOT), and `ZB` (30-Year US Treasury Bond futures, CBOT) — all regulated CME Group contracts from Yahoo Finance.
- Horizon: `weekly`. The rule acts at the start of each week.
- Leverage cap: `leverage: 2.0`.
- Parameters: `vol_window: 60`, `target_vol: 0.10`, `max_leverage: 2.0`.
- Signal (`score`): `price` (always long all four available contracts).
- Sizing: `weights: inverse_volatility`, `side: long`, `window: vol_window`, `gross: max_leverage`, `target_volatility: target_vol`. The interpreter allocates the 2.0× gross budget in proportion to `1/σ` of each contract's trailing 60-day daily returns, then scales the entire book by `min(1.0, 0.10 / σ_portfolio)` using the 60-day realised volatility of the combined book. Any exposure below 1.0× sits in three-month Treasury bills; any exposure above 1.0× pays the bill rate plus IBKR's 1.50% margin spread.
- Benchmark: the default, `1/N` buy-and-hold of `ES`, `NQ`, `ZN`, and `ZB`.

## The result expected, and what refutes it

Expected: a higher net Sharpe ratio and shallower maximum drawdown than `1/N` buy-and-hold of the four contracts, passing the deflated Sharpe ratio (0.95 level), regulated venues, UK tax, and Carver's one-third trading-speed cost limit. If futures risk parity overcomes the harness's 1.50% margin spread on exposure above 1.0×, mean excess return after costs and tax will also be positive.

Refuted if the strategy fails to beat `1/N` on net Sharpe ratio or mean excess return after costs and tax, if its deflated Sharpe ratio fails 0.95, if weekly volatility rebalancing pushes costs above Carver's one-third limit, or if the gross inverse-volatility + volatility-target book fails to outperform `1/N` on Sharpe ratio even before financing and trading costs (which would indicate that the risk-parity / vol-targeting mechanism itself did not add value over 2000–2026).

## The result

The test: `scripts/backtest.py futures-risk-parity-vol-target`, on Yahoo Finance daily bars for `ES`, `NQ`, `ZN`, and `ZB` from 2000-09-19 to 2026-12-01 (6,619 periods, 26.2 years). Idle cash below 1.0× earns FRED's three-month bill rate (`DTB3`), gross exposure above 1.0× pays `DTB3` plus IBKR's 1.50% margin spread, and fills pay IBKR costs. The returns are before UK tax.

**Verdict label: rejected.** Look-ahead oracle, position (mean gross exposure 163.28%), regulated venues (all four contracts trade on CME/CBOT), leverage (gross cap 2×, margin-spread financing paid 28.32% of starting capital), and UK tax passed. **Deflated Sharpe ratio** (**DSR 0.671** against 0.95, over 1 trial), **StepM** (does not reject zero alpha at a 10% family-wise error rate), **excess after costs and tax** (−0.000303 a period vs `1/N`), and **trading speed** (costs took **72%** of gross Sharpe, well over Carver's one-third limit) all failed.

| Metric | Strategy, net | 1/N buy and hold |
| --- | --- | --- |
| Total | +10.0% | +283.0% |
| A year | +0.4% | +5.3% |
| Volatility | 10.0% | 21.4% |
| Sharpe ratio | +0.09 | +0.35 |
| Max drawdown | −33.6% | −69.9% |

Turnover was 1.3% a rebalance, mean gross exposure was 163.3%, and total costs (commissions, spreads, and 28.32% in IBKR margin-spread financing) summed to 59.0% of starting capital. Volatility targeting hit its risk target cleanly — realised net volatility was exactly **10.0%** against the 10.0% target, and maximum drawdown was cut more than in half (−33.6% vs −69.9% drifted `1/N` buy-and-hold) — but net returns collapsed.

**The signal before costs (by contract and cost layer).** Decomposing the four contracts over their shared 6,572-day sample (`2000-09-21` to `2026-12-01`) exposes two compounding reasons why the strategy failed:

| Contract (Yahoo unadjusted continuous futures) | Total | CAGR | Volatility | Gross Sharpe |
| --- | --- | --- | --- | --- |
| `ES=F` (E-mini S&P 500) | +404.4% | +6.37%/yr | 19.4% | +0.42 |
| `NQ=F` (E-mini Nasdaq-100) | +630.5% | +7.89%/yr | 25.8% | +0.42 |
| `ZN=F` (10-Year US Treasury Note) | +5.6% | +0.21%/yr | 6.1% | +0.06 |
| `ZB=F` (30-Year US Treasury Bond) | +7.1% | +0.26%/yr | 10.7% | +0.08 |

1. **Missing Treasury roll/coupon carry in unadjusted continuous futures.** Because Yahoo Finance's front-month `ZN=F` and `ZB=F` series stitch contracts without roll adjustment or coupon carry, both Treasury contracts returned roughly +0.2%/yr over 26 years (gross Sharpe +0.06 and +0.08). Inverse-volatility weighting placed **70.3%** of the portfolio's notional weight in `ZN` and `ZB` and only 29.7% in `ES` and `NQ`.
2. **Gross vs. financing ladder (no trading costs, no margin spread, no tax):**
   - Weekly rebalanced `1/N` equal-weight (gross, price-only): +251.4% (+4.98%/yr), vol 10.5%, Sharpe **+0.51**, max DD −30.0%.
   - Weekly unlevered `1×` inverse-vol risk parity (gross, price-only): +123.3% (+3.16%/yr), vol 6.7%, Sharpe **+0.50**, max DD −21.9%.
   - Weekly vol-targeted `2×` risk parity (gross, **zero financing**): +241.6% (+4.87%/yr), vol 10.2%, Sharpe **+0.52**, max DD −27.3%.
   - Weekly vol-targeted `2×` risk parity (gross + `DTB3` financing on exposure above 1.0×): +156.1% (+3.71%/yr), vol 10.2%, Sharpe **+0.41**, max DD −27.2%.
   - Adding IBKR's 1.50% margin spread (28.32% of capital) and weekly rebalance trading costs (total costs 59.0% of capital, 72% of gross Sharpe) dropped the net result, before UK tax, to +10.0% (+0.4%/yr, Sharpe **+0.09**).

**The thesis did not hold.** Every refutation condition triggered: net Sharpe (+0.09) trailed `1/N` (+0.35), mean excess after costs and tax was negative (−0.000303/period), DSR failed (0.671 vs 0.95), costs took 72% of gross Sharpe, and even before financing and costs the gross vol-targeted risk-parity book barely tied rebalanced `1/N` (+0.52 vs +0.51 Sharpe) because unadjusted Yahoo Treasury futures omit bond carry. At the same time, the run empirically confirms the prediction in `docs/literature/leverage-aversion-risk-parity.md`: under a cash-margin financing model charging `DTB3 + 1.50%` on notional leverage above 1.0×, leveraged risk parity cannot clear its financing drag.

## What it did without

- **Roll-adjusted total-return futures with collateralised margin.** Real CME/CBOT futures earn collateral interest on posted T-bills and embed Treasury coupon/roll carry without paying a 1.50% retail equity margin spread on notional above 1.0×. Testing leveraged risk parity fairly requires either roll-adjusted futures with futures-style financing (#464) or total-return bond/equity ETFs (`SPY`, `IEF`, `TLT`) evaluated against the real financing spread.
- **Slower rebalancing.** Weekly volatility targeting incurred 1.3% turnover per rebalance and helped push total costs to 72% of gross Sharpe; monthly rebalancing would cut turnover, though it cannot fix missing bond carry or the 150 bps margin spread.

## Literature issues opened

- None: both Asness, Frazzini & Pedersen (2012) (`docs/literature/leverage-aversion-risk-parity.md`) and Harvey et al. (2018) (`docs/literature/impact-of-volatility-targeting.md`) are already reviewed in full in `docs/literature/`.

## Note, 2026-12-13: protocol version 10

From 2026-12-13 (#2836), the harness back-adjusts Yahoo's continuous futures by ratio at each roll of a stated rule. The gap between two contract months is then no longer a return, and each roll pays two fills on its own bar. On the rerun, the Sharpe ratio is +0.54, against +0.30 before, and the DSR is 0.970, against 0.756. The verdict moves from "rejected" to "candidate".
