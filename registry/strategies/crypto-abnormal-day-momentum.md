# Crypto: follow a day of abnormal return

Draw `draw-1202224751`: an explore draw for a daily strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** After an abnormal day, a coin moves on in the same direction the next day.
- **Rule:** Each day, hold BTC-USD and ETH-USD long after a return above 2 z-scores and short after one below -2, for one day, else bills.
- **Result:** Sharpe -2.65 against the benchmark's +0.96 from 2016 to 2026, with a drawdown of 100% against 91%; rejected.

## The claim

After a day on which a coin's return is abnormal, the coin's next day moves on in the same direction. So, each day, hold BTC-USD and ETH-USD long after an abnormally high day and short after an abnormally low day, for one day, and hold bills otherwise. This rule earns more after costs than holding the two coins.

## The mechanism

Crypto has no cash flows to anchor its value, and much of its trade is by retail holders who react to news and to price. A large move draws attention, and attention brings in late buyers after a rise and forced or panicked sellers after a fall (leveraged longs liquidated on perpetual-swap venues). That flow arrives over more than one day, so the price goes on in the direction of the shock. The traders who lose to the rule are the late ones, who buy the day after a jump and sell the day after a crash, and the market makers who take the other side of that flow.

The rule is in the market only on the days after a shock. So, unlike `crypto-trend-ma`, it trades seldom, and its costs should take a smaller part of its gross return.

## The sources

- Caporale, G. M. and Plastun, A. Momentum effects in the cryptocurrency market after one-day abnormal returns. *Financial Markets and Portfolio Management*. <https://doi.org/10.1007/s11408-020-00357-1>. Its full text is behind Springer's login, and this run couldn't read it. Only its title, which states the claim, is used. Its sample end, its publication date, its threshold and its results are not checked here, so the spec has no `source` (the registry needs a date for one, and none was read), and the backtest has no out-of-sample split.
- The threshold of 2 standard deviations, the 365-day window and the one-day hold are this thesis's own choices. They were not tuned.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Yahoo Finance.
- Horizon: daily. The rule acts on each daily bar.
- Signal: `z = zscore(return(price, 1), 365)`, the last day's return as a z-score over the last 365 daily returns. A day is abnormal when `z > 2` or `z < -2`.
- Sizing: `side: sign`, equal shares. After an abnormal day it holds the coin long when `z > 2` and short when `z < -2`, to the next close. A coin with no abnormal day isn't held. With no coin held, the book is in bills.
- Benchmark: the default, 1/N of the two coins held without a rule.

## The result expected, and what refutes it

Expected: a positive mean excess return over bills after costs, and a Sharpe ratio after costs above the 1/N buy-and-hold, with a mean gross exposure near 5% and a far smaller drawdown.

Refuted if its mean return after costs on the days it holds a coin is at or below zero, or if its deflated Sharpe ratio is below the harness's level. The rule is out of the market on most days, so it may earn less in total than the coins. That alone doesn't refute the continuation, but it fails the harness's test against the benchmark.

## The result

The test: `scripts/backtest.py crypto-abnormal-day-momentum`, on Yahoo Finance's daily bars from 2015-09-19 to 2026-12-02 (4,092 periods), with idle cash at FRED's three-month bill rate. The first 365 daily returns warm up the z-score. The rule holds short positions, which the tax rules here don't cover, so the result is before tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha at a family-wise error of 10%, and the mean excess over the benchmark is −0.003924 a period.

| Metric | Strategy, net | BTC-USD bought and held |
| --- | --- | --- |
| Total | −99.98% | +25,078.6% |
| A year | −53.1% | +63.8% |
| Volatility | 25.4% | 65.6% |
| Sharpe ratio | −2.94 | +1.05 |
| Max drawdown | −99.98% | −83.4% |

1/N of the two coins earned +58.0% a year, with a Sharpe ratio of +1.01. The rule held a coin on 541 of the 4,092 days, and its mean gross exposure was 7.2%. On those days its mean net return was −1.54%, and the median was −1.40%. Costs, summed over the run as a share of capital, were 63.2%. The harness's trading-speed check says that the return before costs isn't positive either.

**The thesis did not hold.** The next day doesn't follow an abnormal day. A count outside the harness, on the same bars, of the next day's return in the rule's direction gives this:

| After | Days | Mean, in the rule's direction | Days it went the rule's way | t |
| --- | --- | --- | --- | --- |
| BTC-USD, z > 2 | 124 | +0.06% | 47% | 0.15 |
| BTC-USD, z < −2 | 115 | −1.11% | 41% | −2.28 |
| ETH-USD, z > 2 | 70 | −0.54% | 43% | −0.99 |
| ETH-USD, z < −2 | 79 | −0.58% | 47% | −0.84 |

After a rise there is no continuation. After a fall the next day tends to bounce, most of all for bitcoin, so the short side loses. That is the reverse of the claim. This count is a diagnostic only. It is one look at the same data, not a new trial, and it suggests a reversal rule that would need its own thesis.

The costs make a loss into a ruin. The rule trades only on the days after a shock. On those days the bar's range is widest, and the harness estimates the spread from that range (#1175). So each one-day round trip costs about 1% of the position, about twice the gross loss.

## What it did without

- **The paper.** The full text of Caporale and Plastun is behind Springer's login, so its threshold, its window, its sample and its dates weren't read. The rule is this unit's own reading of the paper's title, and the spec has no `source`. The literature issue below asks for the paper.
- **Quoted spreads.** Yahoo has no quotes, and the range-based estimate is the worst case for a rule that trades only on volatile days. A dataset of quoted spreads is under `wanted`.
- **A survivor sample.** BTC and ETH are the two coins that survived and grew most. Yahoo's data drops dead coins.
- **Regulated venues.** Yahoo's crypto prices are a composite of unregulated exchanges.

## Literature issues opened

- #1472: Caporale and Plastun, *Financial Markets and Portfolio Management* (doi:10.1007/s11408-020-00357-1). It asks for the paper.

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2016-07-21, not 2015-09-19. The Sharpe ratio went from -2.94 to -2.73. The verdict doesn't change: rejected.

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 81 of 3,800 days change by more than 0.02 points, and the largest change is 0.15 points. The Sharpe ratio goes from −2.655 to −2.654, the return a year stays −55.7%, and the largest drawdown stays 100.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
