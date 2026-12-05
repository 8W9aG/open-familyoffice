# BTC and ETH unless the real yield rises and the coin's trend is down

Draw `draw-1205003201`: a revise draw for `crypto-real-yield-falling` (`strategies`, `crypto`, `monthly`). `crypto-real-yield-falling` and `crypto-real-yield-shock` stay published unchanged. This thesis is committed before any test.

## What failed in the family

- **`crypto-real-yield-falling`** held BTC-USD and ETH-USD only in months after the 10-year TIPS yield (`DFII10`) fell over 21 daily values. Its sign was wrong: the coins earned more after a small rise in the real yield than after a fall. The gate switched about every second month, and it missed most of 2017 and 2023. It was right only in the two bear markets, 2018 and 2022.
- **`crypto-real-yield-shock`** held the coins unless the real yield was more than 0.5 points above its value 126 daily values before. It kept the bull years, but its excess over 1/N was zero. It missed 2018, because the real yield never rose by 0.5 points over six months then. It held bills for most of 2023 while the coins rallied, because the real yield kept rising while the coins recovered.

So a real-yield gate alone was either too noisy (21 values) or too blunt (0.5 points). In both trials the gate was wrong when the coins rose while the real yield rose.

## The claim

A rise in the real yield hurts crypto only when the coin's own price confirms it. So hold each coin unless two things are both true: the real yield is higher than 126 daily values before, and the coin's close is below its mean over the last 304 daily bars (Faber's 10 months). Hold bills for that coin's half of the book only then. This exit should catch both 2018 and 2022, when the real yield rose and the coins fell, and keep the coins in 2023, when the real yield rose but the coins went up.

## The mechanism

As in `crypto-real-yield-falling`: crypto pays no cash flow, so a higher real discount rate makes its distant demand worth less today, and raises what a holder gives up. But Karau (2021) finds that a Fed tightening can raise bitcoin's price, so the real yield alone does not tell when the discount-rate effect wins. The coin's trend tells whether sellers are winning. A falling trend with a rising real yield is a tightening cycle that is draining demand. A rising trend with a rising real yield is demand that outweighs the rate. The losers are holders who keep crypto through a tightening cycle that the market already prices as bad for it.

The rule is the same as `crypto-dollar-falling-or-trend`, with the real yield in place of the dollar, and close to `crypto-faber-10m`, which exits on the trend alone. Faber's filter exits whenever the trend breaks. This rule exits only when the real yield also rises, so it should switch less and keep the coins through dips in easing cycles.

## The sources

- The family's two runs and their write-ups, which this revision addresses.
- Karau, S. (2021). Monetary policy and Bitcoin. Deutsche Bundesbank Discussion Paper No 41/2021 (#1735). It tests no trading rule.
- Faber, M. (2013). A Quantitative Approach to Tactical Asset Allocation, for the 10-month mean, as `crypto-faber-10m` uses it (304 daily bars, because coins trade every day).
- No source tests this combined rule, so the spec gets no `source`, and the backtest is not split at a source's date.
- The 126-value window is the one that `crypto-real-yield-shock` used. The limit is 0, so any rise counts. The 304-bar mean is `crypto-faber-10m`'s. All are fixed before the test, with no sweep.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Coinbase Exchange.
- Dataset: `fred` / `DFII10`, read at each bar as its last value visible then.
- Horizon: `monthly`.
- Parameters: `lookback: 126`, `zero: 0`, `window: 304`, `half: 0.5`.
- Score: `price`.
- When: `DFII10 − lag(DFII10, lookback) ≤ zero` or `price > mean(price, window)`, for each coin.
- Sizing: `weights: equal`, `side: long`, `cap: half`, so each coin has half the book when its gate is open, and that half is in bills when it is closed.
- Benchmark: `1/N` buy-and-hold of the two coins (the default).
- `family: crypto-real-yield-falling`.

## The result expected, and what refutes it

- **Expected:** the gate holds each coin most months, and holds bills for much of 2018 and 2022. A net Sharpe ratio above 1/N buy-and-hold and above `crypto-real-yield-shock`'s +1.02, a maximum drawdown smaller than 1/N's, and a positive mean excess over 1/N.
- **Refuted:** a net Sharpe ratio at or below 1/N buy-and-hold, a verdict of `rejected`, or a result no better than `crypto-faber-10m`'s trend filter alone (Sharpe +0.80, drawdown 63%) in both the Sharpe ratio and the drawdown. In that last case the real yield adds nothing to the trend. If the gain comes from only one of 2018 and 2022, that is one episode, not a rule, and the write-up reports it.
