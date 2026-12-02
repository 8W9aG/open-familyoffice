# Crypto 90-day time-series momentum on BTC and ETH, rebalanced weekly

Draw `draw-1202014129`: a revision draw for a weekly strategy in the crypto market, revising `crypto-momentum`. This thesis is committed before any test.

## The claim

At the start of each ISO week, hold `BTC-USD` and `ETH-USD` in equal shares whenever the coin's trailing 90-day (~3-month, 13-week) return is above zero, and hold three-month Treasury bills (`DTB3`) otherwise. Keep the exact same rule tree, tickers, weekly rebalance schedule, and `1/N` benchmark as `crypto-momentum`, changing only `lookback` from 7 days to 90 days (a clean single-parameter second trial in the same rule family).

This directly addresses the primary failure diagnosed in `crypto-momentum` (`candidate`, +16.8%/yr net vs +49.4%/yr `1/N`, Sharpe +0.56 vs +0.94, max drawdown −86.3% vs −83.4%): **turnover and trading costs destroyed the strategy.** With `lookback: 7`, `crypto-momentum` turned over 8.69% of the book every day, paid **1,703% of capital** in cumulative trading costs, and surrendered **82% of its gross Sharpe ratio** to costs (well over Carver's 33% limit). Lengthening the lookback from 1 week to 90 calendar days (~1 quarter) cuts signal whipsaws and turnover roughly five- to eight-fold while retaining weekly exit responsiveness when a major crypto bear market begins.

## The mechanism

Liu and Tsyvinski (2021) and Liu, Tsyvinski and Wu (2022) document strong time-series and cross-sectional return continuation in major cryptocurrencies, driven by retail investor attention waves, slow institutional adoption cycles, and leveraged momentum flows that amplify both multi-month bull runs and prolonged crypto winters (2018, 2022). However, because cryptocurrency bid-ask spreads and intraday volatility (captured by the harness's Abdi–Ranaldo daily CHL spread estimator) are much wider than in US equities, short 1-week lookbacks (`crypto-momentum`, 82% of gross Sharpe lost to costs) and daily 20-day moving averages (`crypto-trend-ma`, 94% of gross Sharpe lost to costs) churn capital faster than the signal can pay for itself.

Evaluating a 90-day trend signal once a week separates genuine multi-month bull/bear regimes from weekly noise: the strategy should stay invested through most of multi-month rallies with minimal turnover, step into three-month Treasury bills during prolonged 50%–80% crypto drawdowns, and bring trading costs well below Carver's one-third limit.

## The sources

- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies* 34(6), 2689–2727. Only its abstract and summary findings on cryptocurrency time-series momentum and investor attention were read here; a literature issue will be opened for a full review.
- Liu, Y., Tsyvinski, A. and Wu, X. (2022). Common risk factors in cryptocurrency. *Journal of Finance* 77(2), 1133–1177 (reviewed in `docs/literature/crypto-risk-factors.md`).
- Carver, R. (2015). *Systematic Trading* (reviewed in `docs/literature/systematic-trading-carver.md`), for the rule that trading costs should take less than a third of gross Sharpe ratio.
- `registry/strategies/crypto-momentum.yaml` (`backtests/crypto-momentum.json`), whose 7-day lookback lost 82% of gross Sharpe to costs.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Yahoo Finance.
- Horizon: `weekly` (rebalanced at the start of each ISO week).
- Parameters: `lookback: 90`, `zero: 0` (same parameter names and rule tree as `crypto-momentum`, so `spec.family(rule)` is identical).
- Signal (`score`): `price`.
- Condition (`when`): `gt(return(price, lookback), value(zero))`.
- Sizing: `weights: equal`, `side: long` (50% each when both coins have positive 90-day return; 100% in the single qualifying coin when only one qualifies; 100% three-month Treasury bills when neither qualifies).
- Benchmark: the default, `1/N` of `BTC-USD` and `ETH-USD` bought and held.

## The result expected, and what refutes it

Expected: a sharp drop in turnover and trading costs relative to `crypto-momentum` (costs falling from 82% of gross Sharpe to under Carver's 33% threshold), a higher net annualized return and net Sharpe ratio than `crypto-momentum` (+16.8%/yr, Sharpe +0.56), and a shallower maximum drawdown than `1/N` buy-and-hold (−83.4%). Because `BTC-USD` and `ETH-USD` are survivor coins that compounded at +49.4%/yr, beating `1/N` on raw mean return while sitting in cash during bear phases remains a high bar (so StepM / mean excess return over `1/N` may still fail even if risk-adjusted Sharpe improves substantially).

Refuted if trading costs still take more than a third of gross Sharpe ratio, if net Sharpe ratio fails to improve over `crypto-momentum`'s +0.56 or lags `1/N`'s +0.94, if gross weekly returns on positive-90d coin-weeks do not beat negative-90d coin-weeks, or if the deflated Sharpe ratio fails the harness's 0.95 level.
