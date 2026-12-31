# Order Imbalance and Individual Stock Returns — Theory and Evidence

## Citation

Tarun Chordia, Emory, and Avanidhar Subrahmanyam, UCLA, draft of 7 October 2002, Journal of Financial Economics 2004. [Order Imbalance and Individual Stock Returns — Theory and Evidence](https://www.anderson.ucla.edu/documents/areas/fac/finance/36-00.pdf).

## Status

**Not applicable.** The Coinbase bar rule lacks trade initiator data.

## Read

On 2026-12-31, AI read the journal introduction and draft data and Table 7 through a research assistant. I did not inspect the tapes.

## Summary

**Claim.** Persistent order flow can push prices in the same direction on successive days.

**Method.** Use ISSM and TAQ for NYSE stocks in 1988–98. Sign trades against the quote midpoint at least five seconds earlier. Resolve ties by the last nonzero tick. Follow yesterday’s normalised net buyer count from open to close, crossing the spread both ways.

| Setting | Finding |
| --- | --- |
| Table 7 after spread | Mean 0.09% daily |
| Smallest versus largest quartile | 0.23% versus 0.03% |

## Where the claims go beyond the evidence

**Limits.** The authors warn that commissions can consume the gain. Portfolio averages cannot establish fills at size or predict a continuous coin market.

## Use in this repo

**Application.** `registry/strategies/crypto-signed-volume-band-hourly.yaml` assigns an entire hour’s volume the sign of its price change. A falling hour can contain net aggressive purchases. Compare with timestamped signed trades before transferring the daily result.
