# Weekly volatility-targeted risk parity in equity and Treasury futures

Draw `draw-1202035742`: an explore draw for a weekly strategy in the futures market. This thesis is committed before any test.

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
