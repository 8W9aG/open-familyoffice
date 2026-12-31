# Demand-Based Option Pricing

## Citation

Nicolae Gârleanu, Lasse Heje Pedersen and Allen M. Poteshman, Review of Financial Studies 22, advance access 25 February 2009. [Demand-Based Option Pricing](https://w4.stern.nyu.edu/facdir/lpederse/papers/DBOP.pdf#page=1).

## Status

**Not applicable.** The repo lacks the option customer positions needed to identify demand.

## Read

On 2026-12-31, AI read the paper’s model, position construction and index versus single-stock findings. I did not inspect the raw exchange records.

## Summary

**Claim.** Dealers charge more to absorb demand when hedging leaves inventory risk.

**Method.** Relate option valuation to end-user net positions. A dealer also prices exposure to related contracts through covariance of residual hedging errors.

| Setting | Finding |
| --- | --- |
| 1996–2001 end-user series | Investors hold net long S&P 500 options, particularly downside protection |
| Single stocks | End users hold a net short position overall |

## Where the claims go beyond the evidence

**Limits.** Inventory pressure can raise a quote without delivering a covered-call profit after jumps and trading costs. A net index position masks strike differences.

## Use in this repo

**Application.** `registry/strategies/covered-call-speculators-short.yaml` reads weekly E-mini futures positions over 156 weeks. A futures short could hedge a stock portfolio. The requested Cboe opening and closing records would separate option buyers from sellers. Keep the 2001 endpoint distinct from the strategy’s primary citation.
