# S&P 500 iron condor while the VIX is above realised volatility

## Claim

Holding the copied Cboe S&P 500 Iron Condor Index (`CBOE-CNDR`) at quarterly rebalances only when implied volatility exceeds realised volatility beats holding `CBOE-CNDR` unconditionally. It should raise the Sharpe ratio, cut drawdowns in volatility spikes, and keep positive excess return after option roll costs, spreads, and taxes.

## Mechanism

`CBOE-CNDR` holds Treasury bills and sells a 20-delta S&P 500 put and call each month. It also buys a 5-delta put and call as wings. That short iron condor collects the equity index variance risk premium. Institutional hedgers buy index options above expected realised variance to insure against market jumps and crashes (Carr and Wu, 2009).

Unconditional volatility sellers bear sharp losses when realised volatility surges past implied volatility. In those episodes, realised price swings exceed what option prices compensate for, and short-gamma books lose money rapidly. Stepping into Treasury bills when `VIXCLS` is at or below SPY's trailing 21-day realised volatility avoids selling volatility into active turbulence.

Bollerslev, Tauchen and Zhou (2009) find that the variance risk premium predicts aggregate US equity returns best at a one-quarter horizon. Rebalancing once a quarter matches that horizon. It also limits entry and exit spread costs (`9.8` bps on `CBOE-CNDR`, on top of `4.9` bps a month for rolling the options).

## Sources

- **Bollerslev, Tauchen and Zhou (2009)**, "Expected Stock Returns and Variance Risk Premia", *Review of Financial Studies* 22(11), pp. 4463–4492 (`docs/literature/expected-stock-returns-variance-risk-premia.md`). Sample end: `2007-12-31` (January 1990 through December 2007, 216 months). Published: `2009` (online `2009-02-12`, issue November 2009). The paper tests S&P 500 excess returns, not iron condors. Section 4.2.2 shows that comparing volatilities (`VIX` minus realised volatility) gives almost the same quarterly fit (`t = 2.75`, adjusted R² `6.51%`) as comparing variances (`t = 2.86`, adjusted R² `6.82%`).
- **Carr and Wu (2009)**, "Variance Risk Premiums", *Review of Financial Studies* 22(3), pp. 1311–1341 (`docs/literature/variance-risk-premiums.md`). Sample end: `2003-02-28` (January 1996 through February 2003). Published: `2009` (Advance Access `2008-04-10`). Documents the negative variance risk premium on S&P 500 index options.
- **Cboe S&P 500 Iron Condor Index (`CNDR`) methodology** (`registry/datasets/cboe-indices.yaml`, `registry/tickers/CBOE-CNDR.yaml`). Cboe began live calculation of `CNDR` in 2015. Daily values from `1986-06-20` to 2015 are Cboe back-tested history.

## What the dependency graph says

`CBOE-CNDR` does not appear in `registry/graphs/all.json` or `registry/graphs/suggested-edges.json`, and has no ticker report in `docs/tickers/` yet, because `cboe-indices` entered the registry on 2026-12-24 (#3925). This thesis uses no dependency-graph edge.

## Rule

At the start of each quarter, hold `CBOE-CNDR` (100% long) when FRED `VIXCLS` (as known then) exceeds SPY's annualised 21-day close-to-close realised volatility (`volatility(ticker(SPY), 21) * 1587.45`, where `1587.45 = 100 * sqrt(252)`). Hold three-month Treasury bills otherwise.

- **Universe:** `CBOE-CNDR`. The rule reads `SPY` for realised volatility and never holds it.
- **Benchmark:** `CBOE-CNDR` bought and held.
- **Parameters:** `window: 21`, `annual: 1587.45` (zero-crossing threshold, no fitted cutoff).
- **Costs:** Cboe monthly roll cost (`4.9` bps a third Friday while held), entry and exit spread (`9.8` bps), and default stock venue fees.

## Expected result and what refutes it

The strategy should earn positive mean excess return over `CBOE-CNDR` buy-and-hold and over Treasury bills. It should also achieve a higher Sharpe ratio and smaller maximum drawdown than `CBOE-CNDR`, and pass the exposure-null and deflated Sharpe ratio checks.

The thesis fails if any of these happen:

- Mean excess return over `CBOE-CNDR` or over Treasury bills is zero or negative after costs and tax.
- The Sharpe ratio does not beat `CBOE-CNDR`, or the strategy fails the exposure-null or multiple-testing checks.
- Any edge disappears after Bollerslev, Tauchen and Zhou's `2007-12-31` sample end, or after Cboe began live `CNDR` calculation in 2015.
