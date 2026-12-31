# Betting on the Beat — Prediction Markets and the Switching Strike in Options

## Citation

Evangelos Drellias, Ilias Filippou, Fernando Zapatero and Zhaoque Zhou, SSRN 7810758, 11 December 2026, posted 22 December. [Betting on the Beat — Prediction Markets and the Switching Strike in Options](https://papers.ssrn.com/sol3/Delivery.cfm?abstractid=7810758&mirid=1). [DOI](https://doi.org/10.2139/ssrn.7810758).

## Status

**Not applicable.** A change to the MU rule requires coverage dates absent from the abstract.

## Read

On 2026-12-31, AI read the SSRN abstract and author record. I could not obtain the paper’s firm list, dates or estimates.

## Summary

**Claim.** Earnings contracts may draw some bullish traders away from calls.

**Method.** Compare same-day upside per dollar for a binary earnings payoff and a call spread. Compare strike-level trading in the same firms one year apart.

| Setting | Finding |
| --- | --- |
| Strikes where the contract offers more upside | Call volume falls while put volume shows no corresponding change |

## Where the claims go beyond the evidence

**Limits.** Volatility, earnings uncertainty and available strikes can change within a year. The comparison identifies neither individual migration nor superior prediction of a beat or a stock move.

## Use in this repo

**Application.** `registry/strategies/mu-options-put-call-spread.yaml` needs the first contract listing for MU before a split. Match event windows by moneyness. Score beat probabilities separately from stock direction. Keep the paper date distinct from contract introduction.
