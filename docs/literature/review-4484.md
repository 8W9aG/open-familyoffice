# Liquidity, Resiliency and Market Quality around Predictable Trades — Theory and Evidence

## Citation

Hendrik Bessembinder, Allen Carrion, Laura Tuttle and Kumar Venkataraman, Journal of Financial Economics 2016. [Liquidity, Resiliency and Market Quality around Predictable Trades — Theory and Evidence](https://www.ou.edu/content/dam/price/Finance/CFS/paper/pdf/Bessembinder%20Paper.pdf#page=31).

## Status

**Not applicable.** The order book window does not support a current roll-timing rule.

## Read

On 2026-12-31, AI read the working paper’s order book design, roll results and storage discussion. I did not examine confidential account IDs.

## Summary

**Claim.** Predictable fund rolls attract liquidity suppliers even when total execution costs remain high.

**Method.** Compare CME depth, quoted spreads and recovery after imbalances around US Oil Fund contract rolls with other sessions.

| Setting | Finding |
| --- | --- |
| March 2008 to February 2009 | Twelve monthly rolls, tighter spreads, more depth and faster recovery |
| Estimated annual execution cost | About 3% |
| Longer settlement history | January 1990 to December 2013 |

## Where the claims go beyond the evidence

**Limits.** Liquidity provision and advance positioning can coexist. Execution costs differ from storage and curve effects. Twelve observations from a crisis cannot establish costs under later fund policies.

## Use in this repo

**Application.** `registry/strategies/crude-roll-yield-filter.yaml` uses a 63-bar comparison. It cannot isolate execution costs. Mou’s index schedule in `docs/literature/goldman-roll.md` differs from a single fund roll. Match dated holdings with intraday quotes before attributing underperformance to predation.
