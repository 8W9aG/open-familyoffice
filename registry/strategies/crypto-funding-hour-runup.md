# Bitcoin and ether in the hour after each funding time, after a run-up

Draw `draw-1204062443`: a revise draw for an hourly strategy in the crypto market, of `crypto-funding-hour`. This thesis was written before any test.

## In brief

- **Claim:** Bitcoin and ether earn more in the hour after a perpetual-futures funding time when a 72-hour run-up suggests longs paid high funding.
- **Rule:** Hold BTC-USD or ETH-USD long, each in half the book, in the hour after 00:00, 08:00 and 16:00 UTC only when it rose over 5% in the 72 hours before, else bills.
- **Result:** Sharpe -13.79 against 1/N's +0.78 from 2015 to 2026, with a drawdown of 100% against 90%; rejected.

## The claim

The hour after a perpetual-futures funding time (00:00, 08:00 and 16:00 UTC) pays a premium only when longs paid a high funding rate at that settlement. A coin that rose over the last three days stands in for a high funding rate. So holding BTC-USD or ETH-USD long in the hour after each funding time, only when that coin rose more than 5% over the 72 hours before, earns a positive return before costs. Its Sharpe ratio is above that of `crypto-funding-hour`, which held that hour after every settlement.

## What failed in the unit that this revises

`crypto-funding-hour` held both coins in the hour after every settlement. It was rejected: its return before costs wasn't positive, so the hours after the funding times paid no premium. Its write-up named the missing piece: the mechanism needs positive funding, when longs pay, and the rule held whatever the funding rate was. A funding-rate history isn't registered. This revision uses a proxy for it, and changes nothing else.

## The mechanism

Funding is set from the perpetual's premium over spot. Schmeling, Schrimpf and Todorov find that crypto carry, the futures' premium over spot, comes mainly from "trend-chasing and attention by smaller investors seeking leveraged upside exposure to crypto assets in boom periods". So after a run-up, leveraged longs crowd in, the premium widens, and funding is high. That is when a long gains the most from closing just before a settlement and opening again just after it. If enough longs do this, they sell into the settlement and buy back in the hour after it. The rule holds through their buying. The ones who lose to it are the longs who pay the spread twice to skip one high funding payment.

## The sources

- Hansen, P. R., Kim, C. and Kimbrough, W. (2021). Periodicity in Cryptocurrency Volatility and Liquidity. arXiv:2109.12142. The main source, for the funding times and the spikes in volume and volatility at them. The sample ends on 31 May 2021. It was first posted on 24 September 2021. It reports volume and volatility, not returns.
- Schmeling, M., Schrimpf, A. and Todorov, K. (2023). Crypto carry. BIS Working Paper 1087. Published on 4 April 2023. For the link between trend-chasing in boom periods and a high premium of futures over spot. Its sample end could not be read, so it gives none here.
- Baur, Cahill, Godfrey and Liu (2019), as in `crypto-funding-hour`: time-of-day effects in bitcoin's returns that do not persist. The main reason to expect the claim to fail again.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on Coinbase Exchange's hourly bars. Family: `crypto-funding-hour`.
- Gate, for each coin on its own: act on the bars that start at 23:00, 07:00 and 15:00 UTC, as `crypto-funding-hour` does, so the book holds the hour from 00:00 to 01:00, from 08:00 to 09:00 and from 16:00 to 17:00 UTC. And the coin's return over its last 72 hourly bars is above 5% (`return(price, 72) > 0.05`).
- Sizing: equal weights, long only. A coin that passes the gate holds half the book. The rest is in bills.
- Benchmark: the default, 1/N of the two held long.
- Source split: Hansen, Kim and Kimbrough's sample end, 2021-05-31, as in the unit that this revises.

## The result expected, and what refutes it

Expected: a mean return in the held hours above zero before costs, and above the mean return before costs of `crypto-funding-hour`.

