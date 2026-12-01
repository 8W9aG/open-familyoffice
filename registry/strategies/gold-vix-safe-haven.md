# Gold safe-haven timing on VIX spikes

Draw `draw-1201223101`: an explore draw for a daily strategy in the commodities market. This thesis is committed before any test.

## The claim

Each trading day, hold `GLD` when the Cboe Volatility Index (`VIXCLS`) is more than one standard deviation above its trailing 252-day mean. Hold three-month Treasury bills otherwise. This rule captures gold's short-lived safe-haven bid during equity stress episodes while sitting in bills during calm markets, producing a higher Sharpe ratio and smaller drawdown than buying and holding `GLD`.

## The mechanism

Baur and Lucey (2010) distinguish a hedge (uncorrelated with stocks on average) from a safe haven (uncorrelated or negatively correlated with stocks during extreme market stress). Across US, UK and German markets they find that gold acts as a safe haven after extreme negative stock shocks, but only for a short window of about 15 trading days.

During sudden equity sell-offs, leveraged investors and risk-constrained funds liquidate equities and rotate capital into perceived stores of value such as gold and Treasury bills. That flight-to-safety flow bids gold up while implied equity volatility spikes. Once volatility normalises, the safe-haven bid fades and investors who buy gold late in the panic or hold through long flat cycles lose to those who step back into bills.

## The sources

- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? An analysis of stocks, bonds and gold. *The Financial Review* 45(2), 217–229. <https://doi.org/10.1111/j.1540-6288.2010.00244.x>. Only its citation, RePEc abstract and published summary findings (including the ~15-trading-day safe-haven horizon) were read here. A literature issue will be opened for a full review.
- The 252-day trailing z-score window (one trading year) and the 1-standard-deviation threshold are this thesis's own un-tuned choices. They define equity stress relative to the recent volatility regime so the rule fires during sharp spikes rather than staying permanently on or off across decades.

## The exact rule

- Tickers: `GLD` (SPDR Gold Shares), from Yahoo Finance.
- Datasets: `fred` / `VIXCLS` (Cboe Volatility Index close).
- Horizon: `daily`. The rule acts on each daily bar.
- Parameters: `window: 252`, `threshold: 1`.
- Signal (`score`): `price` (positive constant selection whenever `when` holds).
- Condition (`when`): `zscore(series(fred.VIXCLS), window) > $threshold`.
- Sizing: `weights: equal`, `side: long` (100% `GLD` when the condition holds, 100% three-month Treasury bills otherwise).
- Benchmark: the default, `GLD` bought and held.

## The result expected, and what refutes it

Expected: positive net excess return over Treasury bills on active days, a net Sharpe ratio above `GLD` buy-and-hold, a smaller maximum drawdown than `GLD`, and a mean gross exposure near 10% to 20%.

Refuted if the strategy's net Sharpe ratio is below `GLD` buy-and-hold, if its deflated Sharpe ratio fails the harness's 0.95 threshold, if its mean excess return over the benchmark after costs and tax is at or below zero, or if `GLD` falls rather than rises during VIX spikes (for example, during forced cash liquidations such as 2008 and March 2020).
