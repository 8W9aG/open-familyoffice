# The VIX Futures Basis — Evidence and Trading Strategies

## Citation

David P. Simon and Jim Campasano, working paper, 27 June 2012, [Journal of Derivatives 21(3), 2014, 54–69](https://doi.org/10.3905/jod.2014.21.3.054). [The VIX Futures Basis — Evidence and Trading Strategies](https://cassinicap.com/the-VIX-futures-basis.pdf#page=1).

## Status

**Not applicable.** The registry lacks the dated contract quotes for replication.

## Read

On 2026-12-31, AI read the PDF introduction, trading design, costs and results tables. The measurements below refer to the working paper.

## Summary

**Claim.** The futures premium predicts futures returns more reliably than changes in spot VIX.

**Method.** Divide the futures price less spot VIX by business days to settlement. Require at least ten days left. Sell above 0.10 points per day and buy below −0.10. Hedge with short and long E-mini contracts respectively.

| Setting | Finding |
| --- | --- |
| Forecast sample | January 2006 to December 2011 |
| Hedged shorts, five-day exits, 2007–11 | Mean USD 539, 55 wins and 27 losses, reported p = 0.007 |

## Where the claims go beyond the evidence

**Limits.** The simulation charges spreads and USD 3 round trip per contract. Early exits and hedge variants add trials. A single slope threshold in the main table gives no total search count.

## Use in this repo

**Application.** `registry/strategies/put-write-vix-curve.yaml` compares VIXCLS with VXVCLS and sells puts. Both are volatility indices. That comparison cannot recover roll per day. For #1342 retain the 2011 endpoint and 2012 draft date.
