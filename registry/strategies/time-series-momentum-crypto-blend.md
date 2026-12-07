# Time-series momentum in BTC and ETH, on a vote of 1-, 3- and 12-month trends

## In brief

- **Claim:** A vote of 1-, 3- and 12-month trends turns at crypto's lows sooner than a 12-month trend, and beats holding BTC and ETH.
- **Rule:** Each month, hold each of BTC-USD and ETH-USD long if two of its 30-, 91- and 365-day returns are positive, else short, scaled down to 40% volatility.
- **Result:** Sharpe +0.56 against 1/N's +0.98 from 2016 to 2026, with a drawdown of 81% against 89%; rejected.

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

## The test

`uv run python scripts/backtest.py time-series-momentum-crypto-blend`, from 2016-08-02 to 2026-12-03 (3,776 daily periods), on Coinbase Exchange's prices, at Coinbase Advanced's fees and range-estimated spreads. The family `time-series-momentum` now has 17 trials, and each member's record was rerun to count them.

## The result

**Rejected.** The book made +19.4% a year with a Sharpe ratio of +0.56, against 1/N's +55.8% a year and +0.98. Its drawdown was 81%, against 1/N's 89%. Its deflated Sharpe ratio is 0.52 over 17 trials, against the level of 0.95. StepM does not reject a zero alpha, and its mean excess over the benchmark after costs is below 0.

Each calendar year, against the benchmark and the parent, `time-series-momentum-crypto`:

| Year | This book | Benchmark | Parent |
| --- | --- | --- | --- |
| 2016 (from August) | +58% | +15% | +58% |
| 2017 | +380% | +3,750% | +380% |
| 2018 | −14% | −80% | +15% |
| 2019 | +53% | +31% | −59% |
| 2020 | −42% | +389% | −18% |
| 2021 | +74% | +257% | +92% |
| 2022 | +30% | −67% | +36% |
| 2023 | −47% | +104% | −31% |
| 2024 | +56% | +65% | +78% |
| 2025 | −50% | −9% | −51% |
| 2026 (to 3 December) | +16% | −44% | +25% |

**The thesis did not hold.** The vote helped in the year it was made for: in 2019 the book made 53%, where the parent lost 59%. But the thesis also expected a smaller loss than the parent's in 2020 and 2023, and the book lost more in both: 42% against 18% in 2020, and 47% against 31% in 2023. It also did worse in 2018, with −14% against +15%. These are years of sharp falls and rebounds, where a 1- or 3-month return changes sign often. The record holds the book's returns, not its positions, so it doesn't show each turn. But the pattern fits the risk that the thesis named: the fast signals were whipsawed. Over the whole test the Sharpe ratio is +0.56, against the parent's +0.55 on the same data. So the faster signals traded one kind of loss for another, and added nothing.

The 40% volatility target did not hold the book near 40%. It measured 50%, as in the parent, because the scale reads the last 90 days.

**After the source.** 3,624 of the 3,776 periods are after Hurst, Ooi and Pedersen's sample end (2016-12-31). The Sharpe ratio there is +0.53, against the benchmark's +0.98. So the edge did not hold after the source, in this market.

## What the unit did without

- **The paper's mix.** The paper holds the equal mix of the three signals, so its position is a third of full size when the signals disagree. The grammar's `sign` side holds a full position, so this rule holds the sign of the mix. The mix would hold less in the months when the signals disagree, which are the whipsaw months above. It could cut the losses of 2020 and 2023, but the parent and this unit both lost in those years, so the mix would sit between two losing books.
- **A real short.** As in the parent, the harness charges a spot short its default borrow fee of 0.20% a year, not a perpetual future's funding. The YAML keeps the funding-rate dataset under `wanted`.
- **Two coins.** BTC and ETH are survivors, and two assets give the book little diversification. The paper's result comes from 67 markets.
- **Range-estimated spreads.** Coinbase's daily bars have no quoted spreads (#1175).

## Literature

No new issues. `docs/literature/century-of-trend-following.md` reviews Hurst, Ooi and Pedersen (2017), `docs/literature/time-series-momentum.md` reviews Moskowitz, Ooi and Pedersen (2012), and #1158 reviews Liu and Tsyvinski (2021).
