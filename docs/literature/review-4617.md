# Debt, Agency, and Management Contracts in REITs — The External Advisor Puzzle

## Citation

Dennis R. Capozza (Michigan) and Paul J. Seguin (Minnesota). Journal of Real Estate Finance and Economics 20(2), 91–116, 2000. [Earlier manuscript](https://websites.umich.edu/%7Ereecon/restate/faculty/Capozza/ad0498e.pdf), 27 April 1998. [Debt, Agency, and Management Contracts in REITs — The External Advisor Puzzle](https://deepblue.lib.umich.edu/handle/2027.42/47758).

## Status

**planned**. #5056 will compare financing exposures within dated peer groups.

## Read

On 2026-12-31, AI read the indexed journal abstract and earlier manuscript’s sample, expense tables and conclusions. The journal PDF was inaccessible. Detailed numbers below come from the manuscript.

## Summary

The authors compare externally advised US equity REITs with internally managed trusts. They relate contracts to leverage, borrowing costs, property cash flows and valuations. Fees tied to assets or property income can reward expansion even when debt costs exceed the property yield.

| Setting | Finding |
| --- | --- |
| 1985–92 | 75 trusts and 298 annual observations |
| Annual stock performance | External management lags by over seven percentage points |
| External versus internal, table 2 | Debt ratios 42.9% versus 32.3%. Interest expense over debt 9.00% versus 7.59% |
| General expenses over assets | 1.23% versus 1.09% |
| Estimated marginal borrowing penalty | 285 basis points for external management |

## Where the claims go beyond the evidence

**Denominators matter.** The borrowing coefficient differs from the raw average spread. Neither measures the share of the stock return gap directly. General expenses include more than advisory fees. Controlling for excess interest removes the significant valuation association. Contracts and financing choices can still share causes.

## Use in this repo

**Check the fee base.** `docs/tickers/SPINCO-1620393.md` reports that NXRT pays 1.00% of average real estate assets plus 0.20% for administration. The expansion incentive matters even though historical penalties need not persist.

**Build dated labels.** Use management agreements, proxies and 10-K disclosures from SEC acceptance onward. Track amendments and internalization. `registry/datasets/sec-text.yaml` lacks a proxy and agreement parser. Match property type, size, leverage and maturity before comparing costs.