Refuted if the return before costs (the net total plus the costs) isn't above zero, or the mean return after costs is at or below zero, or the deflated Sharpe ratio, over the family's trials, is below the harness's level. The gate holds less often than the parent did, so the costs are smaller, but the coins' spreads are still range-estimated and overstated (#1175). The return before costs is the test of the mechanism.

## The result

The test: `scripts/backtest.py crypto-funding-hour-runup`, on Coinbase Exchange's hourly bars from 2015-01-04 to 2026-12-04 (104,452 periods), with idle cash at the three-month bill rate. ETH-USD starts on 2016-05-23.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's 2 trials. StepM doesn't reject a zero alpha.

| Metric | Strategy, net | 1/N of the two, held long |
| --- | --- | --- |
| A year | -99.7% | +39.7% |
| Sharpe ratio | -8.12 | +0.80 |
| Max drawdown | -100.0% | -90.2% |

The gate held a coin 3.3% of the hours, against 12.5% for `crypto-funding-hour`. So the run-up gate cut the trading by about three quarters. But each round trip still costs a range-estimated spread on an hourly bar (#1175), which is far larger than the hour's mean return. Costs decided the net result again.

**Before costs, the gate did what the thesis expected, but only before the source's date.** The harness's trading-speed check reports that the return before costs isn't positive. That check adds costs over the starting capital to returns over the current equity, so it can call a gross gain a loss once the equity has collapsed (#1583). So the mean gross return of the held hours was computed from the same hourly bars, outside the harness. It is the close of the hour held over the close of the bar before it:

| Hours held, mean gross return | BTC-USD | ETH-USD |
| --- | --- | --- |
| Every hour | +0.85 bp | +1.16 bp |
| The hour after each funding time (`crypto-funding-hour`) | +0.54 bp | +3.11 bp |
| The same, after a run-up over 5% (this unit) | +1.95 bp | +10.97 bp |
| This unit, to 2021-05-31 | +3.05 ± 2.93 bp (1,386 hours) | +19.88 ± 14.86 bp (1,518 hours) |
| This unit, from 2021-06-01 | -0.15 ± 2.63 bp (732 hours) | -1.96 ± 2.73 bp (1,046 hours) |

The ± is one standard error. Over the whole sample, the run-up gate raised the mean of the held hours above that of the parent's gate and of all hours, for both coins, as the thesis expected. But the gain sits in the years to May 2021, and is not significant there: ETH-USD's is mostly 2016 and 2017. From June 2021, in the years when Binance's perpetuals settle at these times, neither coin earned anything in the held hours.

**The thesis did not hold.** The mean return after costs is below zero and the deflated Sharpe ratio is below the level, either of which refutes it. The mechanism, a premium in the hour after a high funding payment, shows no edge in the span where it should be strongest.

**After the source.** The backtest is split at Hansen, Kim and Kimbrough's sample end, 2021-05-31. The Sharpe ratio was -7.03 before it, against 1/N's +1.27, and -18.83 after it, against 1/N's +0.38. The mean excess over the benchmark was negative on both sides, so there was no edge after the source's date. The gross means above say the same before costs.

## What it did without

- **The funding rate itself.** A 72-hour run-up over 5% is a proxy for high positive funding, from Schmeling, Schrimpf and Todorov's link between carry and trend-chasing. It is not the rate paid. A funding-rate history is recorded under `wanted`, as for `crypto-funding-hour`.
- **A quoted spread and a crypto cost model.** The coins' spreads come from the range estimator, which overstates them on hourly bars (#1175). With a few basis points of real spread, the net result would still be near zero after June 2021, because the gross mean is.
- **A sound before-costs measure in the harness.** See #1583. The gross means here were computed outside the harness.
- **Clean early data.** The data-quality check flags Coinbase's 2015 bars, as for `crypto-funding-hour`.

## Literature issues opened

- Issue #1916: Schmeling, Schrimpf and Todorov (2023), *Crypto carry*, BIS Working Paper 1087.
- Hansen, Kim and Kimbrough (2021) and Baur, Cahill, Godfrey and Liu (2019) are already issues #1729 and #1730.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from −13.79 to −13.78, and the largest drawdown stays at 100.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
