# Currency Strength Meter 8 Currencies

## Citation

09151993a, [Currency Strength Meter 8 Currencies](https://www.mql5.com/en/code/81333), MQL5 Code Base 81333, 20 December 2026. The source credits XPro by Xander.

## Status

**planned**. #5052 will check whether the available data support a faithful intraday comparison.

## Read

On 31 December 2026, a model read the public Code Base description and downloaded source directly. We inspected the calculation and defaults without running MetaTrader.

## Summary

The panel ranks USD, EUR, GBP, JPY, CHF, CAD, AUD and NZD.
It adds each pair’s simple percentage change to the base currency and subtracts it from the quote currency.
It averages each sum over available pairs and displays the strongest and weakest names.

| Setting | Source finding |
| --- | --- |
| Complete panel | 28 pairs, seven contributions per currency |
| Default change | Current hourly bar against 24 bars ago |
| Live update | Every ten seconds |

## Where the claims go beyond the evidence

**A changing sample.** The calculation skips unavailable prices and uses the current unfinished bar.
Different brokers can therefore produce different ranks. Negating a simple return also differs from calculating the reciprocal return.
The author describes a display and reports no trades.

## Use in this repo

**Separate momentum from carry.** `registry/strategies/fx-g10-momentum-1m-sort.yaml` uses seven dollar crosses, 21 weekday bars and carry.
It buys two and sells two. This panel includes USD and uses a shorter horizon.

**Freeze the comparison.** Require synchronized closed quotes, compare the widest pair with a dollar-based ranking and charge both spreads.
Daily FRED quotes cannot recover the intraday panel.
