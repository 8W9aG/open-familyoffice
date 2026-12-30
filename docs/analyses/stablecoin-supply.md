# New stablecoins before a rise in bitcoin and ether

**Status:** the rule was written on 2026-12-30, before any price was read for this test. It ran once on the same day, and fails.

## Idea

Chi, Chu and Hao (arXiv 2411.06327) find that flows of the stablecoin `USDT` into exchanges come before gains in bitcoin and ether, within hours. Those flows aren't free to download. The supply of the stablecoins is free, by day. An issuer makes new coins when buyers bring dollars, so a jump in supply may be money on its way to other coins.

This is a different signal from the paper's, and slower.

## Rule ST1

- **Data:** Coin Metrics' free community files. The daily supply of `USDT` and `USDC`, and the daily prices of bitcoin and ether. The files are for non-commercial use.
- **Signal:** the growth in the two supplies together over 7 days, against its median over the last 180 days.
- **Rule:** hold bitcoin and ether in equal shares while the growth is above the median, else hold cash. A day's signal is traded at the close of the next day, UTC.
- **Size:** 20% a year of volatility over the volatility of the last 60 days, at most 100%.
- **Costs:** 15 basis points for each trade.
- **Pass, all needed:** from 2018, a monthly Sharpe ratio of +0.76 or more, and higher than that of the same coins at the same size without the signal. A ratio above 0 from 2023. One run.

## Result: fails

| | February 2016 to 2017 | From 2018 | From 2023 |
| --- | --- | --- | --- |
| **`ST1`** | +1.56 | **+0.48** (t = +1.4) | +0.79 |
| The same coins without the signal | +3.04 | +0.49 (t = +1.5) | +0.50 |

The rule holds coins on 42% of the days, and does no better than holding them all the time. From 2023 it is ahead, but three years can't tell that from luck.
