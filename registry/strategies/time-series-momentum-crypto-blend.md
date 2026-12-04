# Time-series momentum in BTC and ETH, on a vote of 1-, 3- and 12-month trends

## What failed in `time-series-momentum-crypto`

`time-series-momentum-crypto` held each of BTC-USD and ETH-USD long or short on the sign of its 12-month return. It was rejected, with a Sharpe ratio of +0.53 against 1/N's +1.01. Its short leg earned in the bear markets of 2018 and 2022, as its thesis expected. But a 12-month return stays below zero for months after a low. So the book was short at the start of each fast recovery: late 2015, 2019, early 2020 and 2023. It lost 62% in 2019 alone, and these losses were larger than the gains in the falls.

The 12-month signal was too slow to turn. This revision changes only the signal, and keeps the rest of the parent's rule.

## The claim

A vote of the 1-, 3- and 12-month trends earns more for each unit of risk than holding BTC-USD and ETH-USD, when the book holds only these two coins, long or short.

## The mechanism

- **A faster turn at the low.** The 1- and 3-month returns turn positive weeks or months after a low, while the 12-month return is still negative. When two of the three signals are positive, the book is long. So the book leaves its short soon after the turn, and does not hold it through the first months of a recovery.
- **The slow signal still holds in the long falls.** In a long bear market, all three signals are mostly negative, so the book stays short through most of 2018 and 2022, where the parent earned.
- **Under-reaction and herding.** Moskowitz, Ooi and Pedersen explain time-series momentum by slow reaction to news, then over-reaction. Liu and Tsyvinski (2021) find time-series momentum in crypto at horizons of one to eight weeks, which the 1-month signal is near.
- **Who loses.** Late buyers at the top of a cycle and holders who sell late in a fall, as for the parent.

## The sources

- **The main source:** Hurst, Ooi and Pedersen (2017), "A century of evidence on trend-following investing", *Journal of Portfolio Management* 44(1), pp. 15–29 ([docs/literature/century-of-trend-following.md](../../docs/literature/century-of-trend-following.md)). Its rule is an equal mix of 1-, 3- and 12-month time-series momentum. Its sample ends in 2016, and it was published in 2017.
- Moskowitz, Ooi and Pedersen (2012), "Time series momentum", the parent's source ([docs/literature/time-series-momentum.md](../../docs/literature/time-series-momentum.md)).
- Liu and Tsyvinski (2021), "Risks and returns of cryptocurrency", *Review of Financial Studies* (#1158).

## The rule

- **Tickers:** BTC-USD and ETH-USD, spot, from Coinbase Exchange.
- **Each month,** at the first bar of the month, read each coin's return over the last 30, 91 and 365 daily bars (1, 3 and 12 months, since crypto trades every day).
- **Side:** long a coin when two or more of its three returns are above 0, else short. This is the sign of the equal mix of the three signals' signs. The paper holds the mix itself, so its position can be a third of full size when the signals disagree. The grammar's `sign` side holds full size or nothing, so this rule holds the mix's sign.
- **Weights:** inverse to each coin's volatility over the last 90 daily bars, to a gross of 1, as in the parent.
- **Volatility target:** scale the whole book down to 40% a year on the same 90 bars, never up, as in the parent. The rest is in bills.
- **Parameters:** `fast: 30`, `medium: 91`, `slow: 365`, `vol_window: 90`, `target_vol: 0.40`, `zero: 0`, `half: 0.5`. The three lookbacks are the paper's, so this test adds no new choice there.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above 1/N's (about +1.0 from 2016 to 2026), with a smaller drawdown than 1/N's, and a smaller loss than the parent's in 2019, 2020 and 2023.
- **Refuted:** a Sharpe ratio at or below 1/N's. The faster signals may also turn the book too often in crypto's sharp swings, so that each turn pays the spread and the book is whipsawed. A Sharpe ratio not above the parent's +0.53 would show the fast signals add nothing.
