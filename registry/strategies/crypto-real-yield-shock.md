# BTC and ETH except after a large rise in the real yield

Draw `draw-1203195649`: a revise draw for `crypto-real-yield-falling` (`strategies`, `crypto`, `monthly`). `crypto-real-yield-falling` stays published unchanged. This thesis is committed before any test.

## What failed in `crypto-real-yield-falling`

It holds BTC-USD and ETH-USD each month when FRED's 10-year TIPS yield (`DFII10`) is lower than 21 daily values before, and bills otherwise. On Coinbase's prices its Sharpe ratio is +0.50 against BTC-USD's +1.01, a candidate only because the deflated Sharpe ratio is just over 0.95. Two things failed:

- **The gate switched about every second month** on small moves of the real yield. Estimated costs took 71% of the Sharpe ratio before costs.
- **The gate missed most of the bull years.** It held bills for 58% of 2017 and 75% of 2023. Over the test, the coins earned more in months after a small rise in the real yield than after a fall. The gate was right only in the two bear markets, 2018 and 2022, when the real yield rose by a large amount and stayed up.

## The claim

A small monthly move of the real yield says nothing about crypto's next month. A large, lasting rise does: it marks a tightening cycle that drains demand for long-duration risk assets. So hold the two coins by default, and hold bills only when the real yield is more than 50 basis points higher than 126 daily values before (about six months). This rule switches less often than `crypto-real-yield-falling`, keeps the coins in the bull years, and still steps aside in the large tightening cycles. Its net Sharpe ratio should be higher than both `crypto-real-yield-falling`'s and 1/N buy-and-hold's.

## The mechanism

As in `crypto-real-yield-falling`: crypto pays no cash flow, so its value rests on demand far in the future, which a higher real discount rate makes worth less today. A higher real yield also raises what a holder of a coin gives up. This account should hold for large, persistent changes, which change investors' required returns. It should not hold for monthly noise in the TIPS market. Karau (2021) finds that a Fed tightening shock raises bitcoin's price in the short run, which fits the failure of the 21-value gate. His result does not cover a sustained rise in real yields of half a percentage point or more.

The losers are holders who keep crypto through a tightening cycle, when leveraged buyers sell and the price falls further than the rate rise alone explains.

## The sources

- `crypto-real-yield-falling`'s run, and its write-up, which this revision addresses.
- Karau, S. (2021). Monetary policy and Bitcoin. Deutsche Bundesbank Discussion Paper No 41/2021 (#1735). It tests no trading rule, so the spec gets no `source`, and the backtest is not split at a source's date.
- The 126-value window and the 0.5 point limit are fixed before the test, as round values for a half year and half a percentage point, with no sweep.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Coinbase Exchange.
- Dataset: `fred` / `DFII10`, read at each bar as its last value visible then.
- Horizon: `monthly`.
- Parameters: `lookback: 126`, `limit: 0.5` (percentage points).
- Score: `price`, so every coin with a price is held when the gate is open.
- When: `DFII10 − lag(DFII10, lookback) < limit`.
- Sizing: `weights: equal`, `side: long`. Bills when the gate is closed.
- Benchmark: `1/N` buy-and-hold of the two coins (the default).
- `family: crypto-real-yield-falling`.

## The result expected, and what refutes it

- **Expected:** the gate holds the coins in most months, and holds bills for much of 2022. A net Sharpe ratio above `crypto-real-yield-falling`'s +0.50 and above 1/N buy-and-hold, with a smaller maximum drawdown and less of the Sharpe ratio taken by costs.
- **Refuted:** a net Sharpe ratio at or below 1/N buy-and-hold, or a verdict of `rejected`. If the gate gains only from 2022, that is one episode, not a rule, and the write-up reports it.
