# For Real Estate, All Rate Rises Are Not Created Equal

## Citation

Bryan Reid, MSCI Research, 25 April 2018. [For Real Estate, All Rate Rises Are Not Created Equal](https://www.msci.com/research-and-insights/blog-post/for-real-estate-all-rate-rises-are-not-created-equal).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the MSCI article, scenario commentary and footnotes. It estimated the unlabeled bar heights from exhibit 1 on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Growth can lift rents enough to offset a higher discount rate. Stagflation can cut valuations and weaken rents together.

**Method.** Reid uses the Barra Integrated Model to compare growth with controlled inflation against a tightening cycle that induces recession. Private property carries no leverage in the model.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Strong growth | Listed property gains about 3% and private property about 2%. Bonds fall |
| Weak growth | Listed property loses about 10% versus roughly 4.5% for private property |

## Where the claims go beyond the evidence

**Scenarios.** The comparison gives neither event probabilities nor historical hit rates. Leverage can explain some of the difference. The chart gives no exact data labels.

## Use in this repo

**Connection.** `registry/strategies/vnq-real-yield-unpaid-rise.md` requires a real-time distinction. Using the property fund’s own trend can confuse price weakness with weak economic activity.

**Test.** Combine rising real yields with initial jobless claims available on each decision date via `registry/datasets/fred.yaml`. Compare VNQ excess returns over bills across rising and falling claims. Report every episode.
