# Quarterly volatility-managed spot crypto (BTC and ETH)

Draw `draw-1202141627`: an explore draw for a quarterly strategy in the crypto market. This thesis is committed before any test.

## The claim

At the start of each quarter, hold spot Bitcoin (`BTC-USD`) and Ether (`ETH-USD`) weighted inversely by their trailing 90-day (one-quarter) daily return volatility, and scale total crypto exposure down to a **40% annualized portfolio volatility target** (`min(1.0, 0.40 / sigma_90)`), parking scaled-out capital in three-month US Treasury bills (`DTB3`). Because gross exposure is capped at `1.0`, the rule never levers up during calm periods and only de-risks during high-volatility stress or mania regimes. Benchmark directly against `cash` (`DTB3`) in the harness while explicitly comparing risk-adjusted performance (Sharpe ratio, volatility, and maximum drawdown) against passive `1/N` (`BTC-USD`/`ETH-USD`) and `BTC-USD` buy-and-hold.

Unlike `bito-vol-managed` (which tested daily volatility scaling on a short 2021–2026 CME-futures ETF with contango roll drag and suffered 110% cost drag from daily turnover), evaluating **spot** `BTC-USD` and `ETH-USD` at the **quarterly** horizon spans 12+ years (2014–2026, four full crypto boom-bust cycles) with only four rebalances a year — keeping Yahoo range-estimated spread costs well inside Carver's one-third limit while capturing volatility clustering across major drawdowns (2018, 2020, 2022, 2026).

## The mechanism

Moreira and Muir (2017) and Harvey et al. (2018) establish that financial-asset volatility clusters strongly across quarters while expected returns do not rise proportionally with realized variance — and often turn negative during leverage-unwinding volatility spikes. Scaling risky exposure inversely with trailing realized volatility cuts left-tail drawdowns and improves the Sharpe ratio without estimating expected returns.

Spot cryptocurrencies exhibit some of the sharpest volatility clustering in liquid markets: annualized realized volatility swings from ~30%–40% during orderly accumulation phases to 80%–130% during speculative blow-offs and forced-liquidation crashes (2018, March 2020, May 2021, and May–November 2022). Weighting `BTC-USD` and `ETH-USD` inversely by trailing 90-day volatility prevents the more volatile Ether leg from dominating portfolio variance, while scaling the combined book to a 40% volatility target automatically shifts capital into three-month Treasury bills during violent liquidation regimes.

Those who lose to volatility management relative to static buy-and-hold are leveraged or unhedged crypto holders who absorb full 75%–85% drawdowns during forced-liquidation spikes when risk-adjusted compensation is lowest.

## The sources

- Moreira, A. and Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance* 72(4), 1611–1644 (reviewed in `docs/literature/volatility-managed-portfolios.md`).
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. and Van Hemert, O. (2018). The impact of volatility targeting. *Journal of Portfolio Management* 45(1), 14–33 (reviewed in `docs/literature/impact-of-volatility-targeting.md`).
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *Review of Financial Studies* 34(6), 2689–2727 (literature issue #1158).
- `bito-vol-managed` and `volatility-managed-spy` (this registry): prior daily/monthly volatility-management tests showing that daily rebalancing churns spreads in `BITO` (110% of gross Sharpe).
- Both parameters (`vol_window: 90` calendar days = one quarter for 24/7 crypto; `target_vol: 0.40` ≈ half of unconditional ~75%–80% crypto volatility) are un-tuned calendar/economic defaults fixed before testing.

## The exact rule

- Tickers: `[BTC-USD, ETH-USD]` (daily Yahoo Finance spot crypto closes; `BTC-USD` from 2014-09, `ETH-USD` from 2017-11).
- Horizon: `quarterly`.
- Benchmark: `cash` (three-month Treasury bills, FRED `DTB3`); `BTC-USD` buy-and-hold is checked automatically as the market competitor (#961), and passive `1/N` (`BTC-USD`/`ETH-USD`) is compared directly in the results.
- Parameters: `vol_window: 90`, `target_vol: 0.40`.
- Signal (`score`): `price`.
- Sizing: `weights: inverse_volatility`, `side: long`, `window: 90`, `target_volatility: 0.40` (unlevered gross cap `1.0`; scaled-out capital earns `DTB3`).

## The result expected, and what refutes it

Expected: annualized volatility near the 40% target (roughly half of passive `BTC-USD`/`ETH-USD`'s ~65%–75% volatility); sharply smaller maximum drawdown than `BTC-USD` buy-and-hold (−83%+) and `crypto-m2-liquidity` (−88%); low quarterly trading costs well within Carver's one-third limit (`trading speed` pass); higher net Sharpe ratio than passive `1/N` (`BTC-USD`/`ETH-USD`) and `BTC-USD` buy-and-hold; positive net excess return over `cash` (`DTB3`) after costs and UK tax; and DSR above 0.95 with StepM rejecting zero alpha (spanning 10+ years out-of-sample after Moreira & Muir's 2015 sample end).

Refuted if mean excess return over `cash` after costs and UK tax is at or below zero, if DSR fails 0.95 or StepM fails to reject zero alpha, if quarterly trading costs exceed Carver's one-third limit, or — crucially for Moreira and Muir's mechanism — if `crypto-vol-managed` fails to improve the Sharpe ratio relative to passive `1/N` (`BTC-USD`/`ETH-USD`) buy-and-hold or if high-volatility crypto quarters outperform low-volatility quarters before costs (showing that volatility scaling merely reduced average crypto exposure without improving risk-adjusted efficiency).
