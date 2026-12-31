# Large deviation theory and Cramér’s theorem

## Citation

@probnstat, [Large deviation theory and Cramér’s theorem](https://x.com/probnstat/status/2135082999314366939), X, 21 December 2026 UTC. No institutional affiliation or data accompany the explanation.

## Status

**not applicable**. The theorem does not supply finite-sample error rates for dependent portfolio returns.

## Read

On 31 December 2026, a model read the public post through FxTwitter. We did not evaluate the accompanying illustration or run a simulation.

## Summary

The post describes the exponential decay of a sample mean’s upper tail for independent, identically distributed observations.
It obtains the rate by maximizing the threshold times a tilt minus the log moment generating function.
It contrasts large departures with central limit fluctuations and mentions optimization.

## Where the claims go beyond the evidence

**Logarithmic accuracy.** The theorem gives a limit for the log probability divided by sample size.
It need not give an accurate probability ratio in a small sample.
The usual theorem needs exponential moments around zero. A heavy right tail can instead make a single large observation decisive.

## Use in this repo

**Do not infer drawdown odds.** `docs/soundness.md` addresses repeated strategy tests.
The mean of independent observations misses serial dependence, changing volatility and the order of losses.
The post supplies neither a fitted return law nor a correction for choosing a strategy.
