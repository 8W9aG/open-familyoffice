# Ten mathematical modules for a trading system

## Citation

@poxxwavve, [Chinese-language post](https://x.com/poxxwavve/status/2135355768404681030), X, 22 December 2026 UTC. The author proposes using Claude to generate Python.

## Status

**not applicable**. The module list leaves instruments, labels, fitting windows and execution undefined.

## Read

On 31 December 2026, a model read the complete Chinese text through FxTwitter and translated the examples. No implementation or trading log accompanied it.

## Summary

The author combines a Roll spread estimate, median pairwise slope and standardized residual with best-quote imbalance.
A logistic model estimates direction. Expected gains net of costs and an adaptive acceptance threshold determine entry.
Range volatility, fractional Kelly sizing and expected shortfall control exposure. The post suggests rolling tests and removing one module at a time.

| Setting | Source finding |
| --- | --- |
| Bid and ask sizes | 11 and 26 imply imbalance near −0.405 |
| Illustrative forecast horizon | 20 seconds |
| Example acceptance target | 20% |
| Tail calculation | Worst 250 of 10,000 losses |

## Where the claims go beyond the evidence

**Components lack a joint test.** Positive lag covariance makes the proposed Roll square root invalid.
Queue imbalance needs contemporaneous depth. A changing cutoff controls frequency without guaranteeing positive returns.
The tail example specifies neither a distribution nor simulation seeds.

## Use in this repo

**Check existing functions.** `open_familyoffice/overnight/counts.py` includes a Parkinson estimate. `open_familyoffice/sizing/weights.py` provides Kelly scaling.
Neither function supplies a fitted 20-second forecast.
Count every omission and selected combination under `docs/soundness.md`. Reserve untouched data for the final comparison.
