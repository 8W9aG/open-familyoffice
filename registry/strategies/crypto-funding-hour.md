# Bitcoin and ether in the hour after each perpetual-futures funding

Draw `draw-1203162103`: an explore draw for an hourly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** Bitcoin and ether earn more in the hour after each perpetual-futures funding time, so holding them only then beats holding them all day.
- **Rule:** Hold BTC-USD and ETH-USD long in equal halves from 00:00 to 01:00, 08:00 to 09:00 and 16:00 to 17:00 UTC, else bills.
- **Result:** Sharpe -33.51 against 1/N's +0.78 from 2015 to 2026, with a drawdown of 100% against 90%; rejected.

## The claim

Bitcoin and ether earn more in the hour after each perpetual-futures funding time (00:00, 08:00 and 16:00 UTC) than in other hours. So holding BTC-USD and ETH-USD long only in those three hours earns a positive return after costs, with a Sharpe ratio above that of the two held long all day.

## The mechanism

The large crypto venues settle perpetual-futures funding every eight hours, at 00:00, 08:00 and 16:00 UTC. Funding has been positive most of the time: longs pay shorts. A long who closes just before the settlement and opens again just after it pays no funding for that period. If enough longs do this, they sell into the settlement and buy after it, so the price falls into the settlement and recovers in the hour after it. The rule takes the other side of their selling and holds through their buying. The ones who lose to it are the longs who pay a spread twice to avoid one funding payment, and the market makers who absorb their flow at the settlement.

Hansen, Kim and Kimbrough find spikes in volume and volatility at 00:00 and 16:00 UTC, and smaller ones at 08:00, on Binance and Coinbase, for bitcoin and ether. They relate them to the funding times. They report volume and volatility, not returns. So the return pattern in this thesis is this thesis's own claim, not the paper's.

## The sources

- Hansen, P. R., Kim, C. and Kimbrough, W. (2021). Periodicity in Cryptocurrency Volatility and Liquidity. arXiv:2109.12142. The sample ends on 31 May 2021. It was first posted on 24 September 2021.
- Baur, D. G., Cahill, D., Godfrey, K. and Liu, Z. F. (2019). Bitcoin time-of-day, day-of-week and month-of-year effects in returns and trading volume. *Finance Research Letters* 31, 78–92. Only its abstract was read: it finds time-of-day effects in returns that do not persist over time. This is the main reason to expect the claim to fail.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on Coinbase Exchange's hourly bars.
- Horizon: hourly.
- Score: the ticker's price, which is above zero, so every ticker is held when the gate is open (`side: long`, equal weights).
- Gate: act on the bars that start at 23:00, 07:00 and 15:00 UTC. The order fills at that bar's close, so the book holds the hour from 00:00 to 01:00, from 08:00 to 09:00 and from 16:00 to 17:00 UTC (`registry/README.md`, *When a rule acts*). Bills otherwise.
- Benchmark: the default, 1/N of the two held long.

## The result expected, and what refutes it

Expected: a mean return in the three held hours above the mean of all hours, before costs.

Refuted if the return before costs (the net total plus the costs) isn't above zero, or the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The rule trades three round trips a day. The coins' spreads come from the range estimator, which overstates them (#1175). So costs can decide it even if the thesis holds before costs. The return before costs is the test of the mechanism.

## The result

The test: `scripts/backtest.py crypto-funding-hour`, on Coinbase Exchange's hourly bars from 2015-01-01 to 2026-12-03 (104,510 periods), with idle cash at the three-month bill rate. ETH-USD starts on 2016-05-23.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha.

| Metric | Strategy, net | 1/N of the two, held long |
| --- | --- | --- |
| A year | -100.0% | +40.3% |
| Sharpe ratio | -35.50 | +0.81 |
| Max drawdown | -100.0% | -90.2% |

The book was in the market 12.5% of the time, three hours a day. Costs came to 84 times capital over the twelve years, from six fills a day.

**The thesis did not hold, even before costs.** The harness's trading-speed check reports that the rule's return before costs isn't positive. So the hours after the funding times did not pay a premium over the coins' other hours. The rule earned less than its share of the coins' rise, which is what the thesis said would refute it. This agrees with Baur, Cahill, Godfrey and Liu, who find time-of-day effects in bitcoin's returns that do not persist.

**After the source.** The backtest is split at Hansen, Kim and Kimbrough's sample end, 2021-05-31. The Sharpe ratio was -30.29 before it, against 1/N's +1.27, and -47.86 after it, against 1/N's +0.40. The mean excess over the benchmark was negative on both sides, so there was no edge after the source's date. The source reports volume and volatility, not returns, so this is a test of this thesis's claim, not of the paper's.

**The costs are overstated, but don't decide it.** The coins have no quoted spread in the registry, so their spreads come from the range estimator, which overstates them (#1175). The sign before costs is what refutes the thesis.

## What it did without

- **The funding rate itself.** The mechanism needs positive funding, when longs pay. The rule held the hour after every settlement, whatever the funding rate was. A rule that held only after a settlement of high positive funding would test the mechanism more sharply. That needs a funding-rate history, recorded under `wanted`.
- **The perpetual-futures era only.** Binance's perpetuals, which settle at 00:00, 08:00 and 16:00 UTC, started in September 2019. BitMEX's, from 2016, settle at 04:00, 12:00 and 20:00 UTC. The years before 2019 test the 00:00, 08:00 and 16:00 hours with no Binance settlement in them. The after-the-source span, from June 2021, is all in the Binance era, and it was negative too.
- **Clean early data.** The data-quality check flags Coinbase's 2015 bars at 01:00 UTC, with moves of up to 41% in one bar.
- **A quoted spread and a crypto cost model.** See #1175.

## Literature issues opened

- Issue #1729: Hansen, Kim and Kimbrough (2021), arXiv:2109.12142.
- Issue #1730: Baur, Cahill, Godfrey and Liu (2019), *Finance Research Letters*.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from −33.51 to −33.48, and the largest drawdown stays at 100.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
