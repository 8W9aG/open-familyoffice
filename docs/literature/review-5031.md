# Lévy processes and the Lévy–Khintchine formula

## Citation

@probnstat, [Lévy processes and the Lévy–Khintchine formula](https://x.com/probnstat/status/2134895271238901893), X, 21 December 2026 UTC. No institutional affiliation or data accompany the explanation.

## Status

**not applicable**. The exposition specifies no return distribution to fit or test.

## Read

On 31 December 2026, a model read the public post through FxTwitter. We did not evaluate the accompanying illustration or run a simulation.

## Summary

The author defines processes starting at zero with stationary independent increments and continuity in probability.
The characteristic exponent combines drift, Brownian variance and a jump measure with compensation for small jumps.
Examples include Poisson arrivals, Brownian motion and stable noise for learning algorithms.

## Where the claims go beyond the evidence

**A family of laws.** Independent increments exclude persistent volatility clustering in the basic specification.
Stable laws below index two lack finite variance. The Brownian example has no jumps.
A possible escape from an optimization minimum gives no measured market forecast.

## Use in this repo

**Specify the model first.** A simulator would need a time step, jump intensity, size law and a comparison with historical blocks.
A Sharpe ratio needs finite variance. The visualization change in #4992 offers no calibration sample.
The post supplies no data for the evaluation in `docs/soundness.md`.
