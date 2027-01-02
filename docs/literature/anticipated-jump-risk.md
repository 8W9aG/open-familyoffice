# The Anticipated Jump Risk Premium

## Citation

Rodrigo Hizmeri (Liverpool), Alexandros Kostakis (Liverpool and Alliance Manchester Business School) and Lucio Sarno (Cambridge and CEPR).
[The Anticipated Jump Risk Premium](https://doi.org/10.2139/ssrn.7774939).
SSRN preprint of 1 December 2026, posted 12 December. SSRN reports no specific grant or competing interests.
We found no public code or matched quote file.

## Status

**planned**. [Issue #5256](https://github.com/8W9aG/open-familyoffice/issues/5256) needs three option maturities to test the signal after June 2026.

## Read

On 2027-01-02 two AI readers checked the abstract and the supplied manuscript text.
We checked equations 7–8, sections 3 and 4, tables 1 and 6 and appendix table IA.3 directly.
We used no summary-only numbers. We did not inspect each plotted point or verify the underlying quotes.

## Summary

**Claim.** Investors earn more the day after the market prices a sharp increase in anticipated jump risk (AJR).
The authors interpret this as compensation for exposure to large moves.

**Method.** From 3 October 2016 through 30 June 2026 the authors sample Cboe SPXW quotes one minute before the close.
They use 15:59 Eastern or 12:59 on short sessions.
They exclude crossed quotes, quotes with both zero bid and zero volume, and violations of arbitrage bounds.
Put-call parity gives the forward for each expiry.
Let vi denote annual Black–Scholes implied variance from the call at that forward and Ti the time to expiry in years.

- T1 uses the shortest expiry, one or two trading days. From 11 May 2022 it always spans one day.
- T2 uses the longest expiry within 50–65 trading days. T3 uses the shortest within 110–167.
- Equation 7 estimates common variance as F = (T3 v3 − T2 v2) / (T3 − T2).
- Equation 8 gives AJR = T1 (v1 − F). It neglects anticipated jumps between T2 and T3.
- Subtract yesterday's AJR from today's. Rank **signed changes**. A large fall belongs in the lower tail.

The authors use Bloomberg index settlements and the one-month Treasury yield from FRED.
Table 6 tests next-day S&P 500 excess returns with Newey–West standard errors.

**Findings.** Table 6B uses percentiles from the full sample. Each t-statistic tests a mean against zero.

| Daily change in AJR | Days | Mean excess return (bp) | t |
| --- | ---: | ---: | ---: |
| All | 2,446 | 4.8 | 2.375 |
| Above percentile 75 | 612 | 22.4 | 3.673 |
| At or below percentile 75 | 1,834 | −1.0 | −0.365 |
| At or below percentile 25 | 611 | −4.9 | −0.770 |

Table 6A controls for the prior excess return and the change in common variance.
One standard deviation more in the AJR change predicts 22 bp more the next day (t = 4.47).
The prior return has t = −0.89. The authors also check announcement dates and omit each weekday in turn.

## Where the claims go beyond the evidence

**Timing.** A trader in 2016 could not know the full-sample cutoff.
A minute to process three expiries and trade leaves little room for delays.
The worst return in the upper group was −9.513%. The mean test measures neither the spread between groups nor profit after costs.

**Attribution.** The reversal control weakens a simple bounce explanation. It cannot establish why traders demand compensation.
Table IA.3 excludes both early pandemic turmoil and the mixed expiry period.
Across 1,036 observations the controlled estimate falls to 13 bp (t = 2.49).
Alone, short variance changes explain 1.10% of return variation against 1.06% for AJR changes, using adjusted R².

## Use in this repo

**Existing test.** The [weekly futures rule](../../registry/strategies/index-futures-vix-spike.md) holds ES and NQ after high VIX levels.
It earned a Sharpe ratio of 0.16 against 0.38 for holding both.
That test leaves daily changes open. VIXCLS and VIX1D alone lack the forward variance in equation 7.

**Public proxy.** Match [Cboe VIX1D closes](https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX1D_History.csv) to Yahoo Finance SPY by US session from 13 May 2022.
Use the first 661 daily changes through 2024 to fix the upper quartile by linear interpolation.
Round index levels to hundredths before subtraction. Test signal dates from 2 January 2025 through 29 December 2026.
The last exit falls on 30 December. All sessions match.

**Execution.** Gross uses SPY adjusted close to next adjusted close, including the overnight move.
For net, buy at the next open and sell at that close. Subtract 1 bp per side as an assumption.
Both columns show mean bp per trade before tax, without subtracting cash returns.

| Signal | Trades | Gross | Net |
| --- | ---: | ---: | ---: |
| All sessions | 499 | 5.45 | −0.90 |
| Rise above 1.52 points | 150 | 17.68 | 6.02 |
| Same rise after a SPY loss that session | 110 | 29.03 | 16.54 |
| Any SPY loss that session | 231 | 10.06 | 0.73 |
| Absolute change above 3.93 points | 144 | 19.76 | 2.50 |
| Rise above 3.93 | 80 | 37.81 | 11.25 |
| Fall beyond 3.93 | 64 | −2.80 | −8.44 |

**Fragility.** The signed rule requires 300 orders. Frequent short-term gains could add tax costs.
Omit the 9 April 2025 rebound and the signed mean falls to −1.43 bp net. The absolute rule falls to −5.29 bp.
For signals from July 2026, after the paper sample, the signed rule averages −26.99 bp net across 38 trades.
Trading all 126 sessions averages −10.11 bp net. This short retrospective check gives little support for trading the proxy.
Only matched AJR observations can establish how often the signals agree.
