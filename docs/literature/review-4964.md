# International Stock Return Predictability: What Is the Role of the United States?

## Citation

David E. Rapach, Jack K. Strauss and Guofu Zhou. Journal of Finance 68(4), 1633–1662, 2013. [Replication by Boriss Siliverstovs](https://ecomod.net/system/files/StockReturnPredictabilityGoodBad_V01.pdf?cookies=1), ETH Zurich, 10 November 2015. [International Stock Return Predictability: What Is the Role of the United States?](https://doi.org/10.1111/jofi.12041).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the authors’ indexed abstract and the replication PDF. It used replication table 1 for the numerical results. It did not obtain the full original article on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** US equity returns contain information about subsequent foreign returns. The reverse relation appears weaker.

**Method.** The original authors model news diffusion across countries. Siliverstovs reproduces columns 2 and 5 of table VII using out-of-sample R² and Clark–West tests.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| January 1985 through December 2010, out-of-sample R² in percent with p below 0.05 | Canada 1.304, France 1.520, Germany 1.572, Netherlands 3.805, Sweden 2.900, Switzerland 2.639 |
| Other countries, R² in percent | Australia −0.685, Italy 0.918, Japan 0.821, UK 0.286 |
| UK, full evaluation | p = 0.165 |
| UK, recessions / expansions | 5.652% / −1.013% |

## Where the claims go beyond the evidence

**Timing.** The accessible material did not establish the original adjustment for different market closing hours. Recession classifications may arrive later. A general country index says little about a specific property sector.

## Use in this repo

**Connection.** `registry/strategies/iukp-us-property-lead-weekly.md` takes a monthly signal into a weekly UK trade. The broad UK result offers weak support.

**Test.** Use `registry/datasets/yahoo-finance.yaml` for country funds after 2010. Trade only after the US close becomes available locally and repeat with an extra session of delay. The published results leave this extension open.
