# Common Shocks in Stocks and Bonds

## Citation

Anna Cieslak and Hao Pang, NBER 28184, December 2020, Journal of Financial Economics 2021. [Common Shocks in Stocks and Bonds](https://www.nber.org/system/files/working_papers/w28184/w28184.pdf#page=2). [DOI](https://doi.org/10.1016/j.jfineco.2021.06.008).

## Status

**Used.** The paper informs the stock and yield regime interpretation.

## Read

On 2026-12-31, AI read the working paper identification argument and Figure 5 variance decomposition. I did not estimate shock paths.

## Summary

**Claim.** Stock and yield moves can reflect changing risk compensation even when their signs resemble growth or monetary news.

**Method.** Use daily stock and two-, five- and ten-year yield innovations. Distinguish shocks by their relative effects along the curve. Growth and hedging news move stocks and yields together. Monetary and common premium shocks move them apart.

| Setting | Finding |
| --- | --- |
| 1983–2017 daily variance | Growth and policy explain about 80% at two years. Premium shocks explain about 80% at ten years |
| Equities | Nearly 60% premium news, about 25% growth and under 20% monetary news |

## Where the claims go beyond the evidence

**Limits.** These are unconditional variance shares. They give no probability that a particular large rally reflects policy. Sign restrictions leave several admissible decompositions.

## Use in this repo

**Application.** `registry/strategies/kalshi-fed-stock-move-yield-regime.yaml` uses a 63-day window. Rolling correlation describes recent conditions. It cannot classify today’s shock. Compare daily two-year and ten-year changes on rally and selloff days separately, using only releases before the bet.
