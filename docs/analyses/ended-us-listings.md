# Foreign companies that end their US listing

**Status:** the rule was written on 2026-12-30, before any return after a listing's end was computed. Only the first and last dates, the number of prices and the mean trading of 30 shares had been read, to see that prices exist.

## Idea

A foreign company can leave the New York exchanges by choice. It files Form 25, and later Form 15F. Its US shares then trade over the counter. Some US holders may not keep such a share, so they sell in a hurry, although the company hasn't changed. A buyer after the end earns the way back.

**The main doubt, known now:** most of these shares can be exchanged for the company's shares at home. So the US price can't move far from the home price.

## Rule FD1

- **Event:** Form 25 from 2010 by a company that also filed a Form 15F. The symbol over the counter is matched by hand from the company's name, before any return is read.
- **Entry:** buy at the close of the tenth session after the filing, because the listing ends ten days after it. Hold 63 sessions, or to the last price.
- **Size:** 5% of the capital each, or equal shares of 100% when more than 20 are open. A share needs a price of USD 1 and a median of USD 100,000 a day in the five sessions before the entry.
- **Hedge:** sell short the one of `SPY`, `EFA` and `EEM` with the highest correlation over the last 252 sessions. The size is the share's beta to it, from 0 to 1.5.
- **Costs:** 30 basis points a share trade, 2 for each ETF trade, and 0.5% a year to borrow the ETF.
- **Pass, all needed:** from 2018, a monthly Sharpe ratio of +0.6 or more and a t-statistic of 2 or more. A ratio above 0 from 2023, and above 0 before 2018. One run.

## Result: fails

89 companies were matched by hand. 26 have no price at the entry, 29 are too small, and 34 have a trade.

| Version | From 2018 | t | From 2023 | 2010 to 2017 |
| --- | --- | --- | --- | --- |
| **After costs** | **+0.10** | **+0.3** | **+0.54** | **+0.24** |
| Before costs | +0.15 | +0.5 | +0.59 | +0.33 |

- **There are too few.** 15 trades from 2018 is about two a year. Their mean is +2.0% before costs, with a t-statistic of 0.4.
- **One choice made before the run:** a share with less than 120 sessions of its own history is hedged with `EFA`, one for one. The new symbol often starts on the day the listing ends.
- **Limit:** the companies without prices are left out, and some of those did badly.
