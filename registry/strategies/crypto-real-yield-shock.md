# BTC and ETH except after a large rise in the real yield

Draw `draw-1203195649`: a revise draw for `crypto-real-yield-falling` (`strategies`, `crypto`, `monthly`). `crypto-real-yield-falling` stays published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** Only a large, lasting rise in the real yield hurts crypto, so step aside only then.
- **Rule:** At the start of each month, hold BTC-USD and ETH-USD unless FRED's 10-year TIPS yield is over 0.5 points above its value 126 days before, else bills.
- **Result:** Sharpe +1.02 against BTC-USD's +1.01 from 2015 to 2026, with a drawdown of 88% against 84%; candidate.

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

## The test

`uv run python scripts/backtest.py crypto-real-yield-shock`, on Coinbase Exchange's daily bars from 2015-08-02 to 2026-12-02 (4,141 periods), after the harness's estimated costs and before UK tax. The real yield is read as known at each bar. It is the second trial in the family, so the deflated Sharpe ratio counts two trials.

## The result

| | Strategy, net | BTC-USD bought and held | 1/N of BTC and ETH |
| --- | --- | --- | --- |
| Return a year | +62.7% | +60.1% | +57.5% |
| Sharpe ratio | +1.02 | +1.01 | +0.99 |
| Maximum drawdown | −87.6% | −83.8% | −88.7% |

The verdict is **candidate**. The deflated Sharpe ratio is 0.997, over the level of 0.95, over two trials. But StepM does not reject a zero alpha, and the mean excess over the benchmark after costs and tax is −0.003% a period, which is zero. The gate holds the coins 85% of the time. The harness's estimated costs still take 80% of the Sharpe ratio before costs, over Carver's limit of a third, as a warning.

**The thesis held only by its letter.** The net Sharpe ratio is +1.02, above `crypto-real-yield-falling`'s +0.50 and above 1/N's +0.99. But the margin over 1/N is 0.03, and the excess is zero. The drawdown is only one point smaller than 1/N's, and larger than BTC-USD's. The rule is close to buy-and-hold with one exit:

- **2022:** the gate held bills from May 2022 to March 2023, so it missed the falls of Terra in May and FTX in November. The strategy lost 20% in 2022.
- **2018:** the gate stayed in the coins all year, because the real yield never rose by 0.5 points over six months at a month start. The strategy lost 76%, as buy-and-hold did. So the rule missed one of the two bear markets that it was made for.
- **2023:** the gate held bills from January to March and from October to December, and missed the two rallies of that year. The strategy lost 3% in 2023.
- **2026:** the gate holds bills from August 2026, after a loss of 33% this year.

So the gain over buy-and-hold comes from one episode, 2022, and the missed rallies of 2023 give most of it back. As the refutation clause said, one episode is not a rule. The spec has no `source`, so there is no `after the source` check.

The family's second trial changes `crypto-real-yield-falling`'s verdict from candidate to rejected: its deflated Sharpe ratio, over two trials, falls from 0.952 to 0.848.

## What it had to do without

- Two coins, both survivors. The prices start in 2015, so the test has only three tightening cycles (2018, 2022, 2023).
- Spreads estimated from each bar's range (#1175), not quoted spreads. They take 80% of the Sharpe ratio before costs, although the gate switches only about once a year.
- One window of 126 values and one limit of 0.5 points, fixed before the test, with no sweep.

## Datasets that would make it better

Quoted bid-ask spreads for BTC and ETH (`coinbase-crypto-orderbook`, under `wanted`), at medium impact: the gate switches rarely, so better costs would change the Sharpe ratio less than for `crypto-real-yield-falling`.

## Literature issues opened

None. Karau (2021) is #1735 already, and this revision cites no new source.
