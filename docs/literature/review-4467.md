# Why You Should Never Use the Hodrick-Prescott Filter

## Citation

James D. Hamilton, working paper 2017, Review of Economics and Statistics 2018. [Why You Should Never Use the Hodrick-Prescott Filter](https://public.econ.duke.edu/~boller/Econ.883/Hamilton_wp_17.pdf#page=1).

## Status

**Not applicable.** A fixed change is only a special case of the proposed regression.

## Read

On 2026-12-31, AI read the draft’s filter analysis, regression proposal and random walk example. I did not reproduce the figures.

## Summary

**Claim.** Mechanical smoothing can create artificial dynamics and make endpoint estimates especially unreliable.

**Method.** Regress the observation eight quarters ahead on a constant, the current value and three quarterly lags. Date the residual at the target quarter. The horizon lets cyclical news accumulate.

| Setting | Finding |
| --- | --- |
| Quarterly recommendation | Eight quarters ahead using four levels |
| Driftless random walk | The forecast error reduces to the two-year change |

## Where the claims go beyond the evidence

**Limits.** A one-sided filter still changes serial dependence. With predictable drift or mean reversion, subtracting the old level need not remove the predictable part.

## Use in this repo

**Application.** Compare `registry/strategies/index-futures-output-gap.yaml` with an expanding forecast restricted to targets already observed. The 120-month mean removes a local average. It cannot estimate four separate lag coefficients. Use first-release industrial production for both methods.
