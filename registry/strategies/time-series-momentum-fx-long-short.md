# Time-series momentum, long and short, on seven major pairs timed by their excess return

A revision of `time-series-momentum-slow-weights`, from draw-1217035822 (a revise draw in the FX market at a monthly horizon). It is a new trial in the `time-series-momentum` family. Every earlier unit stays published unchanged. This thesis was written before any test.

## What failed so far

- `time-series-momentum-slow-weights` held six assets across markets, long or short on the sign of each one's 252-day return, weighted by inverse volatility over 252 days. Costs took 33% of its Sharpe ratio, over the trading-speed check's limit of a third, and its net Sharpe ratio of 0.48 trailed 1/N, which BTC-USD's rise dominates. Rerun over the family's trials, it was rejected.
- The family's FX trials (`time-series-momentum-long-capped-fx`, `-fx-both` and `-fx-excess`) were all long only and capped at a third. Each earned less than bills, with Sharpe ratios from −0.22 to −0.09. A long-only rule on dollar pairs holds bills when the dollar trends up against a pair, so it uses only half of each trend.
- No trial in this family has held the seven major pairs both long and short, as Moskowitz, Ooi and Pedersen do. `fx-majors-tsmom` (its own family) did, but weekly, in equal shares, and on the spot move only.

## The claim

The slow-weights rule, moved to the seven major dollar pairs and timed by each pair's excess return, earns more than bills after costs. Each pair is held long or short, so the book takes both sides of each trend. FX majors cost little to trade, so costs stay well under a third of the Sharpe ratio, which addresses what failed in `time-series-momentum-slow-weights`. The benchmark is bills, not a 1/N that one coin dominates.

## The mechanism

Moskowitz, Ooi and Pedersen find that each of their 12 currency pairs' past 12-month excess return predicts its next month's. Their explanation is that investors under-react to news at first and over-react later. In currencies, central banks move rates in slow cycles, and official flows and hedgers do not trade to make a profit. A pair's excess return is its spot move plus its carry, the short-rate gap that a forward position earns. The harness pays this carry on each held pair (#1081) and charges it on each short, so the signal must count it too: a pair whose spot is flat but whose carry is high has earned a positive excess return. Who loses: hedgers and official holders who trade against the trend for reasons other than return.

## The sources

- Moskowitz, Ooi and Pedersen (2012), "Time series momentum", reviewed in `docs/literature/time-series-momentum.md`. Sample end 2009, published 2012. Their currency leg uses forward returns, so its signal is the excess return, and they scale each position by its volatility.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), reviewed in `docs/literature/currency-momentum.md`, find most currency momentum outside the majors. This is the main reason to expect a weak result here.
- Carver, *Systematic Trading*, reviewed in `docs/literature/systematic-trading-carver.md`: costs should take less than a third of the Sharpe ratio.

## What the dependency graph says

No ticker report in `docs/tickers/` covers the seven pairs, so no reported edge predicts them. The rule uses no graph edge.

## The exact rule

`time-series-momentum-slow-weights`'s rule, with its tickers and its signal changed:

- Tickers: EURUSD, USDJPY, GBPUSD, AUDUSD, NZDUSD, USDCAD and USDCHF.
- At the start of each month, each pair's score is its return over the last 252 weekday bars plus its mean carry over the same 252 bars, divided by 100 (carry is in percent a year). This is the score expression of `time-series-momentum-long-capped-fx-excess`.
- Each pair is long if its score is above zero, and short if it is below.
- Weights are inverse to each pair's volatility over 252 bars, at a gross of 1, with no cap, as in `time-series-momentum-slow-weights`.
- Parameters: `lookback: 252`, `vol_window: 252`. No parameter was tuned.

The record starts when a year of each pair's carry is known, in 2003, as `time-series-momentum-long-capped-fx-excess`'s does.

## The result expected, and what refutes it

Expected: a small positive excess over bills after costs, a net Sharpe ratio above 0, and costs under a third of the Sharpe ratio before costs. The family has 28 trials already, so a deflated Sharpe ratio over the level isn't expected, and the likely verdict is rejected.

Refuted if the mean excess over bills after costs is 0 or less, or the net Sharpe ratio is 0 or less.
