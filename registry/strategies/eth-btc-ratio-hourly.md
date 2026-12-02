# Bitcoin against ether when their ratio stretches, hourly

Draw `draw-1202105412`: an explore draw for an hourly strategy in the crypto market. This thesis was written before any test.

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
