# Bitcoin against ether by their three-week return, hourly

Draw `draw-1203051803`: a revise draw for an hourly strategy in the crypto market, on `eth-btc-ratio-hourly`. This thesis was written before any test.

## In brief

- **Claim:** The relative trend of bitcoin and ether continues, so following it earns a positive return after costs.
- **Rule:** Each hour, hold long the coin of BTC-USD and ETH-USD with the higher 504-hour return, and short the other, in equal halves.
- **Result:** Sharpe -6.37 against the benchmark's +0.88 from 2016 to 2026, with a drawdown of 100% against 82%; rejected.

## The claim

`eth-btc-ratio-hourly` lost before costs: when the bitcoin-to-ether ratio stretched, the stretch kept going more often than it reversed. So the revision turns the bet around and follows the relative trend. Each hour, hold long the coin with the higher return over the last three weeks, and short the other, in equal halves. The pair earns a positive return after costs, with little exposure to crypto as a whole.

This is a new trial in the family of `eth-btc-ratio-hourly`, not a replacement. The parent's result stays published, and the deflated Sharpe ratio counts both trials. The revision was chosen after the parent's loss was seen, which is why the family count matters here.

## The mechanism

Liu, Tsyvinski and Wu find that crypto momentum is a priced factor, and that it lives in the larger coins. Their explanation is investor attention and slow reaction: news about one coin, such as an upgrade or a flow into a fund that holds only bitcoin, reaches prices over weeks, not hours. The parent's result agrees: ether fell against bitcoin in long trends in 2024 to 2026. The ones who lose are the traders who buy the coin that has fallen behind, expecting the ratio to revert, as the parent did.

## The sources

- Liu, Tsyvinski and Wu, "Common risk factors in cryptocurrency" (2022), reviewed in `docs/literature/crypto-risk-factors.md`. The review reads the NBER working paper w25882 of May 2019. Its sample runs from 2014 to 2018, and it states no exact last day, so the sample end here is the year 2018. The publication date is the working paper's year, 2019. Its three-week momentum, top fifth minus bottom fifth, earns 4.1% a week before costs (t = 2.74), and 4.2% a week among the coins above the median size.
- The parent, `eth-btc-ratio-hourly` (draw-1202105412): rejected, with a net Sharpe ratio of −2.33 and a loss before costs.

## The exact rule

- Tickers: BTC-USD and ETH-USD, Yahoo's hourly bars.
- Score: each coin's return over the last `lookback: 504` hourly bars. That is three weeks of a market open all day, the paper's three-week lookback.
- Sizing: `side: long_short`, `top: 1`. Hold the coin with the higher score long and the other short, in equal halves, every hour. There is no threshold, so the book is always in the pair.
- Benchmark: 1/N of the two held long.
- Costs: the coins' spreads are range-estimated (#1175).

Two coins can't be ranked into fifths, so the rule ranks the pair. The paper rebalances weekly. This rule reads the score each hour, as the draw's horizon asks, so it trades when the ranking flips, which may be often when the two returns are close.

## The result expected, and what refutes it

Expected: a positive mean return before costs, the opposite of the parent's sign. After costs, positive only if the ranking flips seldom enough that range-estimated spreads don't take the edge.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The out-of-sample check is the whole backtest, because the sample is after 2019.

## The result

The test: `scripts/backtest.py eth-btc-momentum-hourly`, on Yahoo's hourly BTC-USD and ETH-USD from 2024-12-24 to 2026-12-03 (16,986 periods), with idle cash at the three-month bill rate. The first three weeks of bars go to the lookback. Tax isn't applied, because the rules here don't cover shorts. The family now has two trials, and `--family` reran both records.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 2 trials.

| Metric | Strategy, net | 1/N of the two, held long |
| --- | --- | --- |
| Total | −99.8% | |
| A year | −95.6% | −33.2% |
| Volatility | 30.8% | |
| Sharpe ratio | −10.11 | −0.50 |
| Max drawdown | −99.8% | −65.3% |

The book was always in the pair. It traded 3.9% of capital an hour on average: the ranking flipped 297 times in two years, about 150 times a year. Costs came to 118% of the starting capital, in currency. Most of them were paid after equity had fallen far, so as a share of the equity of each hour they were much more.

**The thesis held before costs, and failed after them.** The harness's trading-speed check says the return before costs isn't positive. That check is wrong here (#1583): it adds the costs over the starting capital to returns over the equity of each hour, and most of the costs were paid after equity had fallen far. An independent computation from the same hourly closes, with the same position each hour and no costs, gives a sum of hourly returns of +0.57, about 29% a year, with a Sharpe ratio before costs of about 1.56. The same computation on the parent's rule gives −0.17. So the relative trend between the coins was real in 2024 to 2026, and fading it lost, as the parent found. But each unit traded costs about 1%: Coinbase Advanced's taker fee at its Intro tier, 0.9% (#1451), and the range-estimated spread (#1175). A rule that flips about 150 times a year, trading two units of capital each time, can't pay that.

**After the source.** The whole backtest is after the source's sample end of 2018. The edge didn't hold after costs: the Sharpe ratio is −9.98 against the benchmark's −0.34.

What a next trial in this family could change: rebalance weekly, as the paper does, or hold the ranking until the gap between the two returns passes a band, so that the book flips less. Each is a new trial, and the family count would rise to three.

## What it did without

- **A cheaper venue.** The fee is Coinbase Advanced's US Intro tier, 0.9% for a taker (#1451). This decides the verdict, not the spread estimate: at 0.9% a unit, about 340 units traded a year cost more than the capital. At a high-volume tier or a venue with fees of a few basis points, the same trades would cost a few percent a year, below the gross return of about 29% a year. The harness doesn't model such a tier.
- **Quoted spreads for crypto.** The coins' spreads are range-estimated (#1175), on top of the fee.
- **A cross-section.** The paper ranks hundreds of coins into fifths. Two coins can only be ranked against each other.
- **A long sample.** About two years of hourly bars.
- **Tax on shorts.** The tax rules don't cover short positions.

## Literature issues opened

None. Its source is reviewed already (`docs/literature/crypto-risk-factors.md`). The harness issue #1583 was opened from this result.
