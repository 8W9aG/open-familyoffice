# Bitcoin against ether when their ratio stretches, hourly

Draw `draw-1202105412`: an explore draw for an hourly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** When the bitcoin-to-ether ratio stretches, it partly reverses, so trading the pair earns a positive return after costs.
- **Rule:** Hold the cheap coin of BTC-USD and ETH-USD long and the dear one short while the ratio is over two standard deviations from its 672-hour mean, else bills.
- **Result:** Sharpe -8.14 against the benchmark's +0.94 from 2016 to 2026, with a drawdown of 100% against 91%; rejected.

## The claim

Bitcoin and ether respond to much of the same news, so when the bitcoin-to-ether ratio stretches more than two standard deviations from its four-week mean within hours, the stretch partly reverses. So hold the cheap coin long and the dear one short in equal halves while the stretch lasts. The pair earns a positive return after costs, with little exposure to crypto as a whole.

## The mechanism

As for `gold-silver-ratio-hourly`: a large order or a liquidation in one coin moves its price before arbitrage across the two catches up, and liquidity providers who take the other side are paid when it does (Gatev, Goetzmann and Rouwenhorst 2006). Crypto has more forced selling than metals, from leveraged positions liquidated on one coin's exchange, so the stretches may be larger and revert faster. The ones who lose are the liquidated traders whose orders stretch the ratio.

## The sources

- Gatev, Goetzmann and Rouwenhorst (2006), reviewed in `docs/literature/pairs-trading.md`.
- `gold-silver-ratio-hourly` (draw-1202100642, #1300), the same rule on GLD and SLV: a candidate, with a net Sharpe ratio of 1.49 over 2024 to 2026.

## The exact rule

`gold-silver-ratio-hourly`'s rule on BTC-USD and ETH-USD in place of GLD and SLV, with `window: 672` hourly bars in place of 140, because these markets trade all day, so four weeks is 672 hours, not 140. Each leg's z-score of `difference(ratio(ticker(BTC-USD), price), ratio(price, ticker(ETH-USD)))` is opposite to the other's. Hold while it is above 2 or below −2 (`side: sign`), else bills. Benchmark: 1/N of the two held long.

The coins have no quoted spread in the registry, so theirs are range-estimated (#1175). That may make costs too high for an hourly rule, as it did in `crypto-intraday-momentum`.

## The result expected, and what refutes it

Expected: a positive mean return before costs on the held hours. After costs, positive only if the stretches are large enough to pay for range-estimated spreads.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.

## The result

The test: `scripts/backtest.py eth-btc-ratio-hourly`, on Yahoo's hourly BTC-USD and ETH-USD from 2024-12-03 to 2026-12-02 (17,472 periods), on the fixed hourly feed and clock (#1229, #1235), with idle cash at the three-month bill rate. Tax isn't applied, because the rules here don't cover shorts.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95.

| Metric | Strategy, net | 1/N of the two, held long |
| --- | --- | --- |
| Total | −41.3% | |
| A year | −23.4% | −32.7% |
| Volatility | 11.2% | |
| Sharpe ratio | −2.33 | −0.48 |
| Max drawdown | −42.3% | −65.1% |

The book held the pair 15.2% of the hours. Costs came to 29.5% of capital.

**The thesis did not hold, even before costs.** The harness reports that the rule's return before costs isn't positive. So in these two years, a stretch in the bitcoin-to-ether ratio kept going more often than it reversed, and holding the cheap coin against the dear one lost money. The same rule on gold and silver earned a Sharpe ratio of 1.49. A likely reason, not measured here, is that ether fell against bitcoin in long trends over this period, so a ratio stretch was often the start of a trend, not a dislocation.

**Note, 2026-12-03.** The record was rerun when `eth-btc-momentum-hourly` (draw-1203051803) joined the family, so it now counts 2 trials. The verdict is still rejected. The numbers above are from before #1451 charged Coinbase Advanced's fee on BTC-USD and ETH-USD. The record now shows −84.0% a year and a Sharpe ratio of −10.77, with costs of 92% of the starting capital. An independent computation from the hourly closes gives the rule a sum of hourly returns before costs of −0.17, so the finding that it lost before costs still holds.

## What it did without

- **Quoted spreads for crypto.** The coins' spreads are range-estimated (#1175). The rule lost before costs, so they don't decide it.
- **A long sample.** About two years of hourly bars.
- **Tax on shorts.** The tax rules don't cover short positions.

## Literature issues opened

None. Its source is reviewed already.
