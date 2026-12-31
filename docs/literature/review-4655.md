# Demand for Crash Insurance, Intermediary Constraints, and Risk Premia in Financial Markets

## Citation

Hui Chen, MIT, Scott Joslin, USC, and Sophie Xiaoyan Ni, Hong Kong Baptist and Lingnan universities. [Review of Financial Studies](https://doi.org/10.1093/rfs/hhy004) 32(1), 228–265, January 2019. Online 10 May 2018. [Demand for Crash Insurance, Intermediary Constraints, and Risk Premia in Financial Markets](https://www.nber.org/system/files/working_papers/w25573/w25573.pdf#page=2).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the journal record and NBER working paper 25573, including variable definitions and predictive regressions on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** When intermediaries face constraints, they supply less protection and investors demand larger risk premiums.

**Method.** The authors measure public net opening purchases of deep out-of-the-money SPX puts. They identify supply pressure when purchases and insurance prices move oppositely.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| January 1991 through December 2012 | 264 monthly observations. Strike at most 85% of spot |
| Normalization | Prior three months of average public SPX volume |
| One standard deviation drop in purchases during negative price–quantity months | Next three months’ log equity excess return rises 4.3 percentage points. Normalized measure gives 3 points |
| Corresponding regression R² | 24.7% and 12.3% |

## Where the claims go beyond the evidence

**Different payoffs.** Market excess returns over months do not measure the realized profit of selling puts tomorrow. Normalization substantially lowers fit. The sample ends 31 December 2012 for monthly splitting.

## Use in this repo

**Connection.** `registry/strategies/option-side-dealer-shares.md` uses relative bank returns. Neither those returns nor `registry/datasets/cboe-indices.yaml` identifies public opening trades.

**Test.** Obtain participant and opening flags before attempting replication. Test monthly stock returns and collateralized put returns separately. Hold out dates after online publication under #1342.
