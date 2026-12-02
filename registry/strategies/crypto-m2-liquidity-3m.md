# Crypto allocation on three-month US M2 growth

Draw `draw-1202034159`: a revise draw for `crypto-m2-liquidity` (`strategies`, `crypto`, `quarterly`). This thesis is committed before any test.

## The claim

At the start of each quarter, hold `BTC-USD` and `ETH-USD` in equal shares when trailing **three-month** US M2 money stock growth (`fred` `M2SL`, real-time ALFRED vintages) is above zero, and hold three-month Treasury bills otherwise.

This is a second trial in the exact rule family of `crypto-m2-liquidity` (changing only `lookback_months` from `12` to `3`, aligning the money-growth window with the quarterly rebalance horizon). Removing the nine-month base-effect lag of a 12-month window should let the filter exit into bills promptly when US broad money stops expanding and re-enter crypto promptly when quarterly M2 growth resumes, improving net Sharpe ratio, drawdown, and excess return over `1/N` buy-and-hold relative to `crypto-m2-liquidity`.

## The mechanism

In `crypto-m2-liquidity` (`candidate`, +42.0%/yr net vs +49.1%/yr `1/N`, Sharpe +0.86 vs +0.94, max drawdown −87.9% vs −83.4%, mean excess −0.005563/period, StepM fail), the trailing 12-month US M2 growth filter failed specifically because of **base-effect lag**:

1. Trailing 12-month M2 growth remained above zero throughout the entire 2022 monetary-tightening bear market, because elevated 2021 expansion took nearly a full year to roll out of the 12-month window.
2. When 12-month M2 growth finally turned negative, it kept the strategy in Treasury bills for five quarters from `2023-Q2` through `2024-Q2` — sitting out two major recovery quarters (+56.7% and +68.8% in `1/N` crypto) even after broad money had stabilized on a shorter horizon.

Monetary-liquidity models of asset pricing (Baks & Kramer 1999; Kokabian 2025) link scarce, zero-cash-flow assets to shifts in broad money supply. If liquidity contractions do hurt crypto returns in real time, a one-quarter (`lookback_months: 3`) M2 growth filter matches the quarterly decision clock directly: it detects outright monetary contraction two to three quarters earlier than a 12-month trailing average and returns to crypto as soon as broad money resumes expanding over a single quarter, without incurring the high trading costs of daily trend filters.

## The sources

- Kokabian, P. (2025). The M2-Bitcoin elasticity: A cointegration analysis (2015–2025). *Journal of Economics and Social Dynamics* (<https://doi.org/10.63721/25JESD0104>, preprint <https://doi.org/10.20944/preprints202506.1963>). Tracked for full review in #1095.
- Baks, K., & Kramer, C. (1999). Global liquidity and asset prices: Measurement, implications, and spillovers. *IMF Working Paper* WP/99/168. Only its citation and abstract findings were read here; a literature issue will be opened for a full review.
- `crypto-m2-liquidity` (this registry, draw `draw-1201230451`): the prior trial in this exact rule family (`lookback_months: 12`), whose `What it did without` section identified shorter-window M2 growth / deceleration as the natural follow-up trial.
- The three-month lookback (`lookback_months: 3`) is fixed before testing to match one calendar quarter, with no parameter sweep.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Yahoo Finance (unchanged from `crypto-m2-liquidity`).
- Datasets: `fred` / `M2SL` (US M2 money stock, monthly real-time ALFRED vintages).
- Horizon: `quarterly`. The rule acts at the start of each quarter.
- Parameters: `lookback_months: 3`, `zero: 0`.
- Signal (`score`): `price` (equal selection of all available coins whenever `when` holds).
- Condition (`when`): `return(series(fred.M2SL), lookback_months) > $zero` (identical AST to `crypto-m2-liquidity`, so the ledger counts this as trial 2 in the same family).
- Sizing: `weights: equal`, `side: long` (equal shares of `BTC-USD` and `ETH-USD` when trailing 3-month US M2 growth is positive; 100% three-month Treasury bills otherwise).
- Benchmark: the default, `1/N` buy-and-hold of `BTC-USD` and `ETH-USD`.

## The result expected, and what refutes it

Expected: compared with `crypto-m2-liquidity`, exiting earlier in the 2022 monetary contraction and re-entering earlier in 2023–2024 should raise mean excess return over `1/N` above zero, lift net Sharpe above `1/N`'s +0.94, reduce maximum drawdown below `1/N`'s −83.4%, pass `DSR` across 2 family trials, and keep trading costs well below Carver's one-third limit.

Refuted if mean excess return over `1/N` buy-and-hold after costs and tax remains at or below zero, if net Sharpe still trails `1/N`, if maximum drawdown is not meaningfully reduced, or if the gross quarterly return during negative three-month M2 quarters is no worse than during positive three-month M2 quarters (which would show that even quarterly US M2 contraction fails to time crypto bear markets).
