# Agency Conflicts in Closed-End Funds: The Case of Rights Offerings

## Citation

A. Khorana, S. Wahal and M. Zenner. Journal of Financial and Quantitative Analysis 37(2), 177–200, June 2002. [Agency Conflicts in Closed-End Funds: The Case of Rights Offerings](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/agency-conflicts-in-closedend-funds-the-case-of-rights-offerings/A9BD552704DEECFB4E2BC7E2627D42EC).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the Cambridge abstract and bibliographic record only on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Rights issues can expand fees while eroding shareholder value.

**Method.** The authors compare deviations from net asset value during offers. They examine adviser compensation, affiliated distributors and one detailed case.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| 1988–1998 | 120 closed-end fund offerings |
| Average valuation | Premium at announcement and discount during the offering |
| Larger adviser gains or affiliated brokers | Larger premium decline |

## Where the claims go beyond the evidence

**Execution.** A discount can widen because the portfolio rises. The abstract gives no borrow fees, entitlement costs or return distribution.

## Use in this repo

**Connection.** `docs/tickers/USA.md` cites this mechanism. `registry/strategies/rights-offering-funds-short.md` needs an executable price decline.

**Test.** Date the first public terms using `registry/datasets/sec-edgar.yaml`. Compare net returns with unaffected funds at similar premiums. Charge distributions, rights owed and borrow.
