# USDJPY Volume Surge

## Citation

Forszpaniak, account tomekforszpania, [USDJPY Volume Surge](https://www.mql5.com/en/code/81330), MQL5 Code Base 81330, 20 December 2026. Source file `USDJPY_VolumeSurge.mq5`.

## Status

**planned**. #5052 will check whether the available data support a faithful intraday comparison.

## Read

On 31 December 2026, a model read the public Code Base description and downloaded source directly. We inspected the calculation and defaults without running MetaTrader.

## Summary

The expert adviser buys USD/JPY after an unusually active completed hour.
It calculates a rank with average positions for ties and a standardized tick count. Both windows include the signal bar.
It checks the broker’s calendar and the next bar’s opening time.

| Setting | Source finding |
| --- | --- |
| Rank over 250 bars / standardized volume over 50 | Above 0.8 / above 1.3 |
| Calendar | Monday through Thursday, day below 28 |
| Server hours, signal / entry | 16 through 22 / 11 through 22 |
| Default position | 0.01 lots long |
| Stop / target | Four / two times the 14-bar ATR |
| Daily exit | 22:55 server time |

## Where the claims go beyond the evidence

**The windows intersect.** A signal at 22 would require entry at 23, outside the entry window.
Ordinary next-hour entries therefore run from 17 through 22. A time exit also changes the payoff ratio.
The listing supplies no independent test of the calendar restrictions.

## Use in this repo

**Check data compatibility.** `registry/strategies/usdjpy-gotobi-tokyo-fix.yaml` trades the same pair under a different calendar.
A futures volume record would count contracts in the opposite quote convention.
A faithful replay needs broker tick counts, the server clock and quotes at the forced exit.

**Control for drift.** Compare long exposure in matched hours with and without the volume filters. Count the day and weekday choices as trials.
