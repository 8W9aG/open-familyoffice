# Investing in Chapter 11 Stocks: Trading, Value, and Performance

## Citation

Yuanzhi Li and Zhaodong Zhong. Journal of Financial Markets 16(1), 33–60, 2013. [Investing in Chapter 11 Stocks: Trading, Value, and Performance](https://ideas.repec.org/a/eee/finmar/v16y2013i1p33-60.html).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the authors’ abstract and publication details through RePEc only on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Old common shares can keep trading through bankruptcy despite severe average losses.

**Method.** The authors relate equity value to assets, volatility, interest rates, time and liabilities. They compare return dependence with matched stocks.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Higher assets, volatility, rates or expected duration | Higher equity value |
| Higher liabilities | Lower equity value |
| Greater uncertainty and tighter constraints on short sales | Larger losses |

## Where the claims go beyond the evidence

**Shorting.** The largest losses can coincide with unavailable borrow. The abstract supplies no executable short return or settlement ledger.

## Use in this repo

**Connection.** `docs/tickers/NES.md` distinguishes the original shares from the new claims in #5042. Losing a listing does not establish a zero payoff.

**Test.** Reconcile OTC symbol changes in `registry/datasets/alpha-vantage-prices.yaml` with dated plans from `registry/datasets/sec-edgar.yaml`. Record zero only when cancellation leaves no consideration. Preserve unresolved recoveries as missing.
