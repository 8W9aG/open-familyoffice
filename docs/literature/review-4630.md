# Buying the Gap Up After a Weak Close

## Citation

Yuriy Matso, [From a Hunch to a Tested Rule](https://algofutures.substack.com/p/from-a-hunch-to-a-tested-rule-buying), Algo Futures, Substack, 22 December 2026. The author used TradeStation prices.

## Status

**planned**. #5052 can check the intraday data and execution requirements.

## Read

On 31 December 2026, a model read the public text, assumptions, checks and embedded Python. We did not obtain the original five-minute bars or inspect each chart.

## Summary

Matso buys one E-mini S&P 500 contract after a weak close below the 200-day average. The close must lie in the bottom fifth of its range.
The next opening gap must reach 0.25%. The code divides the adjusted point gap by the prior traded price.
It buys at 09:30 and sells at 16:00 Eastern, excluding short sessions.

| Setting | Source finding |
| --- | --- |
| Back-adjusted sample | 1997 through 22 December 2026 |
| Estimated round trip | $4.50 commission plus $25 slippage |
| Below the average | 207 trades, $72,144 net, 60% winners |
| Above the average | 280 trades, $6,948 loss |
| Profit factor / maximum drawdown below the average | 2.08 / $9,302 |
| Ten best trades | 56% of profits |

## Where the claims go beyond the evidence

**Same-price execution.** The opening print triggers the order and sets the fill. A fixed cost cannot show that the next quote was available.
Matso acknowledges seeing the full history during selection. A grid check on those years provides no independent trial.

## Use in this repo

**Test delayed execution.** Use `registry/datasets/databento-cme.yaml` from June 2010 and recompute each session before rolling.
Compare the first executable ask with the assumed open. Retain the rising-market control and scale returns by contract value.
The SPY setup in #3127 has a tighter closing threshold. Count both variants under `docs/soundness.md`.
