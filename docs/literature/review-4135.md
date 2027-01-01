# Hedge Funds and the Treasury Cash-Futures Disconnect

## Citation

Daniel Barth, Federal Reserve Board, and R. Jay Kahn, Office of Financial Research, working paper 21-01, 15 July 2021 revision. [Hedge Funds and the Treasury Cash-Futures Disconnect](https://ewfs.org/wp-content/uploads/2022/01/171.pdf#page=1).

## Status

**Not applicable.** The public series cannot identify matched trades.

## Read

On 2026-12-31, AI read the PDF introduction, exposure estimates, repo regression and March account. I did not access confidential returns.

## Summary

**Claim.** Hedge funds finance Treasury notes through repo while promising delivery through futures. Funding stress can force them to sell.

**Method.** The authors combine regulatory fund exposures with repo and contract data. The spread regression spans 2010–20. The exposure plot covers 2013–20.

| Setting | Finding |
| --- | --- |
| Peak scale | Over USD 2 trillion gross exposure |
| March 2020 | Funds in the trade sold over USD 100 billion of Treasuries |

## Where the claims go beyond the evidence

**Limits.** The paper finds limited evidence that unwinding itself worsened liquidity. Gross positions double count offsetting risks. A short futures position alone reveals neither the note nor its financing.

## Use in this repo

**Application.** For `COT-ZN` and `registry/strategies/ief-treasury-hedging-pressure.yaml`, lag positions to release. Compare changes in leveraged shorts with repo stress. Label that pair a funding proxy. #3069 would need matched cash holdings to identify the basis. The first draft dates to 1 April 2021.
