# Dynamic Volume-Return Relation of Individual Stocks

## Citation

Guillermo Llorente, Roni Michaely, Gideon Saar and Jiang Wang, Review of Financial Studies 15, 2002, 1005–1047. [Dynamic Volume-Return Relation of Individual Stocks](https://web.mit.edu/wangj/www/pap/LlorenteMichaelySaarWang02.pdf#page=1).

## Status

**Used.** The paper qualifies the economic rationale for the existing XBI strategy.

## Read

On 2026-12-31, AI read the paper’s abstract, trading model and sample definition. I did not reproduce the TAQ estimates.

## Summary

**Claim.** The reason people trade determines whether a large move persists.

**Method.** The authors compare daily turnover and autocorrelation across NYSE and AMEX stocks with different information asymmetry. They use CRSP and TAQ from 1993 through 1998.

| Setting | Finding |
| --- | --- |
| Risk sharing | Returns tend to reverse |
| Private information | Returns tend to continue |

## Where the claims go beyond the evidence

**Limits.** The motive remains latent. A fund can combine portfolio rebalancing with information about several companies.

## Use in this repo

**Application.** `registry/strategies/xbi-high-volume-reversal.yaml` conditions on a loss and high share volume. Compare subsequent returns on dated biotech announcement days with other high-volume days. The strategy lists redemption data as missing. Its volume threshold cannot identify informed trades.
