# Bitcoin against ether by their three-week return, hourly

Draw `draw-1203051803`: a revise draw for an hourly strategy in the crypto market, on `eth-btc-ratio-hourly`. This thesis was written before any test.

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
